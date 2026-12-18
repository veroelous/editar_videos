"""Mede o atraso entre a boca e o áudio (sincronia labial) num vídeo de talking head.
Uso: sync_check.py <video.mp4> <face_landmarker.task> [janela_s=30] [passo_s=60] [ini_s=0] [fim_s=fim]
Para cada janela: abertura da boca (MediaPipe, 30 fps) × envelope do áudio (RMS a 30 Hz), correlação cruzada.
Saída: atraso em ms por janela. Positivo = o áudio vem DEPOIS da boca (som atrasado); negativo = som adiantado.
Até ±40 ms é imperceptível; acima de ~80 ms começa a incomodar."""
import subprocess, sys, json
import numpy as np

V, MODEL = sys.argv[1], sys.argv[2]
WIN = float(sys.argv[3]) if len(sys.argv) > 3 else 30.0
STEP = float(sys.argv[4]) if len(sys.argv) > 4 else 60.0
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", V]))
T0 = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
T1 = float(sys.argv[6]) if len(sys.argv) > 6 else dur
FPS, w, h, SR = 30, 640, 360, 16000

import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

def mouth_series(t0, d):
    opt = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=MODEL), running_mode=vision.RunningMode.VIDEO, num_faces=1)
    lm = vision.FaceLandmarker.create_from_options(opt)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{d:.3f}", "-i", V, "-vf", f"fps={FPS},scale={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    out, k = [], 0
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.frombuffer(b, np.uint8).reshape(h, w, 3))
        r = lm.detect_for_video(img, int(k * 1000 / FPS)); k += 1
        if r.face_landmarks:
            L = r.face_landmarks[0]
            face = abs(L[152].y - L[10].y) or 1e-6
            out.append(abs(L[14].y - L[13].y) / face)
        else:
            out.append(np.nan)
    p.wait(); lm.close()
    return np.array(out)

def audio_series(t0, d):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{d:.3f}", "-i", V, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True).stdout
    x = np.frombuffer(b, np.float32); hop = SR // FPS
    n = len(x) // hop
    return np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-10)

def lag_of(m, a, maxlag=10):
    n = min(len(m), len(a)); m, a = m[:n], a[:n]
    ok = ~np.isnan(m)
    if ok.mean() < 0.5: return None, 0.0, ok.mean()
    m = np.where(ok, m, np.nanmean(m))
    a = np.log(a)
    m = (m - m.mean()) / (m.std() + 1e-9); a = (a - a.mean()) / (a.std() + 1e-9)
    best, bl = -9, 0
    for L in range(-maxlag, maxlag + 1):   # L>0: áudio atrasado em relação à boca
        if L >= 0: c = np.mean(m[: n - L] * a[L:])
        else: c = np.mean(m[-L:] * a[: n + L])
        if c > best: best, bl = c, L
    return bl, best, ok.mean()

res = []
t = T0
while t + 5 < T1:
    d = min(WIN, T1 - t)
    L, c, cov = lag_of(mouth_series(t, d), audio_series(t, d))
    ms = None if L is None else round(L * 1000 / FPS)
    res.append((round(t, 1), ms, round(c, 2), round(cov, 2)))
    print(f"{int(t // 60)}:{t % 60:04.1f}  atraso {ms} ms  (correlação {c:.2f}, rosto em {cov:.0%} dos quadros)", flush=True)
    t += STEP
good = [r[1] for r in res if r[1] is not None and r[2] >= 0.25]
if good: print("mediana:", int(np.median(good)), "ms; faixa:", min(good), "a", max(good), "ms (janelas com correlação ≥ 0,25)")
