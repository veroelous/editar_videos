"""Trilha do desenho: voz (voz.wav do curto 02) + efeitos sintetizados nos pontos das cenas + pad bem baixo."""
import json, numpy as np, soundfile as sf, sys
VOZ, OUT, DUR = sys.argv[1], sys.argv[2], float(sys.argv[3])
D = json.load(open("dados.json")); W = D["words"]; wt = lambda i: W[i]["t"]
v, SR = sf.read(VOZ, dtype="float32"); v = v if v.ndim > 1 else np.stack([v, v], 1)
N = int(DUR * SR); out = np.zeros((N, 2), np.float32); out[:min(N, len(v))] += v[:N]
rng = np.random.default_rng(3); tt = lambda d: np.arange(int(d * SR)) / SR
def put(x, t, g=1.0, pan=0.0):
    i = int(t * SR); x = x[:max(0, N - i)]
    out[i:i + len(x), 0] += g * x * (1 - pan); out[i:i + len(x), 1] += g * x * (1 + pan)
def lp(x, a):  # passa-baixa de 1 polo
    y = np.zeros_like(x); acc = 0.0
    for k in range(len(x)): acc += a * (x[k] - acc); y[k] = acc
    return y
def env(n, at=0.01, rel=0.2):
    t = np.arange(n) / SR; return np.minimum(1, t / at) * np.exp(-t / rel)
def whoosh(d=0.4):
    n = int(d * SR); x = rng.standard_normal(n).astype(np.float32); t = np.arange(n) / n
    y = np.zeros(n, np.float32); acc = 0
    for k in range(n): a = 0.02 + 0.25 * np.sin(np.pi * t[k]); acc += a * (x[k] - acc); y[k] = acc
    return y * np.sin(np.pi * t) ** 2 * 0.9
def pop(f=520): t = tt(0.12); return (np.sin(2 * np.pi * (f + 900 * np.exp(-t * 40)) * t) * env(len(t), .002, .04)).astype(np.float32)
def thud(): t = tt(0.5); return (np.sin(2 * np.pi * (55 + 90 * np.exp(-t * 18)) * t) * env(len(t), .003, .16) * 1.4).astype(np.float32)
def chime(f=1318): t = tt(1.6); return ((np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.01 * t) + .3 * np.sin(2 * np.pi * f * 1.5 * t)) * env(len(t), .003, .5) * .35).astype(np.float32)
def coin(): t = tt(.35); f = rng.uniform(2400, 3600); return ((np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.48 * t)) * env(len(t), .001, .07) * .25).astype(np.float32)
def scratch():
    t = tt(.45); f = 300 + 1600 * np.abs(np.sin(2 * np.pi * 3.2 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sign(np.sin(ph)) * .25 * rng.uniform(.6, 1, len(t)) * env(len(t), .005, .25)).astype(np.float32)
def cough(): x = rng.standard_normal(int(.18 * SR)).astype(np.float32); return lp(x, .08) * env(len(x), .005, .05) * 3
def choir(d):
    t = tt(d); s = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 5 * t) * .3) for f in (261.6, 329.6, 392.0, 523.3))
    return (s / 4 * np.minimum(1, t / .5) * np.minimum(1, (d - t) / .2) * .22).astype(np.float32)
def rotor(d):
    n = int(d * SR); x = lp(rng.standard_normal(n).astype(np.float32), .05); t = np.arange(n) / SR
    return x * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 11 * t))) * np.minimum(1, t / 1.0) * 1.6
def click(): x = rng.standard_normal(int(.02 * SR)).astype(np.float32); return x * env(len(x), .0005, .004) * .5
# cortes de cena (mesmos de anim.html)
cuts = [wt(8), wt(16), wt(19), wt(22), wt(25), wt(38), wt(43), wt(60), wt(89), wt(96), wt(101), wt(112), wt(121), wt(124), wt(136), wt(150), wt(151), wt(166), 78.45, 81.35]
for c in cuts: put(whoosh(), c - .2, .35)
for k in range(14): put(coin(), wt(8) + .3 + k * .37 + rng.uniform(0, .2), .7, rng.uniform(-.6, .6))
put(pop(700), wt(59) + .25, .9); put(thud(), wt(59) + .25, .4)
for k in range(3): put(cough(), wt(73) + .1 + k * .28, .8, -.3)
put(thud(), wt(86), .7); put(pop(400), wt(74), .5)
put(chime(1046), wt(96) + .2, .6)
put(choir(wt(120) + .45 - wt(112)), wt(112), .9)
st1 = wt(120) + .45; put(scratch(), st1 - .05, .8); put(thud(), st1, 1.0)
put(rotor(wt(149) + .55 - (wt(140) + .4) + .3), wt(140) + .4, .5)
st2 = wt(149) + .55; put(scratch(), st2 - .05, .8); put(thud(), st2, 1.0)
put(pop(500), wt(162), .5); put(pop(560), wt(167), .5); put(chime(1318), wt(179), .7); put(chime(1760), wt(179) + .12, .4)
put(pop(650), 78.6, .7)
for k in range(5): put(click(), 78.8 + k * .11, .8)
put(click(), 81.35 + 1.5, 1.5); put(chime(1568), 81.35 + 1.55, .5)
# pad quente bem baixo (≈ −30 dB), some no fim
t = np.arange(N) / SR; pad = sum(np.sin(2 * np.pi * f * t) for f in (130.8, 196.0, 261.6)) / 3
pad *= (0.6 + 0.4 * np.sin(2 * np.pi * t / 8)) * np.minimum(1, t / 2) * np.minimum(1, (DUR - t) / 1.5) * 0.03
out += np.stack([pad, pad], 1).astype(np.float32)
pk = np.abs(out).max()   # sem normalizar: o limitador (ffmpeg alimiter) segura os picos dos efeitos
sf.write(OUT, out, SR, subtype="FLOAT"); print("ok", OUT, round(pk, 2))
