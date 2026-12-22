"""Monta a voz de um desenho a partir do Short/culto: junta trechos, encurta silêncios e acelera se preciso.
Uso: python voz.py <fonte.mp4> <voz.wav> <velocidade> <pausa_max_s> ini-fim [ini-fim ...]   (tempos em s da fonte)"""
import subprocess, sys, numpy as np, soundfile as sf
src, out, sp, pmax = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
SR = 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32); parts = []
def fade(s, n=480):
    s = s.copy(); n = min(n, len(s) // 2)
    if n: s[:n] *= np.linspace(0, 1, n); s[-n:] *= np.linspace(1, 0, n)
    return s
for seg in sys.argv[5:]:
    a, b = map(float, seg.split("-")); parts.append(fade(x[int(a * SR):int(b * SR)]))
y = np.concatenate(parts); h = SR // 50
db = np.array([20 * np.log10(np.sqrt(np.mean(y[i:i + h] ** 2)) + 1e-9) for i in range(0, len(y) - h, h)])
q = db < -42; keep = []; i = last = 0; pm = int(pmax * 50)
while i < len(q):
    if q[i]:
        j = i
        while j < len(q) and q[j]: j += 1
        if j - i > pm: keep.append((last, i + pm // 2)); last = j - (pm - pm // 2)
        i = j
    else: i += 1
keep.append((last, len(q)))
y = np.concatenate([fade(y[a * h:b * h], 240) for a, b in keep])
sf.write(out + ".tmp.wav", y, SR)
af = "highpass=f=80,loudnorm=I=-14:TP=-1.5:LRA=7" + (f",atempo={sp}" if sp != 1 else "")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".tmp.wav", "-af", af, "-ac", "2", "-ar", str(SR), out], check=True)
import os; os.remove(out + ".tmp.wav"); print(out, round(sf.info(out).duration, 2), "s")
