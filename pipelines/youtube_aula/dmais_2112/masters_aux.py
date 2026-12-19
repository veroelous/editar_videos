"""Masters auxiliares alinhados ao bruto.mp4 (mesma duração, quadro a quadro), a partir de edit/segs.json:
  edit/tab_master.mp4 — lousa do tablet (só o papel), com o atraso por trecho (a câmera foi pausada várias vezes; o tablet não);
  edit/cel_master.mp4 — close do diário gravado no celular (cam = cel + 157,573 s).
Onde a fonte não existe, quadro preto. Uso: python3 -I masters_aux.py"""
import json, subprocess
import numpy as np
P = "/home/user/editar_videos/brutos/dmais_2112"; E = f"{P}/edit"; FPS = 30
SEGS = json.load(open(f"{E}/segs.json"))
raw = json.load(open(f"{P}/work/tab_map_raw.json"))   # (tab0, tab1, cam0, cam1, off, n)
blocks = []
for t0, t1, c0, c1, off, n in raw:
    if blocks and abs(blocks[-1][2] - off) < 0.15: blocks[-1][1] = c1
    else: blocks.append([c0, c1, off])
def tab_off(tc):
    for c0, c1, off in blocks:
        if c0 - 1.0 <= tc <= c1 + 1.0: return off
    return None
CROP = (70, 205, 1335, 1015)   # papel do OneNote (sem barras)
TW, TH = 1264, 810
CEL_OFF, CEL_DUR = 157.573, 96.8

def build(name, size, src_of):
    w, h = size; enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                                          "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-g", "30", "-pix_fmt", "yuv420p", f"{E}/{name}"], stdin=subprocess.PIPE)
    black = bytes(w * h * 3); have = 0
    for src, fa, fb in SEGS:
        n = fb - fa; r = src_of(fa / FPS, n)
        if r is None: enc.stdin.write(black * n); continue
        path, ss, vf = r; have += n
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-i", path, "-frames:v", str(n), "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        got = len(b) // (w * h * 3); b = b[:got * w * h * 3]
        if got < n: b += (b[-w * h * 3:] if got else black) * (n - got)
        enc.stdin.write(b)
    enc.stdin.close(); enc.wait(); print(name, "quadros com fonte:", have)

def tab_src(tc, n):
    off = tab_off(tc + n / FPS / 2)
    if off is None: return None
    x0, y0, x1, y1 = CROP
    return (f"{P}/dl/Video_6.mp4", tc - off, f"fps={FPS},crop={x1 - x0}:{y1 - y0}:{x0}:{y0},scale={TW}:{TH}:flags=lanczos")
def cel_src(tc, n):
    t = tc - CEL_OFF
    if t < 0 or t + n / FPS > CEL_DUR: return None
    return (f"{P}/dl/video_20261219_180305.mp4", t, f"fps={FPS},scale=1920:1080:flags=lanczos")
print("blocos do tablet:", [(round(a, 1), round(b, 1), o) for a, b, o in blocks])
build("tab_master.mp4", (TW, TH), tab_src)
build("cel_master.mp4", (1920, 1080), cel_src)
