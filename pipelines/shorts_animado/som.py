"""som.py <cues.json> <voz.wav> <acervo> <saida.wav>: voz + efeitos sintetizados."""
import sys, json, numpy as np, soundfile as sf
CUE, VOZ, ACE, OUT = sys.argv[1:5]; sys.path.insert(0, ACE + "/pipelines/efeitos")
import motion, fx
SR = 48000; J = json.load(open(CUE)); v, _ = sf.read(VOZ, dtype="float32"); v = v if v.ndim == 1 else v.mean(1)
N = int((J["dur"] + J["tail"]) * SR); v = np.pad(v, (0, max(0, N - len(v))))[:N]; mix = np.stack([v, v], 1); S = motion.SFX(SR); rng = np.random.default_rng(3)
T = lambda d: np.arange(int(d * SR)) / SR
nz = lambda s: (s / np.abs(s).max()).astype(np.float32)
def glide(f0, f1, d, h=.3): t = T(d); f = f0 * (f1 / f0) ** (t / d); p = 2 * np.pi * np.cumsum(f) / SR; return nz((np.sin(p) + h * np.sin(2 * p)) * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .06))
def magic():
    o = np.zeros(int(1.1 * SR), np.float32)
    for i, f in enumerate([1047, 1319, 1568, 2093, 2637, 3136]): c = fx.chime(SR, f, .6); a = int(i * .055 * SR); o[a:a + len(c)] += c[:len(o) - a] * (1 - i * .1)
    return nz(o)
def fail(): return nz(np.concatenate([glide(311, 290, .16, .6), glide(247, 175, .34, .6)]))
def crash():
    t = T(.9); n = rng.standard_normal(len(t)); s = n * np.exp(-t * 9); 
    for f in (523, 811, 1327, 2210): s += .5 * np.sin(2 * np.pi * f * t) * np.exp(-t * 7)
    return nz(s + 2 * np.sin(2 * np.pi * 62 * t) * np.exp(-t * 8))
def slap(): t = T(.12); return nz(rng.standard_normal(len(t)) * np.exp(-t * 55) + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 40))
def boing(): t = T(.5); return nz(np.sin(2 * np.pi * (180 * t + 14 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5))) * np.exp(-t * 6))
def tada(): return nz(sum(np.pad(fx.chime(SR, f, .8), (0, 0)) for f in (784, 988, 1175)))
def moo(): t = T(1.0); f = 150 - 38 * t + 5 * np.sin(2 * np.pi * 5 * t); p = 2 * np.pi * np.cumsum(f) / SR; return nz(sum(np.sin(k * p) / k ** .8 for k in range(1, 8)) * np.minimum(1, t / .12) * np.minimum(1, (1 - t) / .3))
def thunder(): t = T(1.3); n = np.cumsum(rng.standard_normal(len(t))); n -= np.convolve(n, np.ones(900) / 900, "same"); return nz(n * np.exp(-t * 3.2) * np.minimum(1, t / .01))
def quebra():
    t = T(.7); s = rng.standard_normal(len(t)) * np.exp(-t * 26)
    for i in range(14): f = 1800 + 3600 * rng.random(); d = int(.3 * rng.random() * SR); u = T(.3); s[d:d + len(u)] += .5 * np.sin(2 * np.pi * f * u) * np.exp(-u * 22)
    return nz(s)
def ring(): t = T(.5); return nz((np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * (np.sin(2 * np.pi * 20 * t) > -.2) * np.minimum(1, (.5 - t) / .05))
def estouro(): t = T(.09); return nz(rng.standard_normal(len(t)) * np.exp(-t * 70))
LIB = {"moo": (moo, -23), "thunder": (thunder, -17), "quebra": (quebra, -14), "ring": (ring, -27), "estouro": (estouro, -17), "riser": (lambda: S.riser(.9), -24), "hit": (S.hit, -15), "thud": (lambda: S.hit(75, .4), -17), "pop": (lambda: S.pop(640), -20), "tick": (lambda: S.tick(1800, .035), -19), "click": (S.click, -14), "chime": (lambda: fx.chime(SR, 1319), -20),
       "magic": (magic, -21), "fail": (fail, -22), "crash": (crash, -14), "slap": (slap, -14), "boing": (boing, -19), "coin": (lambda: nz(np.concatenate([fx.chime(SR, 1975, .06), fx.chime(SR, 2637, .3)])), -22), "tada": (tada, -20)}
for t, k, db in J["cues"]: f, b = LIB[k]; motion.mix(mix, f(), max(0, t), b + db, SR)
for t in J["cuts"][1:] + [J["dur"]]: motion.mix(mix, S.whoosh(.42, 500, 2200), max(0, t - .1), -21, SR)
sf.write(OUT, np.clip(mix, -.97, .97), SR)
