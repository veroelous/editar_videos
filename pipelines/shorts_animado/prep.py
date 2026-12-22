"""Prepara um curto: voz tratada e sem silêncios, tempos das palavras já no vídeo final e recorte dele sem fundo.
Uso: prep.py <fonte.mp4> <palavras.json> <nº do curto, 1..8> <modelo_seg.tflite> <pasta_saida> <ele.json> [so_audio]
ele.json = {"ele": [[ini, fim], ...] em segundos do BRUTO, "capa": t}"""
import sys, os, json, subprocess, numpy as np, soundfile as sf
SRC, PAL, N, MOD, OUT, CFG = sys.argv[1:7]; SPEED, SR, FPS = 1.15, 48000, 30
os.makedirs(f"{OUT}/ele", exist_ok=True)
d = json.load(open(PAL)); d = d if isinstance(d, list) else d.get("curtos", d); c = d[int(N) - 1] if isinstance(d, list) else list(d.values())[int(N) - 1]
cfg = json.load(open(CFG))
AF = "highpass=f=90,afftdn=nf=-30:nr=10,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=2"
keep = []; parts = []
for tr in c["trechos"]:
    a, b = tr["ini"] - 0.03, tr["fim"] + 0.05
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a - 1:.3f}", "-t", f"{b - a + 2:.3f}", "-i", SRC, "-vn", "-ac", "1", "-ar", str(SR), "-af", AF, "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    x = x[SR:SR + int((b - a) * SR)].copy(); h = SR // 50
    e = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9); quiet = e < np.percentile(e, 80) - 24
    segs, i, s0 = [], 0, 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            if (j - i) * h / SR > 0.45: segs.append((s0, i * h + int(.16 * SR))); s0 = j * h - int(.12 * SR)
            i = j
        else: i += 1
    segs.append((s0, len(x)))
    for p, q in segs:
        y = x[p:q].copy(); r = min(int(.012 * SR), len(y) // 2)
        if r < 10: continue
        y[:r] *= np.linspace(0, 1, r); y[-r:] *= np.linspace(1, 0, r); parts.append(y); keep.append((a + p / SR, a + q / SR))
sf.write(f"{OUT}/v0.wav", np.concatenate(parts), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/v0.wav", "-af", f"atempo={SPEED},loudnorm=I=-15:TP=-2:LRA=8", "-ar", str(SR), f"{OUT}/voz.wav"], check=True)
MAP, o = [], 0.0
for a, b in keep: MAP.append((a, b, o)); o += (b - a) / SPEED
def out(ts):
    for a, b, p in MAP:
        if a <= ts <= b: return p + (ts - a) / SPEED
    return min(((abs(ts - z), p + (z - a) / SPEED) for a, b, p in MAP for z in (a, b)))[1]
W = [dict(w=w["w"], a=round(out(w["ini"]), 3), b=round(out(w["fim"]), 3), s=w["ini"]) for t in c["trechos"] for w in t["palavras"]]
nf = int(np.ceil(o * FPS)); ele = {}
def src_t(t): 
    a, b, p = next((m for m in reversed(MAP) if m[2] <= t + 1e-6)); return min(b, a + (t - p) * SPEED)
want = [(i, src_t(i / FPS)) for i in range(nf)]; want = [(i, t) for i, t in want if any(a <= t < b for a, b in cfg["ele"])]
json.dump(dict(dur=o, map=MAP, words=W, ele=[i for i, _ in want]), open(f"{OUT}/dados.json", "w"), ensure_ascii=False)
print("voz", round(o, 2), "s | bruto", round(sum(t["fim"] - t["ini"] for t in c["trechos"]), 1), "| cortes", len(keep), "| quadros dele", len(want))
if len(sys.argv) > 7: sys.exit()
# ---------------------------------------------------------------- recorte dele (4 processos)
import cv2, mediapipe as mp
from multiprocessing import Pool
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
Hs, Ws, K = 480, 854, 3.2
def seg(): return V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(base_options=P.BaseOptions(model_asset_path=MOD), output_confidence_masks=True))
def person(s, im): return 1 - np.squeeze(s.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=im.copy())).confidence_masks[0].numpy_view())
def frames(t0, n):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "1", "-ss", f"{t0:.3f}", "-i", SRC, "-vf", f"setpts=PTS/{SPEED},fps={FPS}", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while (b := p.stdout.read(Hs * Ws * 3)) and len(b) == Hs * Ws * 3: yield np.frombuffer(b, np.uint8).reshape(Hs, Ws, 3)
def cut(s, f, cx, y0, k=K, S=320):
    x0 = int(np.clip(cx - S / 2, 0, Ws - S)); y0 = int(np.clip(y0, 0, Hs - S))
    c = cv2.resize(f[y0:y0 + S, x0:x0 + S], None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4)
    br = (np.clip((c / 255.) ** .45, 0, 1) * 255).astype(np.uint8)   # versão clareada: separa o cabelo do fundo preto
    m = np.clip((np.minimum(person(s, c), person(s, br)) - .4) / .3, 0, 1).astype(np.float32); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))); n, lab, st, _ = cv2.connectedComponentsWithStats((m > .5).astype(np.uint8))
    if n > 1: m *= cv2.dilate((lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8), np.ones((9, 9), np.uint8))
    c = np.clip(c * 1.7 - cv2.GaussianBlur(c, (0, 0), 3) * .7, 0, 255).astype(np.uint8); c = cv2.bilateralFilter(c, 5, 16, 5)
    c = np.clip((c / 255.) ** .85 * 270, 0, 255).astype(np.uint8)
    return np.dstack([c[..., ::-1], (cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3))), (0, 0), 1.6) * 255).astype(np.uint8)])
def run(job):
    r = job; s = seg(); fs = list(frames(r[0][1], len(r))); pos = []
    for k in range(0, len(fs), 6):
        m = person(s, fs[k]) > .5; ys, xs = np.where(m); pos.append((k, np.median(xs), ys.min()) if len(xs) > 800 else (k, *(pos[-1][1:] if pos else (430, 60))))
    pos = np.array(pos, float); idx = np.arange(len(fs)); ker = 5
    def sm(v): v = np.pad(v, ker // 2, mode="edge"); return np.convolve(v, np.ones(ker) / ker, "valid")
    X, Y = np.interp(idx, pos[:, 0], sm(pos[:, 1])), np.interp(idx, pos[:, 0], sm(pos[:, 2]))
    for k, f in enumerate(fs): cv2.imwrite(f"{OUT}/ele/{r[k][0]:05d}.webp", cut(s, f, X[k], Y[k] - 22), [cv2.IMWRITE_WEBP_QUALITY, 90])
    return len(fs), len(r)
runs = []
for i, t in want:
    if runs and i == runs[-1][-1][0] + 1 and abs(t - runs[-1][-1][1] - SPEED / FPS) < .004: runs[-1].append((i, t))
    else: runs.append([(i, t)])
if __name__ == "__main__":
    with Pool(4) as p: res = p.map(run, runs, chunksize=1)
    print("recortes", res)
    s = seg(); f = next(frames(cfg["capa"], 1)); m = person(s, f) > .5; ys, xs = np.where(m)
    cv2.imwrite(f"{OUT}/capa.png", cut(s, f, np.median(xs), ys.min() - 22, 4, 300))
