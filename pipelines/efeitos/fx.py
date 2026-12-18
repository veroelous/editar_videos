"""Biblioteca de efeitos (PIL) — referências reels_claude + nelmoricalde_meet.
Todas as funções desenham em uma camada RGBA (W x H) num instante t (segundos).
Convenção: t0 = início do elemento; animações com ease-out; nada linear.
Ordem de camadas recomendada por frame:
  vídeo  →  títulos/legendas "no espaço"  →  máscara da pessoa (restaura o sujeito por cima)
         →  UI flutuante (badges, toasts, cards)  →  legenda "chapada" (se não for atrás da pessoa)
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = "/usr/share/fonts/opentype/inter/"
_fc = {}
def F(name, size):
    k = (name, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(FD + name + ".otf", int(size))
    return _fc[k]

# paletas
PAL_TECH = dict(bg=(12, 12, 28), ink=(255, 255, 255), accent=(232, 115, 74), cream=(243, 227, 176), glow=(132, 96, 255), muted=(150, 150, 170))
PAL_EBO = dict(bg=(10, 10, 14), ink=(255, 255, 255), accent=(43, 107, 251), cream=(242, 238, 230), glow=(43, 107, 251), muted=(150, 150, 160))

def cl(x): return 0.0 if x < 0 else 1.0 if x > 1 else x
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def back(x, s=1.7): x = cl(x) - 1; return x * x * ((s + 1) * x + s) + 1
def pr(t, t0, d): return cl((t - t0) / d) if d > 0 else (1.0 if t >= t0 else 0.0)
def tw(s, f): b = f.getbbox(s); return b[2] - b[0]

def with_alpha(img, a):
    if a >= 1: return img
    arr = np.asarray(img).copy(); arr[..., 3] = (arr[..., 3] * max(0, a)).astype(np.uint8); return Image.fromarray(arr)

def text_sprite(text, font, fill, shadow=True, pad=24, ref=None):
    """Texto num sprite RGBA próprio (para poder desfocar/escalar isoladamente).
    ref: string cujo bbox vertical define o alinhamento (use o título inteiro ao desenhar letra a letra,
    senão letras acentuadas descem)."""
    b = font.getbbox(text)
    if ref is not None:
        rb = font.getbbox(ref); b = (b[0], rb[1], b[2], rb[3])
    w, h = b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if shadow:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - b[0], pad - b[1] + 4), text, font=font, fill=(0, 0, 0, 150))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d.text((pad - b[0], pad - b[1]), text, font=font, fill=fill)
    return im, pad

def blur_reveal(sprite, k, max_blur=9):
    """k 0..1: desfocado+transparente -> nítido."""
    if k >= 1: return sprite
    s = sprite.filter(ImageFilter.GaussianBlur(max_blur * (1 - k))) if k < 0.98 else sprite
    return with_alpha(s, 0.25 + 0.75 * k)

# ---------------------------------------------------------------- 1. legenda em duas camadas
def caption2(layer, words, t, cx, cy, pal, size_small=46, size_big=62, maxw=860, t_end=None):
    """words: [(t_start, t_end, texto, forte:bool)] de UMA frase.
    Palavras de ligação em branco (linha de cima), palavras fortes maiores em creme (linha de baixo).
    Cada palavra entra com desfoque->foco; a frase sai desfocando em t_end."""
    fs, fb = F("InterDisplay-SemiBold", size_small), F("InterDisplay-ExtraBold", size_big)
    top = [w for w in words if not w[3]]; bot = [w for w in words if w[3]]
    if not bot: top, bot = words[:max(1, len(words) // 2)], words[max(1, len(words) // 2):]
    kout = pr(t, t_end - 0.12, 0.12) if t_end else 0
    for row, font, col, y in [(top, fs, pal["ink"], cy - size_big * 0.55), (bot, fb, pal["cream"], cy + size_small * 0.35)]:
        if not row: continue
        sp = tw(" ", font); widths = [tw(w[2], font) for w in row]
        x = cx - (sum(widths) + sp * (len(row) - 1)) / 2
        for (ts, te, txt, strong), wd in zip(row, widths):
            if t >= ts - 0.04:
                k = eo(pr(t, ts - 0.04, 0.14)) * (1 - kout)
                spr, pad = text_sprite(txt, font, col + (255,), ref="ÁÉÇgjpqy")
                spr = blur_reveal(spr, k if kout == 0 else 1 - kout, 10)
                layer.alpha_composite(spr, (int(x - pad), int(y - pad)))
            x += wd + sp

# ---------------------------------------------------------------- 2. badge numérico
def number_badge(layer, n, t, t0, t1, x, y, pal, size=118, color=None):
    if not (t0 <= t < t1 + 0.25): return
    k = back(pr(t, t0, 0.2), 2.2); ko = pr(t, t1, 0.25)
    s = size * k; col = color or pal["accent"]
    im = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = size
    d.rounded_rectangle([c - s / 2 + 6, c - s / 2 + 12, c + s / 2 + 6, c + s / 2 + 12], radius=s * 0.24, fill=(0, 0, 0, 90))
    im = im.filter(ImageFilter.GaussianBlur(8)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([c - s / 2, c - s / 2, c + s / 2, c + s / 2], radius=s * 0.24, fill=col + (255,))
    if k > 0.6:
        f = F("InterDisplay-Black", int(size * 0.62)); b = f.getbbox(str(n))
        d.text((c - (b[2] - b[0]) / 2 - b[0], c - (b[3] - b[1]) / 2 - b[1]), str(n), font=f, fill=(255, 255, 255, 255))
    layer.alpha_composite(with_alpha(im, 1 - ko), (int(x - size), int(y - size)))

# ---------------------------------------------------------------- 3. toasts, chips e etiquetas
def toast(layer, text, t, t0, t1, x, y, pal, dot=(235, 64, 52), size=30):
    if not (t0 <= t < t1 + 0.25): return
    k = eo(pr(t, t0, 0.25)); ko = pr(t, t1, 0.25)
    f = F("Inter-SemiBold", size); w = tw(text, f) + 80; h = size + 34
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 26, w + 20, h + 26], radius=h / 2, fill=(0, 0, 0, 110)); im = im.filter(ImageFilter.GaussianBlur(10))
    d = ImageDraw.Draw(im); d.rounded_rectangle([20, 20, w + 20, h + 20], radius=h / 2, fill=(22, 22, 30, 235), outline=(255, 255, 255, 40), width=2)
    pulse = 0.6 + 0.4 * math.sin(t * 6)
    d.ellipse([44, 20 + h / 2 - 8, 60, 20 + h / 2 + 8], fill=dot + (int(255 * pulse),))
    d.text((74, 20 + (h - size) / 2 - 3), text, font=f, fill=(235, 235, 240, 255))
    layer.alpha_composite(with_alpha(im, k * (1 - ko)), (int(x - 20), int(y - 20 + 14 * (1 - k))))

def chip_list(layer, items, t, x, y, pal, t1=None, w=360):
    """items: [(t_aparece, titulo, subtitulo)] — chips empilhados com número creme (lista de avisos)."""
    for i, (ta, title, sub) in enumerate(items):
        if t < ta: continue
        k = eo(pr(t, ta, 0.25)); ko = pr(t, t1, 0.25) if t1 else 0
        h = 86; im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([20, 26, w + 20, h + 26], radius=18, fill=(0, 0, 0, 100)); im = im.filter(ImageFilter.GaussianBlur(10)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([20, 20, w + 20, h + 20], radius=18, fill=(20, 20, 30, 235), outline=(255, 255, 255, 36), width=2)
        d.rounded_rectangle([36, 40, 82, 86], radius=10, fill=pal["cream"] + (255,))
        fn = F("InterDisplay-Black", 30); b = fn.getbbox(str(i + 1)); d.text((59 - (b[2] - b[0]) / 2 - b[0], 63 - (b[3] - b[1]) / 2 - b[1]), str(i + 1), font=fn, fill=(20, 20, 30, 255))
        d.text((98, 36), title, font=F("Inter-Bold", 28), fill=(245, 245, 248, 255)); d.text((98, 70), sub, font=F("Inter-Medium", 22), fill=pal["muted"] + (255,))
        layer.alpha_composite(with_alpha(im, k * (1 - ko)), (int(x - 20 + 40 * (1 - k)), int(y - 20 + i * (h + 14))))

def section_tag(layer, text, t, t0, t1, x, y, pal, size=26):
    if not (t0 <= t < t1 + 0.2): return
    k = back(pr(t, t0, 0.22)); ko = pr(t, t1, 0.2)
    f = F("InterDisplay-ExtraBold", size); w = tw(text, f) + 36; h = size + 22
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=10, fill=pal["cream"] + (255,)); d.text((18, 9), text, font=f, fill=(20, 20, 30, 255))
    im = im.resize((max(1, int(w * k)), max(1, int(h * k))), Image.BICUBIC) if k < 1 else im
    layer.alpha_composite(with_alpha(im, 1 - ko), (int(x), int(y)))

# ---------------------------------------------------------------- 4. título cinético (letra a letra + espalhar)
def kinetic_title(layer, kicker, title, t, t0, cx, y, pal, size=150, exit_t=None, per_letter=0.05, color=None, kicker_scale=0.22):
    col = color or pal["cream"]
    fk = F("Inter-Bold", int(size * kicker_scale)); kk = eo(pr(t, t0, 0.3))
    if kicker:
        spaced = " ".join(kicker.upper())
        spr, pad = text_sprite(spaced, fk, (255, 255, 255, 255)); spr = blur_reveal(spr, kk)
        if exit_t: spr = with_alpha(spr, 1 - pr(t, exit_t, 0.25))
        layer.alpha_composite(spr, (int(cx - spr.width / 2), int(y - size * (0.2 + kicker_scale) - pad)))
    f = F("InterDisplay-Black", size); total = tw(title, f); x = cx - total / 2
    rng = np.random.default_rng(len(title))
    for i, ch in enumerate(title):
        cw = tw(ch, f) if ch != " " else tw(" ", f)
        ts = t0 + 0.15 + i * per_letter
        if t >= ts and ch != " ":
            k = eo(pr(t, ts, 0.12)); spr, pad = text_sprite(ch, f, col + (255,), ref=title + "ÁÃÇ")
            spr = blur_reveal(spr, k, 12); dx, dy, rot = 0, 18 * (1 - k), 0
            if exit_t and t >= exit_t:
                ke = eio(pr(t, exit_t + i * 0.02, 0.5)); ang = rng.uniform(-1, 1)
                dx, dy, rot = ang * 500 * ke, (rng.uniform(-1, 0.4)) * 400 * ke, ang * 220 * ke
                spr = with_alpha(spr.rotate(rot, expand=True, resample=Image.BICUBIC), 1 - ke)
            layer.alpha_composite(spr, (int(x - pad + dx), int(y - pad + dy)))
        x += cw

# ---------------------------------------------------------------- 5. painel de vidro
def glass_panel(frame_rgba, box, t, t0, t1, radius=36, tint=(255, 255, 255), alpha=0.18, blur=22):
    """Vidro fosco: desfoca o que está atrás dentro de box e aplica um véu claro + borda fina. Retorna o frame."""
    if not (t0 <= t < t1 + 0.3): return frame_rgba
    k = eo(pr(t, t0, 0.3)) * (1 - pr(t, t1, 0.3))
    x0, y0, x1, y1 = [int(v) for v in box]; y0 += int(30 * (1 - k)); y1 += int(30 * (1 - k))
    reg = frame_rgba.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(blur))
    veil = Image.new("RGBA", reg.size, tint + (int(255 * alpha),)); reg.alpha_composite(veil)
    m = Image.new("L", reg.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, reg.width - 1, reg.height - 1], radius=radius, fill=int(255 * k))
    frame_rgba.paste(reg, (x0, y0), m)
    d = ImageDraw.Draw(frame_rgba); d.rounded_rectangle([x0, y0, x1, y1], radius=radius, outline=(255, 255, 255, int(90 * k)), width=2)
    return frame_rgba

# ---------------------------------------------------------------- 6. transição desfoque + encolher para card
def shrink_to_card(frame_rgb, k, card_box, bg, W, H, radius=40, glow=(132, 96, 255)):
    """k 0..1: tela cheia -> card (box). Primeiros 15% = desfoque forte; resto = encolhe com ease-out."""
    kb = cl(k / 0.15); ks = eo(cl((k - 0.1) / 0.9))
    src = frame_rgb.filter(ImageFilter.GaussianBlur(18 * (1 - abs(kb * 2 - 1)) if k < 0.2 else 0))
    x0, y0, x1, y1 = card_box
    bx = (0 + (x0 - 0) * ks, 0 + (y0 - 0) * ks, W + (x1 - W) * ks, H + (y1 - H) * ks)
    out = bg.copy() if isinstance(bg, Image.Image) else Image.new("RGB", (W, H), bg)
    w, h = int(bx[2] - bx[0]), int(bx[3] - bx[1])
    sw, sh = frame_rgb.size; ar = w / h
    cw = min(sw, sh * ar); ch = cw / ar; cx0 = (sw - cw) / 2; cy0 = (sh - ch) * 0.35
    piece = src.resize((max(1, w), max(1, h)), Image.BICUBIC, box=(cx0, cy0, cx0 + cw, cy0 + ch))
    m = Image.new("L", piece.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=int(radius * ks), fill=255)
    if ks > 0.05:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle([bx[0] - 4, bx[1] - 4, bx[2] + 4, bx[3] + 4], radius=int(radius * ks) + 4, outline=glow + (int(200 * ks),), width=6)
        out = out.convert("RGBA"); out.alpha_composite(g.filter(ImageFilter.GaussianBlur(6))); out = out.convert("RGB")
    out.paste(piece, (int(bx[0]), int(bx[1])), m)
    return out

def dark_bg(W, H, pal):
    """Fundo azul-marinho com vinheta roxa (para demos/templates)."""
    y, x = np.mgrid[0:H, 0:W]; cx, cy = W / 2, H * 0.55
    r = np.sqrt(((x - cx) / W) ** 2 + ((y - cy) / H) ** 2)
    base = np.array(pal["bg"], np.float32); glow = np.array(pal["glow"], np.float32)
    img = base[None, None, :] + glow[None, None, :] * np.clip(0.28 - r * 0.5, 0, 1)[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

# ---------------------------------------------------------------- 7. template "Exemplo N"
def example_template(bg, person_rgb, demo_rgba, kicker, title, caption_words, t, t0, pal, W=1080, H=1920):
    """Topo: demo (card). Base esq.: pessoa em card com borda brilhante. Base dir.: kicker + título + legenda curta."""
    out = bg.copy().convert("RGBA")
    k = eo(pr(t, t0, 0.35))
    if demo_rgba is not None:
        dm = with_alpha(demo_rgba, k); out.alpha_composite(dm, (int((W - dm.width) / 2), int(70 - 60 * (1 - k))))
    card = (40, int(H * 0.53), 470, int(H * 0.53) + 560)
    cw, ch = card[2] - card[0], card[3] - card[1]; sw, sh = person_rgb.size; ar = cw / ch
    pw = min(sw, sh * ar); ph = pw / ar; px0 = (sw - pw) / 2
    piece = person_rgb.resize((cw, ch), Image.BICUBIC, box=(px0, 0, px0 + pw, ph)).convert("RGBA")
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle([card[0] - 5, card[1] - 5, card[2] + 5, card[3] + 5], radius=40, outline=pal["glow"] + (220,), width=7)
    out.alpha_composite(g.filter(ImageFilter.GaussianBlur(7)))
    m = Image.new("L", (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, cw - 1, ch - 1], radius=36, fill=255)
    out.paste(piece, card[:2], m)
    tx = card[2] + 40
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    kt = eo(pr(t, t0 + 0.15, 0.3))
    spr, pad = text_sprite(" ".join(kicker.upper()), F("Inter-Bold", 24), (255, 255, 255, 230), shadow=False); lay.alpha_composite(blur_reveal(spr, kt), (tx - pad, card[1] + 20 - pad))
    ft = F("InterDisplay-Black", 64)
    words = title.upper().split(); lines, cur = [], ""
    for w_ in words:
        c = (cur + " " + w_).strip()
        if tw(c, ft) > W - tx - 40 and cur: lines.append(cur); cur = w_
        else: cur = c
    lines.append(cur)
    for j, l in enumerate(lines):
        spr, pad = text_sprite(l, ft, pal["cream"] + (255,)); lay.alpha_composite(blur_reveal(spr, eo(pr(t, t0 + 0.25 + 0.08 * j, 0.3))), (tx - pad, card[1] + 62 + j * 70 - pad))
    if caption_words:
        x = tx; y = card[1] + 90 + len(lines) * 70 + 40; fc = F("Inter-Bold", 30)
        for ts, te, txt, strong in caption_words:
            if t >= ts - 0.03:
                spr, pad = text_sprite(txt, fc, (pal["cream"] if strong else pal["ink"]) + (255,), shadow=False)
                lay.alpha_composite(blur_reveal(spr, eo(pr(t, ts - 0.03, 0.12))), (int(x - pad), int(y - pad)))
            x += tw(txt + " ", fc)
            if x > W - 60: x = tx; y += 40
    out.alpha_composite(lay)
    return out.convert("RGB")

# ---------------------------------------------------------------- 8. CTA: comentário fixado simulado + teclas
def comment_card(layer, handle, lines, t, t0, x, y, pal, w=860, avatar_col=(243, 200, 80)):
    """lines: [(t_aparece, texto, link)] — card estilo comentário do Instagram."""
    if t < t0: return
    k = eo(pr(t, t0, 0.3)); shown = [l for l in lines if t >= l[0]]
    h = 70 + 58 * len(shown)
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 26, w + 20, h + 26], radius=22, fill=(0, 0, 0, 110)); im = im.filter(ImageFilter.GaussianBlur(12)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, w + 20, h + 20], radius=22, fill=(18, 18, 26, 235), outline=(255, 255, 255, 40), width=2)
    d.ellipse([40, 36, 80, 76], fill=avatar_col + (255,)); d.text((52, 41), handle[0].upper(), font=F("Inter-Bold", 26), fill=(20, 20, 20, 255))
    d.text((94, 42), handle, font=F("Inter-Bold", 26), fill=(240, 240, 245, 255)); d.text((94 + tw(handle, F("Inter-Bold", 26)) + 14, 44), "agora", font=F("Inter-Medium", 22), fill=pal["muted"] + (255,))
    for j, (ta, txt, link) in enumerate(shown):
        kj = eo(pr(t, ta, 0.25)); yy = 92 + j * 58
        d.rounded_rectangle([40, yy, w, yy + 46], radius=12, fill=(40, 40, 52, int(255 * kj)))
        d.text((60, yy + 9), "🔗 " if False else "↗", font=F("Inter-Bold", 24), fill=pal["accent"] + (int(255 * kj),))
        d.text((92, yy + 9), txt, font=F("Inter-Bold", 24), fill=(240, 240, 245, int(255 * kj)))
        if link: d.text((92 + tw(txt, F("Inter-Bold", 24)) + 14, yy + 11), link, font=F("Inter-Medium", 20), fill=(110, 150, 255, int(255 * kj)))
    layer.alpha_composite(with_alpha(im, k), (int(x - 20), int(y - 20 + 20 * (1 - k))))

def keycaps(layer, caps, t, pal, size=84):
    """caps: [(t_aparece, x, y, rótulo)] — teclas brancas pipocando ao redor do rosto."""
    for ta, x, y, lab in caps:
        if t < ta: continue
        k = back(pr(t, ta, 0.18), 2.4); s = size * k
        im = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = size
        d.rounded_rectangle([c - s / 2, c - s / 2 + 8, c + s / 2, c + s / 2 + 8], radius=s * 0.22, fill=(160, 160, 170, 255))
        d.rounded_rectangle([c - s / 2, c - s / 2, c + s / 2, c + s / 2], radius=s * 0.22, fill=(250, 250, 252, 255))
        if k > 0.7:
            f = F("InterDisplay-Black", int(size * 0.5)); b = f.getbbox(lab); d.text((c - (b[2] - b[0]) / 2 - b[0], c - (b[3] - b[1]) / 2 - b[1]), lab, font=f, fill=(25, 25, 30, 255))
        layer.alpha_composite(im, (int(x - size), int(y - size)))

# ---------------------------------------------------------------- 9. objeto na mão (PNG flutuando com brilho)
def object_float(layer, obj_rgba, t, t0, t1, x, y, size, glow_col=(255, 140, 80)):
    if not (t0 <= t < t1 + 0.3): return
    k = back(pr(t, t0, 0.35), 1.8); ko = pr(t, t1, 0.3); s = max(4, int(size * k))
    bob = 10 * math.sin((t - t0) * 3.2)
    g = Image.new("RGBA", (size * 3, size * 3), (0, 0, 0, 0)); gd = ImageDraw.Draw(g); c = size * 1.5
    for r, a in [(1.3, 40), (0.95, 70), (0.6, 110)]:
        gd.ellipse([c - size * r / 1.2, c - size * r / 1.2, c + size * r / 1.2, c + size * r / 1.2], fill=glow_col + (a,))
    g = g.filter(ImageFilter.GaussianBlur(size * 0.22))
    layer.alpha_composite(with_alpha(g, k * (1 - ko)), (int(x - c), int(y - c + bob)))
    o = obj_rgba.resize((s, s), Image.BICUBIC).rotate((1 - k) * 160, expand=True, resample=Image.BICUBIC)
    layer.alpha_composite(with_alpha(o, 1 - ko), (int(x - o.width / 2), int(y - o.height / 2 + bob)))

# ---------------------------------------------------------------- áudio: "plim" de revelação
def chime(sr=48000, f=1318.5, d=0.7):
    t = np.arange(int(d * sr)) / sr
    s = sum(a * np.sin(2 * np.pi * f * m * t) for m, a in [(1, 1), (1.5, .5), (2, .35), (3, .15)]) * np.exp(-t * 6)
    return (s / np.abs(s).max()).astype(np.float32)

# ---------------------------------------------------------------- 10. máscara só das mãos (pele abaixo do queixo)
def hand_mask(src_rgb, y_min, person_mask=None, grow=5, soft=2.5):
    """Detecta pele (YCbCr) abaixo de y_min — usado para as MÃOS passarem na frente da legenda,
    sem esconder o texto atrás do tronco. person_mask (L) opcional restringe à pessoa."""
    ycc = np.asarray(src_rgb.convert("YCbCr")).astype(np.int16)
    Y, Cb, Cr = ycc[..., 0], ycc[..., 1], ycc[..., 2]
    rgb = np.asarray(src_rgb).astype(np.int16); R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    # pele: clara (Y>=100), Cr 133-165, Cb 100-126, e R > G >= B (tecidos vinho/escuros têm B > G ou Y baixo)
    m = (Cr >= 133) & (Cr <= 165) & (Cb >= 100) & (Cb <= 126) & (Y >= 100) & (R > G) & (G >= B - 4) & (R - B > 25)
    m[: int(y_min)] = False
    im = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    # descarta a pele ligada ao pescoço/rosto: tudo que encosta na linha y_min é removido (flood fill)
    yi = int(y_min); band = im.crop((0, yi, im.width, im.height)); bd = np.asarray(band)
    for x in np.where(bd[0] > 0)[0]:
        if band.getpixel((int(x), 0)) > 0: ImageDraw.floodfill(band, (int(x), 0), 0, thresh=0)
    im = Image.new("L", im.size, 0); im.paste(band, (0, yi))
    if person_mask is not None:
        im = Image.fromarray(np.minimum(np.asarray(im), np.asarray(person_mask)))
    im = im.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(grow)).filter(ImageFilter.GaussianBlur(soft))
    return im

# ---------------------------------------------------------------- 11. máscara de mãos precisa (MediaPipe)
class HandMasker:
    """Mãos via MediaPipe HandLandmarker (polígono dos 21 pontos, dilatado) ∩ classe 'pele do corpo'
    do segmentador multiclasse. Não pega pescoço nem rosto. Modelos (.task/.tflite) baixados do
    storage do MediaPipe; caminho padrão no scratchpad (passe models_dir para outro)."""
    def __init__(self, models_dir, video=True):
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        self.mp = mp; self.video = video; self.ts = 0
        mode = vision.RunningMode.VIDEO if video else vision.RunningMode.IMAGE
        self.hands = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=f"{models_dir}/hand_landmarker.task"), running_mode=mode,
            num_hands=2, min_hand_detection_confidence=0.4, min_tracking_confidence=0.4))
        self.seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
            base_options=BaseOptions(model_asset_path=f"{models_dir}/selfie_multiclass.tflite"), running_mode=mode,
            output_category_mask=True))
    def __call__(self, src_rgb, t=None, grow=1.25, soft=2.0):
        W, H = src_rgb.size; arr = np.ascontiguousarray(np.asarray(src_rgb.convert("RGB")))
        img = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=arr)
        if self.video:
            self.ts = int((t if t is not None else self.ts / 1000 + 1 / 30) * 1000); hr = self.hands.detect_for_video(img, self.ts); sr = self.seg.segment_for_video(img, self.ts)
        else:
            hr = self.hands.detect(img); sr = self.seg.segment(img)
        poly = Image.new("L", (W, H), 0); d = ImageDraw.Draw(poly)
        for lm in hr.hand_landmarks:
            pts = np.array([(p.x * W, p.y * H) for p in lm]); c = pts.mean(0); pts = c + (pts - c) * grow
            from math import atan2
            hull = sorted(pts.tolist(), key=lambda p: atan2(p[1] - c[1], p[0] - c[0]))
            d.polygon([tuple(p) for p in hull], fill=255)
        poly = poly.filter(ImageFilter.MaxFilter(15))
        cat = np.squeeze(sr.category_mask.numpy_view() if hasattr(sr.category_mask, "numpy_view") else np.asarray(sr.category_mask))
        skin = Image.fromarray(((cat == 2) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)   # 2 = pele do corpo
        m = Image.fromarray(np.minimum(np.asarray(poly), np.asarray(skin)))
        return m.filter(ImageFilter.GaussianBlur(soft))

# ================================================================ referência 3 (nelmoricalde_chatgpt)
PAL_GOLD = dict(bg=(14, 12, 30), ink=(255, 255, 255), accent=(245, 197, 66), cream=(245, 197, 66), glow=(94, 230, 200), muted=(170, 170, 185))

def y_flip(img, k):
    """Giro no eixo Y (cartão/celular virando). k 0..1: 0 = de frente, 0.5 = de lado (invisível), 1 = de frente de novo.
    Use para trocar o conteúdo: desenhe o conteúdo antigo quando k<0.5 e o novo quando k>=0.5."""
    w, h = img.size; c = abs(math.cos(math.pi * k)); nw = max(2, int(w * c))
    sq = img.resize((nw, h), Image.BICUBIC)
    # leve perspectiva: o lado que se afasta encolhe na vertical
    persp = 0.12 * (1 - c); out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    coeffs = _persp_coeffs([(0, 0), (nw, 0), (nw, h), (0, h)],
                           [(0, h * persp), (nw, 0), (nw, h), (0, h * (1 - persp))] if k < 0.5 else [(0, 0), (nw, h * persp), (nw, h * (1 - persp)), (0, h)])
    sq = sq.transform((nw, h), Image.PERSPECTIVE, coeffs, Image.BICUBIC)
    out.alpha_composite(sq, ((w - nw) // 2, 0)); return out

def _persp_coeffs(src, dst):
    A = []; B = []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def phone_mockup(screen_rgba, w=420, tilt=0.0):
    """Celular com moldura escura, cantos arredondados, ilha e brilho. screen_rgba é redimensionada para a tela."""
    h = int(w * 2.05); r = int(w * 0.16); bz = int(w * 0.035)
    im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 44, w + 30, h + 44], radius=r, fill=(0, 0, 0, 130)); im = im.filter(ImageFilter.GaussianBlur(16)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 30, w + 30, h + 30], radius=r, fill=(28, 28, 34, 255), outline=(120, 120, 135, 255), width=3)
    sw, sh = w - 2 * bz, h - 2 * bz; scr = screen_rgba.convert("RGBA").resize((sw, sh), Image.BICUBIC)
    m = Image.new("L", (sw, sh), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=r - bz, fill=255)
    im.paste(scr, (30 + bz, 30 + bz), m)
    d.rounded_rectangle([30 + w / 2 - w * 0.14, 30 + bz + 14, 30 + w / 2 + w * 0.14, 30 + bz + 14 + w * 0.07], radius=w * 0.035, fill=(0, 0, 0, 255))
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).polygon([(30 + bz, 30 + bz), (30 + w * 0.55, 30 + bz), (30 + bz, 30 + h * 0.4)], fill=(255, 255, 255, 22))
    im.alpha_composite(gl)
    return im.rotate(tilt, expand=True, resample=Image.BICUBIC) if tilt else im

def push_notification(layer, app, text, t, t0, t1, W, pal, y=40, icon_col=(30, 30, 30), progress=True):
    if not (t0 <= t < t1 + 0.3): return
    k = eo(pr(t, t0, 0.35)); ko = eo(pr(t, t1, 0.3))
    w = W - 80; h = 150
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 28, w + 20, h + 28], radius=34, fill=(0, 0, 0, 120)); im = im.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, w + 20, h + 20], radius=34, fill=(32, 32, 40, 238), outline=(255, 255, 255, 30), width=2)
    d.rounded_rectangle([46, 46, 106, 106], radius=16, fill=icon_col + (255,)); d.text((62, 52), "✦" if False else app[0], font=F("Inter-Bold", 38), fill=(255, 255, 255, 255))
    d.text((126, 44), app, font=F("Inter-Bold", 30), fill=(245, 245, 248, 255)); d.text((w - 70, 46), "agora", font=F("Inter-Medium", 24), fill=pal["muted"] + (255,))
    fb = F("Inter-Medium", 28); words = text.split(); line, ly = "", 84
    for wd in words:
        if tw(line + " " + wd, fb) > w - 160: d.text((126, ly), line.strip(), font=fb, fill=(220, 220, 228, 255)); line, ly = wd, ly + 34
        else: line += " " + wd
    d.text((126, ly), line.strip(), font=fb, fill=(220, 220, 228, 255))
    if progress:
        kp = cl((t - t0 - 0.3) / max(0.1, t1 - t0 - 0.6)); d.rounded_rectangle([126, h + 4, w - 40, h + 10], radius=3, fill=(70, 70, 80, 255))
        d.rounded_rectangle([126, h + 4, 126 + (w - 166) * kp, h + 10], radius=3, fill=pal["glow"] + (255,))
    layer.alpha_composite(with_alpha(im, k), (20, int(y - (h + 60) * (1 - k) - (h + 80) * ko)))

def evolving_card(layer, img_rgb, caption, states, t, t0, t1, x, y, pal, w=300, rot=-4):
    """Polaroid que evolui com a fala. states: [(t, 'gif'|'2x'|'film'|texto)] — selos que pipocam e,
    se 'film', vira tira de filme com o quadro atual destacado."""
    if not (t0 <= t < t1 + 0.3): return
    k = back(pr(t, t0, 0.3)); ko = pr(t, t1, 0.3)
    film = any(s == "film" and t >= ts for ts, s in states)
    if not film:
        h = int(w * 1.18); im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle([20, 28, w + 20, h + 28], fill=(0, 0, 0, 90)); im = im.filter(ImageFilter.GaussianBlur(10)); d = ImageDraw.Draw(im)
        d.rectangle([20, 20, w + 20, h + 20], fill=(250, 250, 250, 255))
        ph = img_rgb.convert("RGBA").resize((w - 28, w - 28), Image.BICUBIC); im.paste(ph, (34, 34))
        d.text((36, w + 18), caption, font=F("Inter-Bold", 24), fill=(30, 30, 35, 255))
        for ts, s in states:
            if t < ts or s == "film": continue
            kb = back(pr(t, ts, 0.25), 2.2)
            if s == "gif":
                bw, bh = 74 * kb, 40 * kb; d.rounded_rectangle([w + 20 - bw + 14, 14, w + 34, 14 + bh], radius=10, fill=(40, 190, 120, 255))
                if kb > 0.8: d.text((w + 34 - 62, 18), "GIF", font=F("Inter-Bold", 26), fill=(255, 255, 255, 255))
            elif s == "2x":
                r = 38 * kb; cx, cy = w + 4, w - 6; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=pal["accent"] + (255,))
                if kb > 0.8: d.text((cx - 22, cy - 18), "2x", font=F("InterDisplay-Black", 32), fill=(30, 20, 0, 255))
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    else:
        n = 5; fh = int(w * 0.62); im = Image.new("RGBA", (int(w * 0.62) + 36, n * (fh + 10) + 30), (12, 12, 14, 240)); d = ImageDraw.Draw(im)
        for j in range(n * 2): d.rectangle([4, 10 + j * (fh + 10) / 2, 14, 18 + j * (fh + 10) / 2], fill=(220, 220, 220, 255)); d.rectangle([im.width - 14, 10 + j * (fh + 10) / 2, im.width - 4, 18 + j * (fh + 10) / 2], fill=(220, 220, 220, 255))
        cur = int((t - t0) * 6) % n
        for j in range(n):
            fr = img_rgb.convert("RGBA").resize((int(w * 0.62) - 8, fh), Image.BICUBIC); im.paste(fr, (22, 15 + j * (fh + 10)))
            if j == cur: d.rectangle([20, 13 + j * (fh + 10), 22 + int(w * 0.62) - 6, 15 + j * (fh + 10) + fh + 2], outline=pal["accent"] + (255,), width=4)
    layer.alpha_composite(with_alpha(im, 1 - ko), (int(x - im.width / 2), int(y - im.height / 2 + 30 * (1 - min(1, k)))))

def cards_to_sphere(layer, thumbs, t, t0, t_conv, cx, cy, W, H, radius=230, n=90, seed=3):
    """Chuva de miniaturas caindo do topo (t0..t_conv) que convergem numa esfera girando em (cx,cy)."""
    if t < t0: return
    rng = np.random.default_rng(seed); spin = (t - t0) * 0.9
    ph = np.arccos(1 - 2 * (np.arange(n) + 0.5) / n); th = np.pi * (1 + 5 ** 0.5) * np.arange(n)
    items = []
    for i in range(n):
        sx, sy = rng.uniform(0, W), rng.uniform(-H * 0.6, -60); vy = rng.uniform(0.9, 1.4) * H * 0.7; rot0 = rng.uniform(-40, 40)
        x3 = math.sin(ph[i]) * math.cos(th[i] + spin); y3 = math.cos(ph[i]); z3 = math.sin(ph[i]) * math.sin(th[i] + spin)
        tx, ty = cx + x3 * radius, cy + y3 * radius
        fall_y = sy + vy * (t - t0); fall_x = sx
        kc = eio(pr(t, t_conv + (i % 15) * 0.02, 0.6))
        x = fall_x + (tx - fall_x) * kc; yv = fall_y + (ty - fall_y) * kc
        size = (70 + 30 * rng.uniform()) * (1 - kc) + (34 + 18 * (z3 + 1) / 2) * kc
        items.append((z3 * kc - 2 * (1 - kc), x, yv, size, rot0 * (1 - kc), i))
    for z, x, yv, size, rot, i in sorted(items):
        th_img = thumbs[i % len(thumbs)].convert("RGBA").resize((int(size), int(size)), Image.BICUBIC)
        card = Image.new("RGBA", (int(size) + 8, int(size) + 8), (255, 255, 255, 255)); card.paste(th_img, (4, 4))
        if rot: card = card.rotate(rot, expand=True, resample=Image.BICUBIC)
        a = 0.55 + 0.45 * (z + 1) / 2 if z > -1.5 else 1.0
        layer.alpha_composite(with_alpha(card, a), (int(x - card.width / 2), int(yv - card.height / 2)))

def disintegrate(sprite, k, seed=5, cell=6, drift=(160, -260)):
    """Esfarela um sprite RGBA em partículas que voam e somem (k 0..1). Varre da esquerda para a direita."""
    if k <= 0: return sprite
    w, h = sprite.size; out = Image.new("RGBA", (w + abs(drift[0]) * 2, h + abs(drift[1]) * 2), (0, 0, 0, 0))
    ox, oy = abs(drift[0]), abs(drift[1]); arr = np.asarray(sprite); rng = np.random.default_rng(seed)
    for yy in range(0, h, cell):
        for xx in range(0, w, cell):
            blk = arr[yy:yy + cell, xx:xx + cell]
            if blk[..., 3].max() < 20: continue
            start = (xx / w) * 0.6 + rng.uniform(0, 0.15); kk = cl((k - start) / 0.4)
            if kk >= 1: continue
            dx = drift[0] * kk * rng.uniform(0.5, 1.5); dy = drift[1] * kk * rng.uniform(0.5, 1.5)
            b = Image.fromarray(blk.copy()); b = with_alpha(b, 1 - kk)
            out.alpha_composite(b, (int(ox + xx + dx), int(oy + yy + dy)))
    return out.crop((ox - 0, oy - 0, ox + w + abs(drift[0]), oy + h)) if False else out

def strike_x(layer, box, t, t0, color=(235, 52, 52), width=16):
    """✕ vermelho desenhado em dois traços sobre box (x0,y0,x1,y1)."""
    if t < t0: return
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(layer)
    k1 = eo(pr(t, t0, 0.14)); k2 = eo(pr(t, t0 + 0.12, 0.14))
    d.line([(x0, y0), (x0 + (x1 - x0) * k1, y0 + (y1 - y0) * k1)], fill=color + (255,), width=width)
    if k2 > 0: d.line([(x1, y0), (x1 - (x1 - x0) * k2, y0 + (y1 - y0) * k2)], fill=color + (255,), width=width)

def orbit_recap(layer, sprites, t, t0, cx, cy, W, H, rx=460, ry=170, speed=0.7, speed_lines=True, front_layer=None):
    """Recapitulação: sprites (cards/títulos já usados no vídeo) orbitando a pessoa + linhas radiais de velocidade.
    Desenhe ANTES de restaurar a pessoa com a máscara para os itens 'de trás' ficarem atrás dela."""
    if t < t0: return
    k = eo(pr(t, t0, 0.5)); d = ImageDraw.Draw(layer)
    if speed_lines:
        for i in range(36):
            a = i / 36 * 2 * math.pi + (t - t0) * 0.15; r0 = 260 + 40 * (i % 3)
            d.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * 1400, cy + math.sin(a) * 1400)], fill=(255, 255, 255, int(28 * k)), width=2)
    n = len(sprites); items = []
    for i, sp in enumerate(sprites):
        a = 2 * math.pi * i / n + (t - t0) * speed
        x = cx + math.cos(a) * rx * k; y = cy + math.sin(a) * ry * k; z = math.sin(a)
        s = 0.55 + 0.35 * (z + 1) / 2; items.append((z, x, y, s, sp))
    for z, x, y, s, sp in sorted(items, key=lambda q: q[0]):
        im = sp.resize((max(1, int(sp.width * s)), max(1, int(sp.height * s))), Image.BICUBIC)
        tgt = front_layer if (front_layer is not None and z >= 0) else layer   # metade da frente passa NA FRENTE da pessoa
        tgt.alpha_composite(with_alpha(im, k * (0.6 + 0.4 * (z + 1) / 2)), (int(x - im.width / 2), int(y - im.height / 2)))

# ================================================================ referência snapgram (11/12/2026), ver referencias/snapgram_2026_12/ANALISE.md
SERIF_D = "/home/user/editar_videos/pipelines/efeitos/fonts/"
def FS_(name, size):
    """Fonte serifada (Instrument Serif) pelo mesmo cache de F."""
    k = ("serif:" + name, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(SERIF_D + name + ".ttf", int(size))
    return _fc[k]

_lens_cache = {}
def lens_edge_blur(img, cx, cy, rx, ry, blur=16, feather=0.55, strength=1.0):
    """Desfoque de lente nas bordas (ref. A): centro nítido (elipse em cx,cy com raios rx,ry), bordas e base
    desfocadas como primeiro plano fora de foco. img: PIL RGB. Rápido: desfoca em 1/4 e amplia."""
    W, H = img.size
    key = (W, H, int(cx) // 8, int(cy) // 8, int(rx) // 8, int(ry) // 8, round(feather, 2))
    if key not in _lens_cache:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
        m = np.clip((r - 1.0) / feather, 0, 1); m = m * m * (3 - 2 * m)
        if len(_lens_cache) > 64: _lens_cache.clear()
        _lens_cache[key] = Image.fromarray((m * 255 * strength).astype(np.uint8), "L")
    small = img.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(blur / 4))
    return Image.composite(small.resize((W, H), Image.BICUBIC), img, _lens_cache[key])

def flash(img, t, t0, kind="white", d=0.16):
    """Transição por flash (ref. A): 'white' = superexposição que sobe rápido e decai; 'invert' = 2–3 quadros
    de cor invertida com meio-tom (glitch). Aplique no quadro já composto. Retorna PIL RGB."""
    if not (t0 - 0.04 <= t < t0 + d): return img
    x = (t - (t0 - 0.04)) / (d + 0.04); k = (x / 0.25) if x < 0.25 else (1 - x) / 0.75; k = cl(k)
    if kind == "white":
        return Image.blend(img, Image.new("RGB", img.size, (255, 250, 240)), 0.85 * k)
    from PIL import ImageOps
    inv = ImageOps.posterize(ImageOps.invert(img.convert("RGB")), 3)
    return Image.blend(img, inv, 1.0 if k > 0.35 else k / 0.35)

def stack_phrase(layer, items, t, cx, y, ink=(255, 255, 255), accent=None, small=54, big=150, t_end=None, lead=0.1, shadow=(0, 0, 0, 150), maxw=980):
    """Frase de efeito empilhada (ref. A): cada item [t_fala, texto, estilo, dx] vira uma linha que entra na palavra.
    estilo: 's' sans negrito pequeno · 'i' serifa itálica gigante (accent, se dado) · 'b' sans black gigante.
    dx desloca a linha (escada). Saída desfocando em t_end."""
    fonts = {"s": (F("InterDisplay-Bold", small), ink), "i": (FS_("InstrumentSerif-Italic", big * 1.12), accent or ink),
             "b": (F("InterDisplay-Black", big * 0.78), ink)}
    if t_end and t >= t_end: return   # já saiu: não deixa resto desfocado por baixo do que vem depois
    ko = pr(t, t_end - 0.2, 0.2) if t_end else 0; yy = y
    for it in items:
        ts, txt, sty = it[0], it[1], it[2]; dx = it[3] if len(it) > 3 else 0
        f, col = fonts[sty]; asc, desc = f.getmetrics(); hh = (asc + desc) * (0.78 if sty != "s" else 0.95)
        if t >= ts - lead:
            k = eo(pr(t, ts - lead, 0.18))
            spr, pad = text_sprite(txt, f, col + (255,), shadow=shadow, pad=30)
            spr = blur_reveal(spr, k * (1 - ko), 14)
            s = 1.12 - 0.12 * k if sty != "s" else 1.0
            fit = min(1.0, maxw / max(1, spr.width - 2 * pad)); s *= fit   # linha longa: reduz para caber
            if s != 1.0: spr = spr.resize((int(spr.width * s), int(spr.height * s)), Image.BICUBIC)
            layer.alpha_composite(spr, (int(cx + dx - spr.width / 2), int(yy - pad * s)))
        yy += hh * (min(1.0, maxw / max(1, tw(txt, f))) if sty != "s" else 1.0)

def follow_card(layer, handle, t, t0, cx, cy, avatar=None, scale=2.2, verified=True, btn=(0, 149, 246)):
    """Cartão de perfil com cursor clicando em 'Seguir' (ref. A, final). avatar: PIL RGB/RGBA (recortado em círculo).
    Linha do tempo (a partir de t0): entra 0–0,3 s · cursor chega 0,5–1,0 · clique 1,1 · 'Seguindo' · ícones 1,4."""
    if t < t0: return
    s = scale; k = eo(pr(t, t0, 0.3)); w, h = int(300 * s), int(150 * s)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ar = int(26 * s); ax, ay = int(20 * s), int(14 * s)
    if avatar is not None:
        a = avatar.convert("RGB").resize((2 * ar, 2 * ar), Image.LANCZOS); mk = Image.new("L", (2 * ar, 2 * ar), 0)
        ImageDraw.Draw(mk).ellipse([0, 0, 2 * ar - 1, 2 * ar - 1], fill=255); im.paste(a, (ax, ay), mk)
    else: d.ellipse([ax, ay, ax + 2 * ar, ay + 2 * ar], fill=(60, 60, 70, 255))
    d.ellipse([ax - 3, ay - 3, ax + 2 * ar + 3, ay + 2 * ar + 3], outline=(225, 48, 108, 255), width=max(2, int(1.6 * s)))
    fh = F("Inter-Bold", int(15 * s)); tx = ax + 2 * ar + int(12 * s)
    d.text((tx, ay + int(2 * s)), handle, font=fh, fill=(245, 245, 245, 255))
    if verified:
        vx = tx + tw(handle, fh) + int(6 * s); vy = ay + int(5 * s); r = int(7 * s)
        d.ellipse([vx, vy, vx + 2 * r, vy + 2 * r], fill=(0, 149, 246, 255))
        d.line([(vx + r * 0.55, vy + r * 1.0), (vx + r * 0.9, vy + r * 1.35), (vx + r * 1.5, vy + r * 0.65)], fill=(255, 255, 255, 255), width=max(2, int(1.5 * s)))
    clicked = t >= t0 + 1.1; by = ay + int(26 * s); bw, bh = int(70 * s), int(22 * s)
    pk = back(pr(t, t0 + 1.1, 0.18), 3) if clicked else 1.0
    bcol = (54, 54, 58, 255) if clicked else btn + (255,)
    bx0 = tx; bb = [bx0, by, bx0 + bw * pk, by + bh * pk]
    d.rounded_rectangle(bb, radius=int(6 * s), fill=bcol); fb = F("Inter-Bold", int(11 * s)); lab = "Seguindo" if clicked else "Seguir"
    d.text((bx0 + (bw - tw(lab, fb)) / 2, by + int(4.5 * s)), lab, font=fb, fill=(255, 255, 255, 255))
    mx = bx0 + bw + int(8 * s); d.rounded_rectangle([mx, by, mx + int(100 * s), by + bh], radius=int(6 * s), fill=(54, 54, 58, 255))
    d.text((mx + int(8 * s), by + int(4.5 * s)), "Enviar mensagem", font=fb, fill=(255, 255, 255, 255))
    ik = eo(pr(t, t0 + 1.4, 0.3))
    if ik > 0:   # ícones: curtir, comentar, enviar, salvar (traço fino)
        iy = by + bh + int(18 * s); c = (240, 240, 240, int(255 * ik)); lw = max(2, int(1.6 * s)); u = 9 * s
        for j in range(4):
            x0 = tx - int(28 * s) + j * int(40 * s)
            if j == 0:
                d.arc([x0, iy, x0 + u, iy + u], 150, 360, fill=c, width=lw); d.arc([x0 + u, iy, x0 + 2 * u, iy + u], 180, 30, fill=c, width=lw)
                d.line([(x0 + 0.3, iy + u * 0.7), (x0 + u, iy + u * 1.75), (x0 + 2 * u - 0.3, iy + u * 0.7)], fill=c, width=lw)
            elif j == 1: d.ellipse([x0, iy, x0 + 2 * u, iy + 2 * u], outline=c, width=lw)
            elif j == 2: d.polygon([(x0, iy), (x0 + 2 * u, iy + u * 0.2), (x0 + u * 0.8, iy + 2 * u)], outline=c, width=lw)
            else: d.line([(x0 + u * 0.3, iy), (x0 + u * 0.3, iy + 2 * u), (x0 + u, iy + 1.3 * u), (x0 + u * 1.7, iy + 2 * u), (x0 + u * 1.7, iy), (x0 + u * 0.3, iy)], fill=c, width=lw)
    if t0 + 0.4 <= t < t0 + 2.4:   # cursor
        cu = eio(pr(t, t0 + 0.4, 0.6)); px = bx0 + bw * 0.62 + (1 - cu) * 120 * s; py = by + bh * 0.7 + (1 - cu) * 60 * s
        if t0 + 1.05 <= t < t0 + 1.2: px += 1; py += 2
        z = s * 1.1; pts = [(0, 0), (0, 17), (4.5, 13), (7.5, 20), (10, 19), (7, 12.5), (12.5, 12.5)]
        d.polygon([(px + a * z, py + b * z) for a, b in pts], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))
    layer.alpha_composite(with_alpha(im, k), (int(cx - w / 2), int(cy - h / 2 + 30 * (1 - k))))

def flip_cards(layer, cards, t, cx, y, w=180, h=240, gap=22, back_col=(22, 26, 58), edge=(132, 96, 255), front_col=(250, 250, 252),
               ink=(20, 20, 30), sub_col=(110, 80, 230), t1=None):
    """Cartas '?' que viram e revelam (ref. B). cards: [(t_entra, t_vira, título, subtítulo)].
    Entram de baixo com leve rotação; giram no eixo Y (escala horizontal = |cos|) e mostram a frente."""
    n = len(cards); total = n * w + (n - 1) * gap; ko = pr(t, t1, 0.25) if t1 else 0
    for i, (ti, tf, title, sub) in enumerate(cards):
        if t < ti: continue
        ke = back(pr(t, ti, 0.3), 1.6); x = cx - total / 2 + i * (w + gap) + w / 2
        fl = eio(pr(t, tf, 0.35)) if tf is not None else 0; ang = fl * math.pi; sx = abs(math.cos(ang)); front = ang > math.pi / 2
        im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([20, 28, w + 20, h + 28], radius=18, fill=(0, 0, 0, 120)); im = im.filter(ImageFilter.GaussianBlur(10)); d = ImageDraw.Draw(im)
        if front:
            d.rounded_rectangle([20, 20, w + 20, h + 20], radius=18, fill=front_col + (255,), outline=(255, 255, 255, 255), width=2)
            ft = F("InterDisplay-ExtraBold", int(w * 0.17)); fs = F("Inter-SemiBold", int(w * 0.095))
            d.text((20 + (w - tw(title, ft)) / 2, 20 + h * 0.36), title, font=ft, fill=ink + (255,))
            d.text((20 + (w - tw(sub, fs)) / 2, 20 + h * 0.36 + w * 0.22), sub, font=fs, fill=sub_col + (255,))
        else:
            d.rounded_rectangle([20, 20, w + 20, h + 20], radius=18, fill=back_col + (235,), outline=edge + (255,), width=3)
            fq = F("InterDisplay-Black", int(w * 0.42)); d.text((20 + (w - tw("?", fq)) / 2, 20 + h * 0.27), "?", font=fq, fill=(255, 255, 255, 255))
        if sx < 0.999: im = im.resize((max(1, int(im.width * sx)), im.height), Image.BICUBIC)
        rot = (1 - ke) * (12 if i % 2 else -12) + (3 if i % 2 else -3) * (1 - fl)
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        layer.alpha_composite(with_alpha(im, cl(ke) * (1 - ko)), (int(x - im.width / 2), int(y - im.height / 2 + 80 * (1 - cl(ke)))))

def check_pill(layer, text, t, t0, cx, y, size=30, t1=None, check=(94, 230, 160), fill=(70, 70, 80, 170)):
    """Pílula translúcida com ✓ (ref. B): benefício curto ("✓ para o currículo"). Entra com pop leve."""
    if t < t0 or (t1 and t > t1 + 0.25): return
    k = back(pr(t, t0, 0.22), 1.8); ko = pr(t, t1, 0.25) if t1 else 0
    f = F("Inter-SemiBold", size); w = tw(text, f) + int(size * 2.6); h = int(size * 1.7)
    im = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([15, 15, w + 15, h + 15], radius=h / 2, fill=fill, outline=(255, 255, 255, 60), width=2)
    cx0, cy0 = 15 + size * 0.95, 15 + h / 2; u = size * 0.32
    d.line([(cx0 - u, cy0), (cx0 - u * 0.2, cy0 + u * 0.8), (cx0 + u * 1.1, cy0 - u * 0.9)], fill=check + (255,), width=max(3, int(size * 0.12)))
    d.text((15 + size * 1.7, 15 + (h - size) / 2 - size * 0.12), text, font=f, fill=(255, 255, 255, 255))
    s = cl(k) * 0.3 + 0.7 if k < 1 else 1.0
    if s < 1: im = im.resize((int(im.width * s), int(im.height * s)), Image.BICUBIC)
    layer.alpha_composite(with_alpha(im, cl(k) * (1 - ko)), (int(cx - im.width / 2), int(y - im.height / 2)))

def highlight_box(layer, boxes, t, color=(132, 96, 255), width=5, radius=10, fill_a=40, d=0.35):
    """Caixa de destaque que anda sobre um print (ref. B). boxes: [(t, (x0,y0,x1,y1))]; entre dois tempos a caixa
    desliza e muda de tamanho com eio; antes do 1º tempo não aparece (entra desenhando)."""
    if not boxes or t < boxes[0][0]: return
    cur = boxes[0][1]
    for (ta, ba), (tb, bb) in zip(boxes, boxes[1:]):
        if t >= tb: cur = bb; continue
        if t >= ta: k = eio(pr(t, tb - d, d)); cur = tuple(a + (b - a) * k for a, b in zip(ba, bb)); break
    k0 = eo(pr(t, boxes[0][0], 0.25)); x0, y0, x1, y1 = cur
    cxm, cym = (x0 + x1) / 2, (y0 + y1) / 2; x0, x1 = cxm - (cxm - x0) * k0, cxm + (x1 - cxm) * k0
    ov = Image.new("RGBA", layer.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    dr.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=color + (int(fill_a * k0),), outline=color + (int(255 * k0),), width=width)
    layer.alpha_composite(ov)

# ---------------------------------------------------------------- legenda estilo Nelmo (11/12/2026)
_REF = "ÁÇgjpqy|"
def caption_nelmo(layer, words, t, cx, y, small=62, big=84, ink=(255, 255, 255), strong=(255, 255, 255), emph=(232, 196, 120),
                  t_in=None, t_out=None, gap=10):
    """Legenda em 2 linhas centradas (ref. Nelmo): linha 1 pequena (ligação), linha 2 maior em negrito (o que importa).
    words: [(t_ini, texto, linha 0|1, enfase:bool)] de UM bloco. Cada palavra entra na hora em que é dita, de desfocada
    para nítida; palavra de ênfase em dourado, um pouco maior e com 'pop'. O bloco sai desfocando em t_out.
    Todas as palavras de uma linha usam o mesmo bbox vertical (_REF), então ficam na mesma linha de base.
    y = linha de base da linha 1 (a linha 2 vem logo abaixo; se só houver linha 2, ela ocupa o lugar)."""
    fs, fb, fe = F("InterDisplay-SemiBold", small), F("InterDisplay-ExtraBold", big), F("InterDisplay-Black", int(big * 1.1))
    ko = pr(t, t_out - 0.05, 0.16) if t_out else 0
    if ko >= 1: return
    has0 = any(w[2] == 0 for w in words)
    vis = [w for w in words if t >= w[0] - 0.05]   # a linha cresce centralizada conforme as palavras são ditas
    rows = [[w for w in vis if w[2] == 0], [w for w in vis if w[2] == 1]]
    ys = [y, y + 0.80 * big + 0.22 * small + gap] if has0 else [None, y + 0.5 * big]
    for r, row in enumerate(rows):
        if not row: continue
        fonts = [(fe if w[3] else fb) if r == 1 else (fe if w[3] else fs) for w in row]
        sp = tw(" ", fonts[0]); widths = [tw(w[1], f) for w, f in zip(row, fonts)]
        x = cx - (sum(widths) + sp * (len(row) - 1)) / 2
        for (ts, txt, _, em), f, wd in zip(row, fonts, widths):
            if t >= ts - 0.05:
                k = eo(pr(t, ts - 0.05, 0.14))
                col = emph if em else (strong if r == 1 else ink)
                spr, pad = text_sprite(txt, f, col + (255,), shadow=True, pad=28, ref=_REF)
                h0 = spr.height; top = ys[r] - (pad - f.getbbox(_REF)[1] + f.getmetrics()[0])   # linha de base comum
                if em:   # brilho dourado suave atrás da palavra
                    gl = Image.new("RGBA", spr.size, (0, 0, 0, 0)); bb = f.getbbox(_REF)
                    ImageDraw.Draw(gl).text((pad - f.getbbox(txt)[0], pad - bb[1]), txt, font=f, fill=emph + (110,))
                    spr = Image.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14)), spr)
                    s = 1 + 0.16 * (1 - back(pr(t, ts - 0.05, 0.22), 2.0)) if t < ts + 0.2 else 1.0
                    if abs(s - 1) > 0.005: spr = spr.resize((int(spr.width * s), int(spr.height * s)), Image.BICUBIC)
                else: s = 1.0
                spr = blur_reveal(spr, k * (1 - ko), 10)
                a_ = 1.0 if r == 1 or em else 0.92
                yy = top + h0 / 2 - spr.height / 2
                layer.alpha_composite(with_alpha(spr, a_), (int(x + wd / 2 - spr.width / 2), int(yy + 8 * (1 - k))))
            x += wd + sp
