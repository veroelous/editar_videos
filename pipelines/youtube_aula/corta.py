"""Master cortado a partir de gravações brutas com erros/instruções ("editor … pronto", pausas de leitura).
Uso: PROJ=<pasta> corta.py   — lê edit/cortes.json:
  {"fontes": [{"src": "p1.mp4", "tr": "seg1", "keep": [[a, b], ...], "aud": "p1_fix.wav" (opcional), "fim"/"ini": {"123": 45.6} (opcional: fim/início de palavra forçado), "aud_lag": [ms, ms/s] (opcional: atraso do "aud" em relação ao vídeo)}, ...], "gap": 0.45}
  keep = faixas de índices de palavras (inclusive) da transcrição edit/transcripts/<tr>.json.
  Cada entrada vira uma parte, na ordem da lista: para um GANCHO/cold open, ponha antes uma entrada com a frase mais forte
  (ex.: {"src": "p1.mp4", "tr": "seg1", "keep": [[724, 753]], "hook": true}) e depois o vídeo normal.
Gera bruto.mp4 (1920x1080, 30 fps), edit/transcripts/bruto.json (tempos no master) e edit/cuts.json (instantes de corte).
Pausas entre palavras mantidas > gap viram gap (corta leitura/silêncio). Junções com crossfade de 8 ms no áudio."""
import json, os, subprocess, sys
import numpy as np

D = os.environ["PROJ"]; E = f"{D}/edit"; FPS = 30; SR = 48000; W, H = 1920, 1080
C = json.load(open(f"{E}/cortes.json")); GAP = C.get("gap", 0.45); PRE, POST = 0.08, 0.25
AUD = {f["src"]: f.get("aud", f["src"]) for f in C["fontes"]}
LAG = {f["src"]: f.get("aud_lag", [0, 0]) for f in C["fontes"]}   # "aud": áudio corrigido em arquivo separado (evita copiar o vídeo)

# Silêncios medidos no ÁUDIO (o ASR costuma esticar a última palavra antes de uma pausa de leitura por 10–30 s).
SIL_DB, MINSIL = C.get("sil_db", -55), C.get("minsil", 0.6)
def silences(src):
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f"{D}/{AUD[src]}", "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(b, np.float32); n = 320; m = len(x) // n
    db = 20 * np.log10(np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1)) + 1e-9); q = db < SIL_DB
    runs, k = [], 0
    while k < m:
        if q[k]:
            j = k
            while j < m and q[j]: j += 1
            if (j - k) * 0.02 >= MINSIL: runs.append((k * 0.02, j * 0.02))
            k = j
        else: k += 1
    return runs
TRS = {}
for f in C["fontes"]:
    WS = json.load(open(f"{E}/transcripts/{f['tr']}.json"))["words"]; R = silences(f["src"]); nfix = 0
    for w in WS:
        for s0, s1 in R:
            if s0 > w["end"]: break
            if s1 < w["start"]: continue
            if s0 >= w["start"] + 0.08 and s0 < w["end"]: w["end"] = round(s0 + 0.05, 3); nfix += 1; break
            if s0 <= w["start"] < s1 - 0.05 and s1 < w["end"]: w["start"] = round(s1 - 0.05, 3); w.pop("onset", None); nfix += 1
    for k, v in f.get("fim", {}).items(): WS[int(k)]["end"] = v; nfix += 1   # fim da fala forçado (silêncio com ruído de fundo)
    for k, v in f.get("ini", {}).items(): WS[int(k)]["start"] = v; WS[int(k)].pop("onset", None); nfix += 1   # início forçado (fala emendada)
    TRS[f["tr"]] = WS; print(f["src"], len(R), "silêncios ≥", MINSIL, "s;", nfix, "palavras ajustadas", flush=True)

pieces, words = [], []   # pieces: (fonte, t0, t1)
for f in C["fontes"]:
    WS = TRS[f["tr"]]
    idx = sorted({i for a, b in f["keep"] for i in range(a, b + 1)})
    run = []
    for i in idx:
        if run and (i != run[-1] + 1 or WS[i]["start"] - WS[run[-1]]["end"] > GAP):
            pieces.append((f, run)); run = []
        run.append(i)
    if run: pieces.append((f, run))

segs, out_t, cuts = [], 0.0, []
for f, run in pieces:
    WS = TRS[f["tr"]]
    a = max(0.0, WS[run[0]].get("onset", WS[run[0]]["start"]) - PRE); b = WS[run[-1]]["end"] + POST
    if run[0] > 0: a = max(a, WS[run[0] - 1]["end"] + 0.02)
    if run[-1] + 1 < len(WS): b = min(b, WS[run[-1] + 1].get("onset", WS[run[-1] + 1]["start"]) - 0.02)
    fa, fb = round(a * FPS), round(b * FPS)
    if fb <= fa: continue
    if segs: cuts.append(round(out_t, 3))
    for i in run:
        w = dict(WS[i]); off = out_t - fa / FPS
        for k in ("start", "end", "onset"):
            if k in w: w[k] = round(w[k] + off, 3)
        w["src"] = f["tr"]; w["i_src"] = i; words.append(w)
    segs.append((f["src"], fa, fb, id(f))); out_t += (fb - fa) / FPS
for i, w in enumerate(words): w["i"] = i
os.makedirs(f"{E}/transcripts", exist_ok=True)
json.dump({"words": words}, open(f"{E}/transcripts/bruto.json", "w"), ensure_ascii=False, indent=0)
json.dump(cuts, open(f"{E}/cuts.json", "w"))
print(f"{len(segs)} trechos, {out_t:.1f} s ({out_t / 60:.1f} min), {len(cuts)} cortes")
if "--dry" in sys.argv: sys.exit()

# áudio
aud, cache = [], {}
def audio(src):
    if src not in cache:
        b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f"{D}/{AUD[src]}", "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        cache[src] = np.frombuffer(b, np.float32).reshape(-1, 2)
    return cache[src]
XF = int(0.008 * SR); ramp = np.linspace(0, 1, XF)[:, None]
for src, fa, fb, _ in segs:
    la, lb = LAG[src]; o = (la + lb * fa / FPS) / 1000   # "aud_lag": [ms, ms/s] atraso do áudio corrigido em relação ao vídeo
    x = audio(src)[int((fa / FPS + o) * SR):int((fb / FPS + o) * SR)].copy()
    x[:XF] *= ramp[:len(x[:XF])]; x[-XF:] *= ramp[::-1][-len(x[-XF:]):]
    aud.append(x)
A = np.concatenate(aud); A.astype(np.float32).tofile(f"{E}/master.f32")
if "--audio" in sys.argv:   # só refaz o áudio do master (o vídeo de bruto.mp4 continua o mesmo)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"{D}/bruto.mp4", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", f"{E}/master.f32",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", f"{D}/bruto.tmp.mp4"], check=True)
    os.replace(f"{D}/bruto.tmp.mp4", f"{D}/bruto.mp4"); os.remove(f"{E}/master.f32"); print("ok (só áudio)", f"{D}/bruto.mp4"); sys.exit()

# vídeo: por fonte, o próprio ffmpeg escolhe os quadros mantidos (select por índice a 30 fps) → parte; depois concat + áudio
json.dump([[s_, a_, b_] for s_, a_, b_, _ in segs], open(f"{E}/segs.json", "w"))
by_src = {}
# uma parte por entrada de "fontes", na ordem (permite abertura/cold open com trecho de outra parte do vídeo)
for src, fa, fb, fid in segs: by_src.setdefault((fid, src), []).append((fa, fb))
parts = []
for j, ((_, src), rr) in enumerate(by_src.items()):
    f0 = max(0, min(fa for fa, _ in rr) - 1)   # pula direto para o 1º quadro usado (seek preciso), em vez de decodificar a fonte inteira
    expr = "+".join(f"between(n,{fa - f0},{fb - 1 - f0})" for fa, fb in rr)
    open(f"{E}/sel_{j}.txt", "w").write(f"fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,select='{expr}',setpts=N/{FPS}/TB")
    out = f"{E}/vpart_{j}.mp4"; parts.append(out)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{f0 / FPS:.4f}", "-t", f"{(max(fb for _, fb in rr) - f0 + 2) / FPS:.4f}", "-i", f"{D}/{src}", "-filter_script:v", f"{E}/sel_{j}.txt", "-an",
                    "-c:v", "libx264", "-preset", "fast", "-crf", str(C.get("crf", 16)), "-pix_fmt", "yuv420p", "-r", str(FPS), out], check=True)
    want = sum(fb - fa for fa, fb in rr)
    got = int(subprocess.check_output(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", out]).decode())
    print(src, "quadros", got, "esperados", want, flush=True)
    if got < want:   # fonte terminou antes do fim do último trecho: repete o último quadro para não dessincronizar o áudio
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", out, "-vf", f"tpad=stop_mode=clone:stop={want - got}", "-c:v", "libx264", "-preset", "fast",
                        "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(FPS), out + ".pad.mp4"], check=True); os.replace(out + ".pad.mp4", out)
open(f"{E}/vparts.txt", "w").write("".join(f"file '{p_}'\n" for p_ in parts))
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{E}/vparts.txt", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", f"{E}/master.f32",
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", f"{D}/bruto.mp4"], check=True)
os.remove(f"{E}/master.f32")
print("ok", f"{D}/bruto.mp4")
