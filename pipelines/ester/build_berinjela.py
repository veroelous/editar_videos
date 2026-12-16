#!/usr/bin/env python3
"""Pipeline Ester Nunes | Simples Assim — vídeo longo "Berinjela assada" (2 brutos unidos).

Regras: nunca espelhar/reconstruir/filtrar a Ester; legenda não cobre rosto/mãos; sem identidade do Seu Missias.
Ideias de edição
  * Enquadramento em "janela" arredondada sobre fundo creme/café nos trechos em que ela fala para a câmera
    (cabeça encostada no topo do quadro lê como enquadramento intencional); a janela se expande para tela cheia
    quando o corte vai para a bancada (zoom-through). Onde a cabeça sai do quadro, o plano fecha nas mãos/prato.
  * Fala sempre em 1x; trechos sem fala aceleram (2x–12x, sem áudio) com música; janelas de "SOM ORIGINAL"
    (azeite, colher, faca, mussarela, orégano, forno) ficam em 1x com o som real realçado e a música baixa.
  * Vídeo vertical (resultado) em janela vertical sobre fundo desfocado com legenda ao lado.
Uso: build_berinjela.py --v1 V1 --v2 V2 --t1 t1.json --t2 t2.json --music M.mp3 --out out.mp4 [--preview]
"""
import argparse, json, math, os, subprocess, sys, tempfile, shutil
from multiprocessing import Pool
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B
from motion_longo import (FPS, TER, CRE, CAF, BEG, CLA, ease_out, ease_in, ease_io, ease_back,
                          font, pill_sprite, to_bgra, blit, scaled)

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SR = 48000

# ---------------------------------------------------------------- parâmetros de edição (tempos do bruto V1)
INTRO_END, CLOSE_START = 17.3, 536.5
STEPS = [(17.3, "1 · Fatias de um dedo"), (48.0, "2 · Fure com o garfo"), (89.0, "3 · Molho com temperos"),
         (141.0, "4 · Fio de azeite"), (222.0, "5 · Molho nas fatias"), (315.0, "6 · Tomate fatiado"),
         (430.0, "7 · Muita mussarela"), (520.0, "8 · Orégano")]
ASMR = [(105.4, 110.2), (159.8, 167.8), (236.0, 244.0), (325.5, 333.5), (375.0, 383.0),
        (451.7, 457.1), (520.0, 525.4), (534.6, 538.2)]
JUNK = [(114.3, 115.3), (121.5, 122.6), (352.4, 353.9), (547.8, 549.1)]      # "Empire Bay", "What egg didn't"... (ASR lixo)
HEADCUT = [(138.0, 152.0, (0.50, 0.70), 1.32)]                                # cabeça cortada: fecha em mãos/prato
V1_END = 564.9
GAP_MIN_SPEED, SPEED_MAX = 2.0, 12.0
MAXSUB = 30.0


def lerp(a, b, t): return a + (b - a) * t


def sf(size):
    return ImageFont.truetype(os.path.join(B.FONTS_DIR, "SourceSerif4-Semibold.ttf"), int(size))


# ---------------------------------------------------------------- plano
def group_phrases(words, gap=0.5):
    ph, cur = [], [words[0]]
    for x in words[1:]:
        if x["s"] - cur[-1]["e"] > gap: ph.append(cur); cur = [x]
        else: cur.append(x)
    ph.append(cur)
    return ph


def fixw(w):
    return w.replace("Moçarela", "Mussarela").replace("moçarela", "mussarela")


def in_junk(t): return any(a <= t <= b for a, b in JUNK)


def chunks_for(words, t0, t1, sp):
    """Legendas por trecho 1x: [{t0,t1,words:[(w,t)]}] em tempo local do clipe."""
    ws = [w for w in words if w["s"] >= t0 - 0.05 and w["s"] <= t1 and not in_junk(w["s"])]
    out, cur = [], []
    def flush():
        nonlocal cur
        if cur:
            out.append(cur); cur = []
    for w in ws:
        if cur and (w["s"] - cur[-1]["e"] > 0.5 or len(cur) >= 7 or sum(len(x["w"]) + 1 for x in cur) > 36
                    or cur[-1]["w"].rstrip().endswith((".", "?", "!"))):
            flush()
        cur.append(w)
    flush()
    res = []
    for i, ch in enumerate(out):
        a = (ch[0]["s"] - t0) / sp - 0.05
        b = (ch[-1]["e"] - t0) / sp + 0.28
        if i + 1 < len(out): b = min(b, (out[i + 1][0]["s"] - t0) / sp - 0.02)
        res.append({"t0": max(a, 0), "t1": b, "words": [(fixw(x["w"]), (x["s"] - t0) / sp) for x in ch]})
    return res


def build_plan(a):
    w1 = json.load(open(a.t1))["words"]; w2 = json.load(open(a.t2))["words"]
    ph = [p for p in group_phrases(w1) if not in_junk(p[0]["s"])]
    sp_keeps = sorted([(max(0.0, p[0]["s"] - 0.2), p[-1]["e"] + 0.3) for p in ph])
    merged = []
    for s, e in sp_keeps:
        if merged and s - merged[-1][1] < 1.8: merged[-1][1] = max(merged[-1][1], e)
        else: merged.append([s, e])
    keeps = [(s, e, "speech") for s, e in merged]
    # janelas de som original: tira o que cai sobre fala
    for s, e in ASMR:
        segs = [(s, e)]
        for ks, ke, _ in keeps:
            nxt = []
            for x, y in segs:
                if ke <= x or ks >= y: nxt.append((x, y))
                else:
                    if ks > x: nxt.append((x, ks))
                    if ke < y: nxt.append((ke, y))
            segs = nxt
        keeps += [(x, y, "asmr") for x, y in segs if y - x >= 1.2]
    keeps.sort()
    # ---- trechos do V1 em ordem
    raw = []
    t = keeps[0][0]
    for ks, ke, kind in keeps:
        if ks - t >= 0.15:
            g = ks - t
            if g < 5.0 and not any(a <= ks and b >= t for a, b in JUNK): raw.append((t, ks, 1.0, "asmr"))
            else:
                L = max(1.0, 1.6 * math.sqrt(g)); sp = min(max(g / L, GAP_MIN_SPEED if g > 3 else 2.0), SPEED_MAX)
                raw.append((t, ks, sp, "mute"))
        raw.append((ks, ke, 1.0, kind)); t = max(t, ke)
    # ---- quebra em pontos de capítulo e em máximo de MAXSUB s de bruto nos acelerados
    cuts = [INTRO_END, CLOSE_START] + [s for s, _ in STEPS]
    clips = []
    for s, e, sp, kind in raw:
        pts = sorted({s, e} | {c for c in cuts if s + 0.2 < c < e - 0.2})
        pieces = []
        for x, y in zip(pts[:-1], pts[1:]):
            if sp > 1.0 and y - x > MAXSUB:
                n = math.ceil((y - x) / MAXSUB); step = (y - x) / n
                pieces += [(x + i * step, x + (i + 1) * step) for i in range(n)]
            else: pieces.append((x, y))
        for x, y in pieces: clips.append(dict(kind="v1", src=1, t0=x, t1=y, sp=sp, au=kind))
    # ---- montagem final
    seq = []
    seq.append(dict(kind="cold", src=2, t0=13.7, t1=18.3, sp=1.0, au="speech", lay="vert", theme="B"))
    seq.append(dict(kind="title", src=0, t0=0, t1=2.6, sp=1.0, au="none", lay="card", theme="A"))
    last_step = None
    for c in clips:
        t0 = c["t0"]
        if t0 < INTRO_END - 0.01: c.update(lay="win", theme="A")
        elif t0 >= CLOSE_START - 0.01: c.update(lay="win", theme="B")
        else: c.update(lay="full", theme="A")
        step = None
        for ss, lab in STEPS:
            if t0 >= ss - 0.01: step = lab
        if c["lay"] == "win" and t0 >= CLOSE_START - 0.01: step = None
        c["chip"] = step if c["lay"] == "full" else None
        c["chip_new"] = bool(c["chip"] and c["chip"] != last_step)
        if c["lay"] == "full": last_step = c["chip"]
        seq.append(c)
    seq.append(dict(kind="v2", src=2, t0=0.0, t1=25.25, sp=1.0, au="speech", lay="vert", theme="A",
                    chip="Resultado final", chip_new=True))
    seq.append(dict(kind="end", src=0, t0=0, t1=3.8, sp=1.0, au="none", lay="card", theme="B"))
    # ---- p0 (morph de layout), zoom, legendas, tempos de saída
    t_out = 0
    prev = None
    for i, c in enumerate(seq):
        c["i"] = i
        c["n"] = max(2, int(round((c["t1"] - c["t0"]) / c["sp"] * FPS)))
        c["out0"] = t_out; t_out += c["n"]
        lay = c["lay"]; tgt = 1.0 if lay == "full" else 0.0
        c["p"] = tgt; c["p0"] = tgt
        if prev and c["kind"] == "v1" and prev["kind"] == "v1" and prev["lay"] != lay and {lay, prev["lay"]} == {"win", "full"}:
            c["p0"] = 1.0 - tgt
        z0, z1, fx, fy = 1.0, 1.0, 0.5, 0.5
        if lay == "full":
            if c["sp"] > 1.0: z0, z1 = (1.0, 1.07) if i % 2 == 0 else (1.07, 1.0)
            else: z0, z1 = 1.0, 1.05
            for hs, he, (hx, hy), hz in HEADCUT:
                if c["t0"] < he and c["t1"] > hs: z0 = z1 = hz; fx, fy = hx, hy
        c["zoom"] = (z0, z1, fx, fy)
        c["asmr_chip"] = c["au"] == "asmr" and c["n"] >= 75
        c["badge"] = ("%gx" % round(c["sp"], 1)) if (c["kind"] == "v1" and c["sp"] > 1.0) else None
        if c["au"] == "speech":
            ws = w1 if c["src"] == 1 else w2
            c["caps"] = chunks_for(ws, c["t0"], c["t1"], c["sp"])
        else: c["caps"] = []
        prev = c
    return seq


# ---------------------------------------------------------------- vídeo
def src_iter(path, t0, dur, sp, size, n):
    W, H = size
    vf = (f"setpts=PTS/{sp:.5f}," if sp != 1.0 else "") + f"fps={FPS},scale={W}:{H}:flags=bicubic"
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", path, "-vf", vf,
           "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=W * H * 3 * 4)
    last = np.zeros((H, W, 3), np.uint8)
    for _ in range(n):
        raw = p.stdout.read(W * H * 3)
        if len(raw) == W * H * 3: last = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
        yield last
    p.stdout.close(); p.wait()


def grab(path, t, size):
    return next(src_iter(path, t, 1.0, 1.0, size, 1))


def theme(t):
    return dict(bg=CRE if t == "A" else CAF, tx=CAF if t == "A" else CRE, hi=TER if t == "A" else CLA,
                hd=TER if t == "A" else BEG)


def blur_bg(frame, size, bg, veil=0.80):
    W, H = size
    sm = cv2.resize(frame, (48, 27), interpolation=cv2.INTER_AREA)
    big = cv2.resize(sm, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    col = np.array(bg[::-1], np.float32)
    return (big * (1 - veil) + col * veil).astype(np.uint8)


_mask_cache = {}
def rmask(w, h, r):
    key = (w, h, r)
    if key not in _mask_cache:
        if len(_mask_cache) > 40: _mask_cache.clear()
        s = 3; m = np.zeros((h * s, w * s), np.uint8); R = int(r * s)
        if R < 1: m[:] = 255
        else:
            cv2.rectangle(m, (R, 0), (w * s - R, h * s), 255, -1); cv2.rectangle(m, (0, R), (w * s, h * s - R), 255, -1)
            for cx, cy in ((R, R), (w * s - R, R), (R, h * s - R), (w * s - R, h * s - R)): cv2.circle(m, (cx, cy), R, 255, -1)
        _mask_cache[key] = (cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0)[..., None]
    return _mask_cache[key]


def paste_round(cv, img, x, y, w, h, r, border=0, border_col=TER, shadow=0.0):
    H, W = cv.shape[:2]
    x, y, w, h = int(round(x)), int(round(y)), int(round(w)), int(round(h))
    if shadow > 0:
        pad = int(h * 0.12) + 8
        x0, y0 = max(x - pad, 0), max(y - pad // 2, 0); x1, y1 = min(x + w + pad, W), min(y + h + pad * 2, H)
        sm = np.zeros((y1 - y0, x1 - x0), np.float32)
        m = rmask(w, h, r)[..., 0]
        yy0, xx0 = y + pad // 2 - y0, x - x0
        ys, xs = max(yy0, 0), max(xx0, 0)
        ye, xe = min(yy0 + h, sm.shape[0]), min(xx0 + w, sm.shape[1])
        if ye > ys and xe > xs: sm[ys:ye, xs:xe] = m[ys - yy0:ye - yy0, xs - xx0:xe - xx0]
        sm = cv2.GaussianBlur(sm, (0, 0), max(h * 0.03, 3))[..., None] * shadow
        cv[y0:y1, x0:x1] = (cv[y0:y1, x0:x1].astype(np.float32) * (1 - sm)).astype(np.uint8)
    if border > 0:
        b = int(border)
        bm = rmask(w + 2 * b, h + 2 * b, r + b)
        bx, by = x - b, y - b
        _blend(cv, np.full((h + 2 * b, w + 2 * b, 3), border_col[::-1], np.uint8), bx, by, bm)
    _blend(cv, img, x, y, rmask(w, h, r))


def _blend(cv, img, x, y, m):
    H, W = cv.shape[:2]; h, w = img.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    a = m[y0 - y:y1 - y, x0 - x:x1 - x]
    roi = cv[y0:y1, x0:x1].astype(np.float32)
    cv[y0:y1, x0:x1] = (roi * (1 - a) + img[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32) * a).astype(np.uint8)


def zoom_crop(fr, z, fx, fy, size):
    H, W = fr.shape[:2]
    if z > 1.002:
        cw, ch = W / z, H / z
        x0 = min(max(fx * W - cw / 2, 0), W - cw); y0 = min(max(fy * H - ch / 2, 0), H - ch)
        M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
        return cv2.warpAffine(fr, M, (int(size[0]), int(size[1])) if size == (W, H) else (W, H), flags=cv2.INTER_LINEAR) \
            if size == (W, H) else cv2.resize(fr[int(y0):int(y0 + ch), int(x0):int(x0 + cw)], size, interpolation=cv2.INTER_LINEAR)
    return fr if size == (W, H) else cv2.resize(fr, size, interpolation=cv2.INTER_AREA)


# ---------------------------------------------------------------- sprites
_spr = {}
def cached(key, fn):
    if key not in _spr:
        if len(_spr) > 600: _spr.clear()
        _spr[key] = fn()
    return _spr[key]


def caption_sprite(words, active, maxw, size, col, hi):
    f = sf(size)
    sp_w = f.getlength(" ")
    lines, cur, cw = [], [], 0
    for i, w in enumerate(words):
        ww = f.getlength(w)
        if cur and cw + sp_w + ww > maxw: lines.append(cur); cur, cw = [], 0
        cur.append((i, w, ww)); cw += (sp_w if len(cur) > 1 else 0) + ww
    lines.append(cur)
    lh = int(size * 1.28); pad = 6
    W = int(maxw + 2 * pad + 4); H = lh * len(lines) + 2 * pad
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for li, ln in enumerate(lines):
        tw = sum(x[2] for x in ln) + sp_w * (len(ln) - 1)
        x = pad + (maxw - tw) / 2 + 2
        for i, w, ww in ln:
            d.text((x, pad + li * lh), w, font=f, fill=(hi if i == active else col) + (255,)); x += ww + sp_w
    return to_bgra(im), W, H


def active_caption(caps, tl):
    for ch in caps:
        if ch["t0"] <= tl <= ch["t1"]:
            act = -1
            for i, (w, t) in enumerate(ch["words"]):
                if t <= tl + 0.02: act = i
            return ch, act, min(1.0, (tl - ch["t0"]) / 0.12, (ch["t1"] - tl) / 0.12)
    return None, -1, 0


def draw_bars(cv, x, y, h, tl, col):
    for i in range(4):
        bh = int(h * (0.35 + 0.65 * abs(math.sin(tl * 7 + i * 1.7))))
        cv2.rectangle(cv, (x + i * int(h * 0.35), y + h - bh), (x + i * int(h * 0.35) + int(h * 0.2), y + h), col[::-1], -1)


# ---------------------------------------------------------------- composição
def compose(c, fr, tl, ctx):
    if c["lay"] == "short": return compose_short(c, fr, tl, ctx)
    W, H, k = ctx["W"], ctx["H"], ctx["k"]
    th = theme(c["theme"]); lay = c["lay"]
    punch = 1.0 + 0.06 * (1 - ease_out(tl / 0.22)) if (c["kind"] == "v1" and c["p0"] == c["p"] and tl < 0.22) else 1.0
    prog = tl / max(c["n"] / FPS, 0.1)
    z0, z1, fx, fy = c["zoom"]; z = lerp(z0, z1, prog) * punch
    caps_mode = None
    if lay in ("win", "full"):
        pm = ease_io(tl / 0.5) if c["p0"] != c["p"] else 1.0
        p = lerp(c["p0"], c["p"], pm)
        if p >= 0.999:
            cv = zoom_crop(fr, z, fx, fy, (W, H)).copy(); caps_mode = "full"
        else:
            cv = blur_bg(fr, (W, H), th["bg"], 0.78)
            x, y, w, h, r = lerp(176 * k, 0, p), lerp(76 * k, 0, p), lerp(928 * k, W, p), lerp(522 * k, H, p), lerp(22 * k, 0, p)
            img = zoom_crop(fr, z, fx, fy, (int(round(w)), int(round(h))))
            paste_round(cv, img, x, y, w, h, r, border=max(1, int(5 * k * (1 - p))), border_col=th["hd"], shadow=0.45 * (1 - p))
            hs = cached(("hd", W, c["theme"]), lambda: to_bgra(_header(k, th["hd"])))
            blit(cv, hs, (W - hs.shape[1]) / 2, 14 * k, 1 - p)
            caps_mode = "win" if p < 0.5 else "full"
    else:  # vert
        cv = blur_bg(fr, (W, H), th["bg"], 0.80)
        fh, fw = fr.shape[:2]
        pop = ease_back(tl / 0.4)
        s = lerp(0.82, 1.0, min(pop, 1.1))
        ww, hh = int(fw * s), int(fh * s)
        img = cv2.resize(fr, (ww, hh), interpolation=cv2.INTER_AREA) if s != 1 else fr
        cx, cy = 350 * k, H / 2
        paste_round(cv, img, cx - ww / 2, cy - hh / 2, ww, hh, 20 * k, border=int(5 * k), border_col=th["hd"], shadow=0.45)
        hs = cached(("hdv", W, c["theme"]), lambda: to_bgra(_header(k, th["hd"])))
        blit(cv, hs, 590 * k, 70 * k, 1.0)
        caps_mode = "vert"
    # legendas
    ch, act, a = active_caption(c["caps"], tl)
    if ch and a > 0:
        words = [w for w, _ in ch["words"]]
        if caps_mode == "win":
            sp_, w_, h_ = cached(("cw", W, tuple(words), act, c["theme"]), lambda: caption_sprite(words, act, 900 * k, 36 * k, th["tx"], th["hi"]))
            blit(cv, sp_, (W - w_) / 2, 608 * k + (100 * k - h_) / 2, a)
        elif caps_mode == "full":
            sp_, w_, h_ = cached(("cf", W, tuple(words), act), lambda: caption_sprite(words, act, 980 * k, 38 * k, CRE, CLA))
            g = np.linspace(0, 0.62, int(150 * k))[:, None, None]
            roi = cv[H - int(150 * k):H].astype(np.float32)
            cv[H - int(150 * k):H] = (roi * (1 - g * a) + np.array(CAF[::-1], np.float32) * g * a).astype(np.uint8)
            blit(cv, sp_, (W - w_) / 2, H - 28 * k - h_, a)
        elif caps_mode == "vert":
            sp_, w_, h_ = cached(("cv", W, tuple(words), act, c["theme"]), lambda: caption_sprite(words, act, 560 * k, 46 * k, th["tx"], th["hi"]))
            blit(cv, sp_, 590 * k + (600 * k - w_) / 2, H / 2 - h_ / 2 + 10 * k, a)
    # chips
    if c.get("chip") and caps_mode != "win":
        s_ = cached(("chip", W, c["chip"]), lambda: to_bgra(pill_sprite(c["chip"], 24 * k, TER, CRE)))
        if c["lay"] == "vert": pos = (590 * k, 118 * k)
        else: pos = (24 * k, 20 * k)
        sc = ease_back(tl / 0.4) if c["chip_new"] else 1.0
        blit(cv, scaled(s_, max(sc, 0.05)), pos[0], pos[1], min(1.0, sc * 2) if c["chip_new"] else 1.0)
    if c.get("badge") and caps_mode == "full":
        s_ = cached(("bd", W, c["badge"]), lambda: to_bgra(pill_sprite(c["badge"] + "  ACELERADO", 22 * k, CAF, CRE)))
        sc = ease_back(tl / 0.4)
        blit(cv, scaled(s_, max(sc, 0.05)), W - s_.shape[1] - 18 * k, 20 * k, min(1.0, sc * 2))
    if c.get("asmr_chip") and caps_mode in ("full", "vert"):
        s_ = cached(("as", W), lambda: to_bgra(pill_sprite("SOM ORIGINAL · 1x", 22 * k, CAF, CLA)))
        sc = ease_back(tl / 0.4)
        x = W - s_.shape[1] - 18 * k
        blit(cv, scaled(s_, max(sc, 0.05)), x, 20 * k, min(1.0, sc * 2))
        draw_bars(cv, int(x - 34 * k), int(24 * k), int(30 * k), tl, CLA)
    return cv


def _header(k, col):
    f = font(True, int(24 * k)); txt = "BERINJELA ASSADA"
    l, t, r, b = f.getbbox(txt)
    im = Image.new("RGBA", (r - l + 20, b - t + 14), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - l, 7 - t), txt, font=f, fill=col + (255,))
    return im



# ---------------------------------------------------------------- vídeos curtos (9:16)
SHORT_V1 = (36, 215, 648, 810)      # janela 4:5 (V1 recortado)
SHORT_V2 = (107, 215, 506, 900)     # janela 9:16 (V2)


def crop_to(fr, ww, wh, z, fx, fy):
    Hs, Ws = fr.shape[:2]
    rh = Hs / z; rw = rh * ww / wh
    if rw > Ws: rw = Ws; rh = rw * wh / ww
    x0 = min(max(fx * Ws - rw / 2, 0), Ws - rw); y0 = min(max(fy * Hs - rh / 2, 0), Hs - rh)
    return cv2.resize(fr[int(y0):int(y0 + rh), int(x0):int(x0 + rw)], (ww, wh), interpolation=cv2.INTER_AREA if rw > ww else cv2.INTER_LINEAR)


def title_sprite(text, size, col, hi, maxw):
    toks = []
    parts = text.split("*")
    for i, part in enumerate(parts):
        glue = i > 0 and part[:1] not in (" ", "") and parts[i - 1][-1:] not in (" ", "")
        for j, w in enumerate(part.split(" ")):
            if not w: continue
            toks.append((w, i % 2 == 1, glue and j == 0))
    fs = {False: font(False, int(size)), True: font(True, int(size))}
    lines, cur, cw = [], [], 0
    sp_w = fs[True].getlength(" ")
    for w, b, g in toks:
        ww = fs[b].getlength(w)
        if cur and cw + (0 if g else sp_w) + ww > maxw: lines.append((cur, cw)); cur, cw = [], 0
        cw += ((0 if g else sp_w) if cur else 0) + ww; cur.append((w, b, ww, g))
    lines.append((cur, cw))
    lh = int(size * 1.25); pad = 8
    im = Image.new("RGBA", (int(maxw + 2 * pad + 4), lh * len(lines) + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for li, (ln, cw) in enumerate(lines):
        x = pad + (maxw - cw) / 2 + 2
        for n_, (w, b, ww, g) in enumerate(ln):
            if g and n_ > 0: x -= sp_w
            d.text((x, pad + li * lh), w, font=fs[b], fill=(hi if b else col) + (255,)); x += ww + sp_w
    return to_bgra(im)


def compose_short(c, fr, tl, ctx):
    W, H, k = ctx["W"], ctx["H"], ctx["k"]
    th = theme(c["theme"])
    cv = blur_bg(fr, (W, H), th["bg"], 0.82)
    wx, wy, ww, wh = [int(v * k) for v in c["wr"]]
    prog = tl / max(c["n"] / FPS, 0.1)
    punch = 1.0 + 0.05 * (1 - ease_out(tl / 0.22)) if tl < 0.22 else 1.0
    z0, z1, fx, fy = c["zoom"]; z = lerp(z0, z1, prog) * punch
    paste_round(cv, crop_to(fr, ww, wh, z, fx, fy), wx, wy, ww, wh, 22 * k, border=max(2, int(5 * k)), border_col=th["hd"], shadow=0.45)
    ts = cached(("st", W, c["title"], c["theme"]), lambda: title_sprite(c["title"], 46 * k, th["tx"], th["hi"], 640 * k))
    blit(cv, ts, (W - ts.shape[1]) / 2, 62 * k)
    ch, act, a = active_caption(c["caps"], tl)
    if ch and a > 0:
        words = [w for w, _ in ch["words"]]
        sp_, w_, h_ = cached(("cs", W, tuple(words), act, c["theme"]), lambda: caption_sprite(words, act, 640 * k, 40 * k, th["tx"], th["hi"]))
        blit(cv, sp_, (W - w_) / 2, wy + wh + 22 * k, a)
    if c.get("chip"):
        s_ = cached(("chip", W, c["chip"]), lambda: to_bgra(pill_sprite(c["chip"], 24 * k, TER, CRE)))
        sc = ease_back(tl / 0.4) if c["chip_new"] else 1.0
        blit(cv, scaled(s_, max(sc, 0.05)), wx + 12 * k, wy + 12 * k, min(1.0, sc * 2) if c["chip_new"] else 1.0)
    if c.get("badge"):
        s_ = cached(("bd", W, c["badge"]), lambda: to_bgra(pill_sprite(c["badge"] + "  ACELERADO", 22 * k, CAF, CRE)))
        sc = ease_back(tl / 0.4)
        blit(cv, scaled(s_, max(sc, 0.05)), wx + ww - s_.shape[1] - 10 * k, wy + 12 * k, min(1.0, sc * 2))
    if c.get("asmr_chip"):
        s_ = cached(("as", W), lambda: to_bgra(pill_sprite("SOM ORIGINAL · 1x", 22 * k, CAF, CLA)))
        sc = ease_back(tl / 0.4); x = wx + ww - s_.shape[1] - 10 * k
        blit(cv, scaled(s_, max(sc, 0.05)), x, wy + 12 * k, min(1.0, sc * 2))
        draw_bars(cv, int(x - 34 * k), int(wy + 16 * k), int(30 * k), tl, CLA)
    return cv


def cta_frame(c, tl, ctx):
    W, H, k = ctx["W"], ctx["H"], ctx["k"]
    th = theme(c["theme"])
    cv = blur_bg(ctx["bg_cta"], (W, H), th["bg"], 0.86)
    dur = c["n"] / FPS; fade = min(1.0, tl / 0.15, (dur - tl) / 0.25)
    y = H * 0.17
    for txt, size, col, d in (("O VÍDEO", 120, th["tx"], 0.0), ("COMPLETO", 120, th["hi"], 0.12)):
        s_ = cached(("c1", W, txt, c["theme"]), lambda: to_bgra(_txt(txt, int(size * k), col)))
        e = ease_out((tl - d) / 0.4)
        blit(cv, s_, (W - s_.shape[1]) / 2, y + (1 - e) * 50 * k, e * fade); y += size * 1.05 * k
    for i, (txt, size) in enumerate((("está no canal da Ester", 56), ("no YouTube", 56))):
        s_ = cached(("c2", W, txt, c["theme"]), lambda: to_bgra(_txt(txt, int(size * k), th["tx"], bold=False)))
        blit(cv, s_, (W - s_.shape[1]) / 2, H * 0.52 + i * 74 * k, ease_out((tl - 0.35 - i * 0.1) / 0.4) * fade)
    s_ = cached(("c3", W), lambda: to_bgra(pill_sprite("INSCREVA-SE NO CANAL", 38 * k, TER, CRE)))
    sc = ease_back((tl - 0.8) / 0.45)
    blit(cv, scaled(s_, max(sc, 0.05)), (W - s_.shape[1] * max(sc, 0.05)) / 2, H * 0.70, min(1, sc * 2) * fade)
    return cv


SHORTS = {
 "A": dict(slug="berinjela-assada-em-poucos-passos", title="Berinjela assada em *poucos passos*", clips=[
    (1, 0.03, 4.5, 1.0, "speech", "A", None, 0.25), (1, 22.65, 27.2, 1.0, "speech", "B", "1 · Fatias de um dedo", 0.5),
    (1, 141.0, 143.95, 1.0, "speech", "A", "2 · Fio de azeite", 0.5), (1, 143.95, 160.0, 6.0, "mute", "A", "2 · Fio de azeite", 0.5),
    (1, 160.0, 163.0, 1.0, "asmr", "A", "2 · Fio de azeite", 0.5), (1, 163.0, 236.0, 12.0, "mute", "B", "3 · Molho nas fatias", 0.5),
    (1, 236.0, 239.0, 1.0, "asmr", "B", "3 · Molho nas fatias", 0.5), (1, 239.0, 325.5, 12.0, "mute", "A", "4 · Tomate fatiado", 0.5),
    (1, 325.5, 328.5, 1.0, "asmr", "A", "4 · Tomate fatiado", 0.5), (1, 328.5, 448.0, 14.0, "mute", "B", "5 · Mussarela", 0.5),
    (1, 520.0, 523.5, 1.0, "asmr", "A", "6 · Orégano", 0.5), (1, 525.4, 529.1, 1.0, "speech", "A", "6 · Orégano", 0.5)]),
 "B": dict(slug="eu-so-comia-berinjela-frita", title="Eu só comia berinjela *frita*", clips=[
    (1, 61.0, 70.3, 1.0, "speech", "A", None, 0.5), (1, 73.3, 85.8, 1.0, "speech", "B", None, 0.5),
    (1, 89.7, 96.0, 1.0, "speech", "A", "Molho de tomate", 0.5), (1, 96.0, 104.9, 3.0, "mute", "A", "Molho de tomate", 0.5),
    (1, 104.9, 110.4, 1.0, "speech", "B", "Os temperos", 0.5), (1, 110.4, 141.0, 8.0, "mute", "B", "Os temperos", 0.5),
    (1, 141.0, 146.5, 1.0, "speech", "A", "Fio de azeite", 0.5)]),
 "C": dict(slug="ficou-pronta-hora-de-provar", title="Ficou *pronta*! Hora de provar", clips=[
    (1, 538.4, 546.4, 1.0, "speech", "A", "Meia hora no forno", 0.5), (1, 546.4, 558.3, 6.0, "mute", "A", "Meia hora no forno", 0.5),
    (2, 0.0, 8.6, 1.0, "speech", "B", "Resultado final", 0.5), (2, 8.6, 25.25, 1.0, "speech", "B", "Resultado final", 0.5)]),
 "D": dict(slug="som-da-cozinha", title="O *som* da cozinha", clips=[
    (1, 160.0, 166.5, 1.0, "asmr", "A", "Azeite", 0.5), (1, 166.5, 236.0, 40.0, "mute", "A", "Azeite", 0.5),
    (1, 236.5, 243.0, 1.0, "asmr", "B", "Molho", 0.5), (1, 243.0, 325.5, 40.0, "mute", "B", "Molho", 0.5),
    (1, 326.0, 332.5, 1.0, "asmr", "A", "Tomate", 0.5), (1, 332.5, 375.0, 25.0, "mute", "A", "Tomate", 0.5),
    (1, 375.5, 381.5, 1.0, "asmr", "B", "Tomate", 0.5), (1, 381.5, 451.7, 40.0, "mute", "B", "Mussarela", 0.5),
    (1, 451.8, 457.0, 1.0, "asmr", "A", "Mussarela", 0.5), (1, 457.0, 520.0, 40.0, "mute", "A", "Orégano", 0.5),
    (1, 520.2, 525.3, 1.0, "asmr", "B", "Orégano", 0.5), (2, 0.4, 6.0, 1.0, "asmr", "B", "Do forno", 0.5)]),
}


def build_short_plan(a, key):
    sh = SHORTS[key]
    w1 = json.load(open(a.t1))["words"]; w2 = json.load(open(a.t2))["words"]
    seq, t_out, last_chip = [], 0, None
    for i, (src, t0, t1, sp, au, th, chip, fx0) in enumerate(sh["clips"]):
        c = dict(kind="v1" if src == 1 else "v2", src=src, t0=t0, t1=t1, sp=float(sp), au=au, lay="short", theme=th, title=sh["title"])
        c["wr"] = SHORT_V1 if src == 1 else SHORT_V2
        c["i"] = i; c["n"] = max(2, int(round((t1 - t0) / sp * FPS))); c["out0"] = t_out; t_out += c["n"]
        c["chip"] = chip; c["chip_new"] = bool(chip and chip != last_chip); last_chip = chip
        c["p"] = c["p0"] = 1.0
        fx = fx0
        if src == 1 and t0 < INTRO_END: fx = 0.25
        z0, z1 = (1.0, 1.06) if i % 2 == 0 else (1.06, 1.0)
        c["zoom"] = (z0, z1, fx, 0.5)
        c["asmr_chip"] = au == "asmr" and c["n"] >= 75
        c["badge"] = ("%gx" % round(sp, 1)) if (sp > 1.0 and au == "mute") else None
        c["caps"] = chunks_for(w1 if src == 1 else w2, t0, t1, sp) if au == "speech" else []
        seq.append(c)
    i = len(seq)
    seq.append(dict(kind="cta", src=0, t0=0, t1=4.2, sp=1.0, au="none", lay="card", theme="B" if seq[-1]["theme"] == "A" else "A",
                    i=i, n=int(4.2 * FPS), out0=t_out, p=1.0, p0=1.0, caps=[], chip=None, chip_new=False, zoom=(1, 1, .5, .5)))
    return seq


def card_frame(c, tl, ctx):
    W, H, k = ctx["W"], ctx["H"], ctx["k"]
    th = theme(c["theme"]); bg = ctx["bg_" + c["kind"]]
    cv = blur_bg(bg, (W, H), th["bg"], 0.86 if c["kind"] == "title" else 0.84)
    dur = c["n"] / FPS
    fade = min(1.0, tl / 0.2, (dur - tl) / 0.25) if c["kind"] == "end" else min(1.0, (dur - tl) / 0.25)
    if c["kind"] == "title":
        items = [("BERINJELA", 150, th["tx"], 0.0), ("ASSADA", 150, th["hi"], 0.14)]
        y = H * 0.20
        for txt, size, col, d in items:
            s_ = cached(("t", W, txt), lambda: to_bgra(_txt(txt, int(size * k), col)))
            e = ease_out((tl - d) / 0.45)
            blit(cv, s_, (W - s_.shape[1]) / 2, y + (1 - e) * 60 * k, e * fade); y += size * 1.02 * k
        bar = ease_out((tl - 0.3) / 0.5)
        bw = int(300 * k * bar); cv2.rectangle(cv, (int(W / 2 - bw / 2), int(H * 0.72)), (int(W / 2 + bw / 2), int(H * 0.72) + int(6 * k)), th["hi"][::-1], -1)
        s2 = cached(("sub", W), lambda: to_bgra(_txt("Ester Nunes | Simples Assim", int(34 * k), th["tx"], bold=False)))
        blit(cv, s2, (W - s2.shape[1]) / 2, H * 0.76, ease_out((tl - 0.5) / 0.4) * fade)
    else:
        s1 = cached(("e1", W), lambda: to_bgra(_txt("GOSTOU?", int(130 * k), th["tx"])))
        blit(cv, s1, (W - s1.shape[1]) / 2, H * 0.14 + (1 - ease_out(tl / 0.4)) * 50 * k, ease_out(tl / 0.4) * fade)
        for i, (txt, bgc, fg) in enumerate((("INSCREVA-SE NO CANAL", TER, CRE), ("TEM MAIS NO INSTAGRAM", CRE, CAF))):
            s_ = cached(("ep", W, txt), lambda: to_bgra(pill_sprite(txt, 40 * k, bgc, fg)))
            sc = ease_back((tl - 0.5 - i * 0.25) / 0.45)
            blit(cv, scaled(s_, max(sc, 0.05)), (W - s_.shape[1] * max(sc, 0.05)) / 2, H * (0.50 + 0.17 * i), min(1, sc * 2) * fade)
    if fade < 1.0 and c["kind"] == "end":
        pass
    return cv


def _txt(text, size, color, bold=True):
    f = font(bold, size); l, t, r, b = f.getbbox(text)
    im = Image.new("RGBA", (r - l + 24, b - t + 24), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12 - l, 12 - t), text, font=f, fill=color + (255,))
    return im


def render_clip(job):
    c, a = job["clip"], job["args"]
    vert = a.get("short")
    W, H = ((720, 1280) if a["preview"] else (1080, 1920)) if vert else ((1280, 720) if a["preview"] else (1920, 1080))
    k = W / (720.0 if vert else 1280.0)
    ctx = dict(W=W, H=H, k=k)
    path = os.path.join(a["tmp"], f"c{c['i']:03d}.mp4")
    if os.path.exists(path) and job.get("reuse"): return path
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", path],
                           stdin=subprocess.PIPE)
    n = c["n"]
    if c["kind"] == "cta":
        ctx["bg_cta"] = grab(a["v2"], 17.5, (int(540 * k), int(960 * k)))
        for i in range(n):
            enc.stdin.write(cta_frame(c, i / FPS, ctx).tobytes())
    elif c["lay"] == "card":
        ctx["bg_title"] = grab(a["v1"], 19.0, (W, H)); ctx["bg_end"] = grab(a["v2"], 17.5, (int(540 * k), int(960 * k)))
        for i in range(n):
            enc.stdin.write(card_frame(c, i / FPS, ctx).tobytes())
    else:
        src = a["v1"] if c["src"] == 1 else a["v2"]
        size = (W, H)
        if vert:
            size = (int(1440 * k) // 2 * 2, int(810 * k) // 2 * 2) if c["src"] == 1 else (int(540 * k) // 2 * 2, int(960 * k) // 2 * 2)
        elif c["src"] == 2:
            fh = int(640 * k) // 2 * 2; fw = int(fh * 9 / 16) // 2 * 2; size = (fw, fh)
        for i, fr in enumerate(src_iter(src, c["t0"], c["t1"] - c["t0"] + 0.05, c["sp"], size, n)):
            enc.stdin.write(compose(c, fr, i / FPS, ctx).tobytes())
    enc.stdin.close(); enc.wait()
    return path


# ---------------------------------------------------------------- áudio
def load_audio(path, t0, dur, af=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", path, "-vn"] + (["-af", af] if af else []) + \
          ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()


def mean_db(path, t0, dur):
    r = subprocess.run(["ffmpeg", "-v", "info", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", path, "-vn",
                        "-af", "highpass=f=90,volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    for ln in r.stderr.splitlines():
        if "mean_volume" in ln: return float(ln.split("mean_volume:")[1].split("dB")[0])
    return -50.0


def sfx(name):
    w = load_audio(os.path.join(ROOT, "assets", "sfx", name + ".wav"), 0, 5)
    return w


def build_audio(plan, a, tmp):
    total = sum(c["n"] for c in plan); N = int(total / FPS * SR) + SR
    voice = np.zeros((N, 2), np.float32); fx = np.zeros((N, 2), np.float32)
    env = np.zeros(N, np.float32)
    LEV = dict(none=0.0, mute=1.0, speech=0.16, asmr=0.0)
    def put(buf, x, at, g=1.0):
        i = int(at * SR); j = min(i + len(x), len(buf))
        if i < 0 or j <= i: return
        buf[i:j] += x[:j - i] * g
    for c in plan:
        t_out = c["out0"] / FPS; dur = c["n"] / FPS
        lv = LEV.get(c["au"], 0.0)
        if c["kind"] in ("title", "end", "cta"): lv = 1.0
        if c["kind"] == "cold": lv = 0.0
        i, j = int(t_out * SR), min(int((t_out + dur) * SR), N)
        env[i:j] = lv
        if c["au"] in ("speech", "asmr"):
            src = a["v1"] if c["src"] == 1 else a["v2"]
            if c["au"] == "asmr":
                g = float(np.clip(-24.0 - mean_db(src, c["t0"], c["t1"] - c["t0"]), 0, 30))
                af = f"highpass=f=90,afftdn=nr=14:nf=-42,volume={g:.1f}dB,alimiter=limit=0.7:level=0"
            else:
                af = "highpass=f=80,afftdn=nr=6:nf=-45,dynaudnorm=f=250:g=9:p=0.85:m=14:s=5"
            x = load_audio(src, c["t0"], c["t1"] - c["t0"], af)[: int(dur * SR)]
            e = int(0.012 * SR); x[:e] *= np.linspace(0, 1, e)[:, None]; x[-e:] *= np.linspace(1, 0, e)[:, None]
            put(voice, x, t_out)
    # efeitos
    wh, po, di = sfx("whoosh"), sfx("pop"), sfx("ding")
    for p_, c in zip([None] + plan[:-1], plan):
        t_out = c["out0"] / FPS
        if c["kind"] in ("v1", "v2") and p_ is not None:
            speed_change = (p_.get("sp", 1.0) > 1.0) != (c.get("sp", 1.0) > 1.0)
            morph = c.get("p0", 0) != c.get("p", 0)
            if speed_change or morph or c["kind"] == "v2": put(fx, wh, t_out - 0.12, 0.30)
        if c.get("chip_new"): put(fx, po, t_out + 0.05, 0.35)
        if c["kind"] == "title": put(fx, po, t_out + 0.1, 0.45); put(fx, wh, t_out - 0.1, 0.3)
        if c["kind"] in ("end", "cta"): put(fx, di, t_out + 0.2, 0.4)
    # música: loop com crossfade
    m = load_audio(a["music"], 0, 400)
    m *= 10 ** (-20 / 20) / max(float(np.sqrt((m ** 2).mean())), 1e-6)
    xf = int(2.5 * SR); need = N; bed = m.copy()
    while len(bed) < need + SR:
        ramp = np.linspace(0, 1, xf)[:, None]
        bed = np.concatenate([bed[:-xf], bed[-xf:] * (1 - ramp) + m[:xf] * ramp, m[xf:]])
    bed = bed[:N]
    t_title = next((c["out0"] for c in plan if c["kind"] == "title"), 0) / FPS
    bed = np.roll(bed, int(t_title * SR), axis=0); bed[:int(t_title * SR)] = 0
    ker = np.ones(int(0.5 * SR)) / int(0.5 * SR)
    envs = np.convolve(env, ker, mode="same").astype(np.float32)
    end_t = total / FPS; fo = np.clip((end_t - np.arange(N) / SR) / 2.0, 0, 1).astype(np.float32)
    mus = bed * (envs * fo * 0.22 * 2.0)[:, None]
    mix = (voice * 0.9 + fx + mus)[: int(total / FPS * SR)]
    raw = os.path.join(tmp, "mix.f32"); mix.astype(np.float32).tofile(raw)
    wav = os.path.join(tmp, "mix.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw, wav], check=True)
    # loudnorm 2 passes
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,alimiter=limit=0.78:level=0")
    fin = os.path.join(tmp, "final.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-af", ln, "-ar", "48000", fin], check=True)
    return fin


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v1", required=True); ap.add_argument("--v2", required=True)
    ap.add_argument("--t1", required=True); ap.add_argument("--t2", required=True)
    ap.add_argument("--music", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--plan-out", default=os.path.join(HERE, "plano_berinjela.json"))
    ap.add_argument("--tmp"); ap.add_argument("--preview", action="store_true")
    ap.add_argument("--only"); ap.add_argument("--plan-only", action="store_true"); ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--shorts", nargs="*"); ap.add_argument("--remux", nargs="?", const="1", help="só refaz o áudio e reaproveita o vídeo já renderizado (longo: caminho do video.mp4)"); ap.add_argument("--reuse", action="store_true"); ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    if a.shorts:
        outdir = os.path.dirname(os.path.abspath(a.out)); os.makedirs(outdir, exist_ok=True)
        for key in a.shorts:
            plan = build_short_plan(a, key)
            tot = sum(c["n"] for c in plan) / FPS
            print(f"corte {key}: {len(plan)} clipes, {tot:.1f}s")
            if a.plan_only: continue
            tmp = os.path.join(a.tmp or tempfile.mkdtemp(prefix="berinjela_"), "s" + key); os.makedirs(tmp, exist_ok=True)
            args = dict(v1=a.v1, v2=a.v2, tmp=tmp, preview=a.preview, music=a.music, short=True)
            vid = os.path.join(tmp, "video.mp4")
            if not a.remux:
                with Pool(a.jobs) as pool:
                    paths = pool.map(render_clip, [dict(clip=c, args=args, reuse=a.reuse) for c in plan], chunksize=1)
                lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in paths))
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
            aud = build_audio(plan, args, tmp)
            out = os.path.join(outdir, f"corte_{key}_{SHORTS[key]['slug']}.mp4")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                            "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", out], check=True)
            print("OK", out)
        return
    plan = build_plan(a)
    json.dump(plan, open(a.plan_out, "w"), ensure_ascii=False, indent=1)
    tot = sum(c["n"] for c in plan) / FPS
    print(f"{len(plan)} clipes, duração {tot:.1f}s ({int(tot//60)}:{tot%60:04.1f})")
    for c in plan[:400]:
        print(f"  {c['i']:3d} {c['kind']:5s} src{c['src']} {c['t0']:7.2f}-{c['t1']:7.2f} x{c['sp']:.1f} {c['au']:6s} {c['lay']:4s} -> {c['n']/FPS:5.1f}s {c.get('chip') or ''}")
    if a.plan_only: return
    tmp = a.tmp or tempfile.mkdtemp(prefix="berinjela_"); os.makedirs(tmp, exist_ok=True)
    args = dict(v1=a.v1, v2=a.v2, tmp=tmp, preview=a.preview, music=a.music)
    sel = plan
    if a.only:
        lo, hi = [int(x) for x in a.only.split("-")]; sel = [c for c in plan if lo <= c["i"] <= hi]
    vid = os.path.join(tmp, "video.mp4")
    if a.remux:
        vid = a.remux
    else:
        jobs = [dict(clip=c, args=args, reuse=a.reuse) for c in sel]
        with Pool(a.jobs) as pool:
            paths = pool.map(render_clip, jobs, chunksize=1)
        if a.only: return
        lst = os.path.join(tmp, "list.txt")
        open(lst, "w").write("".join(f"file '{p}'\n" for p in paths))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    if a.no_audio:
        shutil.copy(vid, a.out); return
    aud = build_audio(plan, args, tmp)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", a.out], check=True)
    print("OK", a.out)


if __name__ == "__main__":
    main()
