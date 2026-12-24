#!/usr/bin/env python3
"""Shorts/Reels da Ester com ELA NARRADORA + animação que conta a história (9:16).

Layout (coords de 720x1280): título fixo no topo · janela 16:9 com a Ester inteira (imagem original, sem recorte de silhueta) ·
legenda Source Serif 4 logo abaixo · PALCO de animação (kinetic type, balões de conversa, ícones de traço, contador, passos,
mãozinha da marca) · barra de progresso fina · cortina (wipe) entre as cenas · fecha com o cartão "O VÍDEO COMPLETO está no
canal da Ester no YouTube" + INSCREVA-SE.  Temas A (creme) e B (café) alternando de cena em cena. Fala a 1,10x.

Uso:  python3 -I narradora.py --short s1 --src bruto.mp4 --trans t8.json --music musica.m4a --out saida.mp4 --tmp tmp [--preview]
      (--plan-only | --stills "cena:t,t")
Os roteiros (cenas, trechos do bruto, beats de animação) ficam em shorts_v8.py.
"""
import argparse, importlib, json, math, os, re, subprocess, sys, tempfile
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
                             load_audio, sfx, src_iter, grab, SR)
from motion_longo import FPS, TER, CRE, CAF, BEG, CLA, ease_out, ease_in, ease_io, ease_back, font, pill_sprite, to_bgra, blit, scaled
import motion as MO
from anim_icons import icon

OLI = (115, 123, 76)
SPEECH = 1.10
WIPE_D = 0.42
CTA_S = 4.2
WIN = (60, 204, 600, 338)          # janela da Ester (16:9)
STAGE = (36, 684, 648, 386)        # palco da animação
CAP_Y = 204 + 338 + 14

JUNK_RE = re.compile(r"^(yeah|mm|uh|okay|oh|see|ne|and|eh|nah|faí|join|hims|the|mice|u|j|і)$", re.I)
NAMEFIX = {"Ster.": "Ester.", "Ster,": "Ester,", "Esther": "Ester", "Esther,": "Ester,", "Esther.": "Ester.", "Esther?": "Ester?", "Carpio": "carpo", "Carpio.": "carpo."}


# ------------------------------------------------------------------ transcrição
def load_words(path):
    raw = json.load(open(path))["words"]
    clean = []
    for i, w in enumerate(raw):
        t = re.sub(r"[^\wÀ-ÿ]", "", w["w"])
        if JUNK_RE.match(t) or re.search(r"[\u0400-\u04FF]", w["w"]):
            continue
        txt = NAMEFIX.get(w["w"], w["w"])
        if t == "1" and i + 1 < len(raw) and re.sub(r"[^\d]", "", raw[i + 1]["w"]) == "10" and i > 0 and raw[i - 1]["w"].startswith("João"):
            txt = "10:10"
        if re.sub(r"[^\d]", "", w["w"]) == "10" and i > 0 and raw[i - 1]["w"].startswith("1") and i > 1 and raw[i - 2]["w"].startswith("João"):
            continue
        clean.append(dict(w=txt, s=w["s"], e=w["e"]))
    return raw, clean


def make_segs(raw, clean, a, b, gap=0.7):
    ws = [w for w in clean if w["s"] >= a - 0.02 and w["e"] <= b + 0.06]
    groups, cur = [], []
    for w in ws:
        if cur and w["s"] - cur[-1]["e"] > gap:
            groups.append(cur); cur = []
        cur.append(w)
    if cur: groups.append(cur)
    segs = []
    for g in groups:
        s0, e0 = g[0]["s"] - 0.12, g[-1]["e"] + 0.24
        ids = {id(x) for x in g}
        for r in raw:
            if r["e"] <= g[0]["s"] + 0.001 and r["e"] + 0.02 > s0 and not any(abs(r["s"] - x["s"]) < 1e-6 for x in g):
                s0 = max(s0, r["e"] + 0.02)
            if r["s"] >= g[-1]["e"] - 0.001 and r["s"] - 0.02 < e0 and not any(abs(r["s"] - x["s"]) < 1e-6 for x in g):
                e0 = min(e0, r["s"] - 0.02)
        segs.append(dict(s=s0, e=e0, words=g))
    return segs


# ------------------------------------------------------------------ cena: tempo
def seg_frames(sc): return [max(2, int(round((g["e"] - g["s"]) / SPEECH * FPS))) for g in sc["segs"]]
def scene_dur(sc): return sum(seg_frames(sc)) / FPS


def s2o(sc, ts):
    o = 0.0
    for g, n in zip(sc["segs"], seg_frames(sc)):
        if ts < g["s"] - 0.05: return o
        if ts <= g["e"] + 0.05: return o + max(0.0, (ts - g["s"]) / SPEECH)
        o += n / FPS
    return max(o - 0.05, 0.0)


def o2s(sc, to):
    o = 0.0
    for gi, (g, n) in enumerate(zip(sc["segs"], seg_frames(sc))):
        d = n / FPS
        if to < o + d or gi == len(sc["segs"]) - 1:
            r = min(max(to - o, 0), d); return g["s"] + r * SPEECH, gi, r, d
        o += d


# ------------------------------------------------------------------ sprites e primitivas
def S(v, k): return int(round(v * k))


def tsp(text, size, col, kind="serif"):
    def mk():
        f = BB.sf(int(size)) if kind == "serif" else font(kind == "bold", int(size))
        l, t, r, b = f.getbbox(text); pad = int(size * 0.35)
        im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), tuple(col) + (0,))
        ImageDraw.Draw(im).text((pad - l, pad - t), text, font=f, fill=tuple(col) + (255,))
        return to_bgra(im)
    return cached(("tsp", text, int(size), tuple(col), kind), mk)


def ics(name, size, th):
    col, acc = (TER, OLI) if th["bg"] == CRE else (CLA, BEG)
    return cached(("ic", name, int(size), col), lambda: to_bgra(icon(name, int(size), col, acc)))


def put(reg, sp, cx, cy, a=1.0, sc=1.0, blur=0.0):
    if sp is None or a <= 0.01: return
    if abs(sc - 1) > 0.004: sp = scaled(sp, max(sc, 0.02))
    if blur > 0.4: sp = cv2.GaussianBlur(sp, (0, 0), blur)
    blit(reg, sp, cx - sp.shape[1] / 2, cy - sp.shape[0] / 2, min(a, 1.0))


def alpha_rect(reg, x0, y0, x1, y1, col, a):
    H, W = reg.shape[:2]; x0, y0, x1, y1 = max(int(x0), 0), max(int(y0), 0), min(int(x1), W), min(int(y1), H)
    if x1 <= x0 or y1 <= y0: return
    roi = reg[y0:y1, x0:x1].astype(np.float32); reg[y0:y1, x0:x1] = (roi * (1 - a) + np.array(col[::-1], np.float32) * a).astype(np.uint8)


def disc(reg, cx, cy, r, col, a):
    if a <= 0.01 or r < 1: return
    ov = reg.copy(); cv2.circle(ov, (int(cx), int(cy)), int(r), col[::-1], -1, cv2.LINE_AA)
    cv2.addWeighted(ov, a, reg, 1 - a, 0, reg)


def exit_fade(tl, bt):
    if bt.get("last"): return 1.0
    return 1 - ease_in((tl - (bt["o1"] - 0.24)) / 0.24)


def wrap(text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if f.getlength(t) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    if cur: lines.append(cur)
    return lines


# ------------------------------------------------------------------ beats do palco
def decor(reg, k, th, tl, seed):
    rng = np.random.RandomState(seed); H, W = reg.shape[:2]
    col = OLI if th["bg"] == CRE else BEG
    ov = reg.copy()
    for i in range(9):
        x, y0, r, sp, ph = rng.rand() * W, rng.rand() * H, (3 + rng.rand() * 6) * k, 6 + rng.rand() * 10, rng.rand() * 6
        y = (y0 - tl * sp * k) % (H + 20 * k) - 10 * k
        cv2.circle(ov, (int(x + math.sin(tl * 0.8 + ph) * 10 * k), int(y)), int(r), (TER if i % 3 == 0 else col)[::-1], -1, cv2.LINE_AA)
    cv2.addWeighted(ov, 0.20, reg, 0.80, 0, reg)


def b_kin(reg, k, th, tl, bt):
    H_, W_ = reg.shape[:2]; lines = bt["lines"]
    hs = [ln["sz"] * k * 1.16 for ln in lines]; y = (H_ - sum(hs)) / 2 + bt.get("dy", 0) * k
    xa = exit_fade(tl, bt)
    for ln, h in zip(lines, hs):
        cy = y + h / 2; y += h
        e = ease_out((tl + bt.get("shift", 0) - ln["o"]) / 0.45)
        col = th["hi"] if ln.get("hi") else th["tx"]
        sp = tsp(ln["t"], ln["sz"] * k, col, ln.get("st", "serif"))
        fit = min(1.0, (W_ - 26 * k) / sp.shape[1])
        put(reg, sp, W_ / 2, cy + (1 - e) * 24 * k, e * xa, (0.93 + 0.07 * e) * fit, (1 - e) * 7 * k)


def b_icons(reg, k, th, tl, bt):
    H_, W_ = reg.shape[:2]; items = bt["items"]; n = len(items); xa = exit_fade(tl, bt)
    head = bt.get("head")
    cy = H_ * (0.50 if head else 0.44)
    isz = min(130 * k, (W_ - 40 * k) / n - 40 * k)
    if head:
        e = ease_out((tl + bt.get("shift", 0) - bt["o0"]) / 0.45)
        put(reg, tsp(head, 40 * k, th["tx"], "serif"), W_ / 2, 0.14 * H_ + (1 - e) * 16 * k, e * xa, 1.0, (1 - e) * 5 * k)
    xs = [W_ * (i + 0.5) / n for i in range(n)]
    for i, it in enumerate(items):
        t0 = tl + bt.get("shift", 0) - it["o"]
        e = ease_back(t0 / 0.55) if t0 > 0 else 0.0
        if e <= 0: continue
        disc(reg, xs[i], cy, isz * 0.62 * min(e, 1), th["hi"], 0.15 * xa)
        put(reg, ics(it["ic"], isz, th), xs[i], cy, min(1, e * 2) * xa, max(e, 0.05))
        la = ease_out((t0 - 0.15) / 0.4)
        put(reg, tsp(it["lab"], 31 * k, th["tx"], "bold"), xs[i], cy + isz * 0.82 + (1 - la) * 12 * k, la * xa)
        if bt.get("arrows") and i > 0:
            x0, x1 = xs[i - 1] + isz * 0.55, xs[i] - isz * 0.55; p = ease_io(t0 / 0.5)
            for j in range(6):
                if j / 6 < p: cv2.circle(reg, (int(x0 + (x1 - x0) * j / 5), int(cy)), max(2, int(4 * k)), (OLI if th["bg"] == CRE else BEG)[::-1], -1, cv2.LINE_AA)


def b_number(reg, k, th, tl, bt):
    H_, W_ = reg.shape[:2]; xa = exit_fade(tl, bt)
    t0 = tl + bt.get("shift", 0) - bt["o"]
    if t0 < 0: return
    e = ease_out(t0 / 1.2)
    v = int(round(bt["value"] * e))
    cx, cy = W_ / 2, H_ * 0.45
    R = 0.34 * H_
    cv2.ellipse(reg, (int(cx), int(cy)), (int(R), int(R)), -90, 0, 360, (th["hd"] if th["bg"] == CRE else BEG)[::-1], max(2, int(3 * k)), cv2.LINE_AA)
    cv2.ellipse(reg, (int(cx), int(cy)), (int(R), int(R)), -90, 0, 360 * e * bt.get("ring", 1.0), (OLI if th["bg"] == CRE else CLA)[::-1], max(4, int(11 * k)), cv2.LINE_AA)
    put(reg, tsp(str(v), 170 * k, th["hi"], "serif"), cx, cy - 12 * k, ease_out(t0 / 0.25) * xa)
    put(reg, tsp(bt.get("suffix", ""), 44 * k, th["tx"], "bold"), cx, cy + 0.17 * H_ + 10 * k, ease_out((t0 - 0.2) / 0.4) * xa)
    if bt.get("label"):
        put(reg, tsp(bt["label"], 40 * k, th["tx"], "serif"), cx, H_ * 0.92, ease_out((t0 - 0.7) / 0.5) * xa)


def b_bubble(reg, k, th, tl, bt):
    H_, W_ = reg.shape[:2]; msgs = bt["msgs"]; xa = exit_fade(tl, bt)
    sz = bt.get("sz", 35) * k; f = BB.sf(int(sz)); maxw = W_ * 0.66
    lay, tot = [], 0
    for m in msgs:
        ls = wrap(m["text"], f, maxw - 40 * k); bh = len(ls) * sz * 1.28 + 36 * k
        bw = max(f.getlength(x) for x in ls) + 40 * k
        lay.append((ls, bw, bh)); tot += bh + 34 * k + 20 * k
    y = max(10 * k, (H_ - tot) / 2)
    ring = th["hd"] if th["bg"] == CRE else BEG
    for m, (ls, bw, bh) in zip(msgs, lay):
        t0 = tl + bt.get("shift", 0) - m["o"]; top = y + 34 * k; y += bh + 34 * k + 20 * k
        if t0 < 0: continue
        e = ease_back(t0 / 0.42); left = m.get("side", "L") == "L"
        av = 78 * k; ax = 16 * k + av / 2 if left else W_ - 16 * k - av / 2; ay = top + av / 2 - 4 * k
        # avatar
        disc(reg, ax, ay, av / 2 * min(e, 1.05), TER if th["bg"] == CRE else CLA, min(1, e * 2) * xa)
        put(reg, tsp(m["who"][0].upper(), 40 * k, CRE if th["bg"] == CRE else CAF, "bold"), ax, ay - 1 * k, min(1, e * 2) * xa, max(e, 0.05))
        put(reg, tsp(m["who"], 24 * k, th["tx"], "bold"), ax if left else ax, top - 22 * k, min(1, e * 2) * xa)
        # balão
        bx0 = (ax + av / 2 + 14 * k) if left else (ax - av / 2 - 14 * k - bw)
        fill = (255, 252, 247) if th["bg"] == CRE else (0x7A, 0x56, 0x47)
        a_ = min(1, e * 1.6) * xa
        sx = bx0 + bw / 2; sy = top + bh / 2
        sc_ = 0.82 + 0.18 * min(e, 1.1)
        w2, h2 = bw * sc_, bh * sc_
        ov = reg.copy()
        cv2.rectangle(ov, (int(sx - w2 / 2 + 14 * k), int(sy - h2 / 2)), (int(sx + w2 / 2 - 14 * k), int(sy + h2 / 2)), fill[::-1], -1)
        cv2.rectangle(ov, (int(sx - w2 / 2), int(sy - h2 / 2 + 14 * k)), (int(sx + w2 / 2), int(sy + h2 / 2 - 14 * k)), fill[::-1], -1)
        for qx, qy in ((sx - w2 / 2 + 14 * k, sy - h2 / 2 + 14 * k), (sx + w2 / 2 - 14 * k, sy - h2 / 2 + 14 * k), (sx - w2 / 2 + 14 * k, sy + h2 / 2 - 14 * k), (sx + w2 / 2 - 14 * k, sy + h2 / 2 - 14 * k)):
            cv2.circle(ov, (int(qx), int(qy)), int(14 * k), fill[::-1], -1, cv2.LINE_AA)
        tx_ = bx0 - 8 * k if left else bx0 + bw + 8 * k
        tri = np.array([[tx_ + (14 * k if left else -14 * k), top + 22 * k], [tx_ + (14 * k if left else -14 * k), top + 44 * k], [tx_, top + 34 * k]], np.int32)
        cv2.fillConvexPoly(ov, tri, fill[::-1], cv2.LINE_AA)
        cv2.addWeighted(ov, a_, reg, 1 - a_, 0, reg)
        # texto digitado
        nchar = len(m["text"]); dur = min(1.7, max(0.5, nchar * 0.03)); vis = int(nchar * min(1.0, max(0.0, (t0 - 0.12) / dur)))
        if vis > 0:
            shown, ytxt = 0, sy - (len(ls) * sz * 1.28) / 2
            col = CAF if th["bg"] == CRE else CRE
            for li, ln in enumerate(ls):
                part = ln[:max(0, vis - shown)]; shown += len(ln) + 1
                if part:
                    sp = tsp(part, sz, col, "serif"); put(reg, sp, bx0 + 20 * k + sp.shape[1] / 2 - 0.35 * sz * 0.0, ytxt + li * sz * 1.28 + sz * 0.64, xa, 1.0)


def b_hand(reg, k, th, tl, bt):
    H_, W_ = reg.shape[:2]; xa = exit_fade(tl, bt)
    t0 = tl + bt.get("shift", 0) - bt["o"]
    if t0 < 0: return
    e = ease_back(t0 / 0.6)
    cx, cy = W_ / 2, H_ * 0.35
    disc(reg, cx, cy, 0.27 * H_ * min(e, 1), CRE if th["bg"] == CAF else (255, 247, 238), 0.92 * xa)
    pulse = 1 + 0.035 * math.sin(t0 * 5.0)
    ang = 9 * math.sin(max(t0 - 0.4, 0) * 7.0) * max(0, 1 - max(t0 - 0.4, 0) / 2.4)
    hs = cached(("hand", int(0.40 * H_)), lambda: to_bgra(icon("mao", int(0.40 * H_), TER, OLI)))
    h_, w_ = hs.shape[:2]; pad = int(0.2 * max(h_, w_))
    hs2 = cv2.copyMakeBorder(hs, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    M = cv2.getRotationMatrix2D((pad + w_ * 0.2, pad + h_ * 0.9), ang, max(e, 0.05) * pulse)
    hr = cv2.warpAffine(hs2, M, (w_ + 2 * pad, h_ + 2 * pad), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    blit(reg, hr, cx - hr.shape[1] / 2, cy - hr.shape[0] / 2 + 6 * k, min(1, e * 2) * xa)
    for i, ln in enumerate(bt.get("lines", ["Uma mão.", "Muitas possibilidades."])):
        a = ease_out((t0 - 0.6 - 0.45 * i) / 0.4)
        sp_ = tsp(ln, 46 * k, th["hi"] if i else th["tx"], "serif")
        put(reg, sp_, cx, H_ * (0.77 + 0.12 * i) + (1 - a) * 14 * k, a * xa, min(1.0, (W_ - 24 * k) / sp_.shape[1]), (1 - a) * 5 * k)


def b_steps(reg, k, th, tl, bt):
    H_, W_ = reg.shape[:2]; items = bt["items"]; n = len(items); xa = exit_fade(tl, bt)
    rh = min(112 * k, (H_ - 30 * k) / n); y0 = (H_ - rh * n) / 2
    cx = 70 * k
    col_line = th["hd"] if th["bg"] == CRE else BEG
    last_e = 0
    for i, it in enumerate(items):
        t0 = tl + bt.get("shift", 0) - it["o"]
        cy = y0 + rh * (i + 0.5)
        if i > 0 and t0 > -0.35:
            p = ease_io((t0 + 0.35) / 0.35); cv2.line(reg, (int(cx), int(cy - rh)), (int(cx), int(cy - rh + rh * p)), col_line[::-1], max(2, int(4 * k)), cv2.LINE_AA)
        if t0 < 0: continue
        e = ease_back(t0 / 0.5)
        disc(reg, cx, cy, 33 * k * min(e, 1.05), th["hi"], min(1, e * 2) * xa)
        put(reg, tsp(str(i + 1), 40 * k, CRE if th["bg"] == CRE else CAF, "bold"), cx, cy - 1 * k, min(1, e * 2) * xa, max(e, 0.05))
        a = ease_out((t0 - 0.1) / 0.4)
        sp = tsp(it["t"], 44 * k, th["tx"], "bold"); fit = min(1.0, (W_ - cx - 70 * k) / sp.shape[1])
        put(reg, sp, cx + 56 * k + sp.shape[1] * fit / 2, cy + (1 - a) * 8 * k, a * xa, fit)
        if it.get("ic"):
            put(reg, ics(it["ic"], 56 * k, th), W_ - 54 * k, cy, a * xa, max(e, 0.05))


def rrect(reg, cx, cy, w, h, r, fill, a):
    ov = reg.copy(); x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    cv2.rectangle(ov, (int(x0 + r), int(y0)), (int(x1 - r), int(y1)), fill[::-1], -1)
    cv2.rectangle(ov, (int(x0), int(y0 + r)), (int(x1), int(y1 - r)), fill[::-1], -1)
    for qx, qy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        cv2.circle(ov, (int(qx), int(qy)), int(r), fill[::-1], -1, cv2.LINE_AA)
    cv2.addWeighted(ov, a, reg, 1 - a, 0, reg)


def b_word(reg, k, th, tl, bt):
    """UM ícone/desenho (ou até 3 com sinal entre eles) + UMA palavra de destaque. Nada de frase repetindo a fala."""
    H_, W_ = reg.shape[:2]; xa = exit_fade(tl, bt)
    t0 = tl + bt.get("shift", 0) - bt["o"]
    if t0 < 0: return
    ics_ = bt["ic"] if isinstance(bt["ic"], list) else [bt["ic"]]
    n = len(ics_); isz = (150 if n == 1 else 112) * k
    cy = H_ * 0.40; e = ease_back(t0 / 0.55)
    join = bt.get("join", "+")
    xs = [W_ / 2 + (i - (n - 1) / 2) * (isz + 46 * k) for i in range(n)]
    disc(reg, W_ / 2, cy, (isz * 0.78 + (n - 1) * (isz + 46 * k) * 0.5) * min(e, 1) if n == 1 else 0, th["hi"], 0.14 * xa)
    for i, nm in enumerate(ics_):
        ei = ease_back((t0 - 0.12 * i) / 0.55)
        if n > 1: disc(reg, xs[i], cy, isz * 0.66 * min(ei, 1), th["hi"], 0.14 * xa)
        put(reg, ics(nm, isz, th), xs[i], cy + (1 - min(ei, 1)) * 18 * k, min(1, ei * 2) * xa, max(ei, 0.05) * (1 + 0.025 * math.sin(t0 * 4)))
        if i > 0:
            put(reg, tsp(join, 52 * k, th["hi"], "bold"), (xs[i] + xs[i - 1]) / 2, cy, min(1, ei * 2) * xa)
    # confete leve no pop
    pr = ease_out(t0 / 0.9)
    for j in range(10):
        ang = j * math.tau / 10 + 0.4; rr = (isz * 0.75 + 70 * k * pr)
        disc(reg, W_ / 2 + math.cos(ang) * rr * 1.25, cy + math.sin(ang) * rr * 0.82, (5 - 3 * pr) * k, TER if j % 2 else (OLI if th["bg"] == CRE else BEG), 0.8 * (1 - pr) * xa)
    wa = ease_out((t0 - 0.2) / 0.4)
    sp_ = tsp(bt["word"], bt.get("sz", 66) * k, th["hi"], "serif"); fit = min(1.0, (W_ - 30 * k) / sp_.shape[1])
    put(reg, sp_, W_ / 2, H_ * 0.80 + (1 - wa) * 16 * k, wa * xa, fit, (1 - wa) * 6 * k)
    if bt.get("sub"):
        put(reg, tsp(bt["sub"], 30 * k, th["tx"], "bold"), W_ / 2, H_ * 0.92, ease_out((t0 - 0.5) / 0.4) * xa)


def b_talk(reg, k, th, tl, bt):
    """Personagem fala: avatar + balão com ÍCONE (e até 2 palavras), sem transcrever a fala."""
    H_, W_ = reg.shape[:2]; msgs = bt["msgs"]; xa = exit_fade(tl, bt)
    n = len(msgs); rh = min(150 * k, (H_ - 20 * k) / n); y0 = (H_ - rh * n) / 2
    for i, m in enumerate(msgs):
        t0 = tl + bt.get("shift", 0) - m["o"]
        if t0 < 0: continue
        e = ease_back(t0 / 0.45); left = m.get("side", "L") == "L"; cy = y0 + rh * (i + 0.5)
        av = 80 * k; ax = 20 * k + av / 2 if left else W_ - 20 * k - av / 2
        disc(reg, ax, cy, av / 2 * min(e, 1.05), TER if th["bg"] == CRE else CLA, min(1, e * 2) * xa)
        put(reg, tsp(m["who"][0].upper(), 42 * k, CRE if th["bg"] == CRE else CAF, "bold"), ax, cy - 1 * k, min(1, e * 2) * xa, max(e, 0.05))
        put(reg, tsp(m["who"], 22 * k, th["tx"], "bold"), ax, cy + av / 2 + 16 * k, min(1, e * 2) * xa)
        isz = 84 * k; lab = m.get("lab")
        lw = tsp(lab, 40 * k, th["tx"], "serif").shape[1] if lab else 0
        bw = isz + (lw * 0.85 if lab else 0) + 56 * k; bh = max(isz + 40 * k, 100 * k)
        bw = min(bw, W_ - av - 70 * k)
        bx = (ax + av / 2 + 18 * k + bw / 2) if left else (ax - av / 2 - 18 * k - bw / 2)
        fill = (255, 252, 247) if th["bg"] == CRE else (0x7A, 0x56, 0x47)
        sc_ = 0.8 + 0.2 * min(e, 1.1)
        rrect(reg, bx, cy, bw * sc_, bh * sc_, 26 * k, fill, min(1, e * 1.6) * xa)
        tx_ = bx - bw / 2 if left else bx + bw / 2; d = 1 if left else -1
        tri = np.array([[tx_ + d * 8 * k, cy - 14 * k], [tx_ + d * 8 * k, cy + 14 * k], [tx_ - d * 12 * k, cy]], np.int32)
        ov = reg.copy(); cv2.fillConvexPoly(ov, tri, fill[::-1], cv2.LINE_AA); cv2.addWeighted(ov, min(1, e * 1.6) * xa, reg, 1 - min(1, e * 1.6) * xa, 0, reg)
        ix = bx - bw / 2 + 28 * k + isz / 2 if lab else bx
        put(reg, ics(m["ic"], isz, th), ix, cy, min(1, e * 2) * xa, max(e, 0.05))
        if lab:
            la = ease_out((t0 - 0.2) / 0.35); sp_ = tsp(lab, 40 * k, CAF if th["bg"] == CRE else CRE, "serif")
            fit = min(0.85, (bw - isz - 70 * k) / sp_.shape[1])
            put(reg, sp_, ix + isz / 2 + 14 * k + sp_.shape[1] * fit / 2, cy + (1 - la) * 8 * k, la * xa, fit)


BEATS = dict(kin=b_kin, icons=b_icons, number=b_number, bubble=b_bubble, hand=b_hand, steps=b_steps, word=b_word, talk=b_talk)


# ------------------------------------------------------------------ composição
def cam_for(sc, gi, r, d):
    z = (1.30, 1.40, 1.34)[(gi + sc["i"]) % 3] + 0.05 * (r / max(d, 0.1))
    return z, 0.42, 0.50


def make_caps(sc):
    caps, o = [], 0.0
    for g, n in zip(sc["segs"], seg_frames(sc)):
        for ch in BA.chunks_for(sc["_clean"], g["s"], g["e"], SPEECH):
            caps.append(dict(t0=ch["t0"] + o, t1=ch["t1"] + o, words=[(w, tt + o) for w, tt in ch["words"]]))
        o += n / FPS
    return caps


def compose(sc, fr, tl, ctx):
    W, H, k = ctx["W"], ctx["H"], ctx["k"]
    th = theme(sc["theme"]); tkey = sc["theme"]
    cv = blur_bg(fr, (W, H), th["bg"], 0.82)
    ts = cached(("ti", W, ctx["title"], tkey), lambda: title_sprite(ctx["title"], 46 * k, th["tx"], th["hi"], 640 * k))
    blit(cv, ts, (W - ts.shape[1]) / 2, 56 * k)
    ly = int(56 * k + ts.shape[0] - 4 * k); lw = int(150 * k)
    cv2.rectangle(cv, (int(W / 2 - lw / 2), ly), (int(W / 2 + lw / 2), ly + max(2, int(3 * k))), th["hi"][::-1], -1)
    # janela da Ester (imagem original, só reenquadramento)
    wx, wy, ww, wh = [S(v, k) for v in WIN]
    _, gi, r, d = o2s(sc, tl)
    z, fx, fy = cam_for(sc, gi, r, d)
    paste_round(cv, crop_to(fr, ww, wh, z, fx, fy), wx, wy, ww, wh, 22 * k, border=max(2, int(5 * k)), border_col=th["hd"], shadow=0.45)
    pl = cached(("pill", W), lambda: to_bgra(pill_sprite("ESTER NUNES", 20 * k, TER, CRE)))
    blit(cv, pl, wx + 10 * k, wy + wh - pl.shape[0] * 0.62, 1.0)
    # mãozinha da marca (adesivo no canto da janela, acena de tempos em tempos)
    ta = tl + ctx["t_abs"]; ph = ta % 7.0
    ang = 12 * math.sin(ph * 14) * max(0.0, 1 - ph / 1.2) if ph < 1.2 else 0.0
    bs = S(86, k)
    sticker = cached(("stk", W), lambda: to_bgra(icon("mao", int(bs * 0.74), TER, OLI)))
    pad = int(bs * 0.3); stk = cv2.copyMakeBorder(sticker, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    M = cv2.getRotationMatrix2D((stk.shape[1] * 0.3, stk.shape[0] * 0.75), ang, 1.0)
    stk = cv2.warpAffine(stk, M, (stk.shape[1], stk.shape[0]), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    scx, scy = wx + ww - S(30, k), wy + S(30, k)
    disc(cv, scx, scy, bs * 0.55, (255, 248, 240) if th["bg"] == CRE else CRE, 0.97)
    cv2.circle(cv, (int(scx), int(scy)), int(bs * 0.55), th["hd"][::-1], max(2, int(3 * k)), cv2.LINE_AA)
    blit(cv, stk, scx - stk.shape[1] / 2, scy - stk.shape[0] / 2 + 2 * k, 1.0)
    # legenda
    ch, act, a = active_caption(sc["caps"], tl)
    if ch and a > 0:
        words = [w for w, _ in ch["words"]]
        sp_, w_, h_ = cached(("cs", W, tuple(words), act, tkey), lambda: caption_sprite(words, act, 640 * k, 40 * k, th["tx"], th["hi"]))
        e = ease_out((tl - ch["t0"]) / 0.24)
        if e < 1.0:
            sg = (1 - e) * 5 * k
            sp_ = cv2.GaussianBlur(sp_, (0, 0), sg) if sg > 0.3 else sp_
            sp_ = scaled(sp_, 0.92 + 0.08 * e)
        blit(cv, sp_, (W - sp_.shape[1]) / 2, S(CAP_Y, k) + (h_ - sp_.shape[0]) / 2, a)
    # palco
    sx, sy, sw, sh = [S(v, k) for v in STAGE]
    reg = cv[sy:sy + sh, sx:sx + sw].copy()
    cardc = np.array((255, 251, 245) if th["bg"] == CRE else (0x6A, 0x49, 0x3C), np.float32)
    reg = (reg.astype(np.float32) * (0.38 if th["bg"] == CRE else 0.45) + cardc[::-1] * (0.62 if th["bg"] == CRE else 0.55)).astype(np.uint8)
    decor(reg, k, th, ta, sc["i"] * 7 + 3)
    for bt in sc["beats"]:
        if bt["o0"] <= tl + bt.get("shift", 0) + 0.05 and (tl < bt["o1"] + 0.02 or bt.get("last")):
            BEATS[bt["kind"]](reg, k, th, tl, bt)
    paste_round(cv, reg, sx, sy, sw, sh, 26 * k, border=max(2, int(3 * k)), border_col=th["hd"], shadow=0.30)
    # progresso (retenção)
    by = S(1086, k); bw = S(648, k); bx = S(36, k)
    cv2.rectangle(cv, (bx, by), (bx + bw, by + max(3, int(5 * k))), th["hd"][::-1] if False else (th["tx"][::-1]), -1)
    ov = cv.copy(); cv2.rectangle(ov, (bx, by), (bx + bw, by + max(3, int(5 * k))), th["bg"][::-1], -1); cv2.addWeighted(ov, 0.78, cv, 0.22, 0, cv)
    pr = min(1.0, ta / ctx["total"])
    cv2.rectangle(cv, (bx, by), (bx + int(bw * pr), by + max(3, int(5 * k))), th["hi"][::-1], -1)
    if sc.get("fade_in") and tl < 0.18:
        a_ = 1 - tl / 0.18; cv = (cv.astype(np.float32) * (1 - a_) + np.array(th["bg"][::-1], np.float32) * a_).astype(np.uint8)
    return cv


def compose_t(sc, fr, tl, ctx):
    if sc.get("prev_img") is not None and tl < WIPE_D:
        a = Image.fromarray(sc["prev_img"][..., ::-1]); b = Image.fromarray(compose(sc, fr, tl, ctx)[..., ::-1])
        im = MO.wipe(a, b, tl / WIPE_D, angle=-14, soft=6, edge=(185, 110, 80), edge_w=max(4, int(8 * ctx["k"])), kind="io")
        return np.ascontiguousarray(np.asarray(im)[..., ::-1])
    return compose(sc, fr, tl, ctx)


# ------------------------------------------------------------------ render
def src_size(k):
    w = min(1920, int(1440 * k)) // 2 * 2; return w, (w * 9 // 16) // 2 * 2


def frames_of(sc, src, k):
    for g, n in zip(sc["segs"], seg_frames(sc)):
        for fr in src_iter(src, g["s"], (n / FPS) * SPEECH + 0.05, SPEECH, src_size(k), n):
            yield fr


def render_scene(job):
    sc, a = job["sc"], job["args"]
    W, H = (720, 1280) if a["preview"] else (1080, 1920); k = W / 720.0
    ctx = dict(W=W, H=H, k=k, t_abs=sc["t_abs"], total=a["total"], title=a["title"])
    path = os.path.join(a["tmp"], f"s{sc['i']:02d}.mp4")
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    if sc["kind"] == "cta":
        ctx["bg_cta"] = grab(a["src"], a["cta_t"], (int(540 * k), int(960 * k)))
        for i in range(sc["n"]):
            frm = BA.cta_short(dict(sc), i / FPS, ctx)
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


def prev_last_image(prev, a):
    W, H = (720, 1280) if a["preview"] else (1080, 1920); k = W / 720.0
    if prev["kind"] == "cta": return None
    ctx = dict(W=W, H=H, k=k, t_abs=prev["t_abs"], total=a["total"], title=a["title"])
    tl = scene_dur(prev) - 1.0 / FPS
    ts, gi, r, d = o2s(prev, tl)
    fr = grab(a["src"], min(ts, prev["segs"][gi]["e"] - 0.04), src_size(k))
    return compose(prev, fr, tl, ctx)


# ------------------------------------------------------------------ áudio
VEQ = ("adeclip,highpass=f=90,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=0.9:g=4,equalizer=f=5200:t=q:w=0.9:g=3,"
       "aexciter=level_in=1:level_out=1:amount=1.6:drive=8:blend=0:freq=5500:ceil=10000,afftdn=nr=8:nf=-45,"
       "dynaudnorm=f=250:g=9:p=0.85:m=10:s=5")


def build_audio(scenes, a, tmp):
    total = sum(sc["n"] for sc in scenes); N = int(total / FPS * SR) + SR
    voice = np.zeros((N, 2), np.float32); fx = np.zeros((N, 2), np.float32); env = np.zeros(N, np.float32)

    def put_(buf, x, at, g=1.0):
        i = int(at * SR); j = min(i + len(x), len(buf))
        if i < 0 or j <= i: return
        buf[i:j] += x[:j - i] * g
    wh, po, di = sfx("whoosh"), sfx("pop"), sfx("ding")
    for sc in scenes:
        t_sc = sc["out0"] / FPS
        if sc["kind"] == "cta":
            env[int(t_sc * SR):int((t_sc + sc["n"] / FPS) * SR)] = 1.0; put_(fx, di, t_sc + 0.2, 0.4); put_(fx, wh, t_sc - 0.05, 0.3); continue
        put_(fx, wh, t_sc - 0.05, 0.30)
        o = 0.0
        for g, n in zip(sc["segs"], seg_frames(sc)):
            dur = n / FPS; i, j = int((t_sc + o) * SR), min(int((t_sc + o + dur) * SR), N)
            env[i:j] = 0.16
            x = load_audio(a["src"], g["s"], g["e"] - g["s"], VEQ + f",atempo={SPEECH}")[: int(dur * SR)]
            e = int(0.012 * SR)
            if len(x) > 2 * e: x[:e] *= np.linspace(0, 1, e)[:, None]; x[-e:] *= np.linspace(1, 0, e)[:, None]
            put_(voice, x, t_sc + o); o += dur
        for bt in sc["beats"]:
            for ot in bt.get("pops", []): put_(fx, po, t_sc + ot + 0.03, 0.26)
        for ot in sc.get("dings", []): put_(fx, di, t_sc + ot, 0.35)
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


# ------------------------------------------------------------------ plano
def build_scenes(spec, raw, clean):
    scenes, o = [], 0
    for i, sd in enumerate(spec["scenes"]):
        sc = dict(sd, kind="scene", i=i, _clean=clean)
        sc["segs"] = []
        for a, b in sd["ranges"]: sc["segs"] += make_segs(raw, clean, a, b)
        sc["n"] = sum(seg_frames(sc)); sc["out0"] = o; sc["t_abs"] = o / FPS; o += sc["n"]
        sc["caps"] = make_caps(sc)
        D = sc["n"] / FPS
        sc["fade_in"] = False
        beats = []
        for bi, bd in enumerate(sd["beats"]):
            bt = dict(bd); bt["o0"] = 0.0 if bd.get("at") is None else s2o(sc, bd["at"])
            if bt["kind"] in ("kin", "icons", "steps", "bubble", "talk"):
                key = "lines" if bt["kind"] == "kin" else ("items" if bt["kind"] in ("icons", "steps") else "msgs")
                bt[key] = [dict(x, o=s2o(sc, x["at"]) if x.get("at") is not None else bt["o0"]) for x in bt[key]]
                bt["pops"] = [x["o"] for x in bt[key] if x.get("pop", bt["kind"] != "kin" or x.get("hi"))]
            else:
                bt["o"] = bt["o0"]; bt["pops"] = [bt["o0"] + 0.1]
            beats.append(bt)
        for bi, bt in enumerate(beats):
            bt["o1"] = beats[bi + 1]["o0"] if bi + 1 < len(beats) else D + 0.5
            bt["last"] = bi + 1 == len(beats)
        if beats and i == 0:
            beats[0]["shift"] = 0.45; beats[0]["o0"] = 0.0
            key = {"kin": "lines", "icons": "items", "steps": "items", "bubble": "msgs", "talk": "msgs"}.get(beats[0]["kind"])
            if key: beats[0][key][0]["o"] = 0.0
        sc["beats"] = beats
        scenes.append(sc)
    th = "B" if scenes[-1]["theme"] == "A" else "A"
    scenes.append(dict(kind="cta", i=len(scenes), theme=th, n=int(CTA_S * FPS), out0=o, t_abs=o / FPS, caps=[], beats=[], segs=[]))
    return scenes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--short", required=True); ap.add_argument("--src", required=True); ap.add_argument("--trans", required=True)
    ap.add_argument("--music", required=True); ap.add_argument("--out", required=True); ap.add_argument("--tmp")
    ap.add_argument("--preview", action="store_true"); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--plan-only", action="store_true"); ap.add_argument("--stills"); ap.add_argument("--only", type=int)
    ap.add_argument("--remux", action="store_true"); ap.add_argument("--specs", default="shorts_v8")
    a = ap.parse_args()
    specs = importlib.import_module(a.specs)
    raw, clean = load_words(a.trans)
    spec = specs.build(a.short, raw, clean)
    scenes = build_scenes(spec, raw, clean)
    tot = sum(s["n"] for s in scenes) / FPS
    for s in scenes: print(f"{s['i']:2d} {s['kind']:5s} {s['theme']} {s['n'] / FPS:5.1f}s  segs={len(s['segs'])}  beats={[b['kind'] for b in s['beats']]}")
    print(f"total {tot:.1f}s  (fala {tot - CTA_S:.1f}s)")
    if a.plan_only: return
    tmp = a.tmp or tempfile.mkdtemp(prefix="narr_"); os.makedirs(tmp, exist_ok=True)
    args = dict(src=a.src, tmp=tmp, preview=a.preview, music=a.music, lufs=-14, total=tot, title=spec["title"], cta_t=spec.get("cta_t", 1500.0))
    W, H = (720, 1280) if a.preview else (1080, 1920); k = W / 720.0
    if a.stills:
        si, ts = a.stills.split(":"); sc = scenes[int(si)]
        ctx = dict(W=W, H=H, k=k, t_abs=sc["t_abs"], total=tot, title=spec["title"])
        for t in [float(x) for x in ts.split(",")]:
            if sc["kind"] == "cta":
                ctx["bg_cta"] = grab(a.src, args["cta_t"], (int(540 * k), int(960 * k))); im = BA.cta_short(dict(sc), t, ctx)
            else:
                tsrc, gi, r, d = o2s(sc, t); fr = grab(a.src, min(tsrc, sc["segs"][gi]["e"] - 0.04), src_size(k)); im = compose(sc, fr, t, ctx)
            cv2.imwrite(os.path.join(tmp, f"still_{a.short}_{si}_{t:g}.png"), im)
        return
    for i, sc in enumerate(scenes):
        sc["prev_img"] = prev_last_image(scenes[i - 1], args) if i > 0 else None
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
