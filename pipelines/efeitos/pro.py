"""Efeitos "pro" para destacar o palestrante (pesquisa de 06/12/2026; ver referencias/PENDENCIAS.md).
- Subject pop: segmentação por quadro (MediaPipe selfie multiclass) → fundo levemente desfocado, escurecido e menos
  saturado; pessoa nítida, com luz de recorte quente na borda (rim light).
- Depth text: título ou número ENTRE o fundo e a pessoa (o texto passa "atrás" da cabeça).
- Gradação de cinema (curvas teal & orange suaves), vinheta e grão.
- Componentes no estilo 21st.dev / Magic UI refeitos em PIL: Text Shimmer, Border Beam (luz que corre na borda do card),
  Number Ticker, Blur Fade de palavras, legenda karaokê (palavra ativa em destaque) e Light Leak nas transições."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from fx import F, eo, eio, pr, cl, text_sprite, blur_reveal, with_alpha

MODELS = "/tmp/claude-0/-home-user-editar-videos/0ca601e2-5ead-5526-97c2-0a2240f4e1d5/scratchpad/models"


class Segmenter:
    """Máscara da pessoa (0–1, float32, tamanho do quadro), suavizada no tempo (EMA) para não tremer."""
    def __init__(self, ema=0.55, work=(640, 360)):
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        self.mp = mp; self.work = work; self.ema = ema; self.prev = None
        self.seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
            base_options=BaseOptions(model_asset_path=f"{MODELS}/selfie_multiclass.tflite"), output_confidence_masks=True))

    def __call__(self, img):
        small = np.ascontiguousarray(np.asarray(img.resize(self.work, Image.BILINEAR)))
        r = self.seg.segment(self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=small))
        m = 1.0 - np.squeeze(r.confidence_masks[0].numpy_view()).astype(np.float32)   # 1 − P(fundo)
        m = np.clip((m - 0.35) / 0.4, 0, 1)
        if self.prev is not None: m = self.ema * m + (1 - self.ema) * self.prev
        self.prev = m
        M = Image.fromarray((m * 255).astype(np.uint8)).resize(img.size, Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))
        return np.asarray(M).astype(np.float32) / 255


def _curve(pts):
    x, y = zip(*pts); return np.clip(np.interp(np.arange(256), x, y), 0, 255).astype(np.uint8)

# curvas: preto levemente levantado, sombras puxando para azul-petróleo, luzes quentes (sutil)
LUT = np.stack([_curve([(0, 10), (64, 58), (128, 132), (192, 204), (255, 250)]),
                _curve([(0, 12), (64, 64), (128, 130), (192, 198), (255, 248)]),
                _curve([(0, 18), (64, 72), (128, 128), (192, 188), (255, 236)])], 1)


class Look:
    """Pipeline de acabamento por quadro. Chamar: base(frame, mask) → (fundo RGBA, pessoa RGB); finish(...)."""
    def __init__(self, W, H, seed=7):
        xs = np.linspace(-1, 1, W)[None, :]; ys = np.linspace(-1, 1, H)[:, None]
        self.vig = (1 - 0.32 * np.clip((xs ** 2 * 0.55 + ys ** 2 * 0.75) - 0.12, 0, 1))[..., None].astype(np.float32)
        rng = np.random.default_rng(seed)
        self.grain = [(rng.standard_normal((H // 2, W // 2)) * 6).astype(np.float32) for _ in range(6)]
        self.W, self.H = W, H

    def background(self, frame):
        sm = frame.resize((self.W // 4, self.H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2.2))
        bg = np.asarray(sm.resize((self.W, self.H), Image.BILINEAR)).astype(np.float32)
        g = bg.mean(2, keepdims=True); bg = (g + (bg - g) * 0.75) * 0.72          # menos saturação, mais escuro
        return Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert("RGBA")

    def finish(self, bg_rgba, frame, m, fi, rim=0.32):
        a = np.asarray(frame).astype(np.float32); b = np.asarray(bg_rgba.convert("RGB")).astype(np.float32)
        a = (a - 128) * 1.06 + 131                                               # pessoa com um pouco mais de contraste
        mm = m[..., None]; out = b * (1 - mm) + a * mm
        edge = np.clip(np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255 - m, 0, 1)
        out += edge[..., None] * np.array([255, 214, 160], np.float32) * rim        # luz de recorte quente
        out = np.clip(out, 0, 255).astype(np.uint8)
        out = np.stack([LUT[:, c][out[..., c]] for c in range(3)], 2).astype(np.float32)
        out *= self.vig
        g = self.grain[fi % len(self.grain)]; out += np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None]
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")


def shimmer(sprite, t, t0, period=2.2, width=0.18, strength=0.65):
    """Text Shimmer: faixa de brilho que atravessa o texto (sprite RGBA)."""
    w, h = sprite.size; p = ((t - t0) % period) / period * (1 + 2 * width) - width
    xs = np.linspace(0, 1, w)[None, :] - np.linspace(0, 0.25, h)[:, None]
    band = np.clip(1 - np.abs(xs - p) / width, 0, 1) ** 2 * strength
    a = np.asarray(sprite).astype(np.float32); al = a[..., 3:] / 255
    a[..., :3] = a[..., :3] + (255 - a[..., :3]) * band[..., None] * al
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def _rr_points(box, r, n=400):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0; per = 2 * (w + h - 4 * r) + 2 * math.pi * r; pts = []
    for k in range(n):
        s = k / n * per
        for (L, f) in [(w - 2 * r, lambda u: (x0 + r + u, y0)), (math.pi * r / 2, lambda u: (x1 - r + r * math.sin(u / r), y0 + r - r * math.cos(u / r))),
                       (h - 2 * r, lambda u: (x1, y0 + r + u)), (math.pi * r / 2, lambda u: (x1 - r + r * math.cos(u / r), y1 - r + r * math.sin(u / r))),
                       (w - 2 * r, lambda u: (x1 - r - u, y1)), (math.pi * r / 2, lambda u: (x0 + r - r * math.sin(u / r), y1 - r + r * math.cos(u / r))),
                       (h - 2 * r, lambda u: (x0, y1 - r - u)), (math.pi * r / 2, lambda u: (x0 + r - r * math.cos(u / r), y0 + r - r * math.sin(u / r)))]:
            if s <= L: pts.append(f(s)); break
            s -= L
    return pts


def beam_card(layer, frame, box, t, t0, t1, lines, pal, radius=30, size=64):
    """Card de vidro com Border Beam (luz azul→amarela correndo na borda) e texto em Blur Fade + Shimmer na linha dourada."""
    k = eo(pr(t, t0, 0.45)) * (1 - eio(pr(t, t1 - 0.35, 0.35)))
    if k <= 0: return
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    crop = frame.crop(box).filter(ImageFilter.GaussianBlur(18))
    glass = Image.new("RGBA", (w, h), (0, 0, 0, 0)); glass.paste(crop, (0, 0))
    tint = Image.new("RGBA", (w, h), (14, 18, 32, 150)); glass.alpha_composite(tint)
    mk = Image.new("L", (w, h), 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, w - 1, h - 1], radius, fill=255); glass.putalpha(mk)
    card = Image.new("RGBA", layer.size, (0, 0, 0, 0)); card.alpha_composite(glass, (x0, y0))
    d = ImageDraw.Draw(card); d.rounded_rectangle(box, radius, outline=(255, 255, 255, 46), width=2)
    pts = _rr_points(box, radius); n = len(pts); head = int(((t - t0) * 0.42 % 1) * n); L = int(n * 0.30)
    beam = Image.new("RGBA", layer.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(beam)
    for j in range(L):
        u = j / L; c = tuple(int(pal["accent"][q] * (1 - u) + pal["cream"][q] * u) for q in range(3))
        p0, p1 = pts[(head - L + j) % n], pts[(head - L + j + 1) % n]; bd.line([p0, p1], fill=c + (int(255 * u),), width=5)
    g = beam.filter(ImageFilter.GaussianBlur(9)); card.alpha_composite(g); card.alpha_composite(g); card.alpha_composite(beam)
    y = y0 + (h - len(lines) * size * 1.18) / 2
    for j, (txt, kind) in enumerate(lines):
        f = F("Inter-Medium", int(size * 0.62)) if kind == "small" else F("InterDisplay-ExtraBold", size)
        col = pal["cream"] if kind == "gold" else (pal["muted"] if kind == "small" else pal["ink"])
        spr, pad = text_sprite(txt, f, col + (255,))
        if kind == "gold": spr = shimmer(spr, t, t0 + 0.5)
        kj = eo(pr(t, t0 + 0.12 + 0.14 * j, 0.5)); spr = blur_reveal(spr, kj)
        card.alpha_composite(spr, (int(x0 + (w - spr.width + 2 * pad) / 2 - pad), int(y - pad)))
        y += (size * 0.75 if kind == "small" else size) * 1.18
    layer.alpha_composite(with_alpha(card, k))


def depth_text(bg, t, t0, t1, kicker, title, cx, cy, pal, size=260, color=None, ticker=None):
    """Título enorme desenhado no FUNDO (antes de compor a pessoa): fica atrás do palestrante.
    ticker=(n0, n1, dur) anima um número (Number Ticker) no lugar do título."""
    k = eo(pr(t, t0, 0.5)) * (1 - eio(pr(t, t1 - 0.4, 0.4)))
    if k <= 0: return
    if ticker:
        n0, n1, dur = ticker; title = str(int(round(n0 + (n1 - n0) * eo(pr(t, t0, dur)))))
    f = F("InterDisplay-ExtraBold", size); spr, pad = text_sprite(title, f, (color or pal["cream"]) + (255,), shadow=False)
    spr = shimmer(spr, t, t0 + 0.3, strength=0.45)
    s = 0.92 + 0.08 * eo(pr(t, t0, 0.8)); spr = spr.resize((int(spr.width * s), int(spr.height * s)), Image.LANCZOS)
    bg.alpha_composite(with_alpha(blur_reveal(spr, eo(pr(t, t0, 0.6)), 14), k), (int(cx - spr.width / 2), int(cy - spr.height / 2)))
    if kicker:
        fk = F("Inter-Bold", int(size * 0.16)); ks, kp = text_sprite(" ".join(kicker.upper()), fk, pal["ink"] + (235,), shadow=False)
        bg.alpha_composite(with_alpha(ks, k), (int(cx - ks.width / 2), int(cy - spr.height / 2 - ks.height * 0.6)))


def karaoke(layer, words, t, cx, y, pal, size=50, maxw=1300):
    """Legenda em frases curtas; a palavra falada fica amarela e um pouco maior. words = [(t0, t1, texto)] da frase."""
    if not words or t < words[0][0] - 0.15 or t > words[-1][1] + 0.35: return
    f = F("Inter-Bold", size); fb = F("InterDisplay-ExtraBold", int(size * 1.08)); sp = f.getlength(" ")
    widths = [(fb if a <= t < b + 0.05 else f).getlength(x) for a, b, x in words]
    total = sum(widths) + sp * (len(words) - 1); x = cx - total / 2
    k = eo(pr(t, words[0][0] - 0.15, 0.25)) * (1 - pr(t, words[-1][1] + 0.15, 0.2))
    d = ImageDraw.Draw(layer)
    for (a, b, txt), wdt in zip(words, widths):
        act = a <= t < b + 0.05; ff = fb if act else f
        col = pal["cream"] if act else ((255, 255, 255) if t >= a else (215, 218, 228))
        d.text((x + 3, y + 4), txt, font=ff, fill=(0, 0, 0, int(150 * k)), anchor="ls")
        d.text((x, y), txt, font=ff, fill=col + (int(255 * k),), anchor="ls"); x += wdt + sp


def phrases(WS, sp, t_max, max_words=6):
    """Agrupa palavras em frases para a legenda karaokê (quebra em pontuação, pausas e no máximo max_words)."""
    out, cur = [], []
    for i, w in enumerate(WS):
        a, b = w["start"] / sp, w["end"] / sp
        if a > t_max: break
        if cur and (a - cur[-1][1] > 0.6 or len(cur) >= max_words): out.append(cur); cur = []
        cur.append((a, b, w["text"]))
        if w["text"][-1] in ".?!,": out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def light_leak(img, t, t0, dur=0.9, col=(255, 170, 90)):
    """Vazamento de luz quente atravessando o quadro (transição de capítulo), em modo screen."""
    p = pr(t, t0, dur)
    if p <= 0 or p >= 1: return img
    W, H = img.size; xs = np.linspace(0, 1, W // 4)[None, :]; ys = np.linspace(0, 1, H // 4)[:, None]
    cx = -0.3 + 1.6 * eio(p); g = np.exp(-(((xs - cx) / 0.28) ** 2 + ((ys - 0.4) / 0.9) ** 2)) * math.sin(math.pi * p) * 0.85
    L = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32)[..., None] / 255
    a = np.asarray(img.convert("RGB")).astype(np.float32) / 255; c = np.array(col, np.float32) / 255 * L
    return Image.fromarray(((1 - (1 - a) * (1 - c)) * 255).astype(np.uint8)).convert("RGBA")


def chapter_full(frame, t, t0, t1, n, title, pal):
    """Capítulo em TELA INTEIRA (o padrão do vídeo longo D+): fundo desfocado e escurecido, número azul enorme,
    'C A P Í T U L O', título em Blur Fade e fio dourado. Regra do Manoel: capítulo chama atenção na tela toda;
    o texto atrás do palestrante fica só para ganchos e frases de efeito."""
    W, H = frame.size; k = eio(pr(t, t0, 0.35)) * (1 - eio(pr(t, t1 - 0.4, 0.4)))
    if k <= 0: return frame
    blur = frame.resize((96, 54), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2)).resize((W, H), Image.BICUBIC).convert("RGBA")
    blur.alpha_composite(Image.new("RGBA", (W, H), pal["bg"] + (200,)))
    frame = Image.blend(frame.convert("RGBA"), blur, k); kk = eo(pr(t, t0 + 0.1, 0.4))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.text((200, 360 + 40 * (1 - kk)), f"{n:02d}", font=F("InterDisplay-Black", 260), fill=pal["accent"] + (int(255 * kk * k),))
    ld.text((640, 430), " ".join("CAPÍTULO"), font=F("Inter-Bold", 30), fill=pal["muted"] + (int(255 * kk * k),))
    ftt = F("InterDisplay-ExtraBold", 84); lines, cur = [], ""
    for w in title.split():
        c = (cur + " " + w).strip()
        if ftt.getlength(c) > 1150 and cur: lines.append(cur); cur = w
        else: cur = c
    lines.append(cur)
    for j, l in enumerate(lines):
        kj = eo(pr(t, t0 + 0.2 + 0.1 * j, 0.4)); spr, pad = text_sprite(l, ftt, pal["ink"] + (255,))
        lay.alpha_composite(with_alpha(blur_reveal(spr, kj), k), (640 - pad + int(40 * (1 - kj)), 480 + j * 100 - pad))
    yl = 480 + len(lines) * 100 + 10
    ld.rounded_rectangle([640, yl, 640 + 160 * kk, yl + 8], radius=4, fill=pal["cream"] + (int(255 * k),))
    frame.alpha_composite(lay); return frame
