#!/usr/bin/env python3
"""Reel único da Abóbora com espinafre (Ester) — 9:16, ~80 s, com lógica de receita.

Layout: título fixo no topo · janela 16:9 (cena inteira, ela inteira) ou janela alta (panela vista de cima) com câmera que
se move (zoom/pan com easing) · legenda logo abaixo · PAINEL animado (checklist, ilustração da dica, "pronta", frase final)
no lugar do que antes era um recorte sem sentido · trilho de etapas embaixo · cortina (wipe) entre as cenas.
Técnicas do editor do Manoel (checklist/check_pill, toast, wipe, mask_reveal, cards), SEMPRE na identidade da Ester
(Archivo + Source Serif 4, terracota/creme/café/oliva).

Uso (prévia): python3 -I build_abobora_reel.py --src raw.mp4 --trans t7.json --music musica.m4a --out reel.mp4 --tmp tmp --preview
"""
import argparse, json, math, os, subprocess, sys, tempfile
from multiprocessing import Pool
import numpy as np
import cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "efeitos"))
import build_berinjela as BB
import build_abobora as BA
from build_berinjela import (theme, blur_bg, paste_round, cached, caption_sprite, active_caption, crop_to, title_sprite,
                             load_audio, mean_db, sfx, src_iter, grab, SR)
from motion_longo import (FPS, TER, CRE, CAF, BEG, CLA, ease_out, ease_io, ease_back, font, pill_sprite, to_bgra, blit, scaled)
import motion as MO

OLI = (115, 123, 76)        # oliva #737B4C
SPEECH = 1.10               # fala a 1,10x (regra da Ester)
WIPE_D = 0.42

# janelas (coordenadas de 720 de largura)
WIDE = (36, 215, 648, 365)
TALL = (36, 215, 648, 540)
TALL2 = (36, 215, 648, 660)

STEPS = ["Refogar", "Abóbora", "Espinafre", "Talinhos", "Pronto"]

TITLE = "Abóbora com espinafre em *poucos passos*"

# ------------------------------------------------------------------ roteiro (tempos do bruto, em segundos)
# seg: (t0, t1, vel, tipo)  tipo: speech | asmr | mute        cam: (t_saida, zoom, fx, fy)
SCENES = [
    dict(id="hook", theme="A", win=WIDE, step=-1, fade=0.06,
         segs=[(28.0, 34.9, SPEECH, "speech"), (35.7, 44.8, SPEECH, "speech")],
         cam=[(0, 1.0, .30, .45), (14, 1.10, .30, .45)],
         panel=dict(kind="check", title="NA PANELA", items=[("Abóbora", 28.4), ("Espinafre", 29.5), ("Filé de frango", 32.9), ("Pouquíssimo óleo", 36.3)])),
    dict(id="refogo", theme="B", win=WIDE, step=0, fade=0.04,
         segs=[(357.0, 361.4, SPEECH, "speech"), (371.3, 376.9, SPEECH, "speech")],
         cam=[(0, 1.0, .46, .5), (9, 1.13, .46, .5)],
         panel=dict(kind="check", title="PASSO A PASSO", items=[("Cebola e alho refogados", 358.0), ("Abóbora na panela", 360.6), ("1 copo de água", 374.5), ("Deixa cozinhar", 376.3)])),
    dict(id="panela", theme="A", win=TALL2, step=1, fade=0, capres=8,
         segs=[(280.0, 284.0, 1.0, "asmr"), (300.0, 346.0, 11.0, "mute")],
         cam=[(0, 1.05, .5, .5), (8, 1.22, .5, .5)],
         panel=dict(kind="note", text="Abóbora cozinhando na água", t=281.0, leaf=False), badge=True),
    dict(id="espinafre", theme="B", win=TALL, step=2, fade=0,
         segs=[(702.8, 708.3, SPEECH, "speech"), (710.0, 741.0, 8.0, "mute")],
         cam=[(0, 1.05, .5, .5), (9, 1.2, .5, .5)],
         panel=dict(kind="note", text="Só as folhinhas, sem o talo", t=703.0), badge=True),
    dict(id="talinhos", theme="A", win=WIDE, step=3, fade=0.07,
         segs=[(764.1, 781.9, SPEECH, "speech"), (811.4, 825.4, 2.5, "mute")],
         cam=[(0, 1.55, .22, .24), (4.5, 1.7, .42, .55), (10, 1.3, .45, .5), (15.5, 1.0, .5, .5), (16.2, 1.0, .5, .5), (21.8, 1.1, .5, .5)],
         panel=dict(kind="tip", t_guardar=767.0, t_torta=768.9, t_sopa=771.4, t_saco=776.1, t_freezer=778.1, t_ok=811.4), badge=True),
    dict(id="pronta", theme="B", win=WIDE, step=4, fade=0,
         segs=[(1331.4, 1334.8, SPEECH, "speech")],
         cam=[(0, 1.0, .5, .5), (3.1, 1.1, .5, .5)],
         panel=dict(kind="done", t=1333.3)),
    dict(id="final", theme="A", win=WIDE, step=4, fade=0,
         segs=[(1908.0, 1919.5, SPEECH, "speech")], live=(1908.7, 1915.5),
         cam=[(0, 1.0, .5, .5), (10.5, 1.1, .5, .5)],
         panel=dict(kind="end", t_almoco=1908.1, t_beijo=1917.7)),
]
CTA_S = 4.2

_WORDS = []


def sec_frames(sc):
    return [max(2, int(round((t1 - t0) / sp * FPS))) for t0, t1, sp, au in sc["segs"]]


def s2o(sc, ts):
    """tempo do bruto -> tempo da cena (saída)."""
    o = 0.0
    for (t0, t1, sp, au), n in zip(sc["segs"], sec_frames(sc)):
        if t0 - 0.01 <= ts <= t1 + 0.01: return o + (ts - t0) / sp
        o += n / FPS
    return o


def o2s(sc, to):
    """tempo da cena -> (tempo do bruto, índice do trecho, tempo no trecho)."""
    o = 0.0
    for gi, ((t0, t1, sp, au), n) in enumerate(zip(sc["segs"], sec_frames(sc))):
        d = n / FPS
        if to < o + d or gi == len(sc["segs"]) - 1:
            r = min(max(to - o, 0), d); return t0 + r * sp, gi, r
        o += d


def scene_dur(sc): return sum(sec_frames(sc)) / FPS


# ------------------------------------------------------------------ desenho
def S(v, k): return int(round(v * k))


def F(bold, size): return font(bold, int(size))


def serif(size): return BB.sf(int(size))


def cam_at(kf, t):
    if t <= kf[0][0]: return kf[0][1:]
    for (t0, z0, x0, y0), (t1, z1, x1, y1) in zip(kf[:-1], kf[1:]):
        if t < t1:
            e = ease_io((t - t0) / max(t1 - t0, 1e-6))
            return z0 + (z1 - z0) * e, x0 + (x1 - x0) * e, y0 + (y1 - y0) * e
    return kf[-1][1:]


def top_fade(img, bg, frac):
    h = img.shape[0]; n = max(2, int(h * frac))
    a = np.linspace(1, 0, n)[:, None, None] ** 1.3
    img = img.copy().astype(np.float32); col = np.array(bg[::-1], np.float32)
    img[:n] = img[:n] * (1 - a) + col * a
    return img.astype(np.uint8)


def card(d, box, r, th, a=1.0):
    fill = (255, 255, 255, int(125 * a)) if th["bg"] == CRE else (245, 235, 221, int(30 * a))
    d.rounded_rectangle(box, radius=r, fill=fill, outline=th["hd"] + (int(150 * a),), width=2)


def check_mark(d, cx, cy, r, th, p, k, solid=True):
    """círculo terracota com check que se desenha (p 0..1)."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=TER + (255,))
    pts = [(cx - r * .45, cy + r * .02), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .32)]
    seg = [(pts[0], pts[1]), (pts[1], pts[2])]; L = [math.dist(*s) for s in seg]; tot = sum(L); run = p * tot
    for (a, b), l in zip(seg, L):
        if run <= 0: break
        f = min(1.0, run / l); run -= l
        d.line([a, (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)], fill=CRE + (255,), width=max(2, int(r * .24)), joint="curve")


def spaced(d, xy, text, f, fill, sp):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill); x += f.getlength(ch) + sp


def panel_check(ov, box, th, k, t, p, sc):
    x0, y0, x1, y1 = box
    card(ov, box, S(26, k), th)
    d = ov
    spaced(d, (x0 + S(26, k), y0 + S(18, k)), p["title"], F(False, S(20, k)), th["hi"] + (255,), S(3, k))
    ry = y0 + S(58, k)
    for lab, ts in p["items"]:
        ts = s2o(sc, ts)
        e = ease_out((t - ts + 0.08) / 0.32)
        if e <= 0: ry += S(54, k); continue
        dx = int((1 - e) * S(34, k)); cy = ry + S(22, k)
        check_mark(d, x0 + S(52, k) - dx, cy, S(17, k), th, min(1.0, max(0.0, (t - ts - 0.12) / 0.28)), k)
        d.text((x0 + S(84, k) - dx, cy - S(19, k)), lab, font=F(True, S(34, k)), fill=th["tx"] + (int(255 * min(1, e * 1.5)),))
        ry += S(54, k)


def leaf(d, cx, cy, ln, ang, col):
    """folha: duas curvas (lente) + nervura."""
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
    pts = []
    for i in range(21):
        s = i / 20; w = math.sin(math.pi * s) * ln * .32
        pts.append((cx + ux * ln * (s - .5) + px * w, cy + uy * ln * (s - .5) + py * w))
    for i in range(20, -1, -1):
        s = i / 20; w = math.sin(math.pi * s) * ln * .32
        pts.append((cx + ux * ln * (s - .5) - px * w, cy + uy * ln * (s - .5) - py * w))
    d.polygon(pts, fill=col)


def icon_stems(d, cx, cy, s, a=1.0):
    col = OLI + (int(255 * a),)
    for i, (dx, ang) in enumerate(((-.18, -14), (0, 0), (.18, 12))):
        x = cx + dx * s * 1.6
        pts = [(x + math.sin(j / 8 * 2.2 + i) * s * .035 + (j / 8 - .5) * ang * s * .012, cy + s * .42 - j / 8 * s * .84) for j in range(9)]
        d.line(pts, fill=col, width=max(3, int(s * .05)), joint="curve")
        leaf(d, pts[-1][0], pts[-1][1] - s * .05, s * .24, -90 + ang * .6, col)


def icon_bag(d, cx, cy, s, th, a=1.0, stems=True):
    c = th["tx"] + (int(255 * a),)
    x0, y0, x1, y1 = cx - s * .34, cy - s * .42, cx + s * .34, cy + s * .42
    d.rounded_rectangle([x0, y0, x1, y1], radius=s * .08, outline=c, width=max(3, int(s * .045)), fill=(255, 255, 255, int(70 * a)))
    d.line([(x0 + s * .03, y0 + s * .16), (x1 - s * .03, y0 + s * .16)], fill=c, width=max(2, int(s * .03)))
    d.line([(x0 + s * .03, y0 + s * .2), (x1 - s * .03, y0 + s * .2)], fill=c, width=max(2, int(s * .03)))
    if stems:
        for dx, ang in ((-.12, -30), (.02, 10), (.13, -15)):
            leaf(d, cx + dx * s, cy + s * .18, s * .3, ang + 90, OLI + (int(235 * a),))


def icon_snow(d, cx, cy, s, th, a=1.0):
    c = th["hi"] + (int(255 * a),)
    for i in range(3):
        ang = math.radians(i * 60 + 90); ux, uy = math.cos(ang) * s * .42, math.sin(ang) * s * .42
        d.line([(cx - ux, cy - uy), (cx + ux, cy + uy)], fill=c, width=max(3, int(s * .05)))
        for sgn in (-1, 1):
            bx, by = cx + sgn * ux * .62, cy + sgn * uy * .62
            for off in (-30, 30):
                a2 = ang + math.radians(off) + (math.pi if sgn < 0 else 0)
                d.line([(bx, by), (bx + math.cos(a2) * s * .13, by + math.sin(a2) * s * .13)], fill=c, width=max(2, int(s * .035)))


def pill(d, cx, cy, text, f, fill, ink, padx, h, a=1.0):
    w = f.getlength(text) + 2 * padx
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=h / 2, fill=fill[:3] + (int(255 * a),))
    d.text((cx - w / 2 + padx, cy - h * .5 + h * .08), text, font=f, fill=ink[:3] + (int(255 * a),))
    return w


def panel_tip(ov, box, th, k, t, p, sc):
    x0, y0, x1, y1 = box; W = x1 - x0
    card(ov, box, S(26, k), th)
    d = ov
    spaced(d, (x0 + S(26, k), y0 + S(16, k)), "DICA DA ESTER", F(False, S(20, k)), th["hi"] + (255,), S(3, k))
    ts = {n: s2o(sc, p["t_" + n]) for n in ("guardar", "saco", "freezer", "torta", "sopa", "ok")}
    cy = y0 + S(104, k); s = S(132, k)
    xs = [x0 + W * .2, x0 + W * .5, x0 + W * .8]
    labs = ["guardar", "saquinho", "freezer"]
    for i, (key, lab) in enumerate((("guardar", labs[0]), ("saco", labs[1]), ("freezer", labs[2]))):
        if t < ts[key]: continue
        e = ease_back((t - ts[key]) / 0.45)
        if e <= 0: continue
        e = min(e, 1.15); cx = xs[i]
        d.rounded_rectangle([cx - s / 2, cy - s / 2 - S(4, k), cx + s / 2, cy + s / 2 - S(4, k)], radius=S(22, k),
                            fill=(255, 255, 255, int(150 * min(1, e))) if th["bg"] == CRE else (245, 235, 221, int(36 * min(1, e))))
        a = min(1.0, e * 1.3); sz = s * .78 * e
        if i == 0: icon_stems(d, cx, cy - S(4, k), sz, a)
        elif i == 1: icon_bag(d, cx, cy - S(4, k), sz, th, a, stems=True)
        else: icon_snow(d, cx, cy - S(4, k), sz, th, a)
        f = F(True, S(23, k)); wlab = f.getlength(lab)
        d.text((cx - wlab / 2, cy + s / 2 + S(2, k)), lab, font=f, fill=th["tx"] + (int(255 * min(1, e * 1.4)),))
        if i < 2:   # seta até o próximo
            nxt = ts[("saco", "freezer")[i]]
            ea = ease_out((t - nxt + 0.28) / 0.3)
            if ea > 0:
                ax = (xs[i] + xs[i + 1]) / 2
                ln = S(26, k) * ea
                d.line([(ax - ln / 2, cy - S(4, k)), (ax + ln / 2, cy - S(4, k))], fill=th["hi"] + (255,), width=S(4, k))
                if ea > .6: d.polygon([(ax + ln / 2 + S(9, k), cy - S(4, k)), (ax + ln / 2 - S(2, k), cy - S(14, k)), (ax + ln / 2 - S(2, k), cy + S(6, k))], fill=th["hi"] + (255,))
    # ok (talinhos já no saquinho)
    eo = ease_back((t - ts["ok"]) / 0.4) if t >= ts["ok"] else 0
    if eo > 0:
        check_mark(d, xs[1] + s * .34, cy - s * .36, S(20, k) * min(eo, 1.1), th, 1.0, k)
    # usos
    ry = y0 + S(236, k)
    et = ease_out((t - ts["torta"]) / 0.3)
    spaced(d, (x0 + S(26, k), ry - S(20, k)), "USE DEPOIS EM", F(False, S(18, k)), th["tx"] + (200,), S(3, k)) if et > 0 else None
    fb = F(True, S(26, k)); cx0 = x0 + S(26, k)
    for key, lab in (("torta", "torta de frango"), ("sopa", "sopinha")):
        e = ease_out((t - ts[key]) / 0.3)
        if e <= 0: continue
        w = fb.getlength(lab) + S(40, k); h = S(44, k)
        d.rounded_rectangle([cx0, ry + S(2, k), cx0 + w, ry + S(2, k) + h], radius=h // 2, fill=TER + (int(255 * e),))
        d.text((cx0 + S(20, k), ry + S(2, k) + h * .12 + (1 - e) * S(8, k)), lab, font=fb, fill=CRE + (int(255 * e),))
        cx0 += w + S(14, k)


def panel_note(ov, box, th, k, t, p, sc):
    x0, y0, x1, y1 = box
    if t < s2o(sc, p["t"]): return
    e = ease_back((t - s2o(sc, p["t"])) / 0.5)
    if e <= 0: return
    e = min(e, 1.1); cy = (y0 + y1) / 2; h = S(62, k) * e
    f = F(True, S(29, k)); w = f.getlength(p["text"]) + S(110 if p.get("leaf", True) else 70, k)
    cx = (x0 + x1) / 2
    ov.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=h / 2, fill=(255, 255, 255, 150) if th["bg"] == CRE else (245, 235, 221, 40),
                         outline=th["hd"] + (170,), width=2)
    if e > .55:
        if p.get("leaf", True):
            leaf(ov, cx - w / 2 + S(38, k), cy, S(40, k), -35, OLI + (255,))
        ov.text((cx - w / 2 + (S(72, k) if p.get("leaf", True) else S(55, k)), cy - S(18, k)), p["text"], font=f, fill=th["tx"] + (255,))


def panel_done(ov, box, th, k, t, p, sc):
    x0, y0, x1, y1 = box
    card(ov, box, S(26, k), th)
    ts = s2o(sc, p["t"]); cx = x0 + S(150, k); cy = (y0 + y1) / 2
    e = ease_back((t - ts + 0.5) / 0.5) if t >= ts - 0.5 else 0
    if e > 0: check_mark(ov, cx, cy, S(66, k) * min(e, 1.1), th, min(1, max(0, (t - ts + 0.3) / 0.45)), k)
    e2 = ease_out((t - ts + 0.4) / 0.4)
    if e2 > 0:
        ov.text((cx + S(100, k), cy - S(66, k) + (1 - e2) * S(20, k)), "a abóbora já está", font=serif(S(34, k)), fill=th["tx"] + (int(255 * e2),))
        ov.text((cx + S(98, k), cy - S(26, k) + (1 - e2) * S(20, k)), "PRONTA", font=F(True, S(86, k)), fill=th["hi"] + (int(255 * e2),))


def panel_end(ov, box, th, k, t, p, sc):
    x0, y0, x1, y1 = box
    card(ov, box, S(26, k), th)
    cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
    t1, t2 = s2o(sc, p["t_almoco"]), s2o(sc, p["t_beijo"])
    e1 = ease_out((t - t1) / 0.5) * (1 - ease_out((t - t2 + 0.15) / 0.35))
    if e1 > 0:
        f = serif(S(46, k)); lab = "o nosso almoço de hoje"; w = f.getlength(lab)
        ov.text((cx - w / 2, cy - S(30, k) + (1 - e1) * S(16, k)), lab, font=f, fill=th["tx"] + (int(255 * e1),))
    e2 = ease_out((t - t2 + 0.1) / 0.55)
    if e2 > 0:
        f = serif(S(60, k)); lab = "beijo no coração"; w = f.getlength(lab)
        ov.text((cx - w / 2, cy - S(42, k) + (1 - e2) * S(20, k)), lab, font=f, fill=th["hi"] + (int(255 * e2),))
        wl = (w + S(30, k)) * ease_out((t - t2 - 0.1) / 0.5)
        ov.rectangle([cx - wl / 2, cy + S(36, k), cx + wl / 2, cy + S(40, k)], fill=th["hi"] + (255,))


def stepper(ov, k, W, th, cur, t):
    y = S(1058, k); xs = [S(100 + i * 130, k) for i in range(5)]
    ov.line([(xs[0], y), (xs[-1], y)], fill=th["hd"] + (110,), width=S(3, k))
    if cur >= 0:
        ov.line([(xs[0], y), (xs[cur], y)], fill=th["hi"] + (255,), width=S(4, k))
    f = F(False, S(22, k))
    for i, (x, lab) in enumerate(zip(xs, STEPS)):
        r = S(10, k)
        if i < cur: ov.ellipse([x - r, y - r, x + r, y + r], fill=th["hi"] + (255,))
        elif i == cur:
            pulse = 1 + .12 * math.sin(t * 5); r2 = int(r * 1.5 * pulse)
            ov.ellipse([x - r2, y - r2, x + r2, y + r2], fill=th["hi"] + (255,), outline=CRE + (255,), width=S(3, k))
        else: ov.ellipse([x - r, y - r, x + r, y + r], fill=th["bg"] + (255,), outline=th["hd"] + (200,), width=S(3, k))
        w = f.getlength(lab)
        ov.text((x - w / 2, y + S(18, k)), lab, font=f, fill=th["tx"] + ((255,) if i == cur else (170,)))


# ------------------------------------------------------------------ composição de um quadro
def layout(sc, k):
    x, y, w, h = [S(v, k) for v in sc["win"]]
    cap_y = y + h + S(14, k)
    py0 = cap_y + S(sc.get("capres", 110), k); py1 = S(1012, k)
    return (x, y, w, h), cap_y, (x, py0, x + w, py1)


def compose(sc, fr, t, ctx, theme_key=None, caps=None):
    W, H, k = ctx["W"], ctx["H"], ctx["k"]
    th = theme(theme_key or sc["theme"])
    cv = blur_bg(fr, (W, H), th["bg"], 0.82)
    (wx, wy, ww, wh), cap_y, pbox = layout(sc, k)
    z, fx, fy = cam_at(sc["cam"], t)
    img = crop_to(fr, ww, wh, z, fx, fy)
    if sc.get("fade", 0) > 0: img = top_fade(img, th["bg"], sc["fade"])
    paste_round(cv, img, wx, wy, ww, wh, 22 * k, border=max(2, int(5 * k)), border_col=th["hd"], shadow=0.45)
    ts = cached(("st", W, TITLE, theme_key or sc["theme"]), lambda: title_sprite(TITLE, 46 * k, th["tx"], th["hi"], 640 * k))
    blit(cv, ts, (W - ts.shape[1]) / 2, 62 * k)
    lw = int(150 * k * (ease_out((t + ctx.get("t_abs", 0) - 0.1) / 0.5) if t + ctx.get("t_abs", 0) < 0.8 else 1.0))
    if lw > 1:
        ly = int(62 * k + ts.shape[0] - 4 * k)
        cv2.rectangle(cv, (int(W / 2 - lw / 2), ly), (int(W / 2 + lw / 2), ly + max(2, int(3 * k))), th["hi"][::-1], -1)
    # legenda (logo abaixo da janela)
    ch, act, a = active_caption(sc["caps"], t)
    if ch and a > 0:
        words = [w for w, _ in ch["words"]]
        sp_, w_, h_ = cached(("cs", W, tuple(words), act, theme_key or sc["theme"]), lambda: caption_sprite(words, act, 640 * k, 40 * k, th["tx"], th["hi"]))
        e = ease_out((t - ch["t0"]) / 0.24)
        if e < 1.0:
            sg = (1 - e) * 5 * k
            sp_ = cv2.GaussianBlur(sp_, (0, 0), sg) if sg > 0.3 else sp_
            sp_ = scaled(sp_, 0.92 + 0.08 * e)
        blit(cv, sp_, (W - sp_.shape[1]) / 2, cap_y + (h_ - sp_.shape[0]) / 2, a)
    # selos na janela
    _, gi, rt = o2s(sc, t)
    t0_, t1_, sp, au = sc["segs"][gi]
    if sc.get("badge") and au in ("mute", "asmr"):
        txt = f"{sp:g}x ACELERADO" if au == "mute" else "SOM ORIGINAL · 1x"
        s_ = cached(("bd", W, txt), lambda: to_bgra(pill_sprite(txt, 21 * k, CAF, CRE if au == "mute" else CLA)))
        e = ease_back(min(rt, t) / 0.4 + 0.001 if rt < 0.5 else 1.0)
        blit(cv, scaled(s_, max(min(e, 1), 0.05)), wx + ww - s_.shape[1] - 10 * k, wy + wh - s_.shape[0] - 12 * k, 1.0)
    # overlay (painel + trilho)
    ov = Image.new("RGBA", (W, H - S(900, k)), (0, 0, 0, 0)); oy = S(900, k)
    d = ImageDraw.Draw(ov)
    # coordenadas do overlay são relativas a oy: desloca desenhando em tela cheia pequena
    full = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(full)
    p = sc["panel"]; box = pbox
    if box[3] - box[1] > S(140, k):
        if p["kind"] == "check": panel_check(d, box, th, k, t, p, sc)
        elif p["kind"] == "tip": panel_tip(d, box, th, k, t, p, sc)
        elif p["kind"] == "done": panel_done(d, box, th, k, t, p, sc)
        elif p["kind"] == "end": panel_end(d, box, th, k, t, p, sc)
    if p["kind"] == "note": panel_note(d, (box[0], box[1], box[2], box[1] + S(110, k)), th, k, t, p, sc)
    stepper(d, k, W, th, sc["step"], t + ctx.get("t_abs", 0))
    y0 = pbox[1] - S(10, k)
    y0 = min(y0, S(1000, k))
    reg = Image.fromarray(cv[y0:, :, ::-1]).convert("RGBA"); reg.alpha_composite(full.crop((0, y0, W, H)))
    cv[y0:] = np.asarray(reg.convert("RGB"))[..., ::-1]
    return cv


def compose_t(sc, fr, t, ctx):
    """com cortina na entrada da cena (varre do quadro final da cena anterior)."""
    if sc.get("prev_img") is not None and t < WIPE_D:
        a = Image.fromarray(sc["prev_img"][..., ::-1]); b = Image.fromarray(compose(sc, fr, t, ctx)[..., ::-1])
        im = MO.wipe(a, b, t / WIPE_D, angle=-14, soft=6, edge=(185, 110, 80), edge_w=max(4, int(8 * ctx["k"])), kind="io")
        return np.ascontiguousarray(np.asarray(im)[..., ::-1])
    return compose(sc, fr, t, ctx)


def make_caps(sc):
    caps = []; o = 0.0
    for (t0, t1, sp, au), n in zip(sc["segs"], sec_frames(sc)):
        if au == "speech":
            for ch in BA.chunks_for(_WORDS, t0, t1, sp):
                caps.append(dict(t0=ch["t0"] + o, t1=ch["t1"] + o, words=[(w, tt + o) for w, tt in ch["words"]]))
        o += n / FPS
    return caps


# ------------------------------------------------------------------ render
def src_size(k): return (int(1440 * k) // 2 * 2, int(810 * k) // 2 * 2)


def frames_of(sc, src, k):
    """gera os quadros de origem de toda a cena (com congelamento opcional)."""
    live = sc.get("live")
    for (t0, t1, sp, au), n in zip(sc["segs"], sec_frames(sc)):
        live_n = n
        if live and t0 <= live[0] + 1 and live[1] < t1:
            live_n = max(1, min(n, int(round((live[1] - t0) / sp * FPS))))
        last = None
        for fr in src_iter(src, t0, (live_n / FPS) * sp + 0.05, sp, src_size(k), live_n):
            last = fr; yield fr
        for _ in range(n - live_n): yield last


def render_scene(job):
    sc, a = job["sc"], job["args"]
    W, H = (720, 1280) if a["preview"] else (1080, 1920); k = W / 720.0
    ctx = dict(W=W, H=H, k=k, t_abs=sc["t_abs"])
    path = os.path.join(a["tmp"], f"s{sc['i']:02d}.mp4")
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    if sc["kind"] == "cta":
        bg = grab(a["src"], 1912.0, (W, H)); bg2 = bg
        ctx["bg_cta"] = grab(a["src"], 1912.0, (int(540 * k), int(960 * k)))
        for i in range(sc["n"]):
            c = dict(sc, theme=sc["theme"]); frm = BA.cta_short(c, i / FPS, ctx)
            if i / FPS < WIPE_D and sc.get("prev_img") is not None:
                im = MO.wipe(Image.fromarray(sc["prev_img"][..., ::-1]), Image.fromarray(frm[..., ::-1]), i / FPS / WIPE_D, angle=-14, soft=6,
                             edge=(185, 110, 80), edge_w=max(4, int(8 * k)), kind="io")
                frm = np.ascontiguousarray(np.asarray(im)[..., ::-1])
            enc.stdin.write(frm.tobytes())
    else:
        for i, fr in enumerate(frames_of(sc, a["src"], k)):
            enc.stdin.write(compose_t(sc, fr, i / FPS, ctx).tobytes())
    enc.stdin.close(); enc.wait()
    return path


def prev_last_image(prev, a, k_args):
    """último quadro (composto) da cena anterior, para a cortina."""
    W, H = (720, 1280) if a["preview"] else (1080, 1920); k = W / 720.0
    ctx = dict(W=W, H=H, k=k, t_abs=prev["t_abs"])
    if prev["kind"] == "cta": return None
    tl = scene_dur(prev) - 1.0 / FPS
    ts, gi, rt = o2s(prev, tl)
    fr = grab(a["src"], min(ts, prev["segs"][gi][1] - 0.04) if not prev.get("live") else min(ts, prev["live"][1]), src_size(k))
    return compose(prev, fr, tl, ctx)


# ------------------------------------------------------------------ áudio
def build_audio(scenes, a, tmp):
    total = sum(sc["n"] for sc in scenes); N = int(total / FPS * SR) + SR
    voice = np.zeros((N, 2), np.float32); fx = np.zeros((N, 2), np.float32); env = np.zeros(N, np.float32)
    LEV = dict(mute=1.0, speech=0.16, asmr=0.0)

    def put(buf, x, at, g=1.0):
        i = int(at * SR); j = min(i + len(x), len(buf))
        if i < 0 or j <= i: return
        buf[i:j] += x[:j - i] * g
    src = a["src"]; wh, po, di = sfx("whoosh"), sfx("pop"), sfx("ding")
    for sc in scenes:
        t_sc = sc["out0"] / FPS
        if sc["kind"] == "cta":
            env[int(t_sc * SR):int((t_sc + sc["n"] / FPS) * SR)] = 1.0; put(fx, di, t_sc + 0.2, 0.4); put(fx, wh, t_sc - 0.05, 0.3); continue
        put(fx, wh, t_sc - 0.05, 0.30)
        o = 0.0
        for (t0, t1, sp, au), n in zip(sc["segs"], sec_frames(sc)):
            dur = n / FPS; i, j = int((t_sc + o) * SR), min(int((t_sc + o + dur) * SR), N)
            env[i:j] = LEV[au]
            if au in ("speech", "asmr"):
                if au == "asmr":
                    g = float(np.clip(-24.0 - mean_db(src, t0, t1 - t0), 0, 20))
                    af = f"highpass=f=90,afftdn=nr=16:nf=-42,volume={g:.1f}dB,alimiter=limit=0.7:level=0"
                else:
                    af = "highpass=f=80,afftdn=nr=12:nf=-42,dynaudnorm=f=250:g=9:p=0.85:m=10:s=5" + (f",atempo={sp}" if sp != 1.0 else "")
                x = load_audio(src, t0, t1 - t0, af)[: int(dur * SR)]
                e = int(0.012 * SR); x[:e] *= np.linspace(0, 1, e)[:, None]; x[-e:] *= np.linspace(1, 0, e)[:, None]
                put(voice, x, t_sc + o)
            o += dur
        p = sc["panel"]
        if p["kind"] == "check":
            for _, ts in p["items"]: put(fx, po, t_sc + s2o(sc, ts) + 0.03, 0.28)
        elif p["kind"] == "tip":
            for key in ("guardar", "saco", "freezer", "torta", "sopa", "ok"): put(fx, po, t_sc + s2o(sc, p["t_" + key]) + 0.03, 0.28)
        elif p["kind"] == "done": put(fx, di, t_sc + s2o(sc, p["t"]) - 0.2, 0.4)
        elif p["kind"] == "note": put(fx, po, t_sc + s2o(sc, p["t"]) + 0.03, 0.28)
        elif p["kind"] == "end": put(fx, po, t_sc + s2o(sc, p["t_almoco"]) + 0.05, 0.25); put(fx, di, t_sc + s2o(sc, p["t_beijo"]) - 0.05, 0.3)
    m = load_audio(a["music"], 0, 400)
    m *= 10 ** (-20 / 20) / max(float(np.sqrt((m ** 2).mean())), 1e-6)
    xf = int(2.5 * SR); bed = m.copy()
    while len(bed) < N + SR:
        ramp = np.linspace(0, 1, xf)[:, None]
        bed = np.concatenate([bed[:-xf], bed[-xf:] * (1 - ramp) + m[:xf] * ramp, m[xf:]])
    bed = bed[:N]
    ker = np.ones(int(0.5 * SR)) / int(0.5 * SR)
    envs = np.convolve(env, ker, mode="same").astype(np.float32)
    end_t = total / FPS; fo = np.clip((end_t - np.arange(N) / SR) / 2.0, 0, 1).astype(np.float32)
    mus = bed * (envs * fo * 0.22 * 2.0)[:, None]
    mix = (voice * 0.9 + fx + mus)[: int(total / FPS * SR)]
    raw = os.path.join(tmp, "mix.f32"); mix.astype(np.float32).tofile(raw)
    wav = os.path.join(tmp, "mix.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw, wav], check=True)
    lufs = a.get("lufs", -14)
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", wav, "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,alimiter=limit=0.78:level=0")
    fin = os.path.join(tmp, "final.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-af", ln, "-ar", "48000", fin], check=True)
    return fin


# ------------------------------------------------------------------ main
def build_scenes(a):
    global _WORDS
    _WORDS = BA.fix_words(json.load(open(a.trans))["words"])
    scenes, o = [], 0
    for i, sc in enumerate(SCENES):
        sc = dict(sc, kind="scene", i=i); sc["caps"] = make_caps(sc)
        sc["n"] = sum(sec_frames(sc)); sc["out0"] = o; sc["t_abs"] = o / FPS; o += sc["n"]
        scenes.append(sc)
    th = "B" if scenes[-1]["theme"] == "A" else "A"
    scenes.append(dict(kind="cta", i=len(scenes), theme=th, n=int(CTA_S * FPS), out0=o, t_abs=o / FPS, caps=[], chip=None, chip_new=False, p=1.0, p0=1.0,
                       panel=dict(kind="none"), step=-1, segs=[]))
    return scenes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True); ap.add_argument("--trans", required=True); ap.add_argument("--music", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--tmp"); ap.add_argument("--preview", action="store_true")
    ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--plan-only", action="store_true")
    ap.add_argument("--stills", help="cena:t,t,... salva PNGs (ex. 4:1,5,9)"); ap.add_argument("--only", type=int)
    ap.add_argument("--remux", action="store_true")
    a = ap.parse_args()
    scenes = build_scenes(a)
    tot = sum(s["n"] for s in scenes) / FPS
    for s in scenes: print(f"{s['i']:2d} {s.get('id', 'cta'):10s} {s['n'] / FPS:5.1f}s")
    print(f"total {tot:.1f}s")
    if a.plan_only: return
    tmp = a.tmp or tempfile.mkdtemp(prefix="reel_"); os.makedirs(tmp, exist_ok=True)
    args = dict(src=a.src, tmp=tmp, preview=a.preview, music=a.music, lufs=-14)
    W, H = (720, 1280) if a.preview else (1080, 1920); k = W / 720.0
    if a.stills:
        si, ts = a.stills.split(":"); sc = scenes[int(si)]
        ctx = dict(W=W, H=H, k=k, t_abs=sc["t_abs"])
        for t in [float(x) for x in ts.split(",")]:
            if sc["kind"] == "cta":
                ctx["bg_cta"] = grab(a.src, 1912.0, (int(540 * k), int(960 * k))); im = BA.cta_short(sc, t, ctx)
            else:
                tsrc, gi, rt = o2s(sc, t)
                fr = grab(a.src, min(tsrc, sc["segs"][gi][1] - 0.04, sc["live"][1] if sc.get("live") else 1e9), src_size(k)); im = compose(sc, fr, t, ctx)
            cv2.imwrite(os.path.join(tmp, f"still_{si}_{t:g}.png"), im)
        return
    for i, sc in enumerate(scenes):
        sc["prev_img"] = prev_last_image(scenes[i - 1], args, k) if i > 0 else None
    vid = os.path.join(tmp, "video.mp4")
    if not a.remux:
        todo = scenes if a.only is None else [scenes[a.only]]
        with Pool(a.jobs) as pool:
            paths = pool.map(render_scene, [dict(sc=sc, args=args) for sc in todo], chunksize=1)
        if a.only is not None: return
        lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in paths))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    aud = build_audio(scenes, args, tmp)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
                    "-shortest", "-movflags", "+faststart", a.out], check=True)
    print("OK", a.out)


if __name__ == "__main__":
    main()
