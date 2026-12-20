"""Dados do desenho animado "Jesus não subiu ao céu de Land Rover": palavras com tempo final (1,15x) e
envelope da voz por quadro (15 qps) para a boca. Voz = voz.wav do curto 02 (reel_palco2, já em 1,15x)."""
import json, numpy as np, soundfile as sf, sys
W02, VOZ, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
L = [l.split(None, 1) for l in open(W02).read().splitlines()[1:]]
words = [dict(t=round(float(a) / 1.15, 3), w=b) for a, b in L]
for i, w in enumerate(words):
    w["e"] = round(min(words[i + 1]["t"] if i + 1 < len(words) else w["t"] + 0.6, w["t"] + 0.9), 3)
v, sr = sf.read(VOZ, dtype="float32"); v = v.mean(1) if v.ndim > 1 else v
F = 15; n = int(len(v) / sr * F) + 1
rms = np.array([np.sqrt(np.mean(v[int(i * sr / F):int((i + 1) * sr / F)] ** 2) + 1e-12) for i in range(n)])
db = 20 * np.log10(rms + 1e-9); lev = np.clip((db + 42) / 22, 0, 1)   # -42 dB fechado … -20 dB aberto
json.dump(dict(words=words, mouth=[round(float(x), 2) for x in lev], dur=len(v) / sr), open(OUT, "w"), ensure_ascii=False)
print(len(words), "palavras", round(len(v) / sr, 2), "s", n, "quadros")
