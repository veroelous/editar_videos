"""Vídeo-aula 16:9 para YouTube (Desenvolve Mais) — ritmo, zooms, capítulos, painéis didáticos com ícones.
Uso: aula.py <chunk> <nchunks> <out.mp4> [t0 t1]   (tempos de saída, para prévia)
Base: edit/base_fast.mov (fala acelerada SP×). Tempos dos eventos = palavras da transcrição / SP."""
import json, sys, os, math, bisect, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, "/home/user/editar_videos/pipelines/efeitos")
import fx
from fx import F, eo, eio, back, pr, tw, with_alpha, text_sprite, blur_reveal

D = os.environ.get("PROJ", "/home/user/editar_videos/brutos/aula"); E = f"{D}/edit"; ICONS = f"{E}/icons"
W, H, FPS = 1920, 1080, 30
SP = float(os.environ.get("SP", 1.15))          # 1.0 = sem acelerar (base = bruto.mp4)
BASE = os.environ.get("BASE", f"{E}/base_fast.mov")
PRO = os.environ.get("PRO", "") == "1"          # gradação de cinema (pro.py) + texto atrás da pessoa
BGDIM = float(os.environ.get("BGDIM", 0))       # >0 (com PRO=1): escurece e desfoca só o fundo (ex.: marca de outro contexto projetada atrás)
END_CARD = 20.0
PAL = dict(bg=(14, 16, 26), ink=(255, 255, 255), accent=(43, 107, 251), cream=(255, 211, 77), glow=(43, 107, 251), muted=(170, 175, 190))
GOLD, BLUE, INK, MUTED = PAL["cream"], PAL["accent"], PAL["ink"], PAL["muted"]
WS = json.load(open(f"{E}/transcripts/bruto.json"))["words"]
BASE_DUR = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", BASE]).decode())
TOTAL = BASE_DUR + END_CARD

def Wt(i): return WS[i]["start"] / SP
def We(i): return WS[i]["end"] / SP
def find(txt, lo, hi):
    for i in list(range(lo, hi + 1)) + list(range(max(0, lo - 25), lo)) + list(range(hi + 1, hi + 40)):
        if 0 <= i < len(WS) and WS[i]["text"].lower().strip(".,?!:;").startswith(txt.lower()):
            return i
    raise KeyError((txt, lo, hi))
def at(txt, lo, hi, d=-0.05): return Wt(find(txt, lo, hi)) + d

# ------------------------------------------------------------------ rosto (suavizado) para zoom
FA = json.load(open(f"{E}/faces.json"))
ft = np.array([f[0] / SP for f in FA]); fcx = np.array([f[1] for f in FA]); fcy = np.array([f[2] for f in FA])
def smooth(a, n=9):
    k = np.ones(n) / n; return np.convolve(np.pad(a, (n // 2, n // 2), mode="edge"), k, mode="valid")
fcx, fcy = smooth(fcx), smooth(fcy)
def face(t):
    return float(np.interp(t, ft, fcx)), float(np.interp(t, ft, fcy))

# ------------------------------------------------------------------ zoom por frase (ritmo)
phr, cur = [], []
for i, w in enumerate(WS):
    if cur and w["start"] - WS[i - 1]["end"] >= 0.6: phr.append(cur); cur = []
    cur.append(w)
phr.append(cur)
EMPH = ("?", "grava", "presta atenção", "ferrou", "cabeça de dono", "pra onde", "vida só", "chama ele", "meu deus", "pelo amor")
ZK = []  # (t, nível, duração da transição)
acc, lvl = 0.0, 1.0
for ph in phr:
    t0 = ph[0]["start"] / SP; txt = " ".join(w["text"] for w in ph).lower(); dur = (ph[-1]["end"] - ph[0]["start"]) / SP
    if dur < 5 and any(k in txt for k in EMPH):
        ZK.append((t0, 1.30, 0.22)); acc = 99; continue
    acc += dur
    if acc > 7:
        lvl = 1.14 if lvl == 1.0 else 1.0; acc = 0; ZK.append((t0, lvl, 0.7))
    elif ZK and ZK[-1][1] > 1.2:
        ZK.append((t0, lvl, 0.5))
# cortes do master (edit/cuts.json): troca seca de enquadramento no corte para esconder o pulo
if os.path.exists(f"{E}/cuts.json"):
    zk = []; last_t = -9; lv_now = 1.0
    keys = sorted([(z[0], "z", z) for z in ZK] + [(c / SP, "c", None) for c in json.load(open(f"{E}/cuts.json"))], key=lambda x: x[0])
    for tt, kind, z in keys:
        if kind == "z":
            if z[2] > 0.3 and z[1] < 1.2 and z[1] == lv_now: continue
            zk.append(z); last_t = tt
            if z[1] < 1.2: lv_now = z[1]
        elif tt - last_t > 1.2 and not (zk and zk[-1][1] > 1.2):
            lv_now = 1.14 if lv_now == 1.0 else 1.0; zk.append((tt, lv_now, 0.001)); last_t = tt
    ZK = zk
ZT = [z[0] for z in ZK]
def zoom_at(t):
    k = bisect.bisect_right(ZT, t) - 1
    if k < 0: return 1.0
    prev = ZK[k - 1][1] if k > 0 else 1.0; t0, lv, d = ZK[k]
    return prev + (lv - prev) * eio(pr(t, t0, d))

# ------------------------------------------------------------------ roteiro gráfico
EV = []
def ev(kind, t0, t1, **kw): EV.append(dict(kind=kind, t0=t0, t1=t1, **kw))
def P(t0, t1, title, kicker="", items=(), **kw): ev("panel", t0, t1, title=title, kicker=kicker, items=list(items), **kw)
def row(t, icon, text, sub=""): return dict(t=t, k="row", icon=icon, text=text, sub=sub)
def num(t, n, icon, text, sub=""): return dict(t=t, k="num", n=n, icon=icon, text=text, sub=sub)
def chip(t, text): return dict(t=t, k="chip", text=text)
def bubble(t, text): return dict(t=t, k="bubble", text=text)
def hand(t, text, note=None, note_t=None, circle_t=None, dur=None): return dict(t=t, k="hand", text=text, note=note, note_t=note_t, circle_t=circle_t, dur=dur)
def stmt(t0, t1, lines): ev("statement", t0, t1, lines=lines)
def pop(t0, t1, icon, label): ev("pop", t0, t1, icon=icon, label=label)
CH_T = []
END_TXT = ("Existe uma", "vida só.")
ROTEIRO = os.environ.get("ROTEIRO", f"{os.path.dirname(os.path.abspath(__file__))}/roteiros/trabalha_e_nao_cresce.py")
exec(open(ROTEIRO).read())
EV.sort(key=lambda e: e["t0"])
_pn = [e for e in EV if e["kind"] == "panel"]
for a_, b_ in zip(_pn, _pn[1:]):
    if b_["t0"] - a_["t1"] < 0.4: a_["t1"] = b_["t0"]; a_["join_next"] = True; b_["join_prev"] = True

# ------------------------------------------------------------------ helpers de desenho
_ic = {}
def icon(name, size):
    k = (name, size)
    if k not in _ic: _ic[k] = Image.open(f"{ICONS}/{name}.png").convert("RGBA").resize((size, size), Image.LANCZOS)
    return _ic[k]
def wrap(text, font, maxw):
    out, cur = [], ""
    for w in text.split():
        c = (cur + " " + w).strip()
        if tw(c, font) > maxw and cur: out.append(cur); cur = w
        else: cur = c
    if cur: out.append(cur)
    return out
def shadow_box(size, radius, alpha=110, blur=18, off=12):
    w, h = size; im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([40, 40 + off, w + 40, h + 40 + off], radius=radius, fill=(0, 0, 0, alpha))
    return im.filter(ImageFilter.GaussianBlur(blur))

# ------------------------------------------------------------------ enquadramento
def crop_box(t, z, aspect=W / H, extra_y=0.0):
    cx, cy = face(t); sw, sh = 1920, 1080
    h = sh / z; w = h * aspect
    if w > sw: w = sw; h = w / aspect
    x0 = cx * sw - w / 2; y0 = cy * sh - h * (0.42 + extra_y)
    x0 = min(max(0, x0), sw - w); y0 = min(max(0, y0), sh - h)
    return (x0, y0, x0 + w, y0 + h)
CARD = (1080, 70, 1860, 1010)   # pessoa no layout de painel
PANEL = (60, 70, 1030, 1010)

def render_panel(t, e):
    pw, ph = PANEL[2] - PANEL[0], PANEL[3] - PANEL[1]
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = 40
    if e["kicker"]:
        spr, pad = text_sprite(" ".join(e["kicker"].upper()), F("Inter-Bold", 24), BLUE + (255,), shadow=False)
        im.alpha_composite(blur_reveal(spr, eo(pr(t, e["t0"] + 0.15, 0.35))), (48 - pad, y - pad)); y += 44
    ft = F("InterDisplay-ExtraBold", 66); lines = wrap(e["title"], ft, pw - 100)
    for j, l in enumerate(lines):
        spr, pad = text_sprite(l, ft, INK + (255,), shadow=False)
        im.alpha_composite(blur_reveal(spr, eo(pr(t, e["t0"] + 0.25 + 0.08 * j, 0.35))), (48 - pad, y - pad)); y += 76
    y += 26
    d.rounded_rectangle([48, y - 14, 140, y - 8], radius=3, fill=GOLD + (int(255 * eo(pr(t, e["t0"] + 0.4, 0.4))),))
    y += 18; cx_chip, cy_chip = 48, None
    for it in e["items"]:
        if t < it["t"] - 0.05: continue
        k = eo(pr(t, it["t"] - 0.05, 0.35)); dy = int(24 * (1 - k)); a = k
        if it["k"] in ("row", "num"):
            if cy_chip is not None: y = cy_chip + 84; cy_chip = None
            x = 48
            if it["k"] == "num":
                r = 30; kk = back(pr(t, it["t"] - 0.05, 0.3), 2.2)
                d.ellipse([x + 30 - r * kk, y + 44 - r * kk, x + 30 + r * kk, y + 44 + r * kk], fill=BLUE + (255,))
                if kk > 0.7:
                    fn = F("InterDisplay-Black", 34); bb = fn.getbbox(str(it["n"])); d.text((x + 30 - (bb[2] - bb[0]) / 2 - bb[0], y + 44 - (bb[3] - bb[1]) / 2 - bb[1]), str(it["n"]), font=fn, fill=(255, 255, 255, 255))
                x += 76
            ic = icon(it["icon"], 96); s = max(1, int(96 * back(pr(t, it["t"] - 0.05, 0.35), 2.0)))
            im.alpha_composite(with_alpha(ic.resize((s, s), Image.LANCZOS), a), (int(x + 46 - s / 2), int(y + 48 - s / 2 + dy)))
            tx = x + 118; fb = F("InterDisplay-Bold", 46); fs = F("Inter-Medium", 31)
            tl = wrap(it["text"], fb, pw - tx - 40); sl = wrap(it["sub"], fs, pw - tx - 40) if it["sub"] else []
            hh = len(tl) * 54 + len(sl) * 38; ty = y + 48 - min(hh, 92) / 2; top = ty
            for l in tl:
                spr, pad = text_sprite(l, fb, INK + (255,), shadow=False); im.alpha_composite(blur_reveal(spr, k), (int(tx - pad), int(ty - pad + dy))); ty += 54
            for l in sl:
                spr, pad = text_sprite(l, fs, GOLD + (255,), shadow=False); im.alpha_composite(blur_reveal(spr, k), (int(tx - pad), int(ty - pad + dy))); ty += 38
            y += max(108, int(top - y) + hh + 22)
        elif it["k"] == "chip":
            fc = F("Inter-Bold", 34); cw = tw(it["text"], fc) + 52
            if cy_chip is None: cy_chip = y + 6; cx_chip = 48
            if cx_chip + cw > pw - 40: cx_chip = 48; cy_chip += 74
            kk = back(pr(t, it["t"] - 0.05, 0.3), 2.0)
            box = Image.new("RGBA", (cw, 60), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
            bd.rounded_rectangle([0, 0, cw - 1, 59], radius=30, fill=BLUE + (235,)); bd.text((26, 9), it["text"], font=fc, fill=(255, 255, 255, 255))
            if kk < 1: box = box.resize((max(1, int(cw * kk)), max(1, int(60 * kk))), Image.BICUBIC)
            im.alpha_composite(with_alpha(box, min(1, a * 1.5)), (int(cx_chip + cw / 2 - box.width / 2), int(cy_chip + 28 - box.height / 2)))
            cx_chip += cw + 14
        elif it["k"] == "bubble":
            fb = F("Inter-SemiBold", 40); ls = wrap(it["text"], fb, pw - 220); bh = len(ls) * 50 + 36; bw = max(tw(l, fb) for l in ls) + 56
            bx = 48; d.rounded_rectangle([bx, y + dy, bx + bw, y + bh + dy], radius=26, fill=(255, 255, 255, int(240 * a)))
            d.polygon([(bx + 30, y + bh + dy), (bx + 60, y + bh + dy), (bx + 26, y + bh + 24 + dy)], fill=(255, 255, 255, int(240 * a)))
            for j, l in enumerate(ls): d.text((bx + 28, y + 14 + j * 50 + dy), l, font=fb, fill=(20, 22, 30, int(255 * a)))
            y += bh + 44
        elif it["k"] == "diagram":
            kd = pr(t, it["t"], 2.2); ay = y + 300; ax, bx = 120, pw - 140
            for (px, lab, tt) in [(ax, "A", it["t"]), (bx, "B", it["t"] + 1.0)]:
                kk = back(pr(t, tt, 0.35), 2.0)
                if kk <= 0: continue
                s = int(110 * kk); im.alpha_composite(icon("round_pushpin", 110).resize((max(1, s), max(1, s))), (int(px - s / 2), int(ay - s)))
                fl = F("InterDisplay-Black", 56); d.text((px - tw(lab, fl) / 2, ay + 20), lab, font=fl, fill=(GOLD if lab == "B" else INK) + (255,))
            n = 18
            for j in range(n):
                if j / n > eio(cl_(kd * 1.2 - 0.2)): break
                xx = ax + 60 + (bx - ax - 120) * j / (n - 1); yy = ay - 50 - 70 * math.sin(math.pi * j / (n - 1))
                d.ellipse([xx - 6, yy - 6, xx + 6, yy + 6], fill=(255, 255, 255, 200))
            if t > it["t"] + 1.6:
                kq = back(pr(t, it["t"] + 1.6, 0.35), 2.0); fq = F("InterDisplay-Black", int(90 * max(0.1, kq)))
                d.text(((ax + bx) / 2 - tw("?", fq) / 2, ay - 230), "?", font=fq, fill=GOLD + (255,))
                fs = F("Inter-SemiBold", 32); s = "o que tem no meio do caminho?"
                d.text(((ax + bx) / 2 - tw(s, fs) / 2, ay + 120), s, font=fs, fill=INK + (int(255 * kq),) if kq <= 1 else INK + (255,))
            y += 420
    return im

# ------------------------------------------------------------------ folha de papel com escrita à mão (exercícios)
HANDF = "/home/user/editar_videos/pipelines/efeitos/fonts/Caveat-Bold.ttf"
_hf = {}
def HF(size):
    if size not in _hf: _hf[size] = ImageFont.truetype(HANDF, size)
    return _hf[size]
INKP, REDP = (26, 36, 84), (205, 52, 44)
_sheet = {}
def paper_sheet(size):
    if size not in _sheet:
        pw, ph = size; im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=18, fill=(250, 247, 238, 255))
        for y in range(206, ph - 30, 86): d.line([(40, y), (pw - 40, y)], fill=(150, 180, 225, 150), width=2)
        d.line([(112, 30), (112, ph - 30)], fill=(225, 120, 120, 170), width=2)
        noise = (np.random.default_rng(7).normal(0, 4, (ph, pw)).clip(-10, 10)).astype(np.int16)
        a = np.array(im).astype(np.int16); a[..., :3] = (a[..., :3] + noise[..., None]).clip(0, 255); im = Image.fromarray(a.astype(np.uint8), "RGBA")
        _sheet[size] = im
    return _sheet[size]
def write_on(im, txt, font, col, x, y, p):
    if p <= 0: return None
    bb = font.getbbox(txt); w, h = bb[2] + 8, bb[3] + 12
    spr = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(spr).text((0, 0), txt, font=font, fill=col + (255,))
    cw = max(1, int(w * min(1, p))); im.alpha_composite(spr.crop((0, 0, cw, h)), (int(x), int(y)))
    return (x + cw, y + h * 0.75) if p < 1 else None
def render_paper(t, e):
    pw, ph = PANEL[2] - PANEL[0], PANEL[3] - PANEL[1]
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(im); tip = None
    if e["kicker"]:
        spr, pad = text_sprite(" ".join(e["kicker"].upper()), F("Inter-Bold", 24), BLUE + (255,), shadow=False)
        im.alpha_composite(blur_reveal(spr, eo(pr(t, e["t0"] + 0.15, 0.35))), (140 - pad, 40 - pad))
    tp = write_on(im, e["title"], HF(78), INKP, 140, 70, pr(t, e["t0"] + 0.3, 0.035 * len(e["title"]) + 0.3)); tip = tip or tp
    y = 206 - 76
    y += 86
    for it in e["items"]:
        if t < it["t"]: y += 86; continue
        sz = 64
        while sz > 40 and HF(sz).getbbox(it["text"])[2] > pw - 140 - (170 if it.get("note") is not None else 50): sz -= 2
        fnt = HF(sz)
        dur = it.get("dur") or 0.04 * len(it["text"]) + 0.3
        tp = write_on(im, it["text"], fnt, INKP, 140, y + 8, pr(t, it["t"], dur)); tip = tp or tip
        if it.get("note") is not None and it.get("note_t") is not None and t >= it["note_t"]:
            tp = write_on(im, str(it["note"]), HF(76), REDP, pw - 150, y, pr(t, it["note_t"], 0.35)); tip = tp or tip
        if it.get("circle_t") is not None and t >= it["circle_t"]:
            kc = eio(pr(t, it["circle_t"], 0.7)); bb = fnt.getbbox(it["text"])
            box = [118, y + 4, 140 + bb[2] + 28, y + 86]
            d.arc(box, start=200, end=200 + 360 * kc, fill=REDP + (255,), width=5)
        y += 86
    if tip:
        pen = icon("pencil", 92).rotate(0); im.alpha_composite(pen, (int(tip[0] - 14), int(tip[1] - 80)))
    return im
def cl_(x): return 0.0 if x < 0 else 1.0 if x > 1 else x

def bg_blur(src):
    s = src.resize((96, 54), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BICUBIC)
    return Image.blend(s, Image.new("RGB", (W, H), PAL["bg"]), 0.55)

def compose_panel(src, t, e):
    """Transição tela cheia → (pessoa em card à direita + painel à esquerda)."""
    kin = 1.0 if e.get("join_prev") else eio(pr(t, e["t0"], 0.55)); kout = 0.0 if e.get("join_next") else eio(pr(t, e["t1"] - 0.55, 0.55)); k = min(kin, 1 - kout)
    z = zoom_at(t)
    full_box = crop_box(t, z); cw, ch = CARD[2] - CARD[0], CARD[3] - CARD[1]
    card_src = crop_box(t, 1.0 + (z - 1.0) * 0.8, aspect=cw / ch)
    sb = tuple(full_box[j] + (card_src[j] - full_box[j]) * k for j in range(4))
    db = (0 + (CARD[0] - 0) * k, 0 + (CARD[1] - 0) * k, W + (CARD[2] - W) * k, H + (CARD[3] - H) * k)
    out = bg_blur(src).convert("RGBA") if k > 0.01 else Image.new("RGBA", (W, H))
    dw, dh = int(db[2] - db[0]), int(db[3] - db[1])
    piece = src.resize((dw, dh), Image.BICUBIC, box=sb).convert("RGBA")
    r = int(36 * k)
    if r > 0:
        out.alpha_composite(shadow_box((dw, dh), r, alpha=int(140 * k)), (int(db[0]) - 40, int(db[1]) - 40))
        m = Image.new("L", (dw, dh), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, dw - 1, dh - 1], radius=r, fill=255)
        out.paste(piece, (int(db[0]), int(db[1])), m)
        ImageDraw.Draw(out).rounded_rectangle([db[0], db[1], db[2], db[3]], radius=r, outline=(255, 255, 255, int(60 * k)), width=2)
    else:
        out.paste(piece, (int(db[0]), int(db[1])))
    if k > 0.02:
        pnl = render_paper(t, e) if e.get("paper") else render_panel(t, e); pw, ph = pnl.size
        if e.get("join_next"): pnl = with_alpha(pnl, 1 - pr(t, e["t1"] - 0.25, 0.25))
        if e.get("paper"):
            glass = paper_sheet((pw, ph)).copy(); out.alpha_composite(shadow_box((pw, ph), 18, alpha=int(150 * k)), (PANEL[0] - 40 - int(80 * (1 - k)), PANEL[1] - 40))
        else:
            glass = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); ImageDraw.Draw(glass).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=36, fill=(10, 12, 22, 170), outline=(255, 255, 255, 40), width=2)
        glass.alpha_composite(pnl); x = PANEL[0] - int(80 * (1 - k))
        out.alpha_composite(with_alpha(glass, k), (x, PANEL[1]))
    return out

def full_frame(src, t):
    return src.resize((W, H), Image.BICUBIC, box=cam_box(t)).convert("RGBA")

def draw_statement(frame, layer, t, e):
    lines = e["lines"]; fbig = F("InterDisplay-ExtraBold", 64); fsm = F("Inter-SemiBold", 36)
    ws = [tw(l, fsm if s == "small" else fbig) for l, s in lines]; bw = max(ws) + 120; bh = 60 + sum(52 if s == "small" else 82 for _, s in lines)
    k = eo(pr(t, e["t0"], 0.35)) * (1 - eo(pr(t, e["t1"] - 0.35, 0.35)))
    x0 = (W - bw) // 2; y0 = H - bh - 60 + int(40 * (1 - k))
    frame = fx.glass_panel(frame, (x0, y0, x0 + bw, y0 + bh), t, e["t0"], e["t1"], tint=(12, 14, 24), alpha=0.6, blur=26)
    y = y0 + 30
    for j, (l, s) in enumerate(lines):
        f = fsm if s == "small" else fbig; col = GOLD if s == "gold" else (MUTED if s == "small" else INK)
        spr, pad = text_sprite(l, f, col + (255,)); spr = with_alpha(blur_reveal(spr, eo(pr(t, e["t0"] + 0.12 + 0.15 * j, 0.35))), k)
        layer.alpha_composite(spr, (int(W / 2 - spr.width / 2), int(y - pad))); y += 52 if s == "small" else 82
    return frame

def draw_pop(layer, t, e):
    k = back(pr(t, e["t0"], 0.4), 1.8); ko = eo(pr(t, e["t1"] - 0.35, 0.35)); a = min(1, k) * (1 - ko)
    cx, _ = face(t); side = 330 if cx > 0.45 else W - 330; y = 420 + 10 * math.sin((t - e["t0"]) * 2.5)
    s = max(1, int(190 * k)); g = Image.new("RGBA", (420, 420), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([60, 60, 360, 360], fill=GOLD + (70,))
    layer.alpha_composite(with_alpha(g.filter(ImageFilter.GaussianBlur(40)), a), (int(side - 210), int(y - 210)))
    layer.alpha_composite(with_alpha(icon(e["icon"], 190).resize((s, s), Image.LANCZOS), a), (int(side - s / 2), int(y - s / 2)))
    fl = F("InterDisplay-Bold", 38); lw = tw(e["label"], fl) + 56; kl = eo(pr(t, e["t0"] + 0.25, 0.3))
    pill = Image.new("RGBA", (lw, 66), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill); pd.rounded_rectangle([0, 0, lw - 1, 65], radius=33, fill=(12, 14, 24, 220)); pd.text((28, 10), e["label"], font=fl, fill=GOLD + (255,))
    layer.alpha_composite(with_alpha(pill, kl * (1 - ko)), (int(side - lw / 2), int(y + 120 + 20 * (1 - kl))))

def draw_chapter(frame, t, e):
    k = eio(pr(t, e["t0"], 0.35)) * (1 - eio(pr(t, e["t1"] - 0.4, 0.4)))
    blur = frame.resize((96, 54), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2)).resize((W, H), Image.BICUBIC)
    tint = Image.new("RGBA", (W, H), PAL["bg"] + (200,)); blur.alpha_composite(tint)
    frame = Image.blend(frame, blur, k)
    d = ImageDraw.Draw(frame); kk = eo(pr(t, e["t0"] + 0.1, 0.4))
    fn = F("InterDisplay-Black", 260); num = f"{e['n']:02d}"
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.text((200, 360 + 40 * (1 - kk)), num, font=fn, fill=BLUE + (int(255 * kk * k),))
    fk = F("Inter-Bold", 30); ld.text((640, 430), " ".join("CAPÍTULO"), font=fk, fill=MUTED + (int(255 * kk * k),))
    ftt = F("InterDisplay-ExtraBold", 84); lines = wrap(e["title"], ftt, 1150)
    for j, l in enumerate(lines):
        kj = eo(pr(t, e["t0"] + 0.2 + 0.1 * j, 0.4)); spr, pad = text_sprite(l, ftt, INK + (255,))
        lay.alpha_composite(with_alpha(blur_reveal(spr, kj), k), (640 - pad + int(40 * (1 - kj)), 480 + j * 100 - pad))
    ld.rounded_rectangle([640, 480 + len(lines) * 100 + 10, 640 + 160 * kk, 488 + len(lines) * 100 + 10], radius=4, fill=GOLD + (int(255 * k),))
    frame.alpha_composite(lay); return frame

def draw_lower(layer, t, e):
    k = eo(pr(t, e["t0"], 0.45)); ko = eo(pr(t, e["t1"] - 0.45, 0.45))
    fn, fr = F("InterDisplay-Bold", 52), F("Inter-Medium", 30)
    w = max(tw(e["name"], fn), tw(e["role"], fr)) + 110; h = 150
    x = 80 - int((w + 120) * (1 - k)) - int((w + 120) * ko); y = H - h - 90
    layer.alpha_composite(shadow_box((w, h), 26), (x - 40, y - 40))
    box = Image.new("RGBA", (w, h), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
    bd.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=(255, 255, 255, 245)); bd.rectangle([0, 18, 12, h - 18], fill=BLUE + (255,))
    bd.text((40, 24), e["name"], font=fn, fill=(18, 20, 30, 255)); bd.text((40, 92), e["role"], font=fr, fill=(90, 95, 110, 255))
    layer.alpha_composite(box, (x, y))

def draw_subscribe(layer, t, e):
    small = e["small"]; t0, t1 = e["t0"], e["t1"]
    k = back(pr(t, t0, 0.45), 1.6); ko = eo(pr(t, t1 - 0.4, 0.4)); a = min(1, k) * (1 - ko)
    sc = 0.75 if small else 1.15
    cx = 330 * sc + 60 if small else W / 2; cy = H - 150 * sc - 40 if small else H - 210
    tclick = t0 + 1.4; subscribed = t >= tclick + 0.1
    fb = F("InterDisplay-Bold", int(46 * sc)); txt = "Inscrito ✓" if subscribed else "Inscreva-se"
    bw, bh = int(360 * sc), int(96 * sc)
    press = 1 - 0.08 * math.sin(math.pi * pr(t, tclick, 0.2))
    btn = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); bd = ImageDraw.Draw(btn)
    bd.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=bh // 2, fill=((200, 200, 205, 255) if subscribed else (230, 33, 23, 255)))
    tx = bw / 2 - tw(txt, fb) / 2; bd.text((tx, bh * 0.2), txt, font=fb, fill=((40, 40, 45, 255) if subscribed else (255, 255, 255, 255)))
    btn = btn.resize((max(1, int(bw * press * min(1, k))), max(1, int(bh * press * min(1, k)))), Image.BICUBIC)
    layer.alpha_composite(shadow_box(btn.size, btn.height // 2, alpha=int(120 * a)), (int(cx - btn.width / 2 - 40), int(cy - btn.height / 2 - 40)))
    layer.alpha_composite(with_alpha(btn, a), (int(cx - btn.width / 2), int(cy - btn.height / 2)))
    # sino e joia
    for j, (name, tt) in enumerate([("bell", t0 + 2.0), ("thumbs_up", t0 + 2.6)]):
        kk = back(pr(t, tt, 0.35), 2.2)
        if kk <= 0: continue
        s = int(110 * sc * kk); wob = 12 * math.sin((t - tt) * 18) * math.exp(-(t - tt) * 3) if name == "bell" else 0
        ic = icon(name, 110).resize((max(1, s), max(1, s)), Image.LANCZOS).rotate(wob, resample=Image.BICUBIC)
        layer.alpha_composite(with_alpha(ic, a), (int(cx + bw / 2 + 30 * sc + j * 130 * sc), int(cy - s / 2)))
    # cursor que clica
    kc = eio(pr(t, t0 + 0.6, 0.8)); px = cx + 260 * sc - 220 * sc * kc; py = cy + 140 * sc - 120 * sc * kc
    if t < tclick + 0.9:
        cur = Image.new("RGBA", (60, 80), (0, 0, 0, 0)); cd = ImageDraw.Draw(cur)
        cd.polygon([(4, 4), (4, 64), (20, 50), (32, 76), (42, 72), (30, 46), (52, 46)], fill=(255, 255, 255, 255), outline=(20, 20, 20, 255))
        if t >= tclick and t < tclick + 0.4:
            rr = 20 + 60 * pr(t, tclick, 0.4); ImageDraw.Draw(layer).ellipse([px - rr, py - rr, px + rr, py + rr], outline=(255, 255, 255, int(200 * (1 - pr(t, tclick, 0.4)))), width=4)
        layer.alpha_composite(with_alpha(cur, a), (int(px), int(py)))

def end_card(t):
    tl = t - BASE_DUR
    im = Image.new("RGBA", (W, H), PAL["bg"] + (255,)); gl = Image.new("RGBA", (W, H)); gd = ImageDraw.Draw(gl)
    for gx in range(0, W, 96): gd.line([(gx, 0), (gx, H)], fill=(255, 255, 255, 14))
    for gy in range(0, H, 96): gd.line([(0, gy), (W, gy)], fill=(255, 255, 255, 14))
    im.alpha_composite(gl); d = ImageDraw.Draw(im)
    k = eo(pr(tl, 0, 0.6))
    for j, (txt, f, col, y) in enumerate([("DESENVOLVE MAIS", F("Inter-Bold", 34), MUTED, 300), (END_TXT[0], F("InterDisplay-ExtraBold", 110), INK, 360), (END_TXT[1], F("InterDisplay-ExtraBold", 110), GOLD, 480)]):
        kj = eo(pr(tl, 0.15 * j, 0.6)); spr, pad = text_sprite(" ".join(txt) if j == 0 else txt, f, col + (255,))
        im.alpha_composite(blur_reveal(spr, kj), (130 - pad, y - pad))
    fs = F("Inter-Medium", 38)
    d.text((130, 680), "assista o próximo vídeo  →", font=fs, fill=INK + (int(255 * eo(pr(tl, 0.8, 0.5))),))
    d.text((130, 740), "e inscreva-se no canal", font=fs, fill=MUTED + (int(255 * eo(pr(tl, 1.0, 0.5))),))
    # áreas livres para os elementos de tela final do YouTube (à direita)
    return im

_grad = None
def bottom_grad(layer, t, e):
    global _grad
    if _grad is None:
        a = (np.clip((np.arange(H) - 560) / 520, 0, 1) ** 1.4 * 215).astype(np.uint8)
        g = np.zeros((H, W, 4), np.uint8); g[..., :3] = PAL["bg"]; g[..., 3] = a[:, None]; _grad = Image.fromarray(g)
    k = eo(pr(t, e["t0"], 0.4)) * (1 - (pr(t, e["exit"] + 0.3, 0.4) if e["exit"] else 0))
    layer.alpha_composite(with_alpha(_grad, k))

def draw_comment(layer, t, e):
    tmp = Image.new("RGBA", (1000, 220), (0, 0, 0, 0))
    fx.comment_card(tmp, "CanalDesenvolveMais", [(e["t0"] + 0.4, e["text"], None)], t, e["t0"], 20, 20, PAL, w=930, avatar_col=BLUE)
    ko = eo(pr(t, e["t1"] - 0.4, 0.4)); s = 1.45
    tmp = with_alpha(tmp.resize((int(1000 * s), int(220 * s)), Image.BICUBIC), 1 - ko)
    layer.alpha_composite(tmp, (int(W / 2 - 490 * s), H - int(220 * s) - 20))

def section_at(t):
    cur = None
    for tt, title in CH_T:
        if t >= tt + 2.1: cur = (tt, title)
    return cur

# ------------------------------------------------------------------ pro: câmera lateral, gradação, texto atrás, B-roll
# ev("cam", t0, t1, z=1.16, ox=0.14): enquadramento com o rosto deslocado (ox > 0 → rosto à direita), p/ texto atrás dele.
# ev("depth", t0, t1, lines=[(dt, kicker, título, x, y, tamanho, cor), ...]): texto entre o fundo e a pessoa (segmentação).
# ev("broll", t0, t1, items=[...], label="..."): imagens/vídeos em sequência (ver draw_broll).
def cam_box(t):
    base = crop_box(t, zoom_at(t))
    c = next((e for e in EV if e["kind"] == "cam" and e["t0"] <= t < e["t1"]), None)
    if not c: return base
    k = eio(pr(t, c["t0"], 0.45)) * (1 - eio(pr(t, c["t1"] - 0.45, 0.45)))
    z = c["z"]; cx, cy = face(t); w, h = W / z, H / z
    x0 = min(max(cx * W - w / 2 - c["ox"] * w, 0), W - w); y0 = min(max(cy * H - h * 0.42, 0), H - h)
    ob = (x0, y0, x0 + w, y0 + h)
    return tuple(base[j] + (ob[j] - base[j]) * k for j in range(4))

if PRO:
    import pro
    _V16 = (pro.Look(W, H).vig * 256).astype(np.uint16)
    _LUT = pro.LUT
def grade(img):
    a = np.asarray(img); o = np.empty_like(a)
    for c in range(3): o[..., c] = _LUT[:, c][a[..., c]]
    return Image.fromarray(((o.astype(np.uint16) * _V16) >> 8).astype(np.uint8))

_BSEG = [None, -9.0]
def bg_dim(src, t):
    """Fundo escurecido (BGDIM) e levemente desfocado; a pessoa fica intacta (segmentação)."""
    if _BSEG[0] is None: _BSEG[0] = pro.Segmenter(ema=0.6)
    if t - _BSEG[1] > 0.2: _BSEG[0].prev = None
    _BSEG[1] = t
    m = _BSEG[0](src)
    b = src.resize((480, 270), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)
    b = Image.blend(b, Image.new("RGB", (W, H), PAL["bg"]), BGDIM)
    b.paste(src, (0, 0), Image.fromarray((m * 255).astype(np.uint8))); return b

_SEG = [None, -9.0]
def depth_compose(frame, t, e):
    if _SEG[0] is None: _SEG[0] = pro.Segmenter()
    if t - _SEG[1] > 0.2: _SEG[0].prev = None
    _SEG[1] = t
    m = _SEG[0](frame.convert("RGB")); bg = frame.copy()
    for dt, kk, title, x, y, size, col in e["lines"]:
        pro.depth_text(bg, t, e["t0"] + dt, e["t1"], kk, title, W * x, H * y, PAL, size=size, color=col)
    bg.paste(frame, (0, 0), Image.fromarray((m * 255).astype(np.uint8))); return bg

_decs, _pics = {}, {}
def vid_frame(key, src, ss, idx, vf, size):
    d = _decs.get(key); n = size[0] * size[1] * 3
    if d is None or idx < d["n"] - 1 or idx > d["n"] + 60:
        if d: d["p"].kill()
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ss + idx / FPS:.3f}", "-i", src, "-vf", f"fps={FPS},{vf}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        d = _decs[key] = dict(p=p, n=idx, last=None)
    while d["n"] <= idx:
        b = d["p"].stdout.read(n)
        if len(b) < n: break
        d["last"] = b; d["n"] += 1
    return Image.frombytes("RGB", size, d["last"]) if d["last"] else Image.new("RGB", size)
def pic(path, size, cover=True):
    k = (path, size, cover)
    if k not in _pics:
        from PIL import ImageOps
        im = ImageOps.exif_transpose(Image.open(path)).convert("RGB"); sw, sh = size
        s = max(sw / im.width, sh / im.height) if cover else min(sw / im.width, sh / im.height)
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        if cover: x = (im.width - sw) // 2; y = (im.height - sh) // 2; im = im.crop((x, y, x + sw, y + sh))
        _pics[k] = im
    return _pics[k]
CW, CH_ = 528, 940   # card vertical (9:16)
def kb(im, u, z0, z1, dx=0.0, dy=0.0):
    z = z0 + (z1 - z0) * u; w, h = im.width / z, im.height / z
    cx = im.width / 2 + dx * (im.width - w) / 2 * (2 * u - 1); cy = im.height / 2 + dy * (im.height - h) / 2 * (2 * u - 1)
    return im.resize((W, H) if im.width >= W else (im.width, im.height), Image.BICUBIC, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
def card_on(bgsrc, card, x=None):
    bg = bgsrc.resize((96, 54), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BICUBIC)
    bg = Image.blend(bg, Image.new("RGB", (W, H), PAL["bg"]), 0.45).convert("RGBA")
    cw, ch = card.size; x = int((W - cw) / 2 if x is None else x - cw / 2); y = (H - ch) // 2
    bg.alpha_composite(shadow_box((cw, ch), 30, alpha=150), (x - 40, y - 40))
    m = Image.new("L", (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, cw - 1, ch - 1], radius=30, fill=255)
    bg.paste(card, (x, y), m); ImageDraw.Draw(bg).rounded_rectangle([x, y, x + cw, y + ch], radius=30, outline=(255, 255, 255, 70), width=2)
    return bg
_certc = {}
def item_frame(e, j, it, u, lt, frame):
    k = it["k"]
    if k == "photo":
        if it.get("card"):
            c = pic(it["src"], (CW, CH_)); c = kb(c, u, 1.0, 1.06)
            return card_on(pic(it["src"], (W // 4, H // 4)), c, it.get("x"))
        return kb(pic(it["src"], (int(W * 1.12), int(H * 1.12))), u, it.get("z0", 1.0), it.get("z1", 1.08), it.get("dx", 0.0), it.get("dy", 0.0)).convert("RGBA")
    if k == "video":
        idx = int(lt * FPS)
        if it.get("card"):
            c = vid_frame((id(e), j), it["src"], it["ss"], idx, f"scale={CW}:{CH_}:force_original_aspect_ratio=increase,crop={CW}:{CH_}", (CW, CH_))
            return card_on(c, c, it.get("x"))
        return vid_frame((id(e), j), it["src"], it["ss"], idx, f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", (W, H)).convert("RGBA")
    if k == "certs":   # certificados em leque sobre o quadro desfocado: [(dt, caminho, ângulo, cx, cy, largura)]
        out = bg_blur(frame.convert("RGB")).convert("RGBA")
        for dt, path, ang, cx, cy, cw in it["cards"]:
            kk = back(pr(lt, dt, 0.5), 1.4)
            if kk <= 0: continue
            key = (path, cw, ang)
            if key not in _certc:
                im = pic(path, (cw, cw), cover=False).convert("RGBA"); sh = shadow_box(im.size, 6, alpha=150, blur=16)
                sh.alpha_composite(im, (40, 40)); _certc[key] = sh.rotate(ang, resample=Image.BICUBIC, expand=True)
            sp = _certc[key]; s = 0.86 + 0.14 * min(1, kk) + 0.02 * u
            sp = sp.resize((int(sp.width * s), int(sp.height * s)), Image.BICUBIC)
            out.alpha_composite(with_alpha(sp, min(1, pr(lt, dt, 0.25))), (int(W * cx - sp.width / 2), int(H * cy - sp.height / 2 - 12 * u)))
        return out
def draw_broll(frame, t, e):
    lt0 = t - e["t0"]; durs = [it.get("dur", 0) for it in e["items"]]; tot = e["t1"] - e["t0"]
    if durs[-1] == 0: durs[-1] = max(0.5, tot - sum(durs[:-1]))
    acc, j = 0.0, 0
    while j < len(durs) - 1 and lt0 >= acc + durs[j]: acc += durs[j]; j += 1
    lt = lt0 - acc; im = item_frame(e, j, e["items"][j], min(1, lt / durs[j]), lt, frame)
    if j > 0 and lt < 0.3:   # fusão curta entre itens
        pv = item_frame(e, j - 1, e["items"][j - 1], 1.0, durs[j - 1] - 0.01, frame); im = Image.blend(pv, im, eio(lt / 0.3))
    k = eio(pr(t, e["t0"], 0.35)) * (1 - eio(pr(t, e["t1"] - 0.35, 0.35)))
    out = Image.blend(frame.convert("RGBA"), im, k) if k < 1 else im
    if e.get("label"):
        kl = eo(pr(t, e["t0"] + 0.4, 0.4)) * (1 - eo(pr(t, e["t1"] - 0.45, 0.35)))
        fl = F("InterDisplay-Bold", 34); lw = tw(e["label"], fl) + 56
        pill = Image.new("RGBA", (lw, 64), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
        pd.rounded_rectangle([0, 0, lw - 1, 63], radius=32, fill=(12, 14, 24, 215)); pd.text((28, 10), e["label"], font=fl, fill=GOLD + (255,))
        out.alpha_composite(with_alpha(pill, kl), (70, H - 64 - 70 + int(20 * (1 - kl))))
    return out

# ------------------------------------------------------------------ lousa do tablet (ev "tela"): lousa grande + rosto pequeno no canto
# TAB = master da lousa alinhado quadro a quadro ao BASE (mesma duração; ver dmais_2112/masters_aux.py).
# ev("tela", t0, t1, label="LOUSA 01/03", title="De onde eu estou partindo?")
TAB = os.environ.get("TAB", "")
TB_BOX = (56, 84, 1496, 1006)        # lousa (1264x810 → 1440x922)
PIP_BOX = (1536, 556, 1866, 1006)    # rosto (retrato)
_tela_bg = None
def tela_bg():
    global _tela_bg
    if _tela_bg is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W * 0.5) / W) ** 2 + ((yy - H * 0.45) / H) ** 2); k = np.clip(d / 0.8, 0, 1)[..., None]
        img = np.array(PAL["bg"], np.float32) * (1 - k * 0.45)
        glow = np.exp(-(((xx - W * 0.86) / (W * 0.25)) ** 2 + ((yy - H * 0.2) / (H * 0.5)) ** 2))[..., None]
        img = img + glow * np.array(BLUE, np.float32) * 0.22
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA"); gd = ImageDraw.Draw(im)
        for gx in range(0, W, 96): gd.line([(gx, 0), (gx, H)], fill=(255, 255, 255, 10))
        for gy in range(0, H, 96): gd.line([(0, gy), (W, gy)], fill=(255, 255, 255, 10))
        _tela_bg = im
    return _tela_bg.copy()
def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=r, fill=255)
    o = im.convert("RGBA"); o.putalpha(m); return o
def compose_tela(src, t, e, cam_full):
    k = eio(pr(t, e["t0"], 0.45)) * (1 - eio(pr(t, e["t1"] - 0.45, 0.45)))
    out = tela_bg()
    x0, y0, x1, y1 = TB_BOX; bw, bh = x1 - x0, y1 - y0
    board = vid_frame(("tela", e["t0"]), TAB, e["t0"], int(round((t - e["t0"]) * FPS)), "scale=1264:810", (1264, 810)).resize((bw, bh), Image.LANCZOS)
    s = 0.94 + 0.06 * k; bw2, bh2 = int(bw * s), int(bh * s); bx, by = int(x0 + (bw - bw2) / 2), int(y0 + (bh - bh2) / 2 + 30 * (1 - k))
    out.alpha_composite(shadow_box((bw2, bh2), 26, alpha=150, blur=22), (bx - 40, by - 40))
    out.alpha_composite(rounded(board.resize((bw2, bh2), Image.BICUBIC), 26), (bx, by))
    # rosto no canto (retrato), segue o rosto
    px0, py0, px1, py1 = PIP_BOX; pw, ph = px1 - px0, py1 - py0
    cb = crop_box(t, 1.9, aspect=pw / ph, extra_y=-0.08)
    pip = src.resize((pw, ph), Image.BICUBIC, box=cb); kp = eo(pr(t, e["t0"] + 0.15, 0.45)) * (1 - eo(pr(t, e["t1"] - 0.5, 0.4)))
    pipr = rounded(pip, 28); ImageDraw.Draw(pipr).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=28, outline=BLUE + (255,), width=5)
    out.alpha_composite(shadow_box((pw, ph), 28, alpha=160), (px0 - 40, py0 - 40 + int(40 * (1 - kp))))
    out.alpha_composite(with_alpha(pipr, kp), (px0, py0 + int(40 * (1 - kp))))
    # coluna direita: rótulo + título
    d = ImageDraw.Draw(out); kl = eo(pr(t, e["t0"] + 0.3, 0.45)) * (1 - eo(pr(t, e["t1"] - 0.5, 0.4)))
    if e.get("label"):
        fl = F("Inter-Bold", 26); lw = tw(e["label"], fl) + 44
        d.rounded_rectangle([px0, 110, px0 + lw, 158], radius=24, fill=BLUE + (int(255 * kl),)); d.text((px0 + 22, 119), e["label"], font=fl, fill=INK + (int(255 * kl),))
    if e.get("title"):
        ft = F("InterDisplay-Bold", 44); y = 190
        for ln in wrap(e["title"], ft, pw + 10):
            spr, pad = text_sprite(ln, ft, INK + (255,)); out.alpha_composite(with_alpha(blur_reveal(spr, kl), kl), (px0 - pad, y - pad)); y += 56
    if k < 1: out = Image.blend(cam_full.convert("RGBA"), out, k)
    return out

# ------------------------------------------------------------------ render
def render(src, t):
    if t >= BASE_DUR: return end_card(t)
    act = [e for e in EV if e["t0"] <= t < e["t1"]]
    if PRO: src = grade(src)
    if PRO and BGDIM > 0: src = bg_dim(src, t)
    pan = next((e for e in act if e["kind"] == "panel"), None)
    frame = compose_panel(src, t, pan) if pan else full_frame(src, t)
    tl_ = next((e for e in act if e["kind"] == "tela"), None)
    if tl_: frame = compose_tela(src, t, tl_, frame)
    dep = next((e for e in act if e["kind"] == "depth"), None)
    if dep and not pan and not tl_: frame = depth_compose(frame, t, dep)
    br = next((e for e in act if e["kind"] == "broll"), None)
    if br: frame = draw_broll(frame, t, br)
    ui = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    busy = pan is not None or br is not None or dep is not None or tl_ is not None or any(e["kind"] in ("chapter", "kinetic") for e in act)
    sec = section_at(t)
    if sec and not busy: fx.section_tag(ui, sec[1].upper(), t, sec[0] + 2.4, 1e9, 50, 44, PAL, size=26)
    for e in act:
        k = e["kind"]
        if k == "statement": frame = draw_statement(frame, ui, t, e)
        elif k == "pop" and not pan: draw_pop(ui, t, e)
        elif k == "lower": draw_lower(ui, t, e)
        elif k == "subscribe": draw_subscribe(ui, t, e)
        elif k == "kinetic": bottom_grad(ui, t, e); fx.kinetic_title(ui, e["kicker"], e["title"], t, e["t0"], W / 2, e["y"], PAL, size=e["size"], exit_t=e["exit"], color=GOLD, kicker_scale=0.3)
        elif k == "comment": draw_comment(ui, t, e)
    frame.alpha_composite(ui)
    ch = next((e for e in act if e["kind"] == "chapter"), None)
    if ch: frame = draw_chapter(frame, t, ch)
    return frame

def grab(t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", BASE, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (W, H), b) if len(b) == W * H * 3 else Image.new("RGB", (W, H))

if __name__ == "__main__" and sys.argv[1] == "frames":   # aula.py frames outdir t1 t2 ...
    os.makedirs(sys.argv[2], exist_ok=True)
    for ts in sys.argv[3:]:
        t = float(ts); render(grab(min(t, BASE_DUR - 0.1)), t).convert("RGB").save(f"{sys.argv[2]}/f_{t:07.2f}.jpg", quality=85)
    sys.exit()
if __name__ == "__main__" and sys.argv[1] == "events":
    for e in EV: print(f"{e['t0']:8.2f} {e['t1']:8.2f} {e['kind']:10s} {e.get('title') or e.get('label') or e.get('kicker') or e.get('lines', '')}")
    print("zoom keys", len(ZK))
    json.dump(dict(base=BASE_DUR, total=TOTAL, zoom=ZK, events=EV), open(f"{E}/events.json", "w"), ensure_ascii=False, default=str); sys.exit()

chunk, nch, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
NF = int(round(TOTAL * FPS)); per = math.ceil(NF / nch); f0, f1 = chunk * per, min(NF, (chunk + 1) * per)
if len(sys.argv) > 5: f0, f1 = int(float(sys.argv[4]) * FPS), int(float(sys.argv[5]) * FPS)
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{f0 / FPS:.4f}", "-i", BASE, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
last = bytes(W * H * 3)
for fi in range(f0, f1):
    t = fi / FPS
    if t < BASE_DUR:
        b = dec.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = b
    enc.stdin.write(render(Image.frombytes("RGB", (W, H), last), t).convert("RGB").tobytes())
    if (fi - f0) % 3000 == 0: print("chunk", chunk, fi - f0, "/", f1 - f0, flush=True)
enc.stdin.close(); enc.wait(); dec.terminate()
print("done chunk", chunk, OUT, "frames", f1 - f0, "TOTAL", round(TOTAL, 2), flush=True)
