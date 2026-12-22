#!/usr/bin/env python3
"""Pipeline Ester Nunes | Simples Assim — vídeo longo "Abóbora com espinafre" (1 bruto de 32 min, 1080p, câmera fixa).

PROBLEMA DO BRUTO: a câmera ficou baixa; em boa parte do vídeo a cabeça da Ester encosta no topo do quadro
(intro e conversas) ou sai dela (cortando, picando, mexendo na panela). Nunca espelhar/reconstruir/filtrar a Ester.
SOLUÇÃO (enquadramento em camadas):
  * "win"   — janela arredondada sobre véu creme/café (moldura do canal). Se a testa/cabelo está cortado, o topo da
              imagem se dissolve suavemente no véu (fade 5–6 %) em vez de ser fatiado: lê como vinheta, não como erro.
  * "locução" — onde a cabeça sai do quadro, o plano fecha em MESA (mãos, tábua, panela, abóbora; câmera segue a Ester
              pela posição do corpo) ou em detalhe (tigela, panela vista de cima) e a voz dela segue como locutora,
              com a pílula "voz da Ester" e as barrinhas de som. A legenda continua embaixo.
  * a intro alterna rosto (janela) e cobertura de detalhe para a abóbora ficar em foco sem cortar a cabeça duas vezes.
Técnica do editor do Manoel (pipelines/efeitos/motion.py): wipe diagonal com fio terracota + mask_reveal (título de
etapa sobe de trás de uma linha), motion blur nos sprites e SFX, SEMPRE com fonte Archivo/Source Serif e paleta da Ester.
Regras: fala sempre 1x; trechos sem fala aceleram (2x–12x, mudos, com música); janelas "SOM ORIGINAL 1x" realçam o
som de panela/azeite/água.
Uso: build_abobora.py --src bruto.mp4 --trans t.json --music M.m4a --out out.mp4 [--preview]
     --shorts A B C D E  (cortes verticais)   --remux   (só refaz o áudio)
"""
import argparse, json, math, os, subprocess, sys, tempfile, shutil
from multiprocessing import Pool
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "efeitos"))
import build as B
import build_berinjela as BB
from build_berinjela import (lerp, theme, blur_bg, paste_round, zoom_crop, cached, caption_sprite, active_caption, draw_bars,
                             crop_to, title_sprite, _txt, load_audio, mean_db, sfx, src_iter, grab, group_phrases,
                             SHORT_V1, SR)
from motion_longo import (FPS, TER, CRE, CAF, BEG, CLA, ease_out, ease_in, ease_io, ease_back,
                          font, pill_sprite, to_bgra, blit, scaled)
import motion as MO

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
HEADER = "ABÓBORA COM ESPINAFRE"
FOCO = json.load(open(os.path.join(HERE, "foco_abobora.json")))["cx"]      # centro x da Ester por segundo (0..1)

# ---------------------------------------------------------------- edição (tempos do bruto)
INTRO_START = 2.8
FINAL_SPEECH = (1908.0, 1919.5)          # "aqui está o nosso almoço..." + "beijo no coração"
FINAL_VIDEO = (1908.7, 1915.5)           # imagem boa; depois congela (câmera virou de lado / aparece outra pessoa)
COLD = dict(a0=35.7, a1=45.6, v0=1909.3, vlive=6.0)   # "é pouquíssimo óleo, então vamos lá... abóbora deliciosa!" sobre a mesa pronta
# (t, rótulo da etapa)
STEPS = [(58.8, "1 · Cebola e alho"), (150.0, "2 · Fio de azeite"), (205.0, "3 · Abóbora e água"),
         (391.0, "4 · Espinafre sem talo"), (700.0, "5 · Espinafre na panela"), (842.0, "6 · Filé de frango"),
         (1080.0, "7 · Saladinha"), (1228.0, "8 · Abóbora pronta"), (1350.0, "9 · Frango e salada"),
         (1800.0, "10 · Montando o prato")]
# janelas de som original 1x (som real realçado)
ASMR = [(152.0, 158.0), (276.0, 283.0), (329.0, 336.0), (666.0, 673.0), (893.0, 899.5), (1284.0, 1290.0),
        (1536.0, 1542.0), (1818.0, 1824.0)]
JUNK = [(66.0, 66.8), (195.0, 195.8), (258.4, 259.0), (286.5, 287.2), (709.4, 711.5), (719.8, 720.5), (726.5, 728.3),
        (892.6, 893.2), (1165.0, 1169.0), (1328.0, 1330.0), (1342.4, 1343.0), (1689.5, 1690.0)]    # lixo do ASR
REWRITE = [(702.9, 708.2, "Colocando esse espinafre, porque a minha abóbora já está bem macia."),
           (882.7, 887.4, "Tá aqui o meu filezinho, ó, de frango."),
           (1364.9, 1371.0, "E agora, fazer a saladinha de tomate com pepino e coentro.")]
WSUB = {"gritem": "refoguei", "esfinafre": "espinafre", "Filhezinho,": "filezinho,", "pequeno": "pepino", "porquê,": "porque,",
        "bola": "abóbora"}
# visão por trecho de FALA: "win" (rosto na moldura; fade = dissolve do topo) | "mesa" | (cx,cy,z) detalhe fixo
# Regra (feedback do usuário): close só onde a cabeça some. Com ela inteira (ou com pouco corte), cena completa na moldura.
SPEECH_VIEW = [(INTRO_START, 13.0, "win", 0.06), (13.0, 22.0, (0.745, 0.78, 2.6), 0), (22.0, 47.0, "win", 0.06),
               (49.0, 60.0, (0.42, 0.42, 1.7), 0),
               (158.0, 190.0, "win", 0.05), (764.0, 785.0, "win", 0.07), (968.0, 978.0, "mesa", 0)]
# trechos SEM fala em que a cabeça está fora do quadro (só aí o plano fecha na mesa)
HEADLESS = [(59.0, 158.0), (190.0, 246.0), (346.0, 356.0), (391.0, 404.0), (600.0, 622.0), (741.0, 764.0), (945.0, 1003.0)]
FADE_RANGES = [(391.0, 420.0, 0.05), (764.0, 790.0, 0.07), (1760.0, 1800.0, 0.04)]
# planos fechados prontos (panela vista de cima, tampa): sem recorte de mesa
CLOSE = [(246.0, 346.0), (622.0, 741.0), (1228.0, 1336.0), (1908.0, 1922.0)]
CROP_OVR = [(889.0, 900.0, (0.5, 0.84, 2.0))]      # frango temperado: panela e tigela (ela está à esquerda, de torso)
MAXSUB = 30.0
GAP_MIN_SPEED, SPEED_MAX = 2.0, 12.0


def in_close(t): return any(a <= t < b for a, b in CLOSE)
def in_headless(t): return any(a <= t < b for a, b in HEADLESS)
def fade_for(t): return next((f for a, b, f in FADE_RANGES if a <= t < b), 0.0)
def in_junk(t): return any(a <= t <= b for a, b in JUNK)


# ---------------------------------------------------------------- palavras / legendas
def fix_words(words):
    out = list(words)
    for a, b, txt in REWRITE:
        sel = [w for w in out if a - 0.05 <= w["s"] <= b + 0.05]
        if not sel: continue
        s0, e0 = sel[0]["s"], sel[-1]["e"]
        toks = txt.split(); step = (e0 - s0) / len(toks)
        new = [dict(w=t, s=s0 + i * step, e=s0 + (i + 1) * step) for i, t in enumerate(toks)]
        out = [w for w in out if not (a - 0.05 <= w["s"] <= b + 0.05)] + new
    out.sort(key=lambda w: w["s"])
    for w in out:
        if w["w"] in WSUB: w["w"] = WSUB[w["w"]]
        if abs(w["s"] - 5.6) < 0.3 and w["w"] == "Eu": w["w"] = "Tô"
    return [w for w in out if not in_junk(w["s"])]


def chunks_for(words, t0, t1, sp):
    ws = [w for w in words if t0 - 0.05 <= w["s"] <= t1]
    out, cur = [], []
    for w in ws:
        if cur and (w["s"] - cur[-1]["e"] > 0.5 or len(cur) >= 7 or sum(len(x["w"]) + 1 for x in cur) > 36
                    or cur[-1]["w"].rstrip().endswith((".", "?", "!"))):
            out.append(cur); cur = []
        cur.append(w)
    if cur: out.append(cur)
    res = []
    for i, ch in enumerate(out):
        a = (ch[0]["s"] - t0) / sp - 0.05
        b = (ch[-1]["e"] - t0) / sp + 0.28
        if i + 1 < len(out): b = min(b, (out[i + 1][0]["s"] - t0) / sp - 0.02)
        res.append({"t0": max(a, 0), "t1": b, "words": [(x["w"], (x["s"] - t0) / sp) for x in ch]})
    return res


def snap(words, t, rad=2.2):
    """Leva um ponto de corte para a maior pausa entre palavras perto dele (não parte frase no meio)."""
    best, bt = 0.0, t
    for a, b in zip(words[:-1], words[1:]):
        g = b["s"] - a["e"]; m = (a["e"] + b["s"]) / 2
        if abs(m - t) <= rad and g > best: best, bt = g, m
    return bt if best >= 0.12 else t


# ---------------------------------------------------------------- foco da câmera (segue a Ester)
def foco(t, win=8.0, lo=0.34, hi=0.66):
    i0, i1 = int(max(t - win / 2, 0)), int(min(t + win / 2, len(FOCO) - 1))
    v = sum(FOCO[i0:i1 + 1]) / max(i1 - i0 + 1, 1)
    return min(max(v, lo), hi)


# ---------------------------------------------------------------- plano
SV = list(SPEECH_VIEW)


def view_for_speech(t):
    for a, b, v, f in SV:
        if a <= t < b: return v, f
    return "win", 0.0


def build_plan(a):
    w = fix_words(json.load(open(a.trans))["words"])
    w = [x for x in w if INTRO_START - 0.3 <= x["s"] < FINAL_SPEECH[0] - 0.3]
    global SV
    SV = [(snap(w, x), snap(w, y), v, f) for x, y, v, f in SPEECH_VIEW]
    ph = group_phrases(w)
    keeps = []
    for p in sorted(ph, key=lambda p: p[0]["s"]):
        s, e = max(INTRO_START, p[0]["s"] - 0.2), p[-1]["e"] + 0.3
        if keeps and s - keeps[-1][1] < 1.8: keeps[-1][1] = max(keeps[-1][1], e)
        else: keeps.append([s, e])
    keeps = [(s, e, "speech", False) for s, e in keeps]
    for s, e in ASMR:
        segs = [(s, e)]
        for ks, ke, _, _ in keeps:
            nxt = []
            for x, y in segs:
                if ke <= x or ks >= y: nxt.append((x, y))
                else:
                    if ks > x: nxt.append((x, ks))
                    if ke < y: nxt.append((ke, y))
            segs = nxt
        keeps += [(x, y, "asmr", True) for x, y in segs if y - x >= 1.2]
    keeps.sort()
    raw = []
    t = keeps[0][0]
    for ks, ke, kind, boost in keeps:
        if ks - t >= 0.15:
            g = ks - t
            if g < 5.0 and not any(x <= ks and y >= t for x, y in JUNK): raw.append((t, ks, 1.0, "asmr", False))
            else:
                L = max(1.0, 1.6 * math.sqrt(g)); sp = min(max(g / L, GAP_MIN_SPEED), SPEED_MAX)
                raw.append((t, ks, sp, "mute", False))
        raw.append((ks, ke, 1.0, kind, boost)); t = max(t, ke)
    g = FINAL_SPEECH[0] - 0.4 - t
    if g > 0.5:
        L = max(1.0, 1.6 * math.sqrt(g)); raw.append((t, FINAL_SPEECH[0] - 0.4, min(max(g / L, GAP_MIN_SPEED), SPEED_MAX), "mute", False))
    # pontos de corte: etapas, visões da fala (encaixados em pausas), planos fechados
    cuts = [s for s, _ in STEPS]
    for x, y, v, f in SV: cuts += [x, y]
    for x, y in CLOSE + HEADLESS + [(a_, b_) for a_, b_, _ in FADE_RANGES]: cuts += [x, y]
    clips = []
    for s, e, sp, kind, boost in raw:
        pts = sorted({s, e} | {c for c in cuts if s + 0.4 < c < e - 0.4})
        pieces = []
        for x, y in zip(pts[:-1], pts[1:]):
            if sp > 1.0 and y - x > MAXSUB:
                n = math.ceil((y - x) / MAXSUB); step = (y - x) / n
                pieces += [(x + i * step, x + (i + 1) * step) for i in range(n)]
            else: pieces.append((x, y))
        for x, y in pieces: clips.append(dict(kind="v1", t0=x, t1=y, sp=sp, au=kind, boost=boost))
    clips = [c for c in clips if (c["t1"] - c["t0"]) / c["sp"] >= (1.0 if c["au"] == "mute" else 0.8 if c["au"] == "asmr" else 0)]
    # ---- montagem
    seq = []
    cold_dur = COLD["a1"] - COLD["a0"]
    seq.append(dict(kind="cold", t0=COLD["v0"], t1=COLD["v0"] + cold_dur, at0=COLD["a0"], at1=COLD["a1"], vfreeze=COLD["v0"] + COLD["vlive"],
                    sp=1.0, au="speech", lay="full", theme="A", crop="pan", vo=True))
    seq.append(dict(kind="title", t0=0, t1=2.8, sp=1.0, au="none", lay="card", theme="A"))
    chap_i, last_step = 0, None
    for c in clips: c["vw"] = view_for_speech(c["t0"] + 0.3)
    for i, c in enumerate(clips[:-1]):      # trecho curtinho de fala herda a visão do vizinho contíguo (sem piscar rosto/detalhe)
        n_ = clips[i + 1]
        if c["au"] == "speech" and n_["au"] == "speech" and abs(n_["t0"] - c["t1"]) < 0.05 and (c["t1"] - c["t0"]) < 1.6:
            c["vw"] = n_["vw"]
    for c in clips:
        t0 = c["t0"]
        step = None
        for ss, lab in STEPS:
            if t0 >= ss - 0.01: step = lab
        c["step"] = step
        if c["au"] == "speech":
            v, fade = c["vw"]
            if v == "win": c.update(lay="win", fade=fade, crop=None)
            else: c.update(lay="full", fade=0, crop=v, vo=True)
        else:
            if in_close(t0 + 0.2): c.update(lay="full", fade=0, crop="pan")
            elif in_headless(t0 + 0.2): c.update(lay="full", fade=0, crop="mesa")
            else: c.update(lay="win", fade=fade_for(t0 + 0.2), crop=None)
        c["chip"] = step if (c["au"] != "speech" or c["lay"] == "full") else None
        c["chip_new"] = bool(c["chip"] and c["chip"] != last_step)
        if c["chip"]: last_step = c["chip"]
        seq.append(c)
    seq.append(dict(kind="final", t0=FINAL_SPEECH[0], t1=FINAL_SPEECH[1], at0=FINAL_SPEECH[0], at1=FINAL_SPEECH[1],
                    vt0=FINAL_VIDEO[0], vfreeze=FINAL_VIDEO[1], sp=1.0, au="speech", lay="full", theme="A", crop="pan", vo=True,
                    chip="Almoço pronto", chip_new=True))
    seq.append(dict(kind="end", t0=0, t1=3.8, sp=1.0, au="none", lay="card", theme="B"))
    # ---- tempos de saída, morph de layout, zoom, legendas
    t_out, prev, th_i = 0, None, 0
    for i, c in enumerate(seq):
        c["i"] = i; c.setdefault("src", 1)
        c["n"] = max(2, int(round((c["t1"] - c["t0"]) / c["sp"] * FPS)))
        c["out0"] = t_out; t_out += c["n"]
        lay = c["lay"]; tgt = 1.0 if lay == "full" else 0.0
        c["p"] = tgt; c["p0"] = tgt
        if prev and prev["kind"] in ("v1", "cold", "final") and c["kind"] in ("v1", "final") and {lay, prev["lay"]} == {"win", "full"}:
            c["p0"] = 1.0 - tgt
        if lay == "win":
            if not (prev and prev["lay"] == "win" and prev["au"] == c["au"]): th_i += 1      # alterna A/B a cada corte de cena
            c["theme"] = "A" if th_i % 2 else "B"
        else: c.setdefault("theme", "A")
        c["badge"] = ("%gx" % round(c["sp"], 1)) if (c["kind"] == "v1" and c["sp"] > 1.0) else None
        c["asmr_chip"] = c["au"] == "asmr" and c.get("boost") and c["n"] >= 75
        c["chapter"] = bool(c.get("chip_new") and c["au"] != "speech" and c["kind"] == "v1" and c["n"] >= 2.4 * FPS)
        if c["au"] == "speech":
            c["caps"] = chunks_for(w if c["kind"] != "cold" and c["kind"] != "final" else
                                   fix_words(json.load(open(a.trans))["words"]), c.get("at0", c["t0"]), c.get("at1", c["t1"]), c["sp"])
        else: c["caps"] = []
        prev = c
    return seq


# ---------------------------------------------------------------- vídeo
def top_fade(img, bg, frac):
    h = img.shape[0]; n = max(2, int(h * frac))
    a = (np.linspace(0, 1, n) ** 1.6)[:, None, None].astype(np.float32)
    out = img.copy(); roi = img[:n].astype(np.float32)
    out[:n] = (roi * a + np.array(bg[::-1], np.float32) * (1 - a)).astype(np.uint8)
    return out


def view_params(c, tl, tsrc):
    """(z, fx, fy) do recorte para os planos 'full'."""
    prog = tl / max(c["n"] / FPS, 0.1)
    cr = c.get("crop")
    if cr == "mesa":
        return lerp(1.9, 1.98, prog), foco(tsrc), 0.71
    if isinstance(cr, (tuple, list)):
        cx, cy, z = cr
        return lerp(z, z * 1.06, prog), cx, cy
    # pan / padrão
    return (lerp(1.0, 1.06, prog) if c.get("i", 0) % 2 == 0 else lerp(1.06, 1.0, prog)), 0.5, 0.5


def header_sprite(k, col):
    f = font(True, int(24 * k)); l, t, r, b = f.getbbox(HEADER)
    im = Image.new("RGBA", (r - l + 20, b - t + 14), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - l, 7 - t), HEADER, font=f, fill=col + (255,))
    return im


def chapter_panel(c, tl, ctx, th):
    """Painel creme com o título da etapa subindo de trás de uma linha (mask_reveal do motion.py, em Archivo)."""
    W, H, k = ctx["W"], ctx["H"], ctx["k"]
    lay = Image.new("RGBA", (W, H), th["bg"] + (255,))
    num, _, title = c["chip"].partition(" · ")
    f1 = font(False, int(34 * k)); f2 = font(True, int(104 * k))
    d = ImageDraw.Draw(lay)
    d.text((W / 2 - f1.getlength("ETAPA " + num.zfill(2)) / 2, H * 0.30), "ETAPA " + num.zfill(2), font=f1, fill=th["hd"] + (255,))
    MO.mask_reveal(lay, title.upper(), tl, 0.05, W / 2, H * 0.60, font=f2, color=th["tx"], line_col=th["hd"], d=0.5)
    return lay


def compose(c, fr, tl, ctx):
    W, H, k = ctx["W"], ctx["H"], ctx["k"]
    th = theme(c["theme"]); lay = c["lay"]
    tsrc = ctx["tsrc"]
    punch = 1.0 + 0.05 * (1 - ease_out(tl / 0.22)) if (c["kind"] == "v1" and c["p0"] == c["p"] and tl < 0.22 and c["lay"] == "full") else 1.0
    z, fx, fy = view_params(c, tl, tsrc); z *= punch
    caps_mode = None
    if lay in ("win", "full"):
        pm = ease_io(tl / 0.5) if c["p0"] != c["p"] else 1.0
        p = lerp(c["p0"], c["p"], pm)
        if p >= 0.999:
            cv = zoom_crop(fr, z, fx, fy, (W, H)).copy(); caps_mode = "full"
        else:
            cv = blur_bg(fr, (W, H), th["bg"], 0.78)
            x, y, w, h, r = lerp(176 * k, 0, p), lerp(76 * k, 0, p), lerp(928 * k, W, p), lerp(522 * k, H, p), lerp(22 * k, 0, p)
            zz, ffx, ffy = (1.0, 0.5, 0.5) if lay == "win" else (z, fx, fy)
            if lay == "win" and p > 0: zz, ffx, ffy = lerp(1.0, z, p), 0.5, 0.5
            img = zoom_crop(fr, zz, ffx, ffy, (int(round(w)), int(round(h))))
            fade = c.get("fade", 0) * (1 - p)
            if fade > 0: img = top_fade(img, th["bg"], fade)
            paste_round(cv, img, x, y, w, h, r, border=max(1, int(5 * k * (1 - p))), border_col=th["hd"], shadow=0.45 * (1 - p))
            hs = cached(("hd", W, c["theme"]), lambda: to_bgra(header_sprite(k, th["hd"])))
            blit(cv, hs, (W - hs.shape[1]) / 2, 14 * k, 1 - p)
            caps_mode = "win" if p < 0.5 else "full"
    ch, act, a = active_caption(c["caps"], tl)
    if ch and a > 0:
        words = [w for w, _ in ch["words"]]
        if caps_mode == "win":
            sp_, w_, h_ = cached(("cw", W, tuple(words), act, c["theme"]), lambda: caption_sprite(words, act, 900 * k, 36 * k, th["tx"], th["hi"]))
            blit(cv, sp_, (W - w_) / 2, 608 * k + (100 * k - h_) / 2, a)
        else:
            sp_, w_, h_ = cached(("cf", W, tuple(words), act), lambda: caption_sprite(words, act, 980 * k, 38 * k, CRE, CLA))
            g = np.linspace(0, 0.62, int(170 * k))[:, None, None]
            roi = cv[H - int(170 * k):H].astype(np.float32)
            cv[H - int(170 * k):H] = (roi * (1 - g * a) + np.array(CAF[::-1], np.float32) * g * a).astype(np.uint8)
            blit(cv, sp_, (W - w_) / 2, H - 34 * k - h_, a)
    wm = caps_mode == "win"
    if c.get("chip"):
        s_ = cached(("chip", W, c["chip"], wm), lambda: to_bgra(pill_sprite(c["chip"], (19 if wm else 24) * k, TER, CRE)))
        sc = ease_back(tl / 0.4) if c["chip_new"] else 1.0
        blit(cv, scaled(s_, max(sc, 0.05)), (176 if wm else 24) * k, (19 if wm else 20) * k, min(1.0, sc * 2) if c["chip_new"] else 1.0)
    if c.get("vo") and caps_mode == "full":
        s_ = cached(("vo", W), lambda: to_bgra(pill_sprite("VOZ DA ESTER", 22 * k, CAF, CRE)))
        sc = ease_back(tl / 0.4)
        x = W - s_.shape[1] - 18 * k
        blit(cv, scaled(s_, max(sc, 0.05)), x, 20 * k, min(1.0, sc * 2))
        draw_bars(cv, int(x - 34 * k), int(24 * k), int(30 * k), tl, CLA)
    rx = (1104 if wm else W - 18) * k
    if c.get("badge"):
        s_ = cached(("bd", W, c["badge"], wm), lambda: to_bgra(pill_sprite(c["badge"] + "  ACELERADO", (18 if wm else 22) * k, CAF, CRE)))
        sc = ease_back(tl / 0.4)
        blit(cv, scaled(s_, max(sc, 0.05)), rx - s_.shape[1], (20 if wm else 20) * k, min(1.0, sc * 2))
    if c.get("asmr_chip"):
        s_ = cached(("as", W, wm), lambda: to_bgra(pill_sprite("SOM ORIGINAL · 1x", (18 if wm else 22) * k, CAF, CLA)))
        sc = ease_back(tl / 0.4); x = rx - s_.shape[1]
        blit(cv, scaled(s_, max(sc, 0.05)), x, 20 * k, min(1.0, sc * 2))
        if not wm: draw_bars(cv, int(x - 34 * k), int(24 * k), int(30 * k), tl, CLA)
    # painel de etapa: varre (wipe) e revela o plano
    if c.get("chapter") and tl < 1.15:
        thc = theme("A")
        panel = chapter_panel(c, tl, ctx, thc)
        kw = min(max((tl - 0.62) / 0.5, 0.0), 1.0)
        a_img = panel.convert("RGB"); b_img = Image.fromarray(cv[..., ::-1])
        if kw <= 0: out = a_img
        else: out = MO.wipe(a_img, b_img, kw, angle=-14, soft=6, edge=TER, edge_w=int(10 * k), kind="io") if kw < 1 else b_img
        cv = np.asarray(out)[..., ::-1].copy()
    return cv


# ---------------------------------------------------------------- cartões
def card_frame(c, tl, ctx):
    W, H, k = ctx["W"], ctx["H"], ctx["k"]
    th = theme(c["theme"]); bg = ctx["bg_" + c["kind"]]
    cv = blur_bg(bg, (W, H), th["bg"], 0.86 if c["kind"] == "title" else 0.84)
    dur = c["n"] / FPS
    fade = min(1.0, tl / 0.2, (dur - tl) / 0.25) if c["kind"] == "end" else min(1.0, (dur - tl) / 0.25)
    if c["kind"] == "title":
        y = H * 0.20
        for txt, size, col, d in (("ABÓBORA", 130, th["tx"], 0.0), ("COM ESPINAFRE", 104, th["hi"], 0.14)):
            s_ = cached(("t", W, txt), lambda: to_bgra(_txt(txt, int(size * k), col)))
            e = ease_out((tl - d) / 0.45)
            blit(cv, s_, (W - s_.shape[1]) / 2, y + (1 - e) * 60 * k, e * fade); y += size * 1.04 * k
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
    return cv


# ---------------------------------------------------------------- frames do clipe
def clip_frames(src, c, size, n):
    """n quadros do clipe; o plano 'congela' em vfreeze (depois, só push lento)."""
    vt0 = c.get("vt0", c["t0"]) if c["kind"] in ("final", "cold") else c["t0"]
    if c["kind"] == "cold": vt0 = c["t0"]
    vfreeze = c.get("vfreeze")
    live_n = n
    if vfreeze is not None:
        live_n = max(1, min(n, int(round((vfreeze - vt0) / c["sp"] * FPS))))
    last = None
    for fr in src_iter(src, vt0, (live_n / FPS) * c["sp"] + 0.05, c["sp"], size, live_n):
        last = fr; yield fr
    while last is not None and live_n < n:
        live_n += 1; yield last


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
        ctx["bg_cta"] = grab(a["src"], 1912.0, (int(540 * k), int(960 * k)))
        for i in range(n): enc.stdin.write((cta_short(c, i / FPS, ctx) if vert else BB.cta_frame(c, i / FPS, ctx)).tobytes())
    elif c["lay"] == "card":
        ctx["bg_title"] = grab(a["src"], 1912.0, (W, H)); ctx["bg_end"] = grab(a["src"], 1909.8, (W, H))
        for i in range(n): enc.stdin.write(card_frame(c, i / FPS, ctx).tobytes())
    else:
        size = (W, H)
        if vert: size = (int(1440 * k) // 2 * 2, int(810 * k) // 2 * 2)
        for i, fr in enumerate(clip_frames(a["src"], c, size, n)):
            ctx["tsrc"] = c["t0"] + i / FPS * c["sp"]
            enc.stdin.write((compose_short(c, fr, i / FPS, ctx) if vert else compose(c, fr, i / FPS, ctx)).tobytes())
    enc.stdin.close(); enc.wait()
    return path


# ---------------------------------------------------------------- vídeos curtos (9:16)
def compose_short_base(c, fr, tl, ctx):
    W, H, k = ctx["W"], ctx["H"], ctx["k"]
    th = theme(c["theme"])
    cv = blur_bg(fr, (W, H), th["bg"], 0.82)
    wx, wy, ww, wh = [int(v * k) for v in c["wr"]]
    prog = tl / max(c["n"] / FPS, 0.1)
    view = c["view"]; tsrc = ctx["tsrc"]
    punch = 1.0   # regra da Ester: sem zoom/punch-in na imagem dela
    if view == "face":
        img = crop_to(fr, ww, wh, 1.0, foco(tsrc, 4.0, lo=0.0, hi=1.0), 0.5)
        if c.get("fade", 0) > 0: img = top_fade(img, th["bg"], c["fade"])
    elif view == "mesa":
        img = crop_to(fr, ww, wh, lerp(1.7, 1.78, prog) * punch, foco(tsrc), 0.72)
    elif isinstance(view, (tuple, list)):
        cx, cy, z = view; img = crop_to(fr, ww, wh, lerp(z, z * 1.06, prog) * punch, cx, cy)
    else:  # pan
        img = crop_to(fr, ww, wh, lerp(1.0, 1.1, prog) * punch, 0.5, 0.5)
    paste_round(cv, img, wx, wy, ww, wh, 22 * k, border=max(2, int(5 * k)), border_col=th["hd"], shadow=0.45)
    ts = cached(("st", W, c["title"], c["theme"]), lambda: title_sprite(c["title"], 46 * k, th["tx"], th["hi"], 640 * k))
    blit(cv, ts, (W - ts.shape[1]) / 2, 62 * k)
    # fio terracota sob o título: se desenha do centro para fora no começo do corte (técnica mask_reveal; topo não se mexe)
    lw = int(150 * k * (ease_out((ctx.get("tabs", tl) - 0.1) / 0.5) if ctx.get("tabs", tl) < 0.8 else 1.0))
    if lw > 1:
        ly = int(62 * k + ts.shape[0] - 4 * k)
        cv2.rectangle(cv, (int(W / 2 - lw / 2), ly), (int(W / 2 + lw / 2), ly + max(2, int(3 * k))), th["hi"][::-1], -1)
    ch, act, a = active_caption(c["caps"], tl)
    if ch and a > 0:
        words = [w for w, _ in ch["words"]]
        sp_, w_, h_ = cached(("cs", W, tuple(words), act, c["theme"]), lambda: caption_sprite(words, act, 640 * k, 40 * k, th["tx"], th["hi"]))
        # entrada do bloco: zoom 92->100% + desfoque->foco (caption2 do Manoel, na regra da Ester)
        e = ease_out((tl - ch["t0"]) / 0.24)
        if e < 1.0:
            sg = (1 - e) * 5 * k
            sp_ = cv2.GaussianBlur(sp_, (0, 0), sg) if sg > 0.3 else sp_
            sp_ = scaled(sp_, 0.92 + 0.08 * e)
        blit(cv, sp_, (W - sp_.shape[1]) / 2, wy + wh + 22 * k + (h_ - sp_.shape[0]) / 2, a)
    if c.get("chip"):
        num, _, nome = c["chip"].partition(" · ")
        if nome and num.isdigit():
            # selo numerado (number_badge do Manoel, em Archivo e terracota) + nome da etapa
            sq = int(46 * k)
            bd = cached(("nb", W, num), lambda: to_bgra(pill_sprite(num, 26 * k, TER, CRE, pad_x=0.55, pad_y=0.35, radius=0.28)))
            nm = cached(("nm", W, nome), lambda: to_bgra(pill_sprite(nome, 21 * k, CRE, CAF)))
            sc = ease_back(tl / 0.4) if c["chip_new"] else 1.0
            blit(cv, scaled(bd, max(sc, 0.05)), wx + 12 * k, wy + 12 * k, min(1.0, sc * 2) if c["chip_new"] else 1.0)
            sc2 = ease_back((tl - 0.12) / 0.4) if c["chip_new"] else 1.0
            blit(cv, scaled(nm, max(sc2, 0.05)), wx + 12 * k + bd.shape[1] + 8 * k, wy + 12 * k + (bd.shape[0] - nm.shape[0]) / 2,
                 min(1.0, sc2 * 2) if c["chip_new"] else 1.0)
        else:
            s_ = cached(("chip", W, c["chip"]), lambda: to_bgra(pill_sprite(c["chip"], 24 * k, TER, CRE)))
            sc = ease_back(tl / 0.4) if c["chip_new"] else 1.0
            blit(cv, scaled(s_, max(sc, 0.05)), wx + 12 * k, wy + 12 * k, min(1.0, sc * 2) if c["chip_new"] else 1.0)
    if c.get("vo"):
        s_ = cached(("vo", W), lambda: to_bgra(pill_sprite("VOZ DA ESTER", 22 * k, CAF, CRE)))
        x = wx + ww - s_.shape[1] - 10 * k
        blit(cv, s_, x, wy + 12 * k, 1.0)
        draw_bars(cv, int(x - 34 * k), int(wy + 16 * k), int(30 * k), tl, CLA)
    if c.get("badge"):
        s_ = cached(("bd", W, c["badge"]), lambda: to_bgra(pill_sprite(c["badge"] + "  ACELERADO", 22 * k, CAF, CRE)))
        sc = ease_back(tl / 0.4)
        blit(cv, scaled(s_, max(sc, 0.05)), wx + ww - s_.shape[1] - 10 * k, wy + wh - s_.shape[0] - 14 * k, min(1.0, sc * 2))
    if c.get("asmr_chip"):
        s_ = cached(("as", W), lambda: to_bgra(pill_sprite("SOM ORIGINAL · 1x", 22 * k, CAF, CLA)))
        sc = ease_back(tl / 0.4); x = wx + ww - s_.shape[1] - 10 * k
        blit(cv, scaled(s_, max(sc, 0.05)), x, wy + 12 * k, min(1.0, sc * 2))
        draw_bars(cv, int(x - 34 * k), int(wy + 16 * k), int(30 * k), tl, CLA)
    return cv


WIPE_D = 0.34


def compose_short(c, fr, tl, ctx):
    """Cortina (wipe do Manoel, fio terracota) na troca de tema A<->B. Só varre as cores do véu; a imagem dela não muda."""
    ctx["tabs"] = tl + c.get("t_off", 0.0)
    pt = c.get("prev_theme")
    if pt and pt != c["theme"] and tl < WIPE_D:
        a_ = compose_short_base(dict(c, theme=pt), fr, tl, ctx)
        b_ = compose_short_base(c, fr, tl, ctx)
        im = MO.wipe(Image.fromarray(a_[..., ::-1]), Image.fromarray(b_[..., ::-1]), tl / WIPE_D, angle=-14, soft=6,
                     edge=(185, 110, 80), edge_w=max(4, int(8 * ctx["k"])), kind="io")
        return np.ascontiguousarray(np.asarray(im)[..., ::-1])
    return compose_short_base(c, fr, tl, ctx)


def cta_short(c, tl, ctx):
    """Fechamento: o card de sempre + pulso no "Inscreva-se" (clique)."""
    cv = BB.cta_frame(c, tl, ctx); W, H, k = ctx["W"], ctx["H"], ctx["k"]
    t = tl - 1.7
    if 0 < t < 0.7:
        e = ease_out(t / 0.7); cx, cy = int(W / 2), int(H * 0.70 + 28 * k)
        ov = cv.copy()
        for i, rr in enumerate((1.0, 1.35)):
            ax, ay = int((205 + 70 * e * rr) * k), int((34 + 40 * e * rr) * k)
            cv2.ellipse(ov, (cx, cy), (ax, ay), 0, 0, 360, (80, 110, 185), max(2, int(4 * k)))
        cv = cv2.addWeighted(ov, 0.55 * (1 - e), cv, 1 - 0.55 * (1 - e), 0)
    return cv


# (t0, t1, vel, tipo, tema, etapa, visão[, extras])   visão: face | mesa | pan | (cx,cy,z)
SHORTS = {
 "A": dict(slug="abobora-com-espinafre-em-poucos-passos", title="Abóbora com espinafre em *poucos passos*", clips=[
    (36.2, 45.6, 1.0, "speech", "A", None, "face"), (59.0, 150.0, 16.0, "mute", "A", "1 · Cebola e alho", "mesa"),
    (152.0, 157.5, 1.0, "asmr", "A", "2 · Fio de azeite", "pan"), (205.0, 246.0, 14.0, "mute", "B", "3 · Abóbora e água", "mesa"),
    (276.0, 281.0, 1.0, "asmr", "B", "3 · Abóbora e água", "pan"), (283.0, 328.0, 12.0, "mute", "B", "3 · Abóbora e água", "pan"),
    (392.0, 700.0, 40.0, "mute", "A", "4 · Espinafre sem talo", "mesa"), (700.0, 741.0, 14.0, "mute", "A", "5 · Espinafre na panela", "pan"),
    (893.0, 898.0, 1.0, "asmr", "B", "6 · Filé de frango", "mesa"), (1230.0, 1284.0, 20.0, "mute", "B", "8 · Abóbora pronta", "pan")]),
 "B": dict(slug="pouquissimo-oleo", title="Pouquíssimo *óleo*", clips=[
    (35.7, 46.0, 1.0, "speech", "A", None, "face"), (150.0, 152.0, 1.0, "asmr", "A", "Fio de azeite", "pan"),
    (152.0, 157.5, 1.0, "asmr", "A", "Fio de azeite", "pan"), (276.0, 284.0, 1.0, "asmr", "B", "Abóbora na panela", "pan"),
    (284.0, 328.0, 11.0, "mute", "B", "Abóbora na panela", "pan"), (329.0, 335.0, 1.0, "asmr", "B", "Um copo de água", "pan")]),
 "C": dict(slug="reeducacao-alimentar", title="Reeducação *alimentar*", clips=[
    (5.3, 13.0, 1.0, "speech", "A", None, "face"), (13.0, 22.0, 1.0, "speech", "A", None, (0.745, 0.78, 2.2)),
    (1627.6, 1648.5, 1.0, "speech", "B", None, "face")]),
 "D": dict(slug="som-da-cozinha", title="O *som* da cozinha", clips=[
    (152.0, 158.0, 1.0, "asmr", "A", "Azeite", "pan"), (158.0, 205.0, 40.0, "mute", "A", "Azeite", "mesa"),
    (276.0, 283.0, 1.0, "asmr", "B", "Abóbora", "pan"), (283.0, 329.0, 30.0, "mute", "B", "Abóbora", "pan"),
    (329.0, 336.0, 1.0, "asmr", "A", "Água", "pan"), (392.0, 666.0, 45.0, "mute", "A", "Espinafre", "mesa"),
    (666.0, 673.0, 1.0, "asmr", "B", "Panela", "pan"), (700.0, 740.0, 30.0, "mute", "B", "Espinafre", "pan"),
    (893.0, 899.0, 1.0, "asmr", "A", "Frango", "mesa"), (1284.0, 1290.0, 1.0, "asmr", "B", "Tampa", "pan")
    ]),
 "E": dict(slug="guarde-os-talinhos", title="Guarde os *talinhos*", clips=[
    (763.6, 783.6, 1.0, "speech", "A", None, "face")]),
}


def expand_short_clips(clips):
    """Close só onde a cabeça some: o trecho é partido nas fronteiras de HEADLESS/CLOSE e cada pedaço escolhe a visão
    (pan = panela de cima, mesa = cabeça fora, face = ela inteira, cena completa)."""
    out = []
    for t0, t1, sp, au, th, chip, view in clips:
        if view not in ("mesa", "pan"): out.append((t0, t1, sp, au, th, chip, view)); continue
        pts = sorted({t0, t1} | {x for a_, b_ in CLOSE + HEADLESS for x in (a_, b_) if t0 < x < t1})
        for x, y in zip(pts[:-1], pts[1:]):
            if (y - x) / sp < 0.5: continue
            m = (x + y) / 2
            v = "pan" if in_close(m) else "mesa" if in_headless(m) else "face"
            out.append((x, y, sp, au, th, chip, v))
    return out


def build_short_plan(a, key):
    sh = SHORTS[key]
    allw = fix_words(json.load(open(a.trans))["words"])
    seq, t_out, last_chip = [], 0, None
    for i, (t0, t1, sp, au, th, chip, view) in enumerate(expand_short_clips(sh["clips"])):
        c = dict(kind="v1", src=1, t0=t0, t1=t1, sp=float(sp), au=au, lay="short", theme=th, title=sh["title"], view=view)
        c["wr"] = SHORT_V1
        c["i"] = i; c["n"] = max(2, int(round((t1 - t0) / sp * FPS))); c["out0"] = t_out; t_out += c["n"]
        c["chip"] = chip; c["chip_new"] = bool(chip and chip != last_chip); last_chip = chip
        c["prev_theme"] = seq[-1]["theme"] if seq else None
        c["t_off"] = (sum(x['n'] for x in seq) / FPS)
        c["p"] = c["p0"] = 1.0
        c["fade"] = 0.06 if (view == "face" and t0 < 60) else 0.07 if (view == "face" and 764 <= t0 < 790) else 0
        c["vo"] = au == "speech" and view != "face"
        c["asmr_chip"] = au == "asmr" and c["n"] >= 75
        c["badge"] = ("%gx" % round(sp, 1)) if (sp > 1.0 and au == "mute") else None
        c["caps"] = chunks_for(allw, t0, t1, sp) if au == "speech" else []
        seq.append(c)
    i = len(seq)
    seq.append(dict(kind="cta", src=0, t0=0, t1=4.2, sp=1.0, au="none", lay="card", theme="B" if seq[-1]["theme"] == "A" else "A",
                    i=i, n=int(4.2 * FPS), out0=t_out, p=1.0, p0=1.0, caps=[], chip=None, chip_new=False))
    return seq


# ---------------------------------------------------------------- áudio
def build_audio(plan, a, tmp):
    total = sum(c["n"] for c in plan); N = int(total / FPS * SR) + SR
    voice = np.zeros((N, 2), np.float32); fx = np.zeros((N, 2), np.float32)
    env = np.zeros(N, np.float32)
    LEV = dict(none=0.0, mute=1.0, speech=0.16, asmr=0.0)
    def put(buf, x, at, g=1.0):
        i = int(at * SR); j = min(i + len(x), len(buf))
        if i < 0 or j <= i: return
        buf[i:j] += x[:j - i] * g
    src = a["src"]
    for c in plan:
        t_out = c["out0"] / FPS; dur = c["n"] / FPS
        lv = LEV.get(c["au"], 0.0)
        if c["kind"] in ("title", "end", "cta"): lv = 1.0
        if c["kind"] == "cold": lv = 0.0
        i, j = int(t_out * SR), min(int((t_out + dur) * SR), N)
        env[i:j] = lv
        if c["au"] in ("speech", "asmr"):
            a0 = c.get("at0", c["t0"]); a1 = c.get("at1", c["t1"])
            if c["au"] == "asmr" and c.get("boost"):
                g = float(np.clip(-24.0 - mean_db(src, a0, a1 - a0), 0, 20))
                af = f"highpass=f=90,afftdn=nr=16:nf=-42,volume={g:.1f}dB,alimiter=limit=0.7:level=0"
            elif c["au"] == "asmr":      # respiro 1x entre falas: só limpa, sem levantar o ruído da sala
                af = "highpass=f=90,afftdn=nr=14:nf=-42,volume=6dB,alimiter=limit=0.7:level=0"
            else:
                af = "highpass=f=80,afftdn=nr=12:nf=-42,dynaudnorm=f=250:g=9:p=0.85:m=10:s=5"
            x = load_audio(src, a0, a1 - a0, af)[: int(dur * SR)]
            e = int(0.012 * SR); x[:e] *= np.linspace(0, 1, e)[:, None]; x[-e:] *= np.linspace(1, 0, e)[:, None]
            put(voice, x, t_out)
    wh, po, di = sfx("whoosh"), sfx("pop"), sfx("ding")
    for p_, c in zip([None] + plan[:-1], plan):
        t_out = c["out0"] / FPS
        if c["kind"] in ("v1", "final") and p_ is not None:
            speed_change = (p_.get("sp", 1.0) > 1.0) != (c.get("sp", 1.0) > 1.0)
            morph = c.get("p0", 0) != c.get("p", 0)
            if speed_change or morph: put(fx, wh, t_out - 0.12, 0.30)
        if c.get("chapter"): put(fx, wh, t_out + 0.55, 0.34); put(fx, po, t_out + 0.12, 0.30)
        elif c.get("chip_new"): put(fx, po, t_out + 0.05, 0.35)
        if c["kind"] == "title": put(fx, po, t_out + 0.1, 0.45); put(fx, wh, t_out - 0.1, 0.3)
        if c["kind"] in ("end", "cta"): put(fx, di, t_out + 0.2, 0.4)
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
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", wav, "-af", f"loudnorm=I={a.get('lufs', -16)}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = (f"loudnorm=I={a.get('lufs', -16)}:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,alimiter=limit=0.78:level=0")
    fin = os.path.join(tmp, "final.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-af", ln, "-ar", "48000", fin], check=True)
    return fin


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True); ap.add_argument("--trans", required=True)
    ap.add_argument("--music", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--plan-out", default=os.path.join(HERE, "plano_abobora.json"))
    ap.add_argument("--tmp"); ap.add_argument("--preview", action="store_true")
    ap.add_argument("--only"); ap.add_argument("--plan-only", action="store_true"); ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--shorts", nargs="*"); ap.add_argument("--remux", nargs="?", const="1"); ap.add_argument("--reuse", action="store_true")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    if a.shorts:
        outdir = os.path.dirname(os.path.abspath(a.out)); os.makedirs(outdir, exist_ok=True)
        for key in a.shorts:
            plan = build_short_plan(a, key)
            tot = sum(c["n"] for c in plan) / FPS
            print(f"corte {key}: {len(plan)} clipes, {tot:.1f}s")
            if a.plan_only: continue
            tmp = os.path.join(a.tmp or tempfile.mkdtemp(prefix="abobora_"), "s" + key); os.makedirs(tmp, exist_ok=True)
            args = dict(src=a.src, tmp=tmp, preview=a.preview, music=a.music, short=True, lufs=-14)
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
    for c in plan:
        print(f"  {c['i']:3d} {c['kind']:5s} {c['t0']:7.1f}-{c['t1']:7.1f} x{c['sp']:.1f} {c['au']:6s} {c['lay']:4s} {str(c.get('crop') or ''):22.22s} -> {c['n']/FPS:5.1f}s {c.get('chip') or ''}")
    if a.plan_only: return
    tmp = a.tmp or tempfile.mkdtemp(prefix="abobora_"); os.makedirs(tmp, exist_ok=True)
    args = dict(src=a.src, tmp=tmp, preview=a.preview, music=a.music)
    sel = plan
    if a.only:
        lo, hi = [int(x) for x in a.only.split("-")]; sel = [c for c in plan if lo <= c["i"] <= hi]
    vid = os.path.join(tmp, "video.mp4")
    if a.remux: vid = a.remux if a.remux != "1" else vid
    else:
        with Pool(a.jobs) as pool:
            paths = pool.map(render_clip, [dict(clip=c, args=args, reuse=a.reuse) for c in sel], chunksize=1)
        if a.only: return
        lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in paths))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    if a.no_audio:
        shutil.copy(vid, a.out); return
    aud = build_audio(plan, args, tmp)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", a.out], check=True)
    print("OK", a.out)


if __name__ == "__main__":
    main()
