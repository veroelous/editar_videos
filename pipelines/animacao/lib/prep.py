"""Dados de um desenho (palavras com tempo + abertura da boca por quadro), a partir da voz JÁ na velocidade final.
Uso: python prep.py <voz.wav> <palavras.json do asr.py> <saida dados.json> [--txt palavras.txt]
- palavras.json: {"words":[{"text","start","end"}]} gerado por pipelines/reels_claude_style/asr.py sobre a própria voz.wav;
- também aceita palavras.txt (1ª linha cabeçalho, depois "tempo palavra") com --txt.
A transcrição tem que ser da própria voz.wav (mesma velocidade, mesmo corte); senão boca e legenda saem fora de sincronia."""
import json, sys, numpy as np, soundfile as sf
VOZ, SRC, OUT = sys.argv[1:4]
if "--txt" in sys.argv:
    L = [l.split(None, 1) for l in open(SRC, encoding="utf-8").read().splitlines()[1:] if l.strip()]
    words = [dict(t=round(float(a), 3), w=b.strip()) for a, b in L]
else:
    words = [dict(t=round(float(w["start"]), 3), w=w["text"].strip()) for w in json.load(open(SRC, encoding="utf-8"))["words"]]
for i, w in enumerate(words):
    w["e"] = round(min(words[i + 1]["t"] if i + 1 < len(words) else w["t"] + 0.6, w["t"] + 0.9), 3)
v, sr = sf.read(VOZ, dtype="float32"); v = v.mean(1) if v.ndim > 1 else v
F = 15; n = int(len(v) / sr * F) + 1
rms = np.array([np.sqrt(np.mean(v[int(i * sr / F):int((i + 1) * sr / F)] ** 2) + 1e-12) for i in range(n)])
lev = np.clip((20 * np.log10(rms + 1e-9) + 42) / 22, 0, 1)   # -42 dB boca fechada … -20 dB aberta
json.dump(dict(words=words, mouth=[round(float(x), 2) for x in lev], dur=len(v) / sr), open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
print(len(words), "palavras,", round(len(v) / sr, 2), "s,", n, "quadros")
for i, w in enumerate(words): print(f"{i:4d} {w['t']:7.2f} {w['w']}")   # índice i = wt(i) no cenas.js
