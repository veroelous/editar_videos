"""Prepara um curto: voz tratada e sem silêncios, tempos das palavras já no vídeo final e quadros dele (imagem original enquadrada).
Uso: prep.py <fonte.mp4> <palavras.json> <nº do curto, 1..8> <modelo_seg.tflite> <pasta_saida> <ele.json> [so_audio]
ele.json = {"ele": [[ini, fim], ...] em segundos do BRUTO, "capa": t}"""
import sys, os, json, subprocess, numpy as np, soundfile as sf
SRC, PAL, N, MOD, OUT, CFG = sys.argv[1:7]; SPEED, SR, FPS = 1.15, 48000, 30
os.makedirs(f"{OUT}/ele", exist_ok=True)
d = json.load(open(PAL)); d = d if isinstance(d, list) else d.get("curtos", d); c = d[int(N) - 1] if isinstance(d, list) else list(d.values())[int(N) - 1]
cfg = json.load(open(CFG)); LIM = cfg.get('limiar', 24); CORTA = cfg.get('corta', []); SEGURA = cfg.get('segura', [])   # corta/segura: trechos do bruto a tirar / a não encurtar
AF = "highpass=f=90,afftdn=nf=-30:nr=10,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=2"
keep = []; parts = []
for tr in c["trechos"]:
    a, b = tr["ini"] - 0.03, tr["fim"] + 0.05
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a - 1:.3f}", "-t", f"{b - a + 2:.3f}", "-i", SRC, "-vn", "-ac", "1", "-ar", str(SR), "-af", AF, "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    x = x[SR:SR + int((b - a) * SR)].copy(); h = SR // 50
    e = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9); quiet = np.convolve(np.pad(e, 2, mode='edge'), np.ones(5) / 5, 'valid') < np.percentile(e, 80) - LIM; ts = a + np.arange(len(e)) * .02
    for p, q in SEGURA: quiet[(ts >= p) & (ts < q)] = False
    segs, i, s0 = [], 0, 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            if (j - i) * h / SR > 0.45: segs.append((s0, i * h + int(.16 * SR))); s0 = j * h - int(.12 * SR)
            i = j
        else: i += 1
    segs.append((s0, len(x)))
    for p, q in CORTA:
        p, q = int((p - a) * SR), int((q - a) * SR); segs = [z for u, v in segs for z in ([(u, v)] if q <= u or p >= v else [(u, p), (q, v)]) if z[1] - z[0] > SR // 50]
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
W = [dict(w="" if any(p <= w["ini"] < q for p, q in CORTA) else w["w"], a=round(out(w["ini"]), 3), b=round(out(w["fim"]), 3), s=w["ini"]) for t in c["trechos"] for w in t["palavras"]]
nf = int(np.ceil(o * FPS)); ele = {}
def src_t(t): 
    a, b, p = next((m for m in reversed(MAP) if m[2] <= t + 1e-6)); return min(b, a + (t - p) * SPEED)
want = [(i, src_t(i / FPS)) for i in range(nf)]; want = [(i, t) for i, t in want if (any(a <= t < b for a, b in cfg["ele"]) if "ele" in cfg else any(a <= i / FPS < b for a, b in cfg["ele_out"]))]
json.dump(dict(dur=o, map=MAP, words=W, ele=[i for i, _ in want]), open(f"{OUT}/dados.json", "w"), ensure_ascii=False)
print("voz", round(o, 2), "s | bruto", round(sum(t["fim"] - t["ini"] for t in c["trechos"]), 1), "| cortes", len(keep), "| quadros dele", len(want))
if len(sys.argv) > 7: sys.exit()
# ---------------------------------------------------------------- quadros dele (4 processos); a segmentação só serve para achar onde ele está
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
CW, CH = 376, 320   # enquadramento no bruto (sempre com folga acima da cabeça)
def crop(f, cx, y0, cw=CW, ch=CH, k=2.6):   # imagem original, sem tirar o fundo
    x0 = min(max(cx - cw / 2, 0), Ws - cw); y0 = min(max(y0, 0), Hs - ch); W2, H2 = round(cw * k), round(ch * k)
    c = cv2.warpAffine(f, np.float32([[k, 0, -x0 * k], [0, k, -y0 * k]]), (W2, H2), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    c = cv2.bilateralFilter(c, 5, 14, 4); c = np.clip(c * 1.6 - cv2.GaussianBlur(c, (0, 0), 2.2) * .6, 0, 255)
    return np.clip((c / 255.) ** .88 * 262, 0, 255).astype(np.uint8)[..., ::-1]
def run(job):
    r = job; s = seg(); fs = list(frames(r[0][1], len(r))); pos = []
    for k in range(0, len(fs), 6):
        m = person(s, fs[k]) > .5; ys, xs = np.where(m); pos.append((k, np.median(xs), ys.min()) if len(xs) > 800 else (k, *(pos[-1][1:] if pos else (430, 60))))
    pos = np.array(pos, float); idx = np.arange(len(fs)); ker = 9   # câmera virtual lenta
    def sm(v): v = np.pad(v, ker // 2, mode="edge"); return np.convolve(v, np.ones(ker) / ker, "valid")
    X, Y = np.interp(idx, pos[:, 0], sm(pos[:, 1])), np.interp(idx, pos[:, 0], sm(pos[:, 2]))
    for k, f in enumerate(fs): cv2.imwrite(f"{OUT}/ele/{r[k][0]:05d}.webp", crop(f, X[k], Y[k] - 34), [cv2.IMWRITE_WEBP_QUALITY, 92])
    return len(fs), len(r)
runs = []
for i, t in want:
    if runs and i == runs[-1][-1][0] + 1 and abs(t - runs[-1][-1][1] - SPEED / FPS) < .004: runs[-1].append((i, t))
    else: runs.append([(i, t)])
if __name__ == "__main__":
    with Pool(4) as p: res = p.map(run, runs, chunksize=1)
    print("recortes", res)
    s = seg(); f = next(frames(cfg["capa"], 1)); m = person(s, f) > .5; ys, xs = np.where(m)
    cv2.imwrite(f"{OUT}/capa.png", crop(f, np.median(xs), ys.min() - 26, 262, 270, 3))
