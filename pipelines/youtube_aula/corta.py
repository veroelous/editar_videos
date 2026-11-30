"""Master cortado a partir de gravações brutas com erros/instruções ("editor … pronto", pausas de leitura).
Uso: PROJ=<pasta> corta.py   — lê edit/cortes.json:
  {"fontes": [{"src": "p1.mp4", "tr": "seg1", "keep": [[a, b], ...]}, ...], "gap": 0.45}
  keep = faixas de índices de palavras (inclusive) da transcrição edit/transcripts/<tr>.json.
Gera bruto.mp4 (1920x1080, 30 fps), edit/transcripts/bruto.json (tempos no master) e edit/cuts.json (instantes de corte).
Pausas entre palavras mantidas > gap viram gap (corta leitura/silêncio). Junções com crossfade de 8 ms no áudio."""
import json, os, subprocess, sys
import numpy as np

D = os.environ["PROJ"]; E = f"{D}/edit"; FPS = 30; SR = 48000; W, H = 1920, 1080
C = json.load(open(f"{E}/cortes.json")); GAP = C.get("gap", 0.45); PRE, POST = 0.08, 0.25

pieces, words = [], []   # pieces: (fonte, t0, t1)
for f in C["fontes"]:
    WS = json.load(open(f"{E}/transcripts/{f['tr']}.json"))["words"]
    idx = sorted({i for a, b in f["keep"] for i in range(a, b + 1)})
    run = []
    for i in idx:
        if run and (i != run[-1] + 1 or WS[i]["start"] - WS[run[-1]]["end"] > GAP):
            pieces.append((f, run)); run = []
        run.append(i)
    if run: pieces.append((f, run))

segs, out_t, cuts = [], 0.0, []
for f, run in pieces:
    WS = json.load(open(f"{E}/transcripts/{f['tr']}.json"))["words"]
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
    segs.append((f["src"], fa, fb)); out_t += (fb - fa) / FPS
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
        b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f"{D}/{src}", "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        cache[src] = np.frombuffer(b, np.float32).reshape(-1, 2)
    return cache[src]
XF = int(0.008 * SR); ramp = np.linspace(0, 1, XF)[:, None]
for src, fa, fb in segs:
    x = audio(src)[int(fa / FPS * SR):int(fb / FPS * SR)].copy()
    x[:XF] *= ramp[:len(x[:XF])]; x[-XF:] *= ramp[::-1][-len(x[-XF:]):]
    aud.append(x)
A = np.concatenate(aud); A.astype(np.float32).tofile(f"{E}/master.f32")

# vídeo: decodifica cada fonte a 30 fps e escreve só os quadros mantidos
enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", f"{E}/master.f32",
                        "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", f"{D}/bruto.mp4"],
                       stdin=subprocess.PIPE)
FS = W * H * 3
by_src = {}
for k, (src, fa, fb) in enumerate(segs): by_src.setdefault(src, []).append(k)
order = list(dict.fromkeys(s for s, _, _ in segs))
for src in order:
    ks = by_src[src]; dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", f"{D}/{src}", "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1",
                                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = 0; last = None
    for k in ks:
        _, fa, fb = segs[k]
        while n < fa:
            if len(dec.stdout.read(FS)) < FS: break
            n += 1
        while n < fb:
            fr = dec.stdout.read(FS)
            if len(fr) < FS: fr = last or bytes(FS)
            else: n += 1
            try: enc.stdin.write(fr); last = fr
            except BrokenPipeError: break
    dec.stdout.close(); dec.wait()
enc.stdin.close(); enc.wait(); os.remove(f"{E}/master.f32")
print("ok", f"{D}/bruto.mp4")
