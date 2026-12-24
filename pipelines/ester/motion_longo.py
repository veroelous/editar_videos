#!/usr/bin/env python3
"""Vídeo longo 16:9 da Ester COM MOTION: zooms, transições, palavras-chave e palavras gigantes por trás dela.

Uso:
  python3 -I motion_longo.py --src bruto.mp4 --work work/ --plan plano.json --out out/ \
      --rvm rvm.onnx [--preview] [--workers 4] [--name "TITULO"] [--only-chunk N]

O que faz (tudo em tempo de saída, quadro a quadro, 30 fps):
  * corta pausas (mesmo critério do build_longo) e mantém trechos "nowords" (vinheta do canal) intactos;
  * zoom: base alternada entre cortes (1,00 / 1,06) + push-in lento + "punch" nos momentos de destaque;
    o centro do zoom segue o rosto (Haar, suavizado) e nunca sai do quadro (não corta braço/mão no limite);
  * transições nos capítulos: whip-pan (L/R), zoom-through e dip creme, com whoosh;
  * palavras gigantes POR TRÁS da Ester (recorte de pessoa com RobustVideoMatting, só nas janelas necessárias);
  * cartões de palavra-chave (pop), faixa de capítulo (terço inferior no topo), chamada final;
  * legenda ASS palavra a palavra, com ênfase nas palavras-chave;
  * áudio: highpass 80 Hz + compressor leve + efeitos discretos + loudnorm 2 passes (-16 LUFS, TP -1,5).
Nunca espelha, reconstrói ou aplica filtro na Ester (só reenquadramento e escurecimento leve do FUNDO).
"""
import argparse, json, math, os, re, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B

FPS = 30
TER, CRE, CAF, BEG, CLA = (0xB9, 0x6E, 0x50), (0xF5, 0xEB, 0xDD), (0x57, 0x39, 0x2F), (0xD6, 0xB9, 0x9B), (0xE8, 0xA3, 0x83)


def ease_out(x):  x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def ease_in(x):   x = min(max(x, 0.0), 1.0); return x ** 3
def ease_io(x):   x = min(max(x, 0.0), 1.0); return 3 * x * x - 2 * x ** 3
def ease_back(x):
    x = min(max(x, 0.0), 1.0); c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


# ----------------------------------------------------------------------------- sprites
def font(bold, size):
    return ImageFont.truetype(os.path.join(B.FONTS_DIR, "Archivo-Bold.ttf" if bold else "Archivo-Regular.ttf"), int(size))


def text_sprite(text, size, color, bold=True, shadow=False, pad=8):
    f = font(bold, size)
    l, t, r, b = f.getbbox(text)
    w, h = r - l + 2 * pad, b - t + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=f, fill=color + (255,))
    return im


def pill_sprite(text, size, bg, fg, sub=None, pad_x=0.7, pad_y=0.42, radius=0.30):
    f = font(True, size)
    l, t, r, b = f.getbbox(text)
    tw, th = r - l, b - t
    px, py = int(size * pad_x), int(size * pad_y)
    w, h = tw + 2 * px, th + 2 * py
    sh = int(size * 0.35)
    im = Image.new("RGBA", (w + 2 * sh, h + 2 * sh), (0, 0, 0, 0))
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((sh, sh + int(size * 0.10), sh + w, sh + h + int(size * 0.10)), int(h * radius), fill=(30, 18, 12, 110))
    shadow = shadow.filter(ImageFilter.GaussianBlur(sh * 0.45))
    im = Image.alpha_composite(im, shadow)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((sh, sh, sh + w, sh + h), int(h * radius), fill=bg + (255,))
    d.text((sh + px - l, sh + py - t), text, font=f, fill=fg + (255,))
    return im


def banner_sprite(label, title, size):
    fl, ft = font(False, size * 0.62), font(True, size)
    ll, lt, lr, lb = fl.getbbox(label); tl, tt, tr, tb = ft.getbbox(title)
    pad = int(size * 0.55)
    w = max(lr - ll, tr - tl) + 2 * pad + int(size * 0.2)
    h = (lb - lt) + (tb - tt) + 2 * pad + int(size * 0.35)
    im = Image.new("RGBA", (w, h), TER + (238,))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, int(size * 0.16), h), fill=CRE + (255,))
    d.text((pad + int(size * 0.2) - ll, pad - lt), label, font=fl, fill=BEG + (255,))
    d.text((pad + int(size * 0.2) - tl, pad + (lb - lt) + int(size * 0.35) - tt), title, font=ft, fill=CRE + (255,))
    return im


def blit(dst, sp, x, y, alpha=1.0):
    """sp = RGBA uint8 (RGB em ordem BGR já convertida). Composição com clipping."""
    h, w = sp.shape[:2]
    x0, y0 = max(int(x), 0), max(int(y), 0)
    x1, y1 = min(int(x) + w, dst.shape[1]), min(int(y) + h, dst.shape[0])
    if x1 <= x0 or y1 <= y0:
        return
    s = sp[y0 - int(y):y1 - int(y), x0 - int(x):x1 - int(x)]
    a = (s[..., 3:4].astype(np.float32) / 255.0) * alpha
    roi = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = (roi * (1 - a) + s[..., :3].astype(np.float32) * a).astype(np.uint8)


def to_bgra(im):
    a = np.array(im)
    return np.ascontiguousarray(a[..., [2, 1, 0, 3]])


def scaled(sp, s):
    if abs(s - 1) < 0.004:
        return sp
    h, w = sp.shape[:2]
    return cv2.resize(sp, (max(2, int(w * s)), max(2, int(h * s))), interpolation=cv2.INTER_LINEAR)



# ----------------------------------------------------------------------------- cartão de título (identidade da Ester)
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets")
SERIF = os.path.join(B.FONTS_DIR, "SourceSerif4-Semibold.ttf")


def spaced_sprite(text, size, color, spacing):
    f = font(True, size)
    ws = [f.getlength(ch) for ch in text]
    w = int(sum(ws) + spacing * (len(text) - 1)) + 8
    h = int(size * 1.5)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 4
    for ch, cw in zip(text, ws):
        d.text((x, 2), ch, font=f, fill=color + (255,)); x += cw + spacing
    return im


class TitleCard:
    """Cartão de abertura: creme, mãozinha da marca acenando, título em Source Serif 4 palavra a palavra, pincelada oliva."""
    def __init__(self, cfg, W, H):
        self.W, self.H, self.cfg = W, H, cfg
        k = H / 1080.0; self.k = k
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.8)) ** 2)
        base = np.array(CRE[::-1], np.float32); lite = np.array((0xFB, 0xF5, 0xEC)[::-1], np.float32)
        t = np.clip(r, 0, 1)[..., None]
        self.bg = (lite * (1 - t) + base * t).astype(np.float32)
        # faixa terracota inferior (onda suave) + oliva fina
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for col, y0, amp, ph in (((0xB9, 0x6E, 0x50), 0.90, 0.03, 0.0), ((0x73, 0x7B, 0x4C), 0.945, 0.02, 1.7)):
            pts = [(x, H * y0 + math.sin(x / W * 6.28 * 1.1 + ph) * H * amp) for x in range(0, W + 8, 8)]
            d.polygon(pts + [(W, H), (0, H)], fill=col + (255,))
        a = np.array(im); m = a[..., 3:4].astype(np.float32) / 255
        self.band = (a[..., 2::-1].astype(np.float32), m)
        # mão
        hand = Image.open(os.path.join(ASSETS, "marca", "mao.png")).convert("RGBA")
        hand = hand.crop(hand.getbbox())
        hh = int(0.37 * H); hw = int(hand.width * hh / hand.height)
        self.hand = hand.resize((hw, hh), Image.LANCZOS)
        # texto
        self.kick = to_bgra(spaced_sprite(cfg.get("kicker", "ESTER NUNES · SIMPLES ASSIM"), 0.030 * H, TER, 0.010 * H))
        words = cfg["title"].split()
        hi = {re.sub(r"[^\wÀ-ÿ]", "", x).lower() for x in cfg.get("hi", ["escondia", "apresentavam"])}
        size = 0.078 * H
        f = ImageFont.truetype(SERIF, int(size))
        lines, cur = [], []
        for wd_ in words:
            test = " ".join(cur + [wd_])
            if f.getlength(test) > 0.80 * W and cur:
                lines.append(cur); cur = []
            cur.append(wd_)
        lines.append(cur)
        self.words = []   # (sprite, x, y)
        lh = size * 1.22; y0 = 0.585 * H
        for li, ln in enumerate(lines):
            tw = f.getlength(" ".join(ln)); x = (W - tw) / 2
            for wd_ in ln:
                col = TER if re.sub(r"[^\wÀ-ÿ]", "", wd_).lower() in hi else CAF
                l_, t_, r_, b_ = f.getbbox(wd_)
                sp = Image.new("RGBA", (int(f.getlength(wd_)) + 12, int(size * 1.5)), (0, 0, 0, 0))
                ImageDraw.Draw(sp).text((6, 4), wd_, font=f, fill=col + (255,))
                self.words.append((to_bgra(sp), x - 6, y0 + li * lh))
                x += f.getlength(wd_ + " ")
        self.under_y = y0 + len(lines) * lh + 0.016 * H
        self.under_w = max(f.getlength(" ".join(ln)) for ln in lines) * 0.46

    def frame(self, kf):
        W, H, k = self.W, self.H, self.k
        t = kf / FPS
        img = self.bg.copy()
        bm = self.band[1] * (0.5 + 0.5 * ease_out(t / 0.5)); img = img * (1 - bm) + self.band[0] * bm
        img = np.clip(img, 0, 255).astype(np.uint8)
        # mão: pop + aceno (gira em torno do pulso, canto inferior esquerdo)
        sc = 0.45 + 0.55 * ease_back((t - 0.10) / 0.55) if t > 0.10 else 0.0
        if sc > 0.02:
            ang = 11 * math.sin((t - 0.55) * 2 * math.pi * 1.5) * max(0.0, 1 - max(0.0, t - 0.55) / 2.2) if t > 0.55 else 0.0
            hs = np.array(self.hand); hs = scaled(to_bgra(self.hand), sc)
            h_, w_ = hs.shape[:2]
            M = cv2.getRotationMatrix2D((w_ * 0.2, h_ * 0.9), ang, 1.0)
            pad = int(0.18 * max(h_, w_)); hs2 = cv2.copyMakeBorder(hs, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
            M[:, 2] += pad
            hr = cv2.warpAffine(hs2, M, (w_ + 2 * pad, h_ + 2 * pad), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
            blit(img, hr, W / 2 - hr.shape[1] / 2, 0.045 * H - pad * 0.3, min(1.0, t / 0.2))
        # kicker
        ka = ease_out((t - 0.45) / 0.4)
        if ka > 0:
            blit(img, self.kick, W / 2 - self.kick.shape[1] / 2, 0.505 * H + (1 - ka) * 14 * k, ka)
        # título palavra a palavra
        for i, (sp, x, y) in enumerate(self.words):
            d = t - (0.85 + 0.085 * i)
            a = ease_out(d / 0.35)
            if a > 0:
                blit(img, sp, x, y + (1 - a) * 26 * k, a)
        # pincelada oliva
        u = ease_io((t - (0.85 + 0.085 * len(self.words) + 0.25)) / 0.6)
        if u > 0:
            x0 = W / 2 - self.under_w / 2; y = self.under_y
            cv2.line(img, (int(x0), int(y)), (int(x0 + self.under_w * u), int(y - 3 * k)), (0x4C, 0x7B, 0x73), max(3, int(8 * k)), cv2.LINE_AA)
        return img


# ----------------------------------------------------------------------------- planejamento
def src2out_factory(segs):
    def f(t):
        for s in segs:
            if s["start"] - 0.3 <= t <= s["end"] + 0.05:
                return s["f0"] + max(0.0, (t - s["start"]) * FPS)
        nxt = [s for s in segs if s["start"] > t]
        return float(nxt[0]["f0"]) if nxt else float(segs[-1]["f0"] + segs[-1]["n"])
    return f


def detect_face(cap, t, cas):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, fr = cap.read()
    if not ok:
        return None
    H, W = fr.shape[:2]
    sc = 640 / W
    g = cv2.cvtColor(cv2.resize(fr, None, fx=sc, fy=sc), cv2.COLOR_BGR2GRAY)
    f = cas.detectMultiScale(g, 1.1, 6, minSize=(40, 40))
    if not len(f):
        return None
    x, y, w, h = max(f, key=lambda r: r[2] * r[3])
    return ((x + w / 2) / (W * sc), (y + h / 2) / (H * sc), w / (W * sc), h / (H * sc))


def build_plan(a):
    cfg = json.load(open(a.plan))
    cfg.setdefault("drop_words", []); cfg.setdefault("fix_words", {}); cfg.setdefault("max_gap_s", 0.8)
    wd = json.load(open(os.path.join(a.work, "transcript.json")))["words"]
    # correções por tempo (ASR): {"t":..., "w":"texto" | ""}
    for fx in cfg.get("fix_t", []):
        i = min(range(len(wd)), key=lambda k: abs(wd[k]["s"] - fx["t"]))
        if abs(wd[i]["s"] - fx["t"]) < 0.12:
            wd[i]["w"] = fx["w"] if fx["w"] else "__drop__"
    cfg["drop_words"].append("__drop__")
    audio = B.Audio(os.path.join(a.work, "audio16k.wav"))
    segs, buf = [], []
    for r in cfg["ranges"]:
        if r.get("card"):                              # cartão de título (sem vídeo-fonte)
            if buf:
                segs += B.resolve(dict(ranges=buf), wd, audio, cfg); buf = []
            k_ = len(segs)
            segs.append(dict(card=r, start=-1000.0 - 10 * k_, end=-1000.0 - 10 * k_ + r.get("dur", 3.6), words=[], speed=None,
                             edge_db=(-60, -60)))
        else:
            buf.append(r)
    if buf:
        segs += B.resolve(dict(ranges=buf), wd, audio, cfg)
    f0 = 0
    for s in segs:
        s["n"] = max(2, int(round((s["end"] - s["start"]) * FPS)))
        s["end"] = s["start"] + s["n"] / FPS
        s["f0"] = f0
        s["intro"] = bool(s.get("card")) or (not s["words"] and any(r.get("nowords") for r in cfg["ranges"]
                                            if abs(r.get("s", -1) - s["start"]) < 0.05))
        f0 += s["n"]
    total_f = f0
    s2o = src2out_factory(segs)
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    cap = cv2.VideoCapture(a.src)

    def face_at(t):
        r = detect_face(cap, t, cas)
        return r or (0.42, 0.33, 0.14, 0.2)

    def snap(e):
        if not e.get("w"):
            return e["t"]
        key = re.sub(r"[^\wÀ-ÿ]", "", e["w"]).lower()
        c = [x for x in wd if abs(x["s"] - e["t"]) <= 2.0 and re.sub(r"[^\wÀ-ÿ]", "", x["w"]).lower() == key]
        return min(c, key=lambda x: abs(x["s"] - e["t"]))["s"] if c else e["t"]

    ev = []   # eventos de tela
    for e in cfg.get("behind", []):
        fa = s2o(e["t"] - 0.12); fb = fa + e.get("dur", 2.4) * FPS
        e["t"] = snap(e); fa = s2o(e["t"] - 0.12); fb = fa + e.get("dur", 2.4) * FPS
        ev.append(dict(kind="behind", f0=fa, f1=fb, text=e["text"], face=face_at(e["t"]), dir=e.get("dir", 1)))
    for e in cfg.get("pops", []):
        fa = s2o(e["t"] - 0.05); fb = fa + e.get("dur", 1.5) * FPS
        e["t"] = snap(e); fa = s2o(e["t"] - 0.05); fb = fa + e.get("dur", 1.5) * FPS
        ev.append(dict(kind="pop", f0=fa, f1=fb, text=e["text"], face=face_at(e["t"]), style=e.get("style", "pop")))
    # capítulos -> índice do segmento que começa o capítulo
    trans = {}
    kinds = ["whip", "zoomthru", "whip", "dip"]
    chap_out = []
    for ci, c in enumerate(cfg.get("chapters", [])):
        j = min(range(len(segs)), key=lambda k: abs(segs[k]["start"] - c["t"]))
        if abs(segs[j]["start"] - c["t"]) > 1.2 or j == 0:
            print("aviso: capítulo sem corte próximo", c); continue
        k = kinds[ci % len(kinds)]
        trans[j] = dict(kind=k, dir=(-1 if (ci // 2) % 2 == 0 else 1))
        ev.append(dict(kind="banner", f0=segs[j]["f0"] + 4, f1=segs[j]["f0"] + 4 + 2.2 * FPS, text=c["title"], n=ci + 1, of=len(cfg["chapters"])))
        chap_out.append((segs[j]["f0"] / FPS, c["title"]))
    for j, sg in enumerate(segs):
        if sg.get("card"):
            trans[j] = dict(kind="dip", dir=1)
            if j + 1 < len(segs):
                trans[j + 1] = dict(kind="dip", dir=1)
    # banner de capítulo não pode sobrepor palavra gigante: se coincidir, o banner entra logo depois
    for b in [e for e in ev if e["kind"] == "banner"]:
        for g in [e for e in ev if e["kind"] == "behind"]:
            if b["f0"] < g["f1"] and g["f0"] < b["f1"]:
                d_ = b["f1"] - b["f0"]; b["f0"] = g["f1"] + 3; b["f1"] = b["f0"] + d_
    # acentos automáticos nos cortes de "parágrafo" (pausa natural longa)
    last = -999.0
    acc = ["zoomthru", "dip"]
    na = 0
    for j in range(1, len(segs)):
        if j in trans or segs[j]["intro"] or segs[j - 1]["intro"]:
            last = max(last, segs[j]["f0"] / FPS) if j in trans else last
            continue
        gap = segs[j]["start"] - segs[j - 1]["end"]
        t_out = segs[j]["f0"] / FPS
        if gap > 1.3 and t_out - last > cfg.get("accent_min_s", 28):
            trans[j] = dict(kind=acc[na % 2], dir=1); na += 1; last = t_out
    # batidas de zoom (jump-cut punch) em fim de frase nos trechos longos
    beats, lastb = [], -999
    for sg in segs:
        if sg["intro"]:
            continue
        lastb = sg["f0"]
        for (t, ws, we) in sg["words"]:
            fo = sg["f0"] + (we - sg["start"]) * FPS
            if re.search(r"[.?!]$", t) and fo - lastb >= 5.5 * FPS and sg["f0"] + sg["n"] - fo > 1.0 * FPS:
                beats.append(int(fo) + 3); lastb = fo
    # punch zooms nos destaques
    punch = [e["f0"] for e in ev if e["kind"] in ("behind", "pop")] + [s2o(t) for t in cfg.get("punch", [])]
    # chunks balanceados por quadros, cortando antes de segmentos
    nch = a.workers * 2
    target = total_f / nch
    chunks, cur, cf = [], [], 0
    for j, s in enumerate(segs):
        cur.append(j); cf += s["n"]
        if cf >= target and len(chunks) < nch - 1:
            chunks.append(cur); cur, cf = [], 0
    if cur:
        chunks.append(cur)
    # palavras na linha do tempo de saída (legenda)
    emph = {w.lower() for w in cfg.get("emph", [])}
    ow = []
    for s in segs:
        for (t, ws, we) in s["words"]:
            ow.append((t, s["f0"] / FPS + ws - s["start"], s["f0"] / FPS + we - s["start"],
                       re.sub(r"[^\wÀ-ÿ]", "", t).lower() in emph))
    # sfx
    sfx = []
    for j, tr in trans.items():
        if segs[j].get("card") or segs[j - 1].get("card"):
            continue
        sfx.append((segs[j]["f0"] / FPS - 0.18, "whoosh"))
    for sg in segs:
        if sg.get("card"):
            sfx.append((sg["f0"] / FPS + 0.10, "whoosh")); sfx.append((sg["f0"] / FPS + 1.45, "ding"))
    for e in ev:
        if e["kind"] == "behind":
            sfx.append((e["f0"] / FPS - 0.05, "whoosh"))
        elif e["kind"] == "pop":
            sfx.append((e["f0"] / FPS, "pop"))
    cap.release()
    return dict(cfg=cfg, segs=segs, beats=beats, ev=ev, trans={int(k): v for k, v in trans.items()}, punch=punch, chunks=chunks,
                total_f=total_f, words=ow, sfx=sfx, chap_out=chap_out)


# ----------------------------------------------------------------------------- render por chunk
class Matte:
    def __init__(self, path, mw):
        import onnxruntime as ort
        so = ort.SessionOptions(); so.intra_op_num_threads = 1
        self.s = ort.InferenceSession(path, so, providers=["CPUExecutionProvider"])
        self.mw = mw
        self.reset()

    def reset(self):
        self.st = [np.zeros((1, 1, 1, 1), np.float32) for _ in range(4)]

    def alpha(self, bgr):
        H, W = bgr.shape[:2]
        mh = int(round(self.mw * H / W / 2) * 2)
        sm = cv2.resize(bgr, (self.mw, mh), interpolation=cv2.INTER_AREA)
        x = (sm[..., ::-1].astype(np.float32) / 255).transpose(2, 0, 1)[None]
        ratio = np.array([min(1.0, 512 / max(self.mw, mh))], np.float32)
        fgr, pha, *self.st = self.s.run(None, {"src": x, "r1i": self.st[0], "r2i": self.st[1], "r3i": self.st[2],
                                                 "r4i": self.st[3], "downsample_ratio": ratio})
        a = cv2.resize(pha[0, 0], (W, H), interpolation=cv2.INTER_LINEAR)
        return np.clip(a, 0, 1)[..., None]


def frames_of(src, start, n, W, H):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-i", src, "-vf", f"scale={W}:{H}:flags=bicubic,fps={FPS}",
           "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=W * H * 3 * 4)
    last = None
    for _ in range(n):
        raw = p.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            if last is None:
                last = np.zeros((H, W, 3), np.uint8)
            yield last
            continue
        last = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
        yield last
    p.stdout.close(); p.wait()


def render_chunk(job):
    plan, ci, a = job["plan"], job["ci"], job["args"]
    W, H = (1280, 720) if a["preview"] else (1920, 1080)
    k = W / 1920.0
    segs, ev, trans = plan["segs"], plan["ev"], plan["trans"]
    out_path = os.path.join(a["tmp"], f"chunk{ci:02d}.mp4")
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", out_path], stdin=subprocess.PIPE)
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    need_matte = any(e["kind"] == "behind" for e in ev)
    matte = Matte(a["rvm"], 640 if a["preview"] else 960) if need_matte else None
    # sprites
    spr = {}
    for i, e in enumerate(ev):
        if e["kind"] == "behind":
            txt = e["text"].upper()
            size = 0.28 * H
            f = font(True, size)
            while f.getbbox(txt)[2] - f.getbbox(txt)[0] > 0.74 * W and size > 40:
                size *= 0.94; f = font(True, size)
            spr[i] = to_bgra(text_sprite(txt, size, CLA, True, pad=4))
        elif e["kind"] == "pop":
            cta = e.get("style") == "cta"
            spr[i] = to_bgra(pill_sprite(e["text"].upper(), 0.058 * H, CRE if cta else TER, CAF if cta else CRE))
        elif e["kind"] == "banner":
            spr[i] = to_bgra(banner_sprite(f"PARTE {e['n']} DE {e['of']}", e["text"].upper(), 0.050 * H))
    # pivô suavizado
    piv = None
    sx0 = a["intro_sx"]
    for j in job["seg_ids"]:
        sg = segs[j]
        if sg.get("card"):
            tc = TitleCard(sg["card"], W, H)
            tr_i, tr_o = trans.get(j), trans.get(j + 1)
            for kf in range(sg["n"]):
                img = tc.frame(kf)
                dip = 0.0
                if tr_i and kf < 7: dip = ease_in(1 - (kf + 1) / 7)
                if tr_o and kf >= sg["n"] - 7: dip = max(dip, ease_in((kf - (sg["n"] - 7) + 1) / 7))
                if dip > 0.01:
                    img = (img.astype(np.float32) * (1 - dip) + np.array(CRE[::-1], np.float32) * dip).astype(np.uint8)
                wr.stdin.write(img.tobytes())
            continue
        gen = frames_of(a["src"], sg["start"], sg["n"], W, H)
        if matte:
            matte.reset()
        tr_in = trans.get(j)
        tr_out = trans.get(j + 1)
        piv = None
        N = 7
        for kf, fr in enumerate(gen):
            T = sg["f0"] + kf
            if sg["intro"]:
                wr.stdin.write(fr.tobytes()); continue
            # ---- pivô (rosto)
            if kf % 10 == 0 or piv is None:
                g = cv2.cvtColor(cv2.resize(fr, (640, int(640 * H / W))), cv2.COLOR_BGR2GRAY)
                ff = cas.detectMultiScale(g, 1.1, 6, minSize=(40, 40))
                if len(ff):
                    x, y, w, h = max(ff, key=lambda r: r[2] * r[3])
                    tgt = np.array([(x + w / 2) / 640 * W, (y + h / 2) / g.shape[0] * H])
                    piv = tgt if piv is None else piv * 0.6 + tgt * 0.4
                elif piv is None:
                    piv = np.array([0.42 * W, 0.34 * H])
            # ---- zoom
            u = kf / max(sg["n"] - 1, 1)
            nb = sum(1 for b in plan["beats"] if sg["f0"] < b <= T)
            z = (1.0, 1.07, 1.035)[(j + nb) % 3] + 0.03 * u
            for pf in plan["punch"]:
                d = (T - pf) / FPS
                if 0 <= d < 2.2:
                    z += 0.075 * (ease_back(d / 0.22) if d < 0.22 else (1 - (d - 0.22) / 1.98))
            z = min(z, 1.2)
            if any(e_["kind"] == "behind" and e_["f0"] - 4 <= T < e_["f1"] for e_ in plan["ev"]):
                z = min(z, 1.10)
            ts_ = sg["start"] + kf / FPS
            for a0, a1 in plan["cfg"].get("nozoom", []):
                k_ = min(1.0, max(0.0, min(ts_ - a0, a1 - ts_) / 0.35 + 0.0))
                z = 1.0 + (z - 1.0) * (1 - k_)
            cx = 0.5 * W + 0.6 * (piv[0] - 0.5 * W)
            cy = 0.5 * H + 0.45 * (piv[1] + 0.10 * H - 0.5 * H)
            # ---- transições (tail do segmento anterior / head deste)
            shift, blur, zt, dip = 0.0, 0, 1.0, 0.0
            if tr_in and kf < N:
                p = 1 - (kf + 1) / N      # 1 -> 0
                if tr_in["kind"] == "whip": shift = tr_in["dir"] * ease_in(p) * 0.20 * W; blur = int(ease_in(p) * 0.09 * W)
                elif tr_in["kind"] == "zoomthru": zt = 1 + 0.35 * ease_in(p); blur = int(ease_in(p) * 20)
                else: dip = ease_in(p)
            if tr_out and kf >= sg["n"] - N:
                p = (kf - (sg["n"] - N) + 1) / N   # 0 -> 1
                if tr_out["kind"] == "whip": shift = -tr_out["dir"] * ease_in(p) * 0.20 * W; blur = int(ease_in(p) * 0.09 * W)
                elif tr_out["kind"] == "zoomthru": zt = 1 + 0.35 * ease_in(p); blur = int(ease_in(p) * 20)
                else: dip = ease_in(p)
            # ---- palavras gigantes por trás (composição no espaço do bruto)
            world = fr
            act = [i for i, e in enumerate(ev) if e["kind"] == "behind" and e["f0"] - 4 <= T < e["f1"]]
            if act and matte:
                i = act[0]; e = ev[i]
                al = matte.alpha(fr)
                if T >= e["f0"]:
                    d = (T - e["f0"]) / FPS; dur = (e["f1"] - e["f0"]) / FPS
                    fin, fout = ease_out(d / 0.35), 1 - ease_in((d - (dur - 0.3)) / 0.3)
                    env = min(fin, fout)
                    sp = spr[i]
                    s_ = 0.88 + 0.12 * fin
                    sp2 = scaled(sp, s_)
                    fcx, fcy, fw, fh = e["face"]
                    amp = min(0.24 * W, max(0.0, (W - sp.shape[1]) / 2 - 0.03 * W))
                    xc = fcx * W + e["dir"] * (-amp + 2 * amp * ease_io(d / dur))
                    xc = min(max(xc, sp2.shape[1] / 2 + 0.02 * W), W - sp2.shape[1] / 2 - 0.02 * W)
                    sph = sp2.shape[0]
                    yc = max((fcy - fh / 2) * H - 0.04 * H + 0.30 * sph - sph / 2, sph / 2 + 0.10 * H)
                    bg = fr.astype(np.float32) * (1 - 0.20 * env)
                    layer = bg.astype(np.uint8)
                    blit(layer, sp2, xc - sp2.shape[1] / 2, yc - sp2.shape[0] / 2, alpha=min(1.0, env * 1.05))
                    world = (fr.astype(np.float32) * al + layer.astype(np.float32) * (1 - al)).astype(np.uint8)
            # ---- warp (centro limitado para nunca sair do quadro)
            def warp(img0, zz, shx=0.0):
                if zz <= 1.001 and not shx:
                    return img0
                tx = min(0.0, max(0.5 * W - zz * cx, W - zz * W))
                ty = min(0.0, max(0.5 * H - zz * cy, H - zz * H))
                M = np.float32([[zz, 0, tx + shx], [0, zz, ty]])
                return cv2.warpAffine(img0, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            if zt > 1.001:
                img = (sum(warp(world, z * (1 + (zt - 1) * m)).astype(np.float32) for m in (1.0, 1.04, 1.08)) / 3).astype(np.uint8)
            else:
                img = warp(world, z, shift)
            if blur > 2:
                kk = blur | 1
                img = cv2.blur(img, (kk, 1)) if (tr_in and tr_in["kind"] == "whip") or (tr_out and tr_out["kind"] == "whip") else cv2.GaussianBlur(img, (kk, kk), 0)
            # ---- sobreposições em tela
            for i, e in enumerate(ev):
                if not (e["f0"] <= T < e["f1"]) or e["kind"] == "behind":
                    continue
                d = (T - e["f0"]) / FPS; dur = (e["f1"] - e["f0"]) / FPS
                sp = spr[i]
                if e["kind"] == "pop":
                    fcx = e["face"][0]
                    right = fcx < 0.52
                    if e.get("style") == "cta":
                        right = True
                    s_in = 0.55 + 0.45 * ease_back(d / 0.30)
                    s_out = 1 - 0.15 * ease_in((d - (dur - 0.2)) / 0.2)
                    al_ = min(ease_out(d / 0.12), 1 - ease_in((d - (dur - 0.2)) / 0.2))
                    sp2 = scaled(sp, s_in * s_out)
                    x = (W - sp2.shape[1] - 0.035 * W) if right else 0.035 * W
                    y = 0.075 * H + (sp.shape[0] - sp2.shape[0]) / 2
                    blit(img, sp2, x + (sp.shape[1] - sp2.shape[1]) / 2 * (0 if right else 1) * 0, y, al_)
                elif e["kind"] == "banner":
                    off = 1 - ease_out(d / 0.35)
                    off2 = ease_in((d - (dur - 0.3)) / 0.3)
                    x = -sp.shape[1] * max(off, off2) + 0.0 * W
                    blit(img, sp, x, 0.045 * H, 1.0)
            if dip > 0.01:
                img = (img.astype(np.float32) * (1 - dip) + np.array(CRE[::-1], np.float32) * dip).astype(np.uint8)
            wr.stdin.write(img.tobytes())
    wr.stdin.close(); wr.wait()
    return out_path


# ----------------------------------------------------------------------------- legendas e áudio
def make_ass(path, words, total, cap_mv):
    cap, outline, hi = B.bgr(B.PAL["CREME"]), B.bgr(B.PAL["CAFE"]), B.bgr(B.DESTAQUE_CLARO)
    ev = []
    blocks, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        txt = " ".join(x[0] for x in cur)
        nxt = words[i + 1] if i + 1 < len(words) else None
        end_s = re.search(r"[.?!…]$", w[0]) is not None
        gap = (nxt[1] - w[2]) if nxt else 9
        too = nxt is not None and len(txt) + 1 + len(nxt[0]) > 34
        if end_s or gap > 0.5 or too or len(cur) >= 7:
            blocks.append(cur); cur = []
    if cur:
        blocks.append(cur)
    for bi, blk in enumerate(blocks):
        nxt_s = blocks[bi + 1][0][1] if bi + 1 < len(blocks) else total
        for j, w in enumerate(blk):
            s = (blk[0][1] - 0.04) if j == 0 else w[1]
            e = blk[j + 1][1] if j + 1 < len(blk) else min(w[2] + 0.35, nxt_s - 0.02)
            e = max(e, s + 0.06)
            parts = []
            for k, x in enumerate(blk):
                col = hi if (k == j or x[3]) else cap
                if k == j and x[3]:
                    parts.append("{\\1c" + col + "\\fscx118\\fscy118\\b1}" + x[0] + "{\\fscx100\\fscy100\\b0}")
                elif k == j:
                    parts.append("{\\1c" + col + "\\fscx106\\fscy106}" + x[0] + "{\\fscx100\\fscy100}")
                else:
                    parts.append("{\\1c" + col + ("\\b1" if x[3] else "") + "}" + x[0] + ("{\\b0}" if x[3] else ""))
            anim = "{\\fad(50,0)\\fscx94\\fscy94\\t(0,110,\\fscx100\\fscy100)}" if j == 0 else ""
            ev.append(f"Dialogue: 2,{B.ts(s)},{B.ts(e)},Cap,,0,0,0,,{anim}{' '.join(parts)}")
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{B.FONT_CAP},62,{cap},{cap},{outline},&H80000000&,0,0,0,0,100,100,0,0,1,5,2,2,160,160,{cap_mv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    open(path, "w", encoding="utf-8").write(hdr + "\n".join(ev) + "\n")


def build_audio(plan, a, tmp):
    segs = plan["segs"]
    # memória baixa: extrai o áudio uma vez para WAV e monta em lotes de 20 recortes (um grafo único com centenas de atrim estoura a RAM)
    wav_src = os.path.join(tmp, "src_audio.wav")
    if not os.path.exists(wav_src) or os.path.getsize(wav_src) < 1000000:
        B.sh(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", wav_src])
    veq = ("adeclip,highpass=f=90,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=0.9:g=4,equalizer=f=5200:t=q:w=0.9:g=3,"
           "aexciter=level_in=1:level_out=1:amount=1.6:drive=8:blend=0:freq=5500:ceil=10000") if plan["cfg"].get("voice_eq") else "highpass=f=80"
    parts, BATCH = [], 20
    for b0 in range(0, len(segs), BATCH):
        lines, labels = [], []
        for i in range(b0, min(b0 + BATCH, len(segs))):
            s = segs[i]; d = s["n"] / FPS
            if s.get("card"):
                lines.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{d:.4f},asetpts=PTS-STARTPTS[a{i}]")
            else:
                lines.append(f"[0:a]atrim=start={s['start']:.4f}:end={s['start'] + d:.4f},asetpts=PTS-STARTPTS,"
                             f"afade=t=in:st=0:d=0.02,afade=t=out:st={max(d - 0.02, 0):.4f}:d=0.02[a{i}]")
            labels.append(f"[a{i}]")
        lines.append("".join(labels) + f"concat=n={len(labels)}:v=0:a=1[o]")
        script = os.path.join(tmp, f"audio_graph_{b0:04d}.txt"); open(script, "w").write(";\n".join(lines))
        part = os.path.join(tmp, f"voz_part_{b0:04d}.wav")
        B.sh(["ffmpeg", "-v", "error", "-y", "-i", wav_src, "-filter_complex_script", script, "-map", "[o]", "-ac", "2", "-ar", "48000",
              "-c:a", "pcm_s16le", part])
        parts.append(part)
    lst = os.path.join(tmp, "voz_parts.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
    cat = os.path.join(tmp, "voz_cat.wav")
    B.sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", cat])
    base = os.path.join(tmp, "voz.wav")
    B.sh(["ffmpeg", "-v", "error", "-y", "-i", cat, "-af", veq, "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", base])
    comp = "acompressor=threshold=-22dB:ratio=2:attack=20:release=250:makeup=1"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", base, "-af", f"{comp},volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    mv = re.search(r"max_volume:\s*(-?[\d.]+) dB", r.stderr)
    vp = float(mv.group(1)) if mv else -3.0
    sfx_wav = os.path.join(tmp, "sfx.wav")
    B.build_sfx_track(plan["sfx"], plan["total_f"] / FPS, vp, sfx_wav)
    mix = os.path.join(tmp, "mix.wav")
    B.sh(["ffmpeg", "-v", "error", "-y", "-i", base, "-i", sfx_wav, "-filter_complex",
          f"[0:a]{comp}[v];[1:a]aformat=sample_rates=48000:channel_layouts=stereo[s];[v][s]amix=inputs=2:duration=first:normalize=0[m]",
          "-map", "[m]", "-c:a", "pcm_s16le", "-ar", "48000", mix])
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", mix, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    ln = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.84:level=0")
    fin = os.path.join(tmp, "audio_final.wav")
    B.sh(["ffmpeg", "-v", "error", "-y", "-i", mix, "-af", ln, "-c:a", "pcm_s16le", "-ar", "48000", fin])
    return fin


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True); ap.add_argument("--work", required=True)
    ap.add_argument("--plan", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--rvm", required=True)
    ap.add_argument("--preview", action="store_true"); ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--name", default="video_longo_motion"); ap.add_argument("--reuse", action="store_true")
    ap.add_argument("--only-chunk", type=int, default=None)
    a = ap.parse_args()
    tmp = os.path.join(a.out, "_tmp_motion"); os.makedirs(tmp, exist_ok=True)
    plan = build_plan(a)
    json.dump(dict(chapters=plan["chap_out"], total_s=plan["total_f"] / FPS, n_seg=len(plan["segs"]),
                   events=[{k: v for k, v in e.items() if k not in ("face",)} for e in plan["ev"]]),
              open(os.path.join(a.out, a.name + "_plano_saida.json"), "w"), ensure_ascii=False, indent=1)
    print(f"{len(plan['segs'])} segmentos, {plan['total_f'] / FPS:.1f}s, {len(plan['ev'])} eventos, {len(plan['trans'])} transições, "
          f"{len(plan['chunks'])} chunks", flush=True)
    args = dict(src=a.src, preview=a.preview, tmp=tmp, rvm=a.rvm, intro_sx=0)
    jobs = [dict(plan=plan, ci=i, seg_ids=c, args=args) for i, c in enumerate(plan["chunks"])]
    if a.only_chunk is not None:
        jobs = [jobs[a.only_chunk]]
    todo = [j for j in jobs if not (a.reuse and os.path.exists(os.path.join(tmp, f"chunk{j['ci']:02d}.mp4")))]
    with Pool(a.workers) as p:
        for done in p.imap_unordered(render_chunk, todo):
            print("chunk ok", done, flush=True)
    if a.only_chunk is not None:
        return
    lst = os.path.join(tmp, "chunks.txt")
    open(lst, "w").write("\n".join(f"file '{os.path.join(tmp, f'chunk{j['ci']:02d}.mp4')}'" for j in jobs))
    video = os.path.join(tmp, "video_sem_audio.mp4")
    B.sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video])
    audio = build_audio(plan, a, tmp)
    ass = os.path.join(tmp, "legendas.ass")
    make_ass(ass, plan["words"], plan["total_f"] / FPS, plan["cfg"].get("cap_marginv", 50))
    final = os.path.join(a.out, f"{a.name}{' (previa 720p)' if a.preview else ''}.mp4")
    B.sh(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", audio, "-vf", f"ass={ass}:fontsdir={B.FONTS_DIR}",
          "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "medium", "-crf", "27" if a.preview else "18",
          "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", final])
    print(f"pronto: {final} ({plan['total_f'] / FPS:.1f}s)", flush=True)
    for t, title in plan["chap_out"]:
        print(f"{int(t // 60)}:{int(t % 60):02d} {title}")


if __name__ == "__main__":
    main()
