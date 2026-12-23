#!/usr/bin/env python3
"""Ícones de traço (line-art) na identidade da Ester: traço terracota arredondado + acento oliva, como a mãozinha da marca.

icon(nome, tamanho, traço, acento) -> imagem PIL RGBA (fundo transparente, RGB do fundo = cor do traço, p/ desfoque limpo).
Grade de desenho 100x100.
"""
import math, os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
MAO = os.path.join(HERE, "..", "..", "assets", "marca", "mao.png")


def _heart(cx, cy, s, n=90):
    pts = []
    for i in range(n + 1):
        t = i / n * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s, cy - y * s))
    return pts


def chaikin(pts, n=3, closed=False):
    for _ in range(n):
        out = []
        seq = pts + pts[:1] if closed else pts
        if not closed: out.append(seq[0])
        for (x0, y0), (x1, y1) in zip(seq[:-1], seq[1:]):
            out += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1), (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
        if not closed: out.append(seq[-1])
        pts = out
    return pts


def icon(name, S, col, acc, lw=5.0):
    if name == "mao":
        im = Image.open(MAO).convert("RGBA"); im = im.crop(im.getbbox())
        sc = S / max(im.size); return im.resize((max(2, int(im.width * sc)), max(2, int(im.height * sc))), Image.LANCZOS)
    k = 4; N = S * k; u = N / 100.0
    im = Image.new("RGBA", (N, N), tuple(col) + (0,)); d = ImageDraw.Draw(im)
    C = tuple(col) + (255,); A = tuple(acc) + (255,)

    def P(pts): return [(x * u, y * u) for x, y in pts]
    def line(pts, c=C, w=lw): d.line(P(pts), fill=c, width=int(w * u), joint="curve"); [d.ellipse([x * u - w * u / 2, y * u - w * u / 2, x * u + w * u / 2, y * u + w * u / 2], fill=c) for x, y in (pts[0], pts[-1])]
    def rect(b, r, c=C, w=lw, fill=None): d.rounded_rectangle([b[0] * u, b[1] * u, b[2] * u, b[3] * u], radius=r * u, outline=c, width=int(w * u), fill=fill)
    def circ(cx, cy, r, c=C, w=lw, fill=None): d.ellipse([(cx - r) * u, (cy - r) * u, (cx + r) * u, (cy + r) * u], outline=c if w else None, width=int(w * u) if w else 0, fill=fill)

    if name == "heart":
        pts = _heart(50, 52, 2.55); d.polygon(P(pts), fill=tuple(acc) + (70,)); line(pts + pts[:2])
        for a_ in (-35, 0, 35):
            r = math.radians(a_ - 90); line([(50 + 40 * math.cos(r), 20 + 40 * math.sin(r) * 0.6 - 6), (50 + 47 * math.cos(r), 20 + 47 * math.sin(r) * 0.6 - 8)], A, 4) if False else None
    elif name == "school":
        line([(10, 46), (50, 16), (90, 46)]); rect((18, 46, 82, 86), 3); rect((42, 62, 58, 86), 2, w=lw * 0.8)
        circ(50, 36, 5, A, lw * 0.7); line([(50, 16), (50, 6)], A, 4); d.polygon(P([(50, 6), (64, 10), (50, 14)]), fill=A)
    elif name == "pencil":
        d.polygon(P([(70, 14), (86, 30), (36, 80), (14, 86), (20, 64)]), outline=C, width=int(lw * u), fill=tuple(acc) + (60,))
        line([(60, 24), (76, 40)]); line([(20, 64), (36, 80)]); line([(14, 86), (22, 78)], A, lw)
    elif name == "book":
        line([(50, 30), (50, 84)]); line([(50, 30), (30, 22), (12, 26), (12, 78), (30, 74), (50, 84)]); line([(50, 30), (70, 22), (88, 26), (88, 78), (70, 74), (50, 84)])
        line([(22, 40), (40, 42)], A, 3.6); line([(22, 54), (40, 56)], A, 3.6)
    elif name == "bus":
        rect((12, 18, 88, 76), 10); line([(12, 52), (88, 52)]); rect((20, 26, 44, 44), 3, A, lw * 0.7); rect((56, 26, 80, 44), 3, A, lw * 0.7)
        circ(32, 80, 8, C, lw, tuple(col) + (0,)); circ(68, 80, 8, C, lw, tuple(col) + (0,)); circ(18, 62, 2.4, A, 0, A)
    elif name == "bubble":
        rect((10, 16, 90, 64), 14); d.polygon(P([(28, 62), (22, 86), (48, 63)]), outline=C, width=int(lw * u)); d.polygon(P([(30, 61), (27, 78), (44, 62)]), fill=(255, 255, 255, 0))
        for x in (34, 50, 66): circ(x, 40, 3.6, A, 0, A)
    elif name == "star":
        pts = []
        for i in range(10):
            r_ = 40 if i % 2 == 0 else 17; a_ = math.pi / 2 + i * math.pi / 5; pts.append((50 + r_ * math.cos(a_), 55 - r_ * math.sin(a_)))
        d.polygon(P(pts), fill=tuple(acc) + (60,)); line(pts + pts[:2])
    elif name == "sparkle":
        pts = []
        for i in range(8):
            r_ = 42 if i % 2 == 0 else 10; a_ = math.pi / 2 + i * math.pi / 4; pts.append((50 + r_ * math.cos(a_), 50 - r_ * math.sin(a_)))
        d.polygon(P(pts), fill=tuple(acc) + (70,)); line(pts + pts[:2]); circ(82, 20, 4, A, 0, A); circ(20, 80, 3, A, 0, A)
    elif name == "braid":
        for i in range(5):
            y = 10 + i * 15
            line([(26, y), (50, y + 11), (74, y)], C if i % 2 == 0 else A, lw * 1.15)
        d.polygon(P([(50, 82), (34, 92), (34, 76)]), fill=A); d.polygon(P([(50, 82), (66, 92), (66, 76)]), fill=A); circ(50, 83, 4, C, 0, C)
    elif name == "phone":
        rect((14, 14, 86, 86), 22); circ(50, 50, 18); circ(72, 28, 3.2, A, 0, A)
    elif name == "tub":
        line([(10, 52), (90, 52)]); line([(14, 52), (20, 76), (80, 76), (86, 52)]); line([(26, 84), (28, 76)]); line([(74, 76), (76, 84)])
        for cx, cy, r_ in ((30, 36, 6), (46, 26, 4.5), (60, 38, 5.5), (72, 28, 3.6)): circ(cx, cy, r_, A, lw * 0.6)
    elif name == "person":
        circ(50, 30, 15); line([(18, 88), (22, 66), (36, 56), (64, 56), (78, 66), (82, 88)])
    elif name == "clock":
        circ(50, 50, 38); line([(50, 50), (50, 28)]); line([(50, 50), (66, 58)], A)
    elif name == "sun":
        circ(50, 50, 16, C, lw, tuple(acc) + (70,))
        for i in range(8):
            a_ = i * math.pi / 4; line([(50 + 27 * math.cos(a_), 50 + 27 * math.sin(a_)), (50 + 40 * math.cos(a_), 50 + 40 * math.sin(a_))], A, lw * 0.9)
    elif name == "eye":
        line(chaikin([(8, 50), (30, 28), (50, 22), (70, 28), (92, 50), (70, 72), (50, 78), (30, 72)], 3, True)); circ(50, 50, 13, A, lw); circ(50, 50, 4, C, 0, C)
    elif name == "cloud":
        pts = chaikin([(22, 72), (12, 60), (18, 48), (30, 46), (32, 32), (46, 24), (60, 30), (66, 40), (80, 42), (90, 54), (84, 68), (74, 72)], 3)
        line(pts + [(22, 72)]); line([(40, 84), (44, 92)], A, 4); line([(56, 84), (60, 92)], A, 4)
    elif name == "check":
        circ(50, 50, 38, C, lw, tuple(acc) + (60,)); line([(32, 52), (45, 65), (70, 36)], C, lw * 1.2)
    elif name == "cross":
        line([(50, 14), (50, 86)], C, lw * 1.2); line([(24, 38), (76, 38)], C, lw * 1.2); [circ(x, y, 3, A, 0, A) for x, y in ((50, 6), (50, 94), (14, 38), (86, 38))]
    elif name == "lock":
        rect((20, 44, 80, 88), 8); d.arc(P([(30, 14), (70, 54)])[0] + P([(30, 14), (70, 54)])[1], 180, 360, fill=C, width=int(lw * u)); circ(50, 66, 5, A, 0, A)
    else:
        circ(50, 50, 30)
    return im.resize((S, S), Image.LANCZOS)
