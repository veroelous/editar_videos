"""Compara a sincronia do vídeo FINAL com a do master/bruto (que está em sincronia por construção).
Uso: sync_compare.py <final.mp4> <master.mp4> <face_landmarker.task> [janela_s=20] [passo_s=60]
Por janela mede: (1) deslocamento do ÁUDIO final × master (correlação, precisão de 1 ms);
(2) deslocamento do VÍDEO final × master (abertura da boca, 30 fps). Dessincronia = vídeo − áudio.
Positivo = no final o som chega DEPOIS da boca. Até ±40 ms é imperceptível."""
import subprocess, sys
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
FINAL, MASTER, MODEL = sys.argv[1:4]
WIN = float(sys.argv[4]) if len(sys.argv) > 4 else 20.0
STEP = float(sys.argv[5]) if len(sys.argv) > 5 else 60.0
SR, FPS = 8000, 30
dur = lambda v: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v]))
T1 = min(dur(FINAL), dur(MASTER)) - 1

import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

def aud(v, t0, d):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{d:.3f}", "-i", v, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.float32)

def mouth(v, t0, d, w=640, h=360):
    opt = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=MODEL), running_mode=vision.RunningMode.VIDEO, num_faces=1)
    lm = vision.FaceLandmarker.create_from_options(opt)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{d:.3f}", "-i", v, "-vf", f"fps={FPS},scale={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    out, k = [], 0
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        r = lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.frombuffer(b, np.uint8).reshape(h, w, 3)), int(k * 1000 / FPS)); k += 1
        if r.face_landmarks:
            L = r.face_landmarks[0]; out.append(abs(L[14].y - L[13].y) / (abs(L[152].y - L[10].y) or 1e-6))
        else: out.append(np.nan)
    p.wait(); lm.close(); return np.array(out)

def xlag(a, b, maxlag):
    """lag L (amostras) que maximiza corr(a[t], b[t-L]); L>0: a está atrasado em relação a b."""
    n = min(len(a), len(b)); a, b = a[:n], b[:n]
    best, bl = -9, 0
    for L in range(-maxlag, maxlag + 1):
        x, y = (a[L:], b[:n - L]) if L >= 0 else (a[:n + L], b[-L:])
        ok = ~(np.isnan(x) | np.isnan(y))
        if ok.sum() < n * 0.4: continue
        x, y = x[ok], y[ok]; c = np.corrcoef(x, y)[0, 1]
        if c > best: best, bl = c, L
    return bl, best

def alag(a, b, maxms=500):
    n = min(len(a), len(b)); a, b = a[:n] - a[:n].mean(), b[:n] - b[:n].mean()
    N = 1 << (2 * n - 1).bit_length()
    c = np.fft.irfft(np.fft.rfft(a, N) * np.conj(np.fft.rfft(b, N)), N)
    m = int(maxms * SR / 1000); cand = np.concatenate([c[:m + 1], c[-m:]]); idx = np.argmax(cand)
    L = idx if idx <= m else idx - len(cand)
    return L * 1000 / SR, cand[idx] / (np.sqrt((a ** 2).sum() * (b ** 2).sum()) + 1e-9)

t, rows = 0.0, []
while t + 5 < T1:
    d = min(WIN, T1 - t)
    a_ms, ac = alag(aud(FINAL, t, d), aud(MASTER, t, d))
    vl, vc = xlag(mouth(FINAL, t, d), mouth(MASTER, t, d), 15)
    v_ms = vl * 1000 / FPS
    rows.append((t, a_ms, ac, v_ms, vc))
    print(f"{int(t // 60)}:{t % 60:04.1f}  áudio {a_ms:+.0f} ms (r={ac:.2f})  vídeo {v_ms:+.0f} ms (r={vc:.2f})  → dessincronia {a_ms - v_ms:+.0f} ms", flush=True)
    t += STEP
ok = [r[1] - r[3] for r in rows if r[2] > 0.3 and r[4] > 0.6]
if ok: print(f"dessincronia (janelas confiáveis): mediana {np.median(ok):+.0f} ms, de {min(ok):+.0f} a {max(ok):+.0f} ms")
