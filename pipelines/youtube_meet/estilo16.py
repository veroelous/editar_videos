"""Estilo ELEGANTE 16:9 (mesma identidade dos reels: grafite + grão, Inter + Instrument Serif itálico dourado).
Layouts: CENTER (câmera ao centro), COL (câmera à esquerda + coluna de texto), FULL (texto em tela cheia + câmera no canto),
CARD (vinheta, sem câmera). Blocos: c_* (coluna), f_* (tela cheia), chapter, intro, endcard."""
import math, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, "/home/user/editar_videos/pipelines/reels_meet"); sys.path.insert(0, "/home/user/editar_videos/pipelines/efeitos")
from estilo import font, sprite, rich, INK, MUTED, GOLD, BG0, BG1, LINE
from fx import eo, eio, back, pr, cl, tw, with_alpha, blur_reveal

W, H = 1920, 1080
BOX = {"center": (480, 80, 1400, 1000), "col": (110, 130, 930, 950), "full": (1590, 760, 1850, 1020), "card": (1590, 760, 1850, 1020)}
CX0, CX1 = 1030, 1810            # coluna de texto
CMID = (CX0 + CX1) / 2
FX = 860                         # centro dos blocos de tela cheia (960 quando não há câmera)
GLOW = None
THEMES = {"dmais": dict(INK=(255, 255, 255), MUTED=(172, 178, 196), GOLD=(255, 211, 77), BG0=(18, 24, 44), BG1=(7, 9, 18),
                        GLOW=(43, 107, 251), serif="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf")}
def set_theme(name):
    """Troca a identidade (cores + fonte do título) em estilo.py e aqui, inclusive nos valores padrão dos argumentos.
    "dmais": Desenvolve Mais (fundo azul-marinho, brilho azul #2B6BFB, ênfase em itálico amarelo, títulos em Inter Display Bold)."""
    import estilo as es, types
    th = THEMES[name]; g = globals(); old = {k: getattr(es, k) for k in ("INK", "MUTED", "GOLD", "BG0", "BG1")}
    rep = {old[k]: th[k] for k in old}
    for mod in (es, sys.modules[__name__]):
        for k in old: setattr(mod, k, th[k])
        for v in list(vars(mod).values()):
            if isinstance(v, types.FunctionType) and v.__defaults__:
                v.__defaults__ = tuple(rep.get(d, d) if isinstance(d, tuple) else d for d in v.__defaults__)
    g["GLOW"] = th["GLOW"]; es.OVR["serif"] = th["serif"]; es._f.clear()

def set_audio_only():
    global CX0, CX1, CMID, FX
    CX0, CX1, FX = 360, 1560, 960; CMID = (CX0 + CX1) / 2

def env(t, t0, t1, din=0.5, dout=0.4): return eo(pr(t, t0, din)) * (1 - eio(pr(t, t1 - dout, dout)))

def line_rich(layer, line, x, y, size, k, base="serif", col=INK, align="left", maxw=780, alpha=1.0):
    """Linha com *destaque*; align left (x = início) ou center (x = centro). y = topo. Retorna tamanho usado."""
    while True:
        parts = rich(line, size, base, col); wsum = sum(tw(p[0], p[1]) for p in parts)
        if wsum <= maxw or size < 28: break
        size = int(size * 0.95)
    asc = parts[0][1].getmetrics()[0] if parts else size
    xx = x if align == "left" else x - wsum / 2
    for txt, f, c in parts:
        im = Image.new("RGBA", (tw(txt, f) + 60, int(size * 1.7)), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((30 - f.getbbox(txt)[0], 30 + asc - f.getmetrics()[0]), txt, font=f, fill=c + (255,))
        if k < 1 or alpha < 1: im = with_alpha(blur_reveal(im, k, 8), alpha)
        layer.alpha_composite(im, (int(xx - 30), int(y - 30 + 22 * (1 - eo(k)))))
        xx += tw(txt, f)
    return size

def wrap(text, f, maxw):
    out, cur = [], ""
    for w in text.split():
        c = (cur + " " + w).strip()
        if tw(c, f) > maxw and cur: out.append(cur); cur = w
        else: cur = c
    if cur: out.append(cur)
    return out

def kicker(layer, text, x, y, k, align="left", col=GOLD, size=24):
    f = font("caps", size); s = " ".join(text.upper()); w = tw(s, f)
    ImageDraw.Draw(layer).text((x if align == "left" else x - w / 2, y), s, font=f, fill=col + (int(255 * k),))
    return w

# ------------------------------------------------------------------ fundo, barra e moldura
_grain = None; _bgc = {}
def background(t):
    global _grain
    if _grain is None:
        rng = np.random.default_rng(1)
        _grain = [Image.fromarray(np.dstack([np.full((H, W), 255, np.uint8)] * 3 + [(rng.random((H, W)) * 14).astype(np.uint8)]), "RGBA") for _ in range(3)]
    key = round(t * 4)
    if key not in _bgc:
        if len(_bgc) > 4: _bgc.clear()
        tt = key / 4; g = np.linspace(0, 1, 54)[:, None, None]
        img = np.repeat(np.array(BG0, np.float32) * (1 - g) + np.array(BG1, np.float32) * g, 96, axis=1)
        yy, xx = np.mgrid[0:54, 0:96].astype(np.float32)
        glow = np.exp(-((xx - 48 - 10 * math.sin(tt * 0.13)) ** 2 / 900 + (yy - 22) ** 2 / 500))[..., None]
        img = img + glow * np.array(GLOW or GOLD, np.float32) * (0.05 + 0.02 * math.sin(tt * 0.3))
        _bgc[key] = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).convert("RGBA")
    bg = _bgc[key].copy(); bg.alpha_composite(_grain[int(t * 12) % 3]); return bg

def topbar(layer, t, total, left, right, a=1.0):
    d = ImageDraw.Draw(layer); d.rectangle([0, 0, W * min(1, t / total), 3], fill=GOLD + (220,))
    if a <= 0: return
    f = font("caps", 21); L = " ".join(left.upper()); R = " ".join(right.replace("*", "").upper())
    d.text((110, 46), L, font=f, fill=MUTED + (int(255 * a),)); d.text((W - 110 - tw(R, f), 46), R, font=f, fill=MUTED + (int(255 * a),))

_fc = {}
def cam(img, box, z, alpha=1.0, pulse=0.0):
    x0, y0, x1, y1 = box; pw, ph = int(x1 - x0), int(y1 - y0)
    if pw < 4 or alpha <= 0.01: return None, (0, 0)
    s = img.width; cw = s / z; c0 = (s - cw) / 2; cy0 = min(max(0, s * 0.46 - cw / 2), s - cw)
    piece = img.resize((pw, ph), Image.BICUBIC, box=(c0, cy0, c0 + cw, cy0 + cw)).convert("RGBA")
    if pulse > 0.05: piece = piece.filter(ImageFilter.GaussianBlur(2 * pulse))
    r = max(10, int(26 * pw / 820))
    if (pw, ph) not in _fc:
        if len(_fc) > 60: _fc.clear()
        sh = Image.new("RGBA", (pw + 160, ph + 160), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([80, 100, pw + 80, ph + 100], radius=r + 4, fill=(0, 0, 0, 150))
        m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=r, fill=255)
        _fc[(pw, ph)] = (sh.filter(ImageFilter.GaussianBlur(28)), m)
    shb, m = _fc[(pw, ph)]; lay = shb.copy(); lay.paste(piece, (80, 80), m)
    ImageDraw.Draw(lay).rounded_rectangle([80, 80, 80 + pw - 1, 80 + ph - 1], radius=r, outline=LINE + (46,), width=2)
    return (with_alpha(lay, alpha) if alpha < 1 else lay), (int(x0) - 80, int(y0) - 80)

# ------------------------------------------------------------------ blocos de coluna
def c_title(L, t, e):
    a = env(t, e["t0"], e["t1"]);  y = e.get("y", 430); size = e.get("size", 92)
    if a <= 0: return
    if e.get("kicker"): kicker(L, e["kicker"], CX0, y - 60, a)
    for j, ln in enumerate(e["lines"]):
        k = eo(pr(t, e["t0"] + 0.12 * j, 0.55)) * (1 - eio(pr(t, e["t1"] - 0.4, 0.4)))
        size = line_rich(L, ln, CX0, y, size, k, alpha=min(1, k * 1.5)); y += size * 1.08

def c_verse(L, t, e):
    a = env(t, e["t0"], e["t1"], 0.6)
    if a <= 0: return
    f = font("serif_i", e.get("size", 56)); lines = wrap(e["text"], f, CX1 - CX0)
    y = 540 - (len(lines) * f.size * 1.2 + 90) / 2
    kicker(L, e["ref"], CX0, y, a); ImageDraw.Draw(L).line([(CX0, y + 44), (CX0 + 80 * eo(pr(t, e["t0"] + 0.2, 0.5)), y + 44)], fill=GOLD + (int(200 * a),), width=2)
    y += 80
    for j, ln in enumerate(lines):
        k = eo(pr(t, e["t0"] + 0.25 + 0.15 * j, 0.6)) * (1 - eio(pr(t, e["t1"] - 0.4, 0.4)))
        im, pad, b = sprite(ln, f, INK); L.alpha_composite(with_alpha(blur_reveal(im, k, 8), k), (int(CX0 - pad), int(y - pad + 18 * (1 - k)))); y += f.size * 1.2

def c_statement(L, t, e):
    if not (e["t0"] <= t < e["t1"]): return
    size = e.get("size", 64); n = len(e["lines"]); y = 540 - n * size * 1.15 / 2
    for ln, tl in e["lines"]:
        k = eo(pr(t, tl - 0.1, 0.6)) * (1 - eio(pr(t, e["t1"] - 0.4, 0.4)))
        if k > 0: line_rich(L, ln, CX0, y, size, k, alpha=min(1, k * 1.4))
        y += size * 1.15

def c_list(L, t, e):
    a = env(t, e["t0"], e["t1"])
    if a <= 0: return
    gap = e.get("gap", 92); n = len(e["items"]); y = 540 - (n * gap + 60) / 2; d = ImageDraw.Draw(L)
    if e.get("title"): kicker(L, e["title"], CX0, y, a); y += 70
    fs = font("sans", e.get("size", 46)); fn = font("serif_i", 54); num = e.get("numbered", True)
    for j, it in enumerate(e["items"]):
        k = eo(pr(t, it[0] - 0.08, 0.5)) * (1 - eio(pr(t, e["t1"] - 0.4, 0.4)))
        if k > 0:
            if num:
                im, pad, _ = sprite(f"{j + 1:02d}", fn, GOLD); L.alpha_composite(with_alpha(im, k), (int(CX0 - pad), int(y - pad - 6)))
            tx = CX0 + (90 if num else 0)
            im, pad, b = sprite(it[1], fs, INK); L.alpha_composite(with_alpha(blur_reveal(im, k, 8), k), (int(tx - pad + 20 * (1 - k)), int(y - pad)))
            if e.get("strike") is not None and t >= e["strike"] + 0.1 * j:
                ks = eo(pr(t, e["strike"] + 0.1 * j, 0.35)); yy = y + (b[3] - b[1]) / 2 + 2
                d.line([(tx - 6, yy), (tx - 6 + (b[2] - b[0] + 12) * ks, yy)], fill=GOLD + (int(230 * k),), width=3)
            if j < n - 1: d.line([(CX0, y + gap - 24), (CX1, y + gap - 24)], fill=LINE + (int(22 * k),), width=1)
        y += gap

def c_versus(L, t, e):
    a = env(t, e["t0"], e["t1"])
    if a <= 0: return
    d = ImageDraw.Draw(L); cx = CMID; kv = eo(pr(t, e["t0"], 0.6))
    d.line([(cx, 380), (cx, 380 + 320 * kv)], fill=LINE + (int(60 * a),), width=1)
    for side, (lab, txt, ti) in (("l", e["left"]), ("r", e["right"])):
        k = eo(pr(t, ti - 0.1, 0.55)) * (1 - eio(pr(t, e["t1"] - 0.4, 0.4)))
        if k <= 0: continue
        x = cx - 40 if side == "l" else cx + 40; f = font("caps", 22); s = " ".join(lab.upper()); w = tw(s, f)
        d.text(((x - w) if side == "l" else x, 400), s, font=f, fill=(MUTED if side == "l" else GOLD) + (int(255 * k),))
        y = 460
        for ln in txt.split("|"):
            f2 = font("serif" if side == "l" else "serif_i", 68); im, pad, b = sprite(ln, f2, INK if side == "l" else GOLD)
            L.alpha_composite(with_alpha(blur_reveal(im, k, 8), k), (int((x - (b[2] - b[0]) - pad) if side == "l" else (x - pad)), int(y - pad + 20 * (1 - k)))); y += 80

def c_counter(L, t, e):
    a = env(t, e["t0"], e["t1"])
    if a <= 0: return
    y = 330; d = ImageDraw.Draw(L)
    for j, (ti, num, lab) in enumerate(e["rows"]):
        k = eo(pr(t, ti - 0.08, 0.5)) * (1 - eio(pr(t, e["t1"] - 0.4, 0.4))); last = j == len(e["rows"]) - 1
        if k > 0:
            m = re.match(r"([^\d]*)(\d+)(.*)", num); shown = f"{m.group(1)}{int(round(int(m.group(2)) * eo(pr(t, ti, 0.6))))}{m.group(3)}" if m else num
            f = font("serif_i" if last else "serif", 120 if last else 96); im, pad, b = sprite(shown, f, GOLD if last else INK)
            L.alpha_composite(with_alpha(im, k), (int(CX0 - pad), int(y - pad)))
            im2, p2, b2 = sprite(lab, font("sans", 42), INK if last else MUTED)
            nw = tw(num, f) + 36   # rótulo depois do número final (números largos como "R$ 1.500" não encavalam)
            L.alpha_composite(with_alpha(blur_reveal(im2, k, 6), k), (int(CX0 + max(250, nw) - p2), int(y + (b[3] - b[1]) - (b2[3] - b2[1]) - p2 - 6)))
            if last: d.line([(CX0, y - 24), (CX0 + 600 * eo(k), y - 24)], fill=LINE + (int(60 * k),), width=1)
        y += 150 if not last else 170

def c_flow(L, t, e):
    a = env(t, e["t0"], e["t1"])
    if a <= 0: return
    gap = e.get("gap", 100); n = len(e["steps"]); y = 540 - (n * gap + 60) / 2; d = ImageDraw.Draw(L); x0 = CX0 + 20
    if e.get("title"): kicker(L, e["title"], CX0, y - 10, a); y += 70
    for j, (ti, txt) in enumerate(e["steps"]):
        k = eo(pr(t, ti - 0.08, 0.45)) * (1 - eio(pr(t, e["t1"] - 0.4, 0.4)))
        if k <= 0: break
        if j > 0: d.line([(x0, y - gap + 18), (x0, y - gap + 18 + (gap - 36) * eo(k))], fill=GOLD + (int(150 * k),), width=2)
        r = 10; d.ellipse([x0 - r, y + 8, x0 + r, y + 8 + 2 * r], outline=GOLD + (int(255 * k),), width=2, fill=(GOLD + (int(255 * k),)) if j == n - 1 else None)
        im, pad, _ = sprite(txt, font("sans", 46), INK); L.alpha_composite(with_alpha(blur_reveal(im, k, 6), k), (int(x0 + 44 - pad + 20 * (1 - k)), int(y - pad - 4)))
        y += gap

def c_dots(L, t, e):
    a = env(t, e["t0"], e["t1"])
    if a <= 0: return
    d = ImageDraw.Draw(L); n = e["n"]; sp = 70; x0 = CMID - sp * (n - 1) / 2; y = 430
    kf = eo(pr(t, e["fade_at"], 0.9))
    for j in range(n):
        kj = eo(pr(t, e["t0"] + 0.06 * j, 0.4)) * a; one = j == e.get("one", 6); r = 18 + (7 * kf if one else 0)
        al = kj * (1 if one else 1 - 0.8 * kf); col = GOLD if (one and kf > 0.3) else INK; dy = -26 * kf if one else 0
        d.ellipse([x0 + j * sp - r, y - r + dy, x0 + j * sp + r, y + r + dy], fill=col + (int(255 * al),))
    for (ti, txt, yy, sty) in e.get("labels", []):
        k = eo(pr(t, ti - 0.08, 0.5)) * (1 - eio(pr(t, e["t1"] - 0.4, 0.4)))
        if k > 0: line_rich(L, txt, CMID, yy, 76 if sty == "big" else 44, k, base="serif" if sty == "big" else "sans", col=INK if sty == "big" else MUTED, align="center")

def c_timeline(L, t, e):
    """passado → presente → futuro: 'explica' (seta dourada) e 'não determina' (seta riscada)."""
    a = env(t, e["t0"], e["t1"])
    if a <= 0: return
    d = ImageDraw.Draw(L); xs = [CX0 + 40, CMID, CX1 - 40]; y = 520
    names = ["passado", "presente", "futuro"]
    for j, (x, nm) in enumerate(zip(xs, names)):
        k = eo(pr(t, e["t0"] + 0.2 * j, 0.5)) * a
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(GOLD if j == 0 else INK) + (int(255 * k),))
        im, pad, b = sprite(nm, font("serif_i" if j == 0 else "serif", 54), INK); L.alpha_composite(with_alpha(im, k), (int(x - (b[2] - b[0]) / 2 - pad), int(y + 30 - pad)))
    ke = eo(pr(t, e["explica"], 0.6)) * a
    if ke > 0:
        d.line([(xs[0] + 20, y), (xs[0] + 20 + (xs[1] - xs[0] - 40) * ke, y)], fill=GOLD + (int(230 * ke),), width=3)
        im, pad, b = sprite("explica", font("sans", 36), GOLD); L.alpha_composite(with_alpha(im, ke), (int((xs[0] + xs[1]) / 2 - (b[2] - b[0]) / 2 - pad), int(y - 70 - pad)))
    kn = eo(pr(t, e["nao"], 0.6)) * a
    if kn > 0:
        for xx in range(int(xs[1] + 20), int(xs[1] + 20 + (xs[2] - xs[1] - 40) * kn), 18): d.line([(xx, y), (xx + 9, y)], fill=MUTED + (int(200 * kn),), width=3)
        im, pad, b = sprite("não determina", font("sans", 36), MUTED); L.alpha_composite(with_alpha(im, kn), (int((xs[1] + xs[2]) / 2 - (b[2] - b[0]) / 2 - pad), int(y - 70 - pad)))
        kx = eo(pr(t, e["nao"] + 0.5, 0.4)) * a; cx_, cy_ = (xs[1] + xs[2]) / 2, y
        if kx > 0:
            d.line([(cx_ - 22, cy_ - 22), (cx_ - 22 + 44 * kx, cy_ - 22 + 44 * kx)], fill=GOLD + (255,), width=4)
            d.line([(cx_ + 22, cy_ - 22), (cx_ + 22 - 44 * kx, cy_ - 22 + 44 * kx)], fill=GOLD + (255,), width=4)

def c_lanes(L, t, e):
    a = env(t, e["t0"], e["t1"])
    if a <= 0: return
    d = ImageDraw.Draw(L); fin = CX1 - 20; top = 300
    kicker(L, "largadas", CX0, top, a, col=MUTED); s = " ".join("CHEGADA"); f = font("caps", 24)
    d.text((fin - tw(s, f), top), s, font=f, fill=MUTED + (int(255 * a),))
    for yy in range(top + 50, 820, 18): d.line([(fin, yy), (fin, yy + 8)], fill=LINE + (int(90 * a),), width=2)
    act = None
    for name, t0 in e["active"]:
        if t >= t0: act = name
    ta = dict(e["active"]); t_all = ta.get("all", 1e9)
    for Ln, (y, xs) in e["lanes"].items():
        t_on = ta[Ln]; seen = t >= t_on or act == "all"; on = act in (Ln, "all")
        if not seen: continue
        kL = eo(pr(t, t_on, 0.6)) * a; dim = 1 if on else 0.4
        p = 0.25 * eio(pr(t, t_on, 3)) + 0.35 * eio(pr(t, t_all, 4)); xr = xs + (fin - 40 - xs) * p
        d.line([(xs, y), (fin, y)], fill=LINE + (int(40 * kL),), width=1)
        d.line([(xs, y), (xr, y)], fill=(GOLD if on else MUTED) + (int(230 * kL * dim),), width=3)
        d.ellipse([xr - 8, y - 8, xr + 8, y + 8], fill=(GOLD if on else MUTED) + (int(255 * kL * dim),))
        im, pad, b = sprite(Ln, font("serif_i", 60), GOLD if on else MUTED); L.alpha_composite(with_alpha(im, kL), (int(CX0 - pad), int(y - (b[3] - b[1]) / 2 - pad - 8)))
        x = xs; fc = font("sans", 32)
        for tc, txt in e["labels"][Ln]:
            if t < tc - 0.05: continue
            kc = eo(pr(t, tc - 0.05, 0.4)) * a; im, pad, b = sprite(txt, fc, INK)
            L.alpha_composite(with_alpha(blur_reveal(im, kc, 5), kc * (1 if on else 0.55)), (int(x - pad), int(y + 20 - pad + 12 * (1 - kc))))
            x += (b[2] - b[0]) + 30

# ------------------------------------------------------------------ tela cheia
def f_word(L, t, e):
    if not (e["t0"] <= t < e["t1"]): return
    size = e.get("size", 130); n = len(e["lines"]); y = 470 - n * size * 1.05 / 2
    a = env(t, e["t0"], e["t1"])
    if e.get("kicker"): kicker(L, e["kicker"], FX, y - 70, a, "center")
    for j, ln in enumerate(e["lines"]):
        k = eo(pr(t, e["t0"] + 0.25 * j, 0.7)) * (1 - eio(pr(t, e["t1"] - 0.35, 0.35)))
        if k > 0: line_rich(L, ln, FX, y, size, k, align="center", maxw=1400, alpha=min(1, k * 1.3))
        y += size * 1.05
    kr = eo(pr(t, e["t0"] + 0.5, 0.8)) * (1 - eio(pr(t, e["t1"] - 0.35, 0.35)))
    if kr > 0: ImageDraw.Draw(L).line([(FX - 120 * kr, y + 28), (FX + 120 * kr, y + 28)], fill=GOLD + (int(200 * kr),), width=2)

def f_verse(L, t, e):
    a = env(t, e["t0"], e["t1"], 0.7, 0.5)
    if a <= 0: return
    f = font("serif_i", e.get("size", 64)); lines = wrap(e["text"], f, 1300)
    y = 470 - (len(lines) * f.size * 1.22 + 90) / 2
    kicker(L, e["ref"], FX, y, a, "center"); ImageDraw.Draw(L).line([(FX - 50 * a, y + 46), (FX + 50 * a, y + 46)], fill=GOLD + (int(200 * a),), width=2)
    y += 90
    for j, ln in enumerate(lines):
        k = eo(pr(t, e["t0"] + 0.3 + 0.22 * j, 0.7)) * (1 - eio(pr(t, e["t1"] - 0.5, 0.5)))
        im, pad, b = sprite(ln, f, INK); L.alpha_composite(with_alpha(blur_reveal(im, k, 8), k), (int(FX - (b[2] - b[0]) / 2 - pad), int(y - pad + 18 * (1 - k)))); y += f.size * 1.22

def chapter(L, t, e):
    a = env(t, e["t0"], e["t1"], 0.5, 0.45)
    if a <= 0: return
    num = f"{e['n']:02d}"; im, pad, b = sprite(num, font("serif_i", 150), GOLD)
    L.alpha_composite(with_alpha(im, a), (int(W / 2 - (b[2] - b[0]) / 2 - pad), int(300 - pad + 20 * (1 - a))))
    kicker(L, "capítulo", W / 2, 500, a, "center", col=MUTED)
    line_rich(L, e["title"], W / 2, 560, 104, eo(pr(t, e["t0"] + 0.2, 0.6)) * (1 - eio(pr(t, e["t1"] - 0.45, 0.45))), align="center", maxw=1500)
    kr = eo(pr(t, e["t0"] + 0.4, 0.7)) * a
    ImageDraw.Draw(L).line([(W / 2 - 90 * kr, 720), (W / 2 + 90 * kr, 720)], fill=GOLD + (int(200 * kr),), width=2)

def intro(L, t, e):
    a = env(t, e["t0"], e["t1"], 0.8, 0.6)
    if a <= 0: return
    kicker(L, e["kicker"], W / 2, 330, a, "center", col=MUTED)
    line_rich(L, e["title"], W / 2, 390, 170, eo(pr(t, e["t0"] + 0.3, 0.9)) * (1 - eio(pr(t, e["t1"] - 0.6, 0.6))), align="center", maxw=1600)
    kr = eo(pr(t, e["t0"] + 0.8, 0.8)) * a
    ImageDraw.Draw(L).line([(W / 2 - 140 * kr, 640), (W / 2 + 140 * kr, 640)], fill=GOLD + (int(200 * kr),), width=2)
    im, pad, b = sprite(e["sub"], font("sans", 34), MUTED); L.alpha_composite(with_alpha(im, eo(pr(t, e["t0"] + 1.0, 0.7)) * a), (int(W / 2 - (b[2] - b[0]) / 2 - pad), int(680 - pad)))

def endcard(L, t, e):
    a = eo(pr(t, e["t0"], 0.8))
    kicker(L, e.get("kicker", "estudo bíblico"), 160, 330, a, col=MUTED)
    y = 380
    for j, ln in enumerate(e["lines"]):
        line_rich(L, ln, 160, y, 140, eo(pr(t, e["t0"] + 0.3 * j, 0.8)), maxw=900); y += 150
    im, pad, b = sprite(e["sub"], font("sans", 34), MUTED); L.alpha_composite(with_alpha(im, eo(pr(t, e["t0"] + 1.0, 0.7))), (int(160 - pad), int(y + 30 - pad)))

_photo = {}
def f_story(L, t, e):
    """Card de história: desenho quadrado à esquerda (zoom lento) + kicker e frases à direita. e: img, kicker, lines, size."""
    a = env(t, e["t0"], e["t1"], 0.5, 0.4)
    if a <= 0: return
    if e["img"] not in _photo: _photo[e["img"]] = Image.open(e["img"]).convert("RGB")
    S = 720; z = 1.0 + 0.06 * pr(t, e["t0"], e["t1"] - e["t0"]); src = _photo[e["img"]]; c = src.width / z
    im = src.crop((int((src.width - c) / 2), int((src.height - c) / 2), int((src.width + c) / 2), int((src.height + c) / 2))).resize((S, S), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, S - 1, S - 1], radius=36, fill=255); im.putalpha(m)
    fr = Image.new("RGBA", (S + 16, S + 16), (0, 0, 0, 0)); ImageDraw.Draw(fr).rounded_rectangle([0, 0, S + 15, S + 15], radius=42, fill=(255, 255, 255, 235))
    fr.alpha_composite(im, (8, 8)); L.alpha_composite(with_alpha(fr, a), (150, int(172 + 24 * (1 - a))))
    x = 1010; kicker(L, e.get("kicker", ""), x, 300, a)
    y = 360
    for j, ln in enumerate(e["lines"]):
        k = eo(pr(t, e["t0"] + 0.35 + 0.45 * j, 0.7)) * (1 - eio(pr(t, e["t1"] - 0.4, 0.4)))
        line_rich(L, ln, x, y, e.get("size", 66), k, maxw=780); y += int(e.get("size", 66) * 1.25)

def lower3(L, t, e):
    k = eo(pr(t, e["t0"], 0.5)) * (1 - eio(pr(t, e["t1"] - 0.5, 0.5)))
    if k <= 0: return
    x, y, sz = e.get("x", CX0), e.get("y", 860), e.get("size", 52)
    im, pad, b = sprite(e["name"], font("serif", sz), INK); L.alpha_composite(with_alpha(im, k), (int(x - pad + 20 * (1 - k)), int(y - pad)))
    kicker(L, e["role"], x, y + sz * 1.27, k, col=GOLD, size=20)


# ------------------------------------------------------------------ gráficos didáticos (D+ 28/12: linha da vida, termômetro, barras)
from PIL import ImageFont as _IF
_fb = {}
def fblack(size, kind="InterDisplay-Black.otf"):
    k = (kind, int(size))
    if k not in _fb: _fb[k] = _IF.truetype("/usr/share/fonts/opentype/inter/" + kind, int(size))
    return _fb[k]
AMBER = (255, 150, 64); BLUE2 = (96, 150, 255)
def _ctext(L, txt, f, col, cx, y, k=1.0, anchor="c"):
    im, pad, b = sprite(txt, f, col); w = b[2] - b[0]
    x = cx - w / 2 if anchor == "c" else (cx if anchor == "l" else cx - w)
    L.alpha_composite(with_alpha(im, k), (int(x - pad), int(y - pad)))
    return w
def _wrap(txt, f, maxw):
    out, cur = [], ""
    for wd in txt.split():
        t2 = (cur + " " + wd).strip()
        if tw(t2, f) <= maxw or not cur: cur = t2
        else: out.append(cur); cur = wd
    return out + ([cur] if cur else [])

def f_linha(L, t, e):
    """A linha da vida: linha que atravessa a tela, 'acima' × 'abaixo', 3 espaços que se revelam um a um;
    opcional: seta que sobe (up) com um texto de ação (up_text)."""
    a = env(t, e["t0"], e["t1"], 0.5, 0.45)
    if a <= 0: return
    d = ImageDraw.Draw(L); cx = FX; y0 = e.get("y", 430); half = 640
    kl = eo(pr(t, e["t0"], 0.9)) * a
    d.line([(cx - half, y0), (cx - half + 2 * half * kl, y0)], fill=GOLD + (int(235 * a),), width=4)
    kicker(L, "acima da linha", cx - half, y0 - 58, eo(pr(t, e["t0"] + 0.4, 0.5)) * a, col=BLUE2)
    kicker(L, "abaixo da linha", cx - half, y0 + 30, eo(pr(t, e["t0"] + 0.5, 0.5)) * a, col=AMBER)
    n = e.get("slots", 3); bw, bh, g = 390, 190, 35; x0 = cx - (n * bw + (n - 1) * g) / 2; yb = y0 + 110
    fnum = font("serif_i", 40); ft = fblack(34, "InterDisplay-Bold.otf"); fq = font("serif_i", 70)
    items = e.get("items", [])
    for j in range(n):
        x = x0 + j * (bw + g); ks = eo(pr(t, e["t0"] + 0.6 + 0.12 * j, 0.5)) * a
        if ks <= 0: continue
        ti = items[j][0] if j < len(items) else None
        kr = eo(pr(t, ti - 0.05, 0.55)) * a if ti is not None else 0
        if kr < 1:   # espaço ainda vazio: contorno tracejado
            al = int(90 * ks * (1 - kr))
            for xx in range(int(x), int(x + bw), 22): d.line([(xx, yb), (min(xx + 11, x + bw), yb)], fill=MUTED + (al,), width=2); d.line([(xx, yb + bh), (min(xx + 11, x + bw), yb + bh)], fill=MUTED + (al,), width=2)
            for yy in range(int(yb), int(yb + bh), 22): d.line([(x, yy), (x, min(yy + 11, yb + bh))], fill=MUTED + (al,), width=2); d.line([(x + bw, yy), (x + bw, min(yy + 11, yb + bh))], fill=MUTED + (al,), width=2)
            _ctext(L, "?", fq, MUTED, x + bw / 2, yb + bh / 2 - 46, ks * (1 - kr) * 0.6)
        if kr > 0:
            d.rounded_rectangle([x, yb + 14 * (1 - kr), x + bw, yb + bh + 14 * (1 - kr)], radius=18, fill=(AMBER[0] // 5, AMBER[1] // 6, AMBER[2] // 8, int(220 * kr)), outline=AMBER + (int(230 * kr),), width=2)
            _ctext(L, f"{j + 1:02d}", fnum, GOLD, x + 26, yb + 14, kr, anchor="l")
            ls = _wrap(items[j][1], ft, bw - 48); yy = yb + 62 + (bh - 62 - len(ls) * 42) / 2 - 8
            for ln in ls: _ctext(L, ln, ft, INK, x + bw / 2, yy + 14 * (1 - kr), kr); yy += 42
    if e.get("up") is not None:
        ku = eo(pr(t, e["up"], 0.8)) * a
        if ku > 0:
            ax = cx; ya, yt = y0 + 70, y0 - 130
            yc = ya + (yt - ya) * ku
            d.line([(ax, ya), (ax, yc)], fill=BLUE2 + (int(255 * ku),), width=8)
            d.polygon([(ax - 26, yc + 30), (ax + 26, yc + 30), (ax, yc - 8)], fill=BLUE2 + (int(255 * ku),))
            if e.get("up_text"): _ctext(L, e["up_text"], fblack(64, "InterDisplay-Bold.otf"), INK, ax, y0 - 250, eo(pr(t, e["up"] + 0.5, 0.5)) * a)

def f_termo(L, t, e):
    """Termômetro em tela cheia: a coluna sobe/desce acompanhando os valores falados (vals: [t, graus, rótulo]);
    no payoff, 'MEDIR ≠ MUDAR'."""
    a = env(t, e["t0"], e["t1"], 0.5, 0.45)
    if a <= 0: return
    d = ImageDraw.Draw(L); tx = FX - 330; top, bot = 210, 740; tw2 = 64; rb = 74
    vals = e["vals"]; cur = vals[0][1]; prev = cur; lab = vals[0][2]; tlast = e["t0"]
    for ti, v, lb in vals:
        if t >= ti: prev, cur, lab, tlast = cur, v, lb, ti
    kv = eio(pr(t, tlast, 0.7)); v = prev + (cur - prev) * kv
    def col(v):
        z = max(0, min(1, v / 47))
        c0, c1, c2 = (80, 150, 255), (255, 190, 70), (240, 70, 60)
        if z < 0.55: c, q = (c0, c1), z / 0.55
        else: c, q = (c1, c2), (z - 0.55) / 0.45
        return tuple(int(c[0][i] + (c[1][i] - c[0][i]) * q) for i in range(3))
    cc = col(v)
    glow = Image.new("RGBA", (900, 900), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([150, 150, 750, 750], fill=cc + (int(70 * a),))
    glow = glow.filter(ImageFilter.GaussianBlur(120)); L.alpha_composite(glow, (int(tx - 450), int((top + bot) / 2 - 450)))
    d.rounded_rectangle([tx - tw2 / 2 - 8, top - 8, tx + tw2 / 2 + 8, bot + 30], radius=40, fill=(255, 255, 255, int(30 * a)), outline=INK + (int(200 * a),), width=3)
    d.ellipse([tx - rb - 8, bot - 10, tx + rb + 8, bot + 2 * rb + 6], fill=(255, 255, 255, int(30 * a)), outline=INK + (int(200 * a),), width=3)
    lv = bot - (bot - top - 20) * max(0, min(1, v / 50))
    d.rounded_rectangle([tx - tw2 / 2 + 6, lv, tx + tw2 / 2 - 6, bot + 20], radius=24, fill=cc + (int(255 * a),))
    d.ellipse([tx - rb + 4, bot + 2, tx + rb - 4, bot + 2 * rb - 6], fill=cc + (int(255 * a),))
    for k in range(0, 51, 10):
        yy = bot - (bot - top - 20) * k / 50; d.line([(tx + tw2 / 2 + 14, yy), (tx + tw2 / 2 + 34, yy)], fill=MUTED + (int(200 * a),), width=2)
    kicker(L, e.get("kicker", "o termômetro"), tx + 200, 250, a)
    po = e.get("payoff"); kp = eo(pr(t, po, 0.6)) if po is not None else 0
    kn = a * (1 - kp)
    if kn > 0:
        _ctext(L, f"{round(v)}°", fblack(210), INK, tx + 200, 330, kn, anchor="l")
        if lab: _ctext(L, lab, font("serif_i", 76), GOLD, tx + 210, 600, kn * eo(pr(t, tlast, 0.5)), anchor="l")
    if kp > 0:
        f = fblack(118); x = tx + 200; y = 400
        w1 = _ctext(L, "MEDIR", f, INK, x, y, kp * a, anchor="l"); w2 = _ctext(L, "≠", f, GOLD, x + w1 + 36, y, kp * a, anchor="l")
        _ctext(L, "MUDAR", f, INK, x + w1 + w2 + 72, y, kp * a, anchor="l")
        if e.get("payoff_sub"): _ctext(L, e["payoff_sub"], font("serif_i", 72), GOLD, x + 4, y + 200, eo(pr(t, po + 0.4, 0.6)) * a, anchor="l")

def f_barras(L, t, e):
    """Orçamento (exemplo hipotético): renda × despesas, a parcela entra, o déficit aparece."""
    a = env(t, e["t0"], e["t1"], 0.5, 0.45)
    if a <= 0: return
    d = ImageDraw.Draw(L); x0 = FX - 560; maxw = 1080; sc = maxw / 2600; y = 290
    kicker(L, "exemplo hipotético", x0, y - 150, a, col=MUTED)
    fl = font("sans", 40); fv = fblack(56, "InterDisplay-Bold.otf")
    def bar(yy, k, segs, label, val, vcol):
        if k <= 0: return
        _ctext(L, label, fl, MUTED, x0, yy - 52, k * a, anchor="l"); xx = x0
        for w_, c in segs:
            ww = w_ * sc * eio(k); d.rounded_rectangle([xx, yy, xx + max(ww, 1), yy + 74], radius=12, fill=c + (int(235 * a * k),)); xx += ww
        _ctext(L, val, fv, vcol, xx + 26, yy + 2, k * a, anchor="l")
    kr = eo(pr(t, e["t_renda"], 0.6)); kd = eo(pr(t, e["t_desp"], 0.6)); kp = eo(pr(t, e["t_parc"], 0.6)); kf = eo(pr(t, e["t_def"], 0.6))
    bar(y, kr, [(1500, BLUE2)], "ganha por mês", "R$ 1.500", INK)
    segs = [(1900, AMBER)] + ([(599 * kp, (240, 70, 60))] if kp > 0 else [])
    bar(y + 190, kd, segs, "gasta por mês" + ("  + parcela do carro" if kp > 0.5 else ""), "R$ 2.499" if kp > 0.5 else "R$ 1.900", INK)
    if kf > 0:
        xr = x0 + 1500 * sc; xd = x0 + 2499 * sc; yy = y + 190 + 110
        d.line([(xr, y + 80), (xr, yy + 20)], fill=INK + (int(120 * kf * a),), width=2)
        d.line([(xr, yy + 20), (xd, yy + 20)], fill=(240, 70, 60, int(255 * kf * a)), width=4)
        _ctext(L, "faltam R$ 999 por mês", fblack(64, "InterDisplay-Bold.otf"), (255, 110, 95), x0, yy + 60, kf * a, anchor="l")
        if e.get("nota"): _ctext(L, e["nota"], font("serif_i", 50), GOLD, x0, yy + 150, eo(pr(t, e["t_def"] + 0.5, 0.5)) * a, anchor="l")

def f_perguntas(L, t, e):
    """Cartela de ação: até 3 perguntas numeradas, uma de cada vez (texto editorial, sem voz)."""
    a = env(t, e["t0"], e["t1"], 0.5, 0.45)
    if a <= 0: return
    x0 = FX - 620; y = 540 - (len(e["items"]) * 150 + 90) / 2 + 10
    if e.get("kicker"): kicker(L, e["kicker"], x0, y, a); y += 80
    fq = fblack(52, "InterDisplay-Bold.otf"); fn = font("serif_i", 70)
    for j, (ti, txt) in enumerate(e["items"]):
        k = eo(pr(t, ti, 0.55)) * a
        if k > 0:
            _ctext(L, f"{j + 1}", fn, GOLD, x0, y - 10 + 16 * (1 - k), k, anchor="l"); yy = y
            for ln in _wrap(txt, fq, 1150): _ctext(L, ln, fq, INK, x0 + 80, yy + 16 * (1 - k), k, anchor="l"); yy += 62
        y += len(_wrap(txt, fq, 1150)) * 62 + 56

# ------------------------------------------------------------------ gráficos D+ 31/12 (assumir o controle)
COOL = (60, 120, 255); HOT = (235, 80, 50)
def _thermo(L, d, tx, top, bot, v, cc, a, tw2=56, rb=64):
    d.rounded_rectangle([tx - tw2 / 2 - 8, top - 8, tx + tw2 / 2 + 8, bot + 30], radius=36, fill=(255, 255, 255, int(30 * a)), outline=INK + (int(200 * a),), width=3)
    d.ellipse([tx - rb - 8, bot - 10, tx + rb + 8, bot + 2 * rb + 6], fill=(255, 255, 255, int(30 * a)), outline=INK + (int(200 * a),), width=3)
    lv = bot - (bot - top - 20) * max(0, min(1, v / 50))
    d.rounded_rectangle([tx - tw2 / 2 + 6, lv, tx + tw2 / 2 - 6, bot + 20], radius=22, fill=cc + (int(255 * a),))
    d.ellipse([tx - rb + 4, bot + 2, tx + rb - 4, bot + 2 * rb - 6], fill=cc + (int(255 * a),))

def f_split(L, t, e):
    """Tela dividida: lá fora 47° (quente) × aqui dentro 18° (estável). focus: o lado de dentro ganha destaque; text: pergunta."""
    a = env(t, e["t0"], e["t1"], 0.45, 0.4)
    if a <= 0: return
    MIS = e.get("pal") == "missias"
    d = ImageDraw.Draw(L); kf = eio(pr(t, e["focus"], 0.7)) if e.get("focus") is not None else 0
    ks = eo(pr(t, e["t0"], 0.6))
    lw = int(W / 2 * ks)
    for x in range(0, lw, 8):   # lado de fora: degradê quente com ondas de calor
        q = x / (W / 2); c = (int(120 + 110 * (1 - q)), int(40 + 50 * q), 30) if not MIS else (int(44 + 30 * (1 - q)), int(38 + 10 * (1 - q)), int(36 + 4 * q))
        d.rectangle([x, 0, x + 8, H], fill=c + (int(225 * a * (1 - 0.55 * kf)),))
    for j in range(7):
        y0 = 260 + j * 90; pts = [(x, y0 + 14 * math.sin(x / 70 + t * 3 + j)) for x in range(40, max(41, lw - 40), 12)]
        if len(pts) > 1: d.line(pts, fill=((168, 107, 69) if MIS else (255, 190, 120)) + (int((90 if MIS else 60) * a * (1 - 0.6 * kf)),), width=3)
    rx = W - int(W / 2 * ks)
    d.rectangle([rx, 0, W, H], fill=((23, 63, 66) if MIS else (14, 30, 78)) + (int(235 * a),))
    gl = Image.new("RGBA", (800, 800), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse([100, 100, 700, 700], fill=(GOLD if MIS else COOL) + (int((60 + 70 * kf) * a),))
    L.alpha_composite(gl.filter(ImageFilter.GaussianBlur(110)), (int(W * 0.75 - 400), 140))
    d.line([(W / 2, 0), (W / 2, H)], fill=INK + (int(120 * a),), width=2)
    al = a * (1 - 0.45 * kf); ar = a
    lk, lv, rk, rv = e.get("lk", "lá fora"), e.get("lv", "47°"), e.get("rk", "aqui dentro"), e.get("rv", "18°")
    fs = e.get("vsize", 230)
    kicker(L, lk, W * 0.25, 300, al, "center", col=MUTED if MIS else (255, 220, 190))
    for j, ln in enumerate(lv.split("|")): _ctext(L, ln, fblack(fs), INK, W * 0.25, 340 + j * fs * 1.02, al)
    kicker(L, rk, W * 0.75, 300, ar, "center", col=GOLD if MIS else BLUE2)
    for j, ln in enumerate(rv.split("|")): _ctext(L, ln, fblack(fs), INK, W * 0.75, 340 + j * fs * 1.02, ar)
    for side, key, x, aa in (("l", "lsub", W * 0.25, al), ("r", "rsub", W * 0.75, ar)):
        if e.get(key) and e.get(key + "_t") is not None:
            ks_ = eo(pr(t, e[key + "_t"], 0.5)) * aa
            if ks_ > 0: _ctext(L, e[key], font("serif_i", 64), GOLD, x, 640, ks_)
    ki = eo(pr(t, e["t0"] + 0.5, 0.6)) * a * (1 if e.get("bar", True) else 0)
    if ki > 0:
        d.rounded_rectangle([W * 0.75 - 130, 640, W * 0.75 + 130, 652], radius=6, fill=(255, 255, 255, int(40 * ki)))
        d.rounded_rectangle([W * 0.75 - 130, 640, W * 0.75 - 130 + 260 * 0.36, 652], radius=6, fill=BLUE2 + (int(255 * ki),))
    if e.get("text") and e.get("t_text") is not None:
        kt = eo(pr(t, e["t_text"], 0.6)) * a
        if kt > 0:
            d.rounded_rectangle([W / 2 - 560, 800, W / 2 + 560, 910], radius=20, fill=(7, 9, 18, int(210 * kt)))
            _ctext(L, e["text"], fblack(62, "InterDisplay-Bold.otf"), GOLD, W / 2, 820, kt)

def f_mede_regula(L, t, e):
    """Termômetro (MEDE) que se transforma em termostato (REGULA)."""
    a = env(t, e["t0"], e["t1"], 0.5, 0.45)
    if a <= 0: return
    d = ImageDraw.Draw(L); cx = FX - 300; kr = eio(pr(t, e["t_regula"], 0.8)); k1 = a * (1 - kr); k2 = a * kr
    if k1 > 0:
        dx = -60 * (1 - eo(pr(t, e["t0"], 0.7)))
        _thermo(L, d, cx + dx, 260, 700, 34, (255, 170, 70), k1)
        _ctext(L, "MEDE", fblack(170), INK, cx + 220, 340, k1, anchor="l")
        _ctext(L, "informa como está lá fora", font("serif_i", 62), GOLD, cx + 228, 540, k1 * eo(pr(t, e["t0"] + 0.4, 0.5)), anchor="l")
    if k2 > 0:
        r = 190; cy = 520; s = 0.85 + 0.15 * kr
        d.ellipse([cx - r * s, cy - r * s, cx + r * s, cy + r * s], outline=INK + (int(220 * k2),), width=4, fill=(255, 255, 255, int(18 * k2)))
        d.arc([cx - (r - 26) * s, cy - (r - 26) * s, cx + (r - 26) * s, cy + (r - 26) * s], 135, 135 + 270 * 0.36 * kr, fill=BLUE2 + (int(255 * k2),), width=14)
        ang = math.radians(135 + 270 * 0.36 * kr); kx, ky = cx + (r - 26) * s * math.cos(ang), cy + (r - 26) * s * math.sin(ang)
        d.ellipse([kx - 16, ky - 16, kx + 16, ky + 16], fill=INK + (int(255 * k2),))
        _ctext(L, "18°", fblack(110), INK, cx, cy - 70, k2)
        _ctext(L, "REGULA", fblack(170), INK, cx + 260, 340, k2, anchor="l")
        _ctext(L, "controla o ambiente onde está", font("serif_i", 62), GOLD, cx + 268, 540, k2 * eo(pr(t, e["t_regula"] + 0.4, 0.5)), anchor="l")

def f_pontos(L, t, e):
    """20 contatos → 1 venda; 60 → 3 (mesma taxa). nota: hipótese."""
    a = env(t, e["t0"], e["t1"], 0.5, 0.45)
    if a <= 0: return
    d = ImageDraw.Draw(L); k6 = eio(pr(t, e["t60"], 0.9)); k3 = eo(pr(t, e["t3"], 0.6))
    sp = 34; gw = 4 * sp; gh = 5 * sp
    xs = [FX - gw / 2] if k6 <= 0 else [FX - gw / 2 + (i - 1) * (gw + 120) * k6 for i in range(3)]
    for gi, gx in enumerate(xs if k6 > 0 else xs):
        kg = a * (1 if gi == 1 or k6 <= 0 else k6)
        if k6 > 0 and gi != 1: gx = FX - gw / 2 + (gi - 1) * (gw + 120) * k6
        for j in range(20):
            x = gx + (j % 4) * sp; y = 380 + (j // 4) * sp; hit = j == 13
            kj = eo(pr(t, e["t20"] + 0.02 * j, 0.3)) * kg
            show_hit = hit and (k6 <= 0 or gi == 1 or k3 > 0) and t >= e["t20"] + 0.8
            col = GOLD if show_hit else INK; rr = 11 if show_hit else 8
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (int((255 if show_hit else 150) * kj),))
    head = "60 contatos" if k6 > 0.5 else "20 contatos"; res = "3 vendas" if k3 > 0.5 else "1 venda"
    _ctext(L, head, fblack(72, "InterDisplay-Bold.otf"), INK, FX, 250, a)
    _ctext(L, res, fblack(96), GOLD, FX, 600, a * eo(pr(t, e["t20"] + 0.8, 0.5)))
    if e.get("nota"): _ctext(L, e["nota"], font("serif_i", 50), MUTED, FX, 760, a)

def f_pratos(L, t, e):
    """Pratos girando em hastes (pequenas ações mantêm o equilíbrio); um oscila e cai quando o movimento para."""
    a = env(t, e["t0"], e["t1"], 0.5, 0.45)
    if a <= 0: return
    d = ImageDraw.Draw(L); labs = e.get("labels", ["ESTUDO", "FAMÍLIA", "SAÚDE", "TRABALHO"]); n = len(labs); sp = 300
    x0 = FX - sp * (n - 1) / 2; base = 760; tipy = 400; fall = e.get("fall", 2)
    kst = eo(pr(t, e["t_para"], 1.2)) if e.get("t_para") is not None else 0
    tf = e.get("t_cai")
    for i, lb in enumerate(labs):
        x = x0 + i * sp; ki = eo(pr(t, e["t0"] + 0.1 * i, 0.5)) * a
        d.line([(x, base), (x, tipy)], fill=MUTED + (int(220 * ki),), width=4)
        _ctext(L, lb, fblack(34, "InterDisplay-Bold.otf"), MUTED, x, base + 24, ki)
        wob = (6 + 26 * kst) * math.sin(t * 6 + i) if i == fall else 4 * math.sin(t * 5 + i)
        px, py = x + wob, tipy - 14; dy = 0; al = ki
        if i == fall and tf is not None and t >= tf:
            q = t - tf; dy = 0.5 * 2600 * q * q; px += 120 * q; al = ki * max(0, 1 - q / 0.9)
        if al <= 0: continue
        d.ellipse([px - 90, py - 22 + dy, px + 90, py + 22 + dy], fill=(255, 255, 255, int(230 * al)), outline=GOLD + (int(255 * al),), width=3)
        hx = px + 70 * math.cos(t * 9 + i)
        d.ellipse([hx - 10, py - 6 + dy, hx + 10, py + 6 + dy], fill=GOLD + (int(255 * al),))
    if e.get("t_txt") is not None:
        kt = eo(pr(t, e["t_txt"], 0.6)) * a
        if kt > 0: _ctext(L, e.get("text", "CONSISTÊNCIA, NÃO PERFEIÇÃO"), fblack(70, "InterDisplay-Bold.otf"), INK, FX, 190, kt)

def _person(d, x, y, col, al, s=1.0):
    d.ellipse([x - 11 * s, y - 52 * s, x + 11 * s, y - 30 * s], fill=col + (int(255 * al),))
    d.rounded_rectangle([x - 15 * s, y - 26 * s, x + 15 * s, y + 18 * s], radius=int(12 * s), fill=col + (int(255 * al),))

def f_fluxo(L, t, e):
    """Figuras indo juntas para a direita; uma vira e segue o outro caminho."""
    a = env(t, e["t0"], e["t1"], 0.5, 0.45)
    if a <= 0: return
    d = ImageDraw.Draw(L); n = 14; gap = 140; y = 600; v = 90; tv = e["t_vira"]; ox = (t - e["t0"]) * v
    for i in range(n):
        x = (FX - 900 + i * gap + ox) % (n * gap) + FX - 900 - gap
        if i == 7: continue
        _person(d, x, y, MUTED, a * 0.8, 1.6)
    xs = FX - 900 + 7 * gap + (min(t, tv) - e["t0"]) * v
    xs = (xs - (FX - 900 - gap)) % (n * gap) + FX - 900 - gap
    if t > tv: xs -= (t - tv) * 55
    _person(d, xs, y, GOLD, a, 1.85)
    if t > tv:
        ka = eo(pr(t, tv, 0.5)) * a
        d.line([(xs - 40, y - 130), (xs - 140, y - 130)], fill=GOLD + (int(255 * ka),), width=5)
        d.polygon([(xs - 160, y - 130), (xs - 136, y - 144), (xs - 136, y - 116)], fill=GOLD + (int(255 * ka),))
    d.line([(FX - 960, y + 32), (FX + 960, y + 32)], fill=LINE + (int(40 * a),), width=2)

# ------------------------------------------------------------------ gráficos dos derivados do culto 19/01 (Seu Missias)
def f_rota(L, t, e):
    """Do ponto A ao ponto B: o carro anda pela rota e deixa uma sementinha no caminho."""
    a = env(t, e["t0"], e["t1"], 0.5, 0.45)
    if a <= 0: return
    d = ImageDraw.Draw(L); xa, xb, y = FX - 560, FX + 560, 560
    pts = [(xa + (xb - xa) * q, y - 120 * math.sin(math.pi * q)) for q in [i / 60 for i in range(61)]]
    kd = eo(pr(t, e["t0"], 1.0))
    n = int(60 * kd)
    for i in range(0, n, 2): d.line([pts[i], pts[i + 1]], fill=MUTED + (int(200 * a),), width=6)
    for (x, yy), lab in ((pts[0], "A"), (pts[-1], "B")):
        d.ellipse([x - 34, yy - 34, x + 34, yy + 34], fill=GOLD + (int(255 * a),)); _ctext(L, lab, fblack(44), (20, 20, 22), x, yy - 26, a)
    q = max(0, min(1, (t - e["t_car"]) / e.get("dur", 6))) if t >= e["t_car"] else 0
    cx, cy = pts[int(q * 60)]
    d.rounded_rectangle([cx - 46, cy - 26, cx + 46, cy + 26], radius=14, fill=INK + (int(255 * a),))
    ks = eo(pr(t, e["t_seed"], 0.6)) * a if e.get("t_seed") is not None else 0
    if ks > 0:
        sx, sy = pts[30]; r = 22 * ks
        d.ellipse([sx - r, sy + 70 - r, sx + r, sy + 70 + r], fill=(110, 200, 120, int(255 * ks)))
        d.line([(sx, sy + 70 - r), (sx, sy + 70 - r - 30 * ks)], fill=(110, 200, 120, int(255 * ks)), width=5)
        _ctext(L, e.get("seed_label", "uma sementinha"), font("serif_i", 60), GOLD, sx, sy + 120, ks)
    if e.get("kicker"): kicker(L, e["kicker"], FX, 250, a, "center")

def f_tribos(L, t, e):
    """12 tribos: 11 trabalham em vários ramos, Levi cuida do templo; no Novo Testamento, todos sacerdotes."""
    a = env(t, e["t0"], e["t1"], 0.5, 0.45)
    if a <= 0: return
    d = ImageDraw.Draw(L); cols, rows, sp = 6, 2, 170; x0 = FX - sp * (cols - 1) / 2; y0 = 420
    kl = eo(pr(t, e["t_levi"], 0.6)) if e.get("t_levi") is not None else 0
    kt = eo(pr(t, e["t_todos"], 0.9)) if e.get("t_todos") is not None else 0
    for j in range(12):
        x = x0 + (j % cols) * sp; y = y0 + (j // cols) * sp; kj = eo(pr(t, e["t0"] + 0.06 * j, 0.4)) * a
        levi = j == 5; on = max(kl if levi else 0, kt)
        col = tuple(int(MUTED[i] + (GOLD[i] - MUTED[i]) * on) for i in range(3)); r = 52 + 10 * on
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (int(255 * kj),))
        if levi and kl > 0.3 and kt < 0.5: _ctext(L, "Levi", font("serif_i", 44), GOLD, x, y + r + 6, kj * kl)
    cap = e.get("cap_todos", "todos sacerdotes") if kt > 0.5 else (e.get("cap_levi", "1 tribo no templo, 11 no trabalho") if kl > 0.5 else e.get("cap", "as doze tribos"))
    _ctext(L, cap, fblack(64, "InterDisplay-Bold.otf"), INK, FX, 230, a)

def f_chips(L, t, e):
    """Palavra no centro e situações do dia a dia aparecendo em volta (uma por vez)."""
    a = env(t, e["t0"], e["t1"], 0.5, 0.45)
    if a <= 0: return
    d = ImageDraw.Draw(L); cx, cy = FX, 520
    _ctext(L, e["center"], fblack(110), GOLD, cx, cy - 66, eo(pr(t, e["t0"], 0.6)) * a)
    items = e["items"]; n = len(items); f = fblack(40, "InterDisplay-Bold.otf")
    for j, (ti, lab) in enumerate(items):
        k = eo(pr(t, ti, 0.45)) * a
        if k <= 0: continue
        ang = -math.pi / 2 + 2 * math.pi * j / n; rx, ry = 560, 300
        x = cx + rx * math.cos(ang) * (0.8 + 0.2 * k); y = cy + ry * math.sin(ang) * (0.8 + 0.2 * k)
        w = tw(lab, f) + 60
        d.line([(cx + (x - cx) * 0.55, cy + (y - cy) * 0.55), (x, y)], fill=GOLD + (int(90 * k),), width=2)
        d.rounded_rectangle([x - w / 2, y - 38, x + w / 2, y + 38], radius=38, fill=(30, 30, 34, int(235 * k)), outline=GOLD + (int(200 * k),), width=2)
        _ctext(L, lab, f, INK, x, y - 26, k)

BLOCKS = dict(c_title=c_title, c_verse=c_verse, c_statement=c_statement, c_list=c_list, c_versus=c_versus, c_counter=c_counter,
              c_flow=c_flow, c_dots=c_dots, c_timeline=c_timeline, c_lanes=c_lanes, f_word=f_word, f_verse=f_verse,
              chapter=chapter, intro=intro, endcard=endcard, lower3=lower3, f_story=f_story, f_linha=f_linha, f_termo=f_termo, f_barras=f_barras, f_perguntas=f_perguntas, f_split=f_split, f_mede_regula=f_mede_regula, f_pontos=f_pontos, f_pratos=f_pratos, f_fluxo=f_fluxo, f_rota=f_rota, f_tribos=f_tribos, f_chips=f_chips)
STATE = {"f_rota": "full", "f_tribos": "full", "f_chips": "full", "f_split": "full", "f_mede_regula": "full", "f_pontos": "full", "f_pratos": "full", "f_fluxo": "full", "f_perguntas": "full", "f_linha": "full", "f_termo": "full", "f_barras": "full", "f_story": "card", "f_word": "full", "f_verse": "full", "chapter": "card", "intro": "card", "endcard": "card"}
