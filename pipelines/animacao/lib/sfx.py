"""Trilha dos desenhos: voz (voz.wav do curto, já em 1,15x) + efeitos sintetizados nos pontos marcados pelas cenas
(cue() em cenas.js, exportados por `node lib/render.js <pasta> cues cues.json`) + whoosh em cada corte + pad bem baixo.
Uso: python lib/sfx.py <cues.json> <voz.wav> <saida.wav>"""
import json, numpy as np, soundfile as sf, sys
CU, VOZ, OUT = sys.argv[1:4]
Q = json.load(open(CU)); DUR = Q["dur"]
v, SR = sf.read(VOZ, dtype="float32"); v = v if v.ndim > 1 else np.stack([v, v], 1)
N = int(DUR * SR); out = np.zeros((N, 2), np.float32); out[:min(N, len(v))] += v[:N]
rng = np.random.default_rng(3); tt = lambda d: np.arange(int(d * SR)) / SR
def put(x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[:N - i]; out[i:i + len(x), 0] += g * x * (1 - pan); out[i:i + len(x), 1] += g * x * (1 + pan)
def lp(x, a):
    y = np.zeros_like(x); acc = 0.0
    for k in range(len(x)): acc += a * (x[k] - acc); y[k] = acc
    return y
def env(n, at=0.01, rel=0.2): t = np.arange(n) / SR; return np.minimum(1, t / at) * np.exp(-t / rel)
def whoosh(d=0.4):
    n = int(d * SR); x = rng.standard_normal(n).astype(np.float32); t = np.arange(n) / n
    y = np.zeros(n, np.float32); acc = 0
    for k in range(n): a = 0.02 + 0.25 * np.sin(np.pi * t[k]); acc += a * (x[k] - acc); y[k] = acc
    return y * np.sin(np.pi * t) ** 2 * 0.9
def pop(f=520): t = tt(0.12); return (np.sin(2 * np.pi * (f + 900 * np.exp(-t * 40)) * t) * env(len(t), .002, .04)).astype(np.float32)
def thud(f=0): t = tt(0.5); return (np.sin(2 * np.pi * (55 + 90 * np.exp(-t * 18)) * t) * env(len(t), .003, .16) * 1.4).astype(np.float32)
def chime(f=1318): t = tt(1.6); return ((np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.01 * t) + .3 * np.sin(2 * np.pi * f * 1.5 * t)) * env(len(t), .003, .5) * .35).astype(np.float32)
def coin(f=0): t = tt(.35); f = rng.uniform(2400, 3600); return ((np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.48 * t)) * env(len(t), .001, .07) * .25).astype(np.float32)
def scratch(f=0):
    t = tt(.45); fr = 300 + 1600 * np.abs(np.sin(2 * np.pi * 3.2 * t)); ph = 2 * np.pi * np.cumsum(fr) / SR
    return (np.sign(np.sin(ph)) * .25 * rng.uniform(.6, 1, len(t)) * env(len(t), .005, .25)).astype(np.float32)
def cough(f=0): x = rng.standard_normal(int(.18 * SR)).astype(np.float32); return lp(x, .08) * env(len(x), .005, .05) * 3
def click(f=0): x = rng.standard_normal(int(.02 * SR)).astype(np.float32); return x * env(len(x), .0005, .004) * .5
def boing(f=0):
    t = tt(.6); fr = 180 + 220 * np.exp(-t * 4) * np.sin(2 * np.pi * 9 * t) ** 2; ph = 2 * np.pi * np.cumsum(fr) / SR
    return (np.sin(ph) * env(len(t), .005, .25) * .7).astype(np.float32)
def crick(f=0):   # grilo: 3 chilreios
    t = tt(.9); car = np.sin(2 * np.pi * 4300 * t); am = (np.sin(2 * np.pi * 30 * t) > 0) * ((t % .3) < .14)
    return (car * am * .12).astype(np.float32)
def gulp(f=0):
    t = tt(.22); fr = 260 + 500 * np.exp(-t * 25); ph = 2 * np.pi * np.cumsum(fr) / SR
    return (np.sin(ph) * env(len(t), .004, .06) * .8 + lp(rng.standard_normal(len(t)).astype(np.float32), .1) * env(len(t), .002, .03) * .6).astype(np.float32)
def splash(f=0): x = rng.standard_normal(int(.9 * SR)).astype(np.float32); return lp(x, .35) * env(len(x), .005, .25) * .5
def chalkf(f=0):
    t = tt(.5); x = rng.standard_normal(len(t)).astype(np.float32) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t) ** 2)
    return (x - lp(x, .3)) * env(len(t), .01, .4) * .25
def moo(f=0):
    t = tt(1.3); fr = 140 - 30 * t; ph = 2 * np.pi * np.cumsum(fr) / SR
    s = sum(np.sin(ph * k) / k for k in range(1, 7)); return (s * np.minimum(1, t / .15) * np.minimum(1, (1.3 - t) / .3) * .25).astype(np.float32)
def tick(f=0): t = tt(.05); return (np.sin(2 * np.pi * 2200 * t) * env(len(t), .0005, .01) * .5).astype(np.float32)
def rocket(f=0):
    n = int(1.4 * SR); x = lp(rng.standard_normal(n).astype(np.float32), .2); t = np.arange(n) / SR
    return x * np.minimum(1, t / .2) * np.minimum(1, (1.4 - t) / .5) * 1.2
def type_(f=0): x = rng.standard_normal(int(.015 * SR)).astype(np.float32); return x * env(len(x), .0005, .003) * .35
def poof(f=0): x = rng.standard_normal(int(.5 * SR)).astype(np.float32); return lp(x, .12) * env(len(x), .01, .12) * 1.6
def flip(f=0): x = rng.standard_normal(int(.08 * SR)).astype(np.float32); return (x - lp(x, .2)) * env(len(x), .002, .03) * .6
def choir(d=1.5, f=0):
    t = tt(d); s = sum(np.sin(2 * np.pi * fq * t + np.sin(2 * np.pi * 5 * t) * .3) for fq in (261.6, 329.6, 392.0, 523.3))
    return (s / 4 * np.minimum(1, t / .5) * np.minimum(1, (d - t) / .2) * .22).astype(np.float32)
FX = dict(pop=pop, thud=thud, chime=chime, coin=coin, scratch=scratch, cough=cough, click=click, boing=boing, cricket=crick,
          gulp=gulp, splash=splash, chalk=chalkf, moo=moo, tick=tick, rocket=rocket, type=type_, poof=poof, flip=flip)
for c in Q["cuts"]: put(whoosh(), c - .2, .35)
for c in Q["cues"]:
    k = c["kind"]
    if k == "choir": put(choir(c["f"] or 1.5), c["t"], c["g"], c["pan"]); continue
    fn = FX[k]; x = fn(c["f"]) if c["f"] and k in ("pop", "chime") else fn()
    put(x, c["t"], c["g"], c["pan"])
t = np.arange(N) / SR; pad = sum(np.sin(2 * np.pi * f * t) for f in (130.8, 196.0, 261.6)) / 3
pad *= (0.6 + 0.4 * np.sin(2 * np.pi * t / 8)) * np.minimum(1, t / 2) * np.minimum(1, (DUR - t) / 1.5) * 0.03
out += np.stack([pad, pad], 1).astype(np.float32)
sf.write(OUT, out, SR, subtype="FLOAT"); print("ok", OUT, round(float(np.abs(out).max()), 2), len(Q["cues"]), "sons", len(Q["cuts"]), "cortes")
