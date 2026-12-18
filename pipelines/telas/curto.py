"""Câmera + gravação de tela num vídeo curto 9:16 (Reels/Shorts), com formatos que se transformam um no outro.
Pedido do Manoel (17/12/2026): versão curta da demonstração de compartilhamento de tela (ver compor.py, a 16:9).

Plano (JSON), além do que o compor.py usa (cam, tab, off, face, work, regions, auto, anchor_left, voice_eq, tab_sys_track, sys_gain):
  speed: velocidade da fala (ex.: 1.1); segs: [[ini, fim], ...] em segundos da câmera
  layouts: {id: {nome, bg (0 estúdio .. 1 câmera desfocada), bgtab (tablet desfocado no fundo), title (título fixo 0/1),
             top ("cam"|"tab"), cut (1 = ele recortado na frente da tela; cut_box [x, y, h] da câmera inteira),
             cap_y (altura da legenda), cam: {box, r, cz, fx, fy, a, phone, ring}, tab: {box, r, src, a, dev, tilt}}}
  timeline: [[t_câmera, id], ...]  (transformação de 0,5 s em toda troca, inclusive nas emendas)
  title: {kicker, l1, l2}  título fixo (capa = 1º quadro já com o título completo)
  highlight: [{t: [ini, fim], box: [x0, y0, x1, y1] em pixels do tablet}]  caixa de destaque sobre a tela + plim
  grid: {dur, title, sub}  grade final com os formatos numerados ("comenta o número")
  end: {dur, kicker, handle}  encerramento: assista o vídeo COMPLETO no canal + Inscreva-se
  v2 (18/12/2026, termos de motion de motion.py): "v2": true liga som em cada movimento (whoosh/swipe/pop/tick/click),
      motion blur nos cartões durante as transformações, etiqueta entrando com borrão, grão no vídeo todo ("grain"),
      título da grade com mask reveal e brilho no título fixo;
      trans: {índice da timeline: {type: "wipe"|"pullback", d, angle, focus [x, y], z0}} troca a transformação daquela troca;
      highlight[i].style = "circle" desenha o círculo à mão no lugar da caixa; crf: qualidade da codificação.
Uso: curto.py <plano.json> [parte k n | thumbs | audio | pack n saída | frame <t_saida>]"""
import json, os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, "/home/user/editar_videos/pipelines/efeitos")
import fx, pro
import motion as M
from fx import F, tw, eo, eio, pr, back, _persp_coeffs

PL = json.load(open(sys.argv[1])); MODE = sys.argv[2] if len(sys.argv) > 2 else "frame"
W, H, FPS = 1080, 1920, 30
CW, CH = 1920, 1080
TW, TH = PL.get("tab_size", [1440, 1080])
OFF = PL["off"]; WK = PL["work"]; os.makedirs(WK, exist_ok=True); SP = PL.get("speed", 1.0)
ACC = tuple(PL.get("accent", [43, 107, 251])); YEL = tuple(PL.get("yellow", [255, 211, 77]))
PAL = dict(bg=(12, 12, 20), ink=(255, 255, 255), accent=ACC, cream=YEL, glow=ACC, muted=(160, 160, 170))
LAY = PL["layouts"]; ORDER = list(LAY.keys()); NUM = {k: i + 1 for i, k in enumerate(ORDER)}
MORPH = PL.get("morph", 0.5)
V2 = PL.get("v2", False); GRAIN = PL.get("grain", 0.0)
TRANS = {int(k): v for k, v in PL.get("trans", {}).items()}

# ------------------------------------------------------------------ tempo de saída ↔ tempo da câmera
SEGS = PL["segs"]; SEG0 = []; acc = 0.0
for a, b in SEGS: SEG0.append(acc); acc += (b - a) / SP
BODY = acc; GD = PL["grid"]["dur"]; ED = PL["end"]["dur"]; TOTAL = BODY + GD + ED
def cam_t(t):
    for (a, b), s0 in zip(SEGS, SEG0):
        if t < s0 + (b - a) / SP: return a + (t - s0) * SP
    return SEGS[-1][1]
def seg_of(t):
    for i, ((a, b), s0) in enumerate(zip(SEGS, SEG0)):
        if t < s0 + (b - a) / SP: return i
    return len(SEGS) - 1
def out_t(tc):
    for (a, b), s0 in zip(SEGS, SEG0):
        if a <= tc < b: return s0 + (tc - a) / SP
    return None

# ------------------------------------------------------------------ rosto (suavizado)
FA = np.array(json.load(open(PL["face"])))
def _smooth(col, k=5):
    v = FA[:, col]; ker = np.ones(k) / k; return np.convolve(np.pad(v, (k // 2, k // 2), mode="edge"), ker, "valid")
FX_, FY_ = _smooth(1), _smooth(2)
def face(tc): return float(np.interp(tc, FA[:, 0], FX_)) * CW, float(np.interp(tc, FA[:, 0], FY_)) * CH

# ------------------------------------------------------------------ estado do layout
def auto_name(tc): return next((r for a, b, r in PL.get("auto", []) if a <= tc < b), "full")
def lay_state(lid, tc):
    L = LAY[lid]; c = dict(box=[0, 0, W, H], r=0, cz=1.0, fx=0.5, fy=0.42, a=1.0, phone=0.0, ring=0.0); c.update(L.get("cam", {}))
    t = dict(box=[0, 0, W, H], r=0, src="auto", a=1.0, dev=0.0, tilt=0.0); t.update(L.get("tab", {}))
    nm = auto_name(tc) if t["src"] == "auto" else t["src"]
    t["rect"] = list(PL["regions"].get(nm, [0, 0, TW, TH])); t["left"] = 1.0 if nm in PL.get("anchor_left", []) else 0.0
    return dict(bg=L.get("bg", 0.0), bgtab=L.get("bgtab", 0.0), title=L.get("title", 0.0), cut=L.get("cut", 0.0),
                cut_box=L.get("cut_box", [0, 620, 1300]), cap_y=L.get("cap_y", 1600), top=L.get("top", "cam"), cam=c, tab=t)
def lerp(a, b, k):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a + (b - a) * k
    if isinstance(a, list): return [lerp(x, y, k) for x, y in zip(a, b)]
    if isinstance(a, dict): return {kk: lerp(a[kk], b[kk], k) for kk in a}
    return b if k >= 0.5 else a
TL = PL["timeline"]
TL_OUT = [out_t(t0) for t0, _ in TL]   # instante de saída de cada troca
TRANS_T = [TL_OUT[i] for i in TRANS if TL_OUT[i] is not None]
def tl_index(t): return max([j for j, to in enumerate(TL_OUT) if to is not None and to <= t + 1e-6], default=0)
def state(t):
    """Estado no instante de SAÍDA t (a transformação corre em tempo de saída, atravessando emendas)."""
    tc = cam_t(t); i = tl_index(t)
    lid = TL[i][1]; cur = lay_state(lid, tc)
    if i == 0 or i in TRANS: return cur, lid, TL_OUT[i], 1.0   # wipe/pullback: troca seca, o efeito faz a passagem
    k = (t - TL_OUT[i]) / MORPH
    if k >= 1: return cur, lid, TL_OUT[i], 1.0
    prev = lay_state(TL[i - 1][1], tc); mix = lerp(prev, cur, eio(k))
    mix["cut"] = cur["cut"]; mix["cut_box"] = cur["cut_box"]   # recorte entra/sai seco na emenda (o whip disfarça), sem fantasma
    return mix, lid, TL_OUT[i], k

# ------------------------------------------------------------------ desenho
def studio_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.5) / W) ** 2 + ((yy - H * 0.4) / H) ** 2)
    base = np.array([22, 24, 32], np.float32); edge = np.array([9, 10, 14], np.float32)
    k = np.clip(d / 0.8, 0, 1)[..., None]; img = base * (1 - k) + edge * k
    glow = np.exp(-(((xx - W * 0.85) / (W * 0.5)) ** 2 + ((yy - H * 0.05) / (H * 0.3)) ** 2))[..., None]
    img = img + glow * np.array(ACC, np.float32) * 0.16
    rng = np.random.default_rng(3); img = img + rng.normal(0, 1.6, img.shape[:2])[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")
STUDIO = studio_bg()

def cam_crop(st, tc):
    x, y, w, h = st["box"]; A = max(w, 1) / max(h, 1)
    ch = CH / st["cz"]; cw = ch * A
    if cw > CW: cw = CW; ch = cw / A
    px, py = face(tc)
    x0 = min(max(px - st["fx"] * cw, 0), CW - cw); y0 = min(max(py - st["fy"] * ch - 0.12 * ch, 0), CH - ch)
    return (x0, y0, x0 + cw, y0 + ch)
def tab_crop(st):
    x, y, w, h = st["box"]; A = max(w, 1) / max(h, 1); x0, y0, x1, y1 = st["rect"]; rw, rh = x1 - x0, y1 - y0
    if rw / rh > A:
        nw = rh * A; cx = (x0 + x1) / 2 * (1 - st.get("left", 0)) + (x0 + nw / 2) * st.get("left", 0); x0, x1 = cx - nw / 2, cx + nw / 2
    else:
        nh = rw / A; y1 = y0 + nh
    return (x0, y0, x1, y1)

def rmask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=max(0, int(r)), fill=255); return m

def card(src_img, crop, st, kind):
    x, y, w, h = [float(v) for v in st["box"]]; w, h = max(2, int(round(w))), max(2, int(round(h)))
    scr = src_img.resize((w, h), Image.BILINEAR, box=crop)
    bz = 0; r = min(st["r"], w / 2, h / 2)
    if kind == "tab" and st["dev"] > 0.01: bz = int(round(20 * st["dev"]))
    if kind == "cam" and st["phone"] > 0.01: bz = int(round(14 * st["phone"]))
    sp = Image.new("RGBA", (w + 2 * bz, h + 2 * bz), (0, 0, 0, 0)); d = ImageDraw.Draw(sp)
    if bz:
        d.rounded_rectangle([0, 0, w + 2 * bz - 1, h + 2 * bz - 1], radius=int(r + bz), fill=(16, 16, 19, 255), outline=(92, 92, 104, 255), width=2)
    sp.paste(scr, (bz, bz), rmask(w, h, r))
    if kind == "cam" and st["ring"] > 0.01:
        d.rounded_rectangle([bz, bz, bz + w - 1, bz + h - 1], radius=int(r), outline=ACC + (int(255 * st["ring"]),), width=6)
    elif kind == "tab" and bz == 0 and st["r"] > 2:
        d.rounded_rectangle([0, 0, w - 1, h - 1], radius=int(r), outline=(255, 255, 255, 40), width=2)
    X, Y = x - bz, y - bz
    if abs(st.get("tilt", 0)) > 0.3:
        a = math.radians(st["tilt"]); sw_, sh_ = sp.size; k = 0.42 * math.sin(abs(a)); cx = math.cos(a)
        nw = sw_ * cx; dx = (sw_ - nw) / 2
        if st["tilt"] > 0: dst = [(dx, 0), (dx + nw, sh_ * k / 2), (dx + nw, sh_ * (1 - k / 2)), (dx, sh_)]
        else: dst = [(dx, sh_ * k / 2), (dx + nw, 0), (dx + nw, sh_), (dx, sh_ * (1 - k / 2))]
        sp = sp.transform(sp.size, Image.PERSPECTIVE, _persp_coeffs([(0, 0), (sw_, 0), (sw_, sh_), (0, sh_)], dst), Image.BICUBIC)
    return sp, int(round(X)), int(round(Y))

def put(base, sp, X, Y, alpha, shadow=True):
    if alpha <= 0.01: return
    if alpha < 0.99: sp = fx.with_alpha(sp, alpha)
    if shadow:
        q = 4; sw_, sh_ = sp.size; pad = 96
        sm = Image.new("L", (sw_ // q + 2 * pad // q, sh_ // q + 2 * pad // q), 0)
        sm.paste(sp.getchannel("A").resize((max(1, sw_ // q), max(1, sh_ // q))), (pad // q, pad // q))
        sm = sm.filter(ImageFilter.GaussianBlur(7)).resize((sw_ + 2 * pad, sh_ + 2 * pad), Image.BILINEAR).point(lambda v: int(v * 0.62 * alpha))
        base.paste(Image.new("RGB", sm.size, (0, 0, 0)), (X - pad, Y - pad + 18), sm)
    base.paste(sp, (X, Y), sp)

def blur_fill(img, crop=None, dark=0.5):
    """Preenche a tela 9:16 com a imagem desfocada (cover) e escurecida."""
    if crop: img = img.crop([int(v) for v in crop])
    w, h = img.size; A = W / H
    if w / h > A: nw = h * A; box = ((w - nw) / 2, 0, (w + nw) / 2, h)
    else: nh = w / A; box = (0, (h - nh) / 2, w, (h + nh) / 2)
    b = img.resize((54, 96), Image.BILINEAR, box=box).filter(ImageFilter.GaussianBlur(2)).resize((W, H), Image.BICUBIC)
    return Image.blend(b, Image.new("RGB", (W, H), (8, 8, 12)), dark)

SEG_ = None
def cutout(base, cam_im, st, tc, a):
    """Ele recortado (segmentação) por cima da tela: câmera inteira na altura hh, com o rosto centralizado."""
    global SEG_
    if SEG_ is None: SEG_ = pro.Segmenter(ema=0.6)
    m = SEG_(cam_im)
    if a <= 0.01: return
    _, y, hh = st["cut_box"]; ww = hh * CW / CH; px, _ = face(tc); x = W / 2 - px / CW * ww
    im = cam_im.resize((int(ww), int(hh)), Image.BILINEAR)
    mk = Image.fromarray((m * 255 * a).astype(np.uint8)).resize(im.size, Image.BILINEAR)
    # sombra suave atrás do recorte (descola da tela)
    sh = mk.resize((im.width // 4, im.height // 4)).filter(ImageFilter.GaussianBlur(10)).resize(im.size).point(lambda v: int(v * 0.55))
    base.paste(Image.new("RGB", im.size, (0, 0, 0)), (int(x) + 10, int(y) + 14), sh)
    base.paste(im, (int(x), int(y)), mk)
    # luz de recorte azul na borda
    edge = mk.filter(ImageFilter.MaxFilter(5)); edge = Image.fromarray(np.clip(np.asarray(edge, np.int16) - np.asarray(mk, np.int16), 0, 255).astype(np.uint8))
    edge = edge.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(min(255, v * 1.6) * 0.8))
    base.paste(Image.new("RGB", im.size, tuple(min(255, c + 80) for c in ACC)), (int(x), int(y)), edge)

def label(L, lid, t_in, t):
    if V2: return label2(L, lid, t_in, t)
    k_in = eo(pr(t, t_in + 0.1, 0.35)); k_out = pr(t, t_in + 3.2, 0.35); a = k_in * (1 - k_out)
    if a <= 0.01: return
    n = f"{NUM[lid]:02d}"; name = LAY[lid]["nome"]; fn, fs = F("Inter-Bold", 30), F("Inter-SemiBold", 27)
    wpill = 68 + tw(name, fs) + 30; x = 36 - 30 * (1 - k_in); y = 46
    d = ImageDraw.Draw(L)
    d.rounded_rectangle([x, y, x + wpill, y + 56], radius=28, fill=(14, 14, 18, int(215 * a)), outline=(255, 255, 255, int(40 * a)), width=2)
    d.ellipse([x + 8, y + 8, x + 48, y + 48], fill=ACC + (int(255 * a),))
    d.text((x + 28 - tw(n, fn) / 2, y + 11), n, font=fn, fill=(255, 255, 255, int(255 * a)))
    d.text((x + 62, y + 12), name, font=fs, fill=(240, 240, 245, int(255 * a)))

def label2(L, lid, t_in, t):
    """Etiqueta do formato entrando da esquerda com motion blur (easing expo) e saindo esmaecendo."""
    if t < t_in + 0.1 or t > t_in + 3.6: return
    n = f"{NUM[lid]:02d}"; name = LAY[lid]["nome"]; fn, fs = M.font("botao", 30), M.font("texto", 27)
    wpill = int(68 + tw(name, fs) + 30); sp = Image.new("RGBA", (wpill + 4, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(sp)
    d.rounded_rectangle([0, 0, wpill, 56], radius=28, fill=(14, 14, 18, 215), outline=(255, 255, 255, 40), width=2)
    d.ellipse([8, 8, 48, 48], fill=ACC + (255,)); d.text((28 - tw(n, fn) / 2, 11), n, font=fn, fill=(255, 255, 255, 255))
    d.text((62, 12), name, font=fs, fill=(240, 240, 245, 255))
    a = 1 - pr(t, t_in + 3.2, 0.35); cx, cy = 36 + sp.width / 2, 46 + sp.height / 2
    M.move(L, sp, (cx - 380, cy), (cx, cy), t, t_in + 0.1, 0.45, kind="expo", blur=0.45, alpha=(a, a))

def title_fixed(L, a):
    if a <= 0.01: return
    T = PL["title"]; d = ImageDraw.Draw(L)
    kk = " ".join(T["kicker"].upper()); fk = M.font("apoio", 26) if V2 else F("Inter-SemiBold", 26)
    d.text((W / 2 - tw(kk, fk) / 2, 150), kk, font=fk, fill=(215, 220, 235, int(230 * a)))
    d.line([(W / 2 - 40, 196), (W / 2 + 40, 196)], fill=YEL + (int(255 * a),), width=3)
    f1 = M.font("titulo", 60) if V2 else F("Inter-Bold", 60); sp, pad = fx.text_sprite(T["l1"], f1, (255, 255, 255, 255))
    L.alpha_composite(fx.with_alpha(sp, a), (int(W / 2 - sp.width / 2), 222 - pad))
    f2 = F("InterDisplay-Black", 124); sp, pad = fx.text_sprite(T["l2"], f2, YEL + (255,))
    if V2: sp, gp = M.glow_sprite(sp, YEL, radius=22, strength=0.45); pad += gp   # brilho discreto na palavra-chave
    L.alpha_composite(fx.with_alpha(sp, a), (int(W / 2 - sp.width / 2), 296 - pad))

def tab_to_screen(st, crop, tx, ty):
    x, y, w, h = st["box"]; x0, y0, x1, y1 = crop
    return x + (tx - x0) / (x1 - x0) * w, y + (ty - y0) / (y1 - y0) * h

# legenda karaokê: frases curtas em tempo de saída
WS = json.load(open(PL["words"]))["words"]
def _phrases():
    out = []
    for (a, b), s0 in zip(SEGS, SEG0):
        cur = []
        for w in WS:
            if not (a - 0.05 <= w["start"] < b): continue
            ta, tb = s0 + (w["start"] - a) / SP, s0 + (min(w["end"], b) - a) / SP
            if cur and (ta - cur[-1][1] > 1.2 or len(cur) >= 4): out.append(cur); cur = []
            cur.append((ta, tb, w["text"]))
            if w["text"][-1] in ".?!,": out.append(cur); cur = []
        if cur: out.append(cur)
    return out
PHR = _phrases()

def compose(cam_im, tab_im, t, with_label=True):
    i = tl_index(t); tr = TRANS.get(i) if i else None; dt = t - TL_OUT[i] if tr else 99.0
    if tr and tr["type"] == "wipe" and 0 <= dt < tr.get("d", 0.55):   # a cena nova entra varrendo a anterior
        a = _compose(cam_im, tab_im, t, False, force=TL[i - 1][1], cap=False); b = _compose(cam_im, tab_im, t, with_label, cap=False)
        out = M.wipe(a, b, dt / tr.get("d", 0.55), angle=tr.get("angle", -18), edge=YEL, edge_w=9).convert("RGBA")
        Lc = Image.new("RGBA", (W, H), (0, 0, 0, 0)); caption(Lc, t, state(t)[0]); out.alpha_composite(Lc); out = out.convert("RGB")   # legenda por cima da varredura
    else:
        pb = tr if (tr and tr["type"] == "pullback" and 0 <= dt < tr.get("d", 0.9)) else None
        out = _compose(cam_im, tab_im, t, with_label, pb=(pb, TL_OUT[i]) if pb else None)
    for s0 in SEG0[1:]:   # emenda: whip curto (não onde já há wipe/pullback)
        dt = t - s0
        if -0.16 < dt < 0.16 and not any(abs(s0 - x) < 1e-3 for x in TRANS_T):
            kk = 1 - abs(dt) / 0.16; z = 1 + 0.04 * kk
            o = out.resize((int(W * z), int(H * z)), Image.BILINEAR); ox, oy = (o.width - W) // 2, (o.height - H) // 2
            out = o.crop((ox, oy, ox + W, oy + H)).filter(ImageFilter.GaussianBlur(9 * kk))
    if GRAIN: out = M.grain(out, t, GRAIN)
    return out

def caption(L, t, st):
    ph = next((p for p in reversed(PHR) if p[0][0] - 0.2 <= t), None)   # uma frase por vez: a última que começou
    if ph and t <= ph[-1][1] + 0.4 and t >= 0.3: pro.karaoke(L, ph, t, W / 2, st["cap_y"], PAL, size=60)

def _compose(cam_im, tab_im, t, with_label=True, force=None, pb=None, cap=True):
    tc = cam_t(t)
    if force: st, lid, t_in, k = lay_state(force, tc), force, 0.0, 1.0
    else: st, lid, t_in, k = state(t)
    stp = state(t - 1 / FPS)[0] if (V2 and not force and 0 < k < 1) else None   # para o motion blur da transformação
    base = STUDIO.copy()
    tcrop = tab_crop(st["tab"])
    if st["bg"] > 0.01: base = Image.blend(base, blur_fill(cam_im), min(1, st["bg"]))
    if st["bgtab"] > 0.01: base = Image.blend(base, blur_fill(tab_im, tcrop, 0.45), min(1, st["bgtab"]))
    els = [("cam", cam_im, cam_crop(st["cam"], tc), st["cam"]), ("tab", tab_im, tcrop, st["tab"])]
    if st["top"] == "cam": els = els[::-1]
    for kind, im, crop, s in els:
        a = s["a"] * (1 - st["cut"]) if kind == "cam" else s["a"]
        if a <= 0.01: continue
        sp, X, Y = card(im, crop, s, kind)
        if stp is not None:   # borrão na direção em que o cartão anda neste quadro
            x0, y0, w0, h0 = stp[kind]["box"]; x1, y1, w1, h1 = s["box"]
            dx, dy = (x1 + w1 / 2) - (x0 + w0 / 2), (y1 + h1 / 2) - (y0 + h0 / 2)
            if math.hypot(dx, dy) > 4: sp = M.motion_blur(sp, dx * 0.6, dy * 0.6, max_len=40, steps=9)
        full = s["box"][2] >= W - 2 and s["box"][3] >= H - 2 and s["r"] < 1
        put(base, sp, X, Y, a, shadow=not full)
    if st["cut"] > 0.01 or LAY[lid].get("cut"): cutout(base, cam_im, st, tc, st["cut"])
    if pb:   # pull back: a cena nova começa no detalhe e abre até o quadro (legenda e etiquetas ficam paradas)
        tr, t0 = pb; base = M.pullback(base, t, t0, tr.get("d", 0.9), tr["focus"], z0=tr.get("z0", 2.0), kind="expo")
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for hl in PL.get("highlight", []):   # caixa de destaque presa ao conteúdo do tablet
        h0, h1 = hl["t"]
        if h0 <= tc < h1 + 0.3:
            x0, y0 = tab_to_screen(st["tab"], tcrop, hl["box"][0], hl["box"][1]); x1, y1 = tab_to_screen(st["tab"], tcrop, hl["box"][2], hl["box"][3])
            ka = 1 - pr(tc, h1, 0.3); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            if hl.get("style") == "circle": M.hand_circle(ov, (x0, y0, x1, y1), t, out_t(h0), d=0.5, color=YEL, width=7, pad=(26, 18))
            else: fx.highlight_box(ov, [(out_t(h0), (x0, y0, x1, y1))], t, color=YEL, width=7, radius=16, fill_a=46)
            L.alpha_composite(fx.with_alpha(ov, ka))
    title_fixed(L, st["title"])
    if cap: caption(L, t, st)
    if with_label: label(L, lid, t_in, t)
    base = base.convert("RGBA"); base.alpha_composite(L); return base.convert("RGB")

# ------------------------------------------------------------------ leitura dos vídeos (com velocidade)
def reader(src, t0, dur, size):
    w, h = size
    vf = f"setpts=(PTS-STARTPTS)/{SP},fps={FPS},scale={w}:{h}:flags=bicubic"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0, t0):.3f}", "-i", src, "-t", f"{dur * SP + 0.5:.3f}", "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=w * h * 3 * 2)
    last = [None]
    def nxt():
        b = p.stdout.read(w * h * 3)
        if len(b) == w * h * 3: last[0] = Image.frombytes("RGB", (w, h), b)
        return last[0]
    def close():
        p.kill(); p.stdout.close(); p.wait()
    nxt.close = close
    return nxt

def frames_range(t_a, t_b):
    n0, n1 = int(round(t_a * FPS)), int(round(min(t_b, BODY) * FPS)); i = n0
    while i < n1:
        t = i / FPS; si = seg_of(t); a, b = SEGS[si]; s_end = SEG0[si] + (b - a) / SP
        j1 = max(i + 1, min(n1, int(math.ceil(s_end * FPS - 1e-6)))); tc0 = cam_t(t)
        rc = reader(PL["cam"], tc0, (j1 - i) / FPS, (CW, CH)); rt = reader(PL["tab"], tc0 - OFF, (j1 - i) / FPS, (TW, TH))
        for j in range(i, j1):
            tt = j / FPS; ci, ti = rc(), rt()
            yield tt, compose(ci, ti, tt)
        rc.close(); rt.close(); i = j1   # fecha os leitores do trecho (sem isso a memória cresce a cada emenda)

# ------------------------------------------------------------------ grade final + encerramento
def grid_card(t, thumbs):
    G = PL["grid"]; base = STUDIO.copy().convert("RGBA"); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    k = eo(pr(t, 0, 0.45)); ft = F("Inter-Bold", 58); s = G["title"]
    if V2: M.mask_reveal(L, s, t, 0.05, W / 2, 178, font=M.font("titulo", 64), color=(255, 255, 255), line_col=YEL, d=0.5)
    else: d.text((W / 2 - tw(s, ft) / 2, 120 - 20 * (1 - k)), s, font=ft, fill=(255, 255, 255, int(255 * k)))
    cols = 4; tw_, th_ = 222, 395; gx, gy = 22, 74; n = len(thumbs)
    y0 = 250
    fn, fs = F("Inter-Bold", 24), F("Inter-SemiBold", 19)
    for i, (lid, im) in enumerate(thumbs):
        r, c = divmod(i, cols); inrow = min(cols, n - r * cols)
        x0 = (W - inrow * tw_ - (inrow - 1) * gx) / 2
        kk = eo(pr(t, 0.2 + 0.07 * i, 0.35))
        if kk <= 0: continue
        cx = x0 + c * (tw_ + gx); cy = y0 + r * (th_ + gy) + 30 * (1 - kk)
        sp = Image.new("RGBA", (tw_, th_)); sp.paste(im.resize((tw_, th_), Image.LANCZOS), (0, 0), rmask(tw_, th_, 14))
        base.alpha_composite(fx.with_alpha(sp, kk), (int(cx), int(cy)))
        d.ellipse([cx - 12, cy - 12, cx + 34, cy + 34], fill=ACC + (int(255 * kk),))
        nn = f"{NUM[lid]:02d}"; d.text((cx + 11 - tw(nn, fn) / 2, cy - 4), nn, font=fn, fill=(255, 255, 255, int(255 * kk)))
        nm = LAY[lid]["curto"]; d.text((cx + tw_ / 2 - tw(nm, fs) / 2, cy + th_ + 12), nm, font=fs, fill=(228, 228, 236, int(255 * kk)))
    # CTA de comentário
    kc = back(pr(t, 1.2, 0.35), 1.8)
    if kc > 0:
        f1, f2 = F("Inter-SemiBold", 44), F("InterDisplay-Black", 64); a1, a2 = G["sub"]
        wtot = tw(a1 + " ", f1) + tw(a2, f2) + 70; x = W / 2 - wtot / 2; y = 1700
        d.rounded_rectangle([x, y, x + wtot, y + 110], radius=55, fill=(18, 18, 26, int(235 * min(1, kc))), outline=YEL + (int(255 * min(1, kc)),), width=3)
        d.text((x + 35, y + 28), a1, font=f1, fill=(255, 255, 255, int(255 * min(1, kc))))
        d.text((x + 35 + tw(a1 + " ", f1), y + 18), a2, font=f2, fill=YEL + (int(255 * min(1, kc)),))
    base.alpha_composite(L); return base.convert("RGB")

def sub_button(L, t, t0, cx, cy):
    if t < t0: return
    k = eo(pr(t, t0, 0.3)); clicked = t >= t0 + 1.0; pk = 1.0 + 0.08 * math.sin(math.pi * pr(t, t0 + 1.0, 0.25)) if clicked else 1.0
    lab = "Inscrito" if clicked else "Inscreva-se"; f = F("Inter-Bold", 54); bw, bh = (tw(lab, f) + 150) * pk, 124 * pk
    d = ImageDraw.Draw(L); a = int(255 * k); y = cy + 30 * (1 - k)
    col = (58, 58, 62, a) if clicked else (196, 22, 28, a)
    d.rounded_rectangle([cx - bw / 2, y - bh / 2, cx + bw / 2, y + bh / 2], radius=int(bh / 2), fill=col)
    ix = cx - bw / 2 + 52 * pk; iy = y
    if clicked:
        d.pieslice([ix - 18, iy - 24, ix + 18, iy + 16], 180, 360, fill=(255, 255, 255, a)); d.rectangle([ix - 18, iy - 5, ix + 18, iy + 12], fill=(255, 255, 255, a))
        d.ellipse([ix - 6, iy + 12, ix + 6, iy + 22], fill=(255, 255, 255, a))
    else: d.polygon([(ix - 14, iy - 20), (ix - 14, iy + 20), (ix + 20, iy)], fill=(255, 255, 255, a))
    d.text((ix + 40 * pk, y - 33), lab, font=f, fill=(255, 255, 255, a))
    if t0 + 0.35 <= t < t0 + 2.2:
        cu = eio(pr(t, t0 + 0.35, 0.6)); mx = cx + bw * 0.18 + (1 - cu) * 220; my = y + 20 + (1 - cu) * 160
        if t0 + 0.95 <= t < t0 + 1.1: mx += 2; my += 3
        z = 3.2; pts = [(0, 0), (0, 17), (4.5, 13), (7.5, 20), (10, 19), (7, 12.5), (12.5, 12.5)]
        d.polygon([(mx + x * z, my + y_ * z) for x, y_ in pts], fill=(255, 255, 255, 255), outline=(20, 20, 20, 255))

END_BG = [None]
def end_card(t):
    E = PL["end"]
    if END_BG[0] is None:
        END_BG[0] = STUDIO
    base = END_BG[0].copy().convert("RGBA"); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    kk = " ".join(E["kicker"].upper()); fk = F("Inter-SemiBold", 26); al = int(230 * eo(pr(t, 0, 0.4)))
    d.text((W / 2 - tw(kk, fk) / 2, 640), kk, font=fk, fill=(215, 220, 235, al)); d.line([(W / 2 - 40, 686), (W / 2 + 40, 686)], fill=YEL + (al,), width=3)
    fx.kinetic_title(L, "assista o vídeo", "COMPLETO", t, 0.0, W / 2, 820, PAL, size=150, color=YEL, kicker_scale=0.3, per_letter=0.035)
    f3 = F("Inter-Bold", 50); s = "no canal " + E["handle"]; k3 = eo(pr(t, 0.6, 0.35))
    sp, pad = fx.text_sprite(s, f3, (255, 255, 255, 255)); L.alpha_composite(fx.with_alpha(sp, k3), (int(W / 2 - sp.width / 2), int(1035 - pad + 16 * (1 - k3))))
    sub_button(L, t, 0.9, W / 2, 1290)
    base.alpha_composite(L); out = base.convert("RGB")
    if t > ED - 0.35: out = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), out, max(0, (ED - t) / 0.35))
    return out

def thumbs_load():
    return [(lid, Image.open(f"{WK}/thumb_{lid}.jpg")) for lid in ORDER if os.path.exists(f"{WK}/thumb_{lid}.jpg")]

def tail_frame(t, th):
    out = grid_card(t, th) if t < GD else end_card(t - GD)
    return M.grain(out, BODY + t, GRAIN) if GRAIN else out

def encode(path):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "medium", "-crf", str(PL.get("crf", 18)), "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)

if MODE == "frame":
    t = float(sys.argv[3])
    if t >= BODY: im = tail_frame(t - BODY, thumbs_load())
    else: _, im = next(frames_range(t, t + 1 / FPS))
    im.save(f"{WK}/frame_{t:.2f}.jpg", quality=90); print("ok", t, cam_t(t), state(min(t, BODY - 0.01))[1])
elif MODE == "thumbs":   # miniatura de cada formato (sem etiqueta), no meio do seu uso
    done = set()
    for i, (t0, lid) in enumerate(TL):
        if lid in done: continue
        ta = TL_OUT[i]; tb = TL_OUT[i + 1] if i + 1 < len(TL) else BODY
        to = min(ta + max(MORPH + 0.4, (tb - ta) * 0.6), tb - 0.1); tc = cam_t(to)
        si = seg_of(to); rc = reader(PL["cam"], tc, 0.1, (CW, CH)); rt = reader(PL["tab"], tc - OFF, 0.1, (TW, TH))
        im = compose(rc(), rt(), to, with_label=False)
        im.save(f"{WK}/thumb_{lid}.jpg", quality=90); done.add(lid); print("thumb", lid, round(to, 2), round(tc, 2))
    grid_card(GD - 0.5, thumbs_load()).save(f"{WK}/formatos.jpg", quality=92); print("grade ok")
elif MODE == "parte":
    k, n = int(sys.argv[3]), int(sys.argv[4]); edges = np.linspace(0, TOTAL, n + 1)
    ta, tb = round(edges[k] * FPS) / FPS, round(edges[k + 1] * FPS) / FPS
    enc = encode(f"{WK}/parte_{k}.mp4"); th = thumbs_load() if tb > BODY else []; cnt = 0
    for tt, im in frames_range(ta, min(tb, BODY)): enc.stdin.write(im.tobytes()); cnt += 1
    for j in range(int(round(max(ta, BODY) * FPS)), int(round(tb * FPS))):
        enc.stdin.write(tail_frame(j / FPS - BODY, th).tobytes()); cnt += 1
    enc.stdin.close(); enc.wait(); print("parte", k, cnt, "quadros")
elif MODE == "audio":
    vchain = "highpass=f=80,afftdn=nf=-30:nr=8,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=2," + PL.get("voice_eq", "") + ",loudnorm=I=-14:TP=-1.5:LRA=8"
    inp, fl = [], []
    for j, (a, b) in enumerate(SEGS):
        inp += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", PL["cam"]]
        inp += ["-ss", f"{a - OFF:.3f}", "-t", f"{b - a:.3f}", "-i", PL["tab"]]
        fl.append(f"[{2 * j}:a:0]aresample=48000,afade=t=in:d=0.03,afade=t=out:st={b - a - 0.05:.3f}:d=0.05[v{j}]")
        fl.append(f"[{2 * j + 1}:a:{PL.get('tab_sys_track', 0)}]aresample=48000,volume={PL.get('sys_gain', 0.5)},afade=t=in:d=0.05,afade=t=out:st={b - a - 0.08:.3f}:d=0.08[s{j}]")
    fl.append("".join(f"[v{j}]" for j in range(len(SEGS))) + f"concat=n={len(SEGS)}:v=0:a=1,atempo={SP},{vchain}[voz]")
    fl.append("".join(f"[s{j}]" for j in range(len(SEGS))) + f"concat=n={len(SEGS)}:v=0:a=1,atempo={SP}[sis]")
    fl.append(f"[voz][sis]amix=inputs=2:normalize=0,apad=pad_dur={GD + ED + 0.5:.2f}[mix]")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", ";".join(fl), "-map", "[mix]", "-t", f"{TOTAL:.3f}", "-ar", "48000", f"{WK}/voz.wav"], check=True)
    import soundfile as sf
    x, sr = sf.read(f"{WK}/voz.wav", dtype="float32"); x = x if x.ndim == 2 else np.stack([x, x], 1)
    x[int(BODY * sr):] = 0   # depois da fala: só os efeitos
    rng = np.random.default_rng(1); d = int(0.5 * sr); nz = rng.normal(0, 1, d).astype(np.float32)
    env = np.sin(np.linspace(0, np.pi, d)) ** 2; ff = np.fft.rfft(nz); fr = np.fft.rfftfreq(d, 1 / sr)
    ws = np.fft.irfft(ff * np.exp(-((fr - 900) / 700) ** 2), d).astype(np.float32); ws = ws / (np.abs(ws).max() + 1e-9) * env * 0.12
    def add(sig, at, g):
        i0 = int(at * sr)
        if i0 < 0 or i0 >= len(x): return
        s = sig[: len(x) - i0] * g; x[i0:i0 + len(s)] += s[:, None]
    db = lambda v: 10 ** (v / 20)
    if not V2:
        for to in TL_OUT[1:]:
            if to is not None: add(ws, to - 0.25, 1.0)
        add(ws, BODY - 0.25, 1.3); add(ws, BODY + GD - 0.25, 1.3)
        for hl in PL.get("highlight", []): add(fx.chime(sr), out_t(hl["t"][0]) + 0.05, db(-24))
    else:   # som em cada movimento (motion.SFX), baixo sob a voz
        S = M.SFX(sr)
        for i, to in enumerate(TL_OUT):
            if to is None: continue
            if i:
                ty = TRANS.get(i, {}).get("type", "morph")
                if ty == "wipe": add(S.swipe(0.32), to - 0.02, db(-15))
                elif ty == "pullback": add(S.whoosh(0.7, 1900, 450, 800), to - 0.05, db(-16)); add(S.hit(64, 0.5), to + 0.03, db(-25))
                else: add(S.whoosh(0.45, 600, 1400, 600), to - 0.2, db(-18))
            add(S.pop(660), to + 0.14, db(-29))   # etiqueta do formato
        for hl in PL.get("highlight", []):
            t0 = out_t(hl["t"][0]); add(S.whoosh(0.5, 2600, 3600, 900), t0, db(-27)); add(fx.chime(sr), t0 + 0.45, db(-24))
        add(S.whoosh(0.5, 700, 1500, 600), BODY - 0.25, db(-15)); add(S.whoosh(0.5, 700, 1500, 600), BODY + GD - 0.25, db(-15))
        for j in range(len(ORDER)): add(S.tick(1700 + 70 * j), BODY + 0.2 + 0.07 * j + 0.05, db(-30))
        add(S.pop(520), BODY + 1.22, db(-22)); add(S.click(), BODY + GD + 1.9, db(-17))
    add(fx.chime(sr, f=988), BODY + 1.25, db(-25)); add(fx.chime(sr, f=1568), BODY + GD + 1.9, db(-24))
    sf.write(f"{WK}/audio.wav", np.clip(x, -1, 1), sr); print("audio ok", round(len(x) / sr, 2))
elif MODE == "pack":
    n = int(sys.argv[3]); out = sys.argv[4]
    open(f"{WK}/partes.txt", "w").write("".join(f"file '{WK}/parte_{k}.mp4'\n" for k in range(n)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{WK}/partes.txt", "-i", f"{WK}/audio.wav",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", out], check=True)
    print("ok", out, round(os.path.getsize(out) / 2 ** 20, 1), "MiB")
