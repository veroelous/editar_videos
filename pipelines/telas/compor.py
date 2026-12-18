"""Câmera + gravação de tela (tablet/celular/PC) num vídeo 16:9, com layouts que se transformam um no outro.
Pedido do Manoel (17/12/2026): demonstrar as configurações possíveis de compartilhamento de tela.

Plano (JSON):
  cam, tab: arquivos-fonte; off: segundos do tablet = segundos da câmera - off (achado por correlação do áudio)
  face: json [[t, cx, cy, w, h], ...] (0..1) do rosto na câmera (mediapipe, 2/s) — o recorte da câmera segue o rosto
  segs: [[ini, fim], ...] trechos da câmera que ficam (o resto é cortado; as emendas ganham um "whip" rápido)
  regions: {nome: [x0, y0, x1, y1]} recortes da tela do tablet (ex.: "papel" = só a lousa, sem cabeçalho)
  auto: [[ini, fim, região], ...] região usada quando o layout pede "auto" (ex.: OneNote → "papel")
  layouts: {id: {nome, bg (0 estúdio .. 1 câmera desfocada), brand, top ("cam"|"tab"),
             cam: {box, r, cz (zoom), fx, fy (onde o rosto fica no quadro), a, phone, ring},
             tab: {box, r, src ("auto" | região), a, dev (moldura de aparelho), tilt (graus, perspectiva)}}}
  timeline: [[t_câmera, id_layout], ...]   troca com transformação suave (0,8 s), exceto no início de trecho
  final: true → quadro final com a grade de todos os layouts numerados (para escolher)
Uso: compor.py <plano.json> [parte k n | thumbs | audio | pack | frame <t_saida>]"""
import json, os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, "/home/user/editar_videos/pipelines/efeitos")
import fx
from fx import F, tw, eo, eio, pr, _persp_coeffs

PL = json.load(open(sys.argv[1])); MODE = sys.argv[2] if len(sys.argv) > 2 else "frame"
W, H, FPS = 1920, 1080, 30
CW, CH = 1920, 1080          # câmera
TW, TH = PL.get("tab_size", [1440, 1080])
OFF = PL["off"]; WK = PL["work"]; os.makedirs(WK, exist_ok=True)
ACC = tuple(PL.get("accent", [43, 107, 251])); INK = (255, 255, 255)
LAY = PL["layouts"]; ORDER = list(LAY.keys()); NUM = {k: i + 1 for i, k in enumerate(ORDER)}
MORPH = PL.get("morph", 0.8)

# ------------------------------------------------------------------ tempo de saída ↔ tempo da câmera
SEGS = PL["segs"]; SEG0 = []; acc = 0.0
for a, b in SEGS: SEG0.append(acc); acc += b - a
BODY = acc; FINAL = PL.get("final_dur", 7.0) if PL.get("final") else 0.0; TOTAL = BODY + FINAL
def cam_t(t):
    for (a, b), s0 in zip(SEGS, SEG0):
        if t < s0 + (b - a): return a + (t - s0)
    return SEGS[-1][1]
def seg_of(t):
    for i, ((a, b), s0) in enumerate(zip(SEGS, SEG0)):
        if t < s0 + (b - a): return i
    return len(SEGS) - 1

# ------------------------------------------------------------------ rosto (suavizado)
FA = np.array(json.load(open(PL["face"])))
def _smooth(col, k=5):
    v = FA[:, col]; ker = np.ones(k) / k; return np.convolve(np.pad(v, (k // 2, k // 2), mode="edge"), ker, "valid")
FX_, FY_ = _smooth(1), _smooth(2)
def face(tc): return float(np.interp(tc, FA[:, 0], FX_)) * CW, float(np.interp(tc, FA[:, 0], FY_)) * CH

# ------------------------------------------------------------------ estado do layout
def region(name, tc):
    if name == "auto":
        name = next((r for a, b, r in PL.get("auto", []) if a <= tc < b), "full")
    return PL["regions"].get(name, [0, 0, TW, TH])
def lay_state(lid, tc):
    L = LAY[lid]; c = dict(box=[0, 0, W, H], r=0, cz=1.0, fx=0.5, fy=0.42, a=1.0, phone=0.0, ring=0.0); c.update(L.get("cam", {}))
    t = dict(box=[0, 0, W, H], r=0, src="auto", a=1.0, dev=0.0, tilt=0.0); t.update(L.get("tab", {}))
    t["rect"] = list(region(t["src"], tc)); t["left"] = 1.0 if (t["src"] if t["src"] != "auto" else next((r for a, b, r in PL.get("auto", []) if a <= tc < b), "full")) in PL.get("anchor_left", []) else 0.0
    return dict(bg=L.get("bg", 0.0), brand=L.get("brand", 0.0), top=L.get("top", "cam"), cam=c, tab=t)
def lerp(a, b, k):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a + (b - a) * k
    if isinstance(a, list): return [lerp(x, y, k) for x, y in zip(a, b)]
    if isinstance(a, dict): return {kk: lerp(a[kk], b[kk], k) for kk in a}
    return b if k >= 0.5 else a
TL = PL["timeline"]
SEG_STARTS = [a for a, b in SEGS]
def state(tc):
    i = max(j for j, (t0, _) in enumerate(TL) if t0 <= tc + 1e-6) if tc >= TL[0][0] else 0
    t0, lid = TL[i]; cur = lay_state(lid, tc)
    if i == 0 or any(abs(t0 - s) < 0.05 for s in SEG_STARTS): return cur, lid, t0, 1.0
    k = (tc - t0) / MORPH
    if k >= 1: return cur, lid, t0, 1.0
    prev = lay_state(TL[i - 1][1], tc); return lerp(prev, cur, eio(k)), lid, t0, k

# ------------------------------------------------------------------ desenho
def studio_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.5) / W) ** 2 + ((yy - H * 0.38) / H) ** 2)
    base = np.array([24, 25, 29], np.float32); edge = np.array([10, 10, 12], np.float32)
    k = np.clip(d / 0.75, 0, 1)[..., None]; img = base * (1 - k) + edge * k
    glow = np.exp(-(((xx - W * 0.78) / (W * 0.35)) ** 2 + ((yy - H * 0.1) / (H * 0.45)) ** 2))[..., None]
    img = img + glow * np.array(ACC, np.float32) * 0.10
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
    if rw / rh > A:   # mais largo que o quadro: corta dos lados (ou só da direita, se o conteúdo começa na esquerda)
        nw = rh * A; cx = (x0 + x1) / 2 * (1 - st.get("left", 0)) + (x0 + nw / 2) * st.get("left", 0); x0, x1 = cx - nw / 2, cx + nw / 2
    else: nh = rw / A; y1 = y0 + nh   # mais alto que o quadro: fica com o topo (onde está o conteúdo)
    return (x0, y0, x1, y1)

def rmask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=max(0, int(r)), fill=255); return m

def card(src_img, crop, st, kind):
    """Devolve (sprite RGBA, x, y) já com moldura (aparelho/celular), cantos e perspectiva."""
    x, y, w, h = [float(v) for v in st["box"]]; w, h = max(2, int(round(w))), max(2, int(round(h)))
    scr = src_img.resize((w, h), Image.BILINEAR, box=crop)
    bz = 0; r = st["r"]
    if kind == "tab" and st["dev"] > 0.01: bz = int(round(22 * st["dev"]))
    if kind == "cam" and st["phone"] > 0.01: bz = int(round(14 * st["phone"]))
    sp = Image.new("RGBA", (w + 2 * bz, h + 2 * bz), (0, 0, 0, 0)); d = ImageDraw.Draw(sp)
    if bz:
        d.rounded_rectangle([0, 0, w + 2 * bz - 1, h + 2 * bz - 1], radius=int(r + bz), fill=(16, 16, 19, 255), outline=(92, 92, 104, 255), width=2)
    sp.paste(scr, (bz, bz), rmask(w, h, r))
    if kind == "cam" and st["phone"] > 0.3:   # ilha do celular
        a = int(255 * min(1, (st["phone"] - 0.3) / 0.4)); cx = (w + 2 * bz) / 2
        d.rounded_rectangle([cx - w * 0.13, bz + 14, cx + w * 0.13, bz + 14 + w * 0.06], radius=w * 0.03, fill=(0, 0, 0, a))
    if kind == "cam" and st["ring"] > 0.01:
        d.rounded_rectangle([bz, bz, bz + w - 1, bz + h - 1], radius=int(r), outline=ACC + (int(255 * st["ring"]),), width=5)
    elif kind == "tab" and bz == 0 and st["r"] > 2:
        d.rounded_rectangle([0, 0, w - 1, h - 1], radius=int(r), outline=(255, 255, 255, 40), width=2)
    X, Y = x - bz, y - bz
    if abs(st.get("tilt", 0)) > 0.3:   # perspectiva: gira em Y (lado direito afunda quando tilt > 0)
        a = math.radians(st["tilt"]); sw_, sh_ = sp.size; k = 0.42 * math.sin(abs(a)); cx = math.cos(a)
        nw = sw_ * cx; dx = (sw_ - nw) / 2
        if st["tilt"] > 0: dst = [(dx, 0), (dx + nw, sh_ * k / 2), (dx + nw, sh_ * (1 - k / 2)), (dx, sh_)]
        else: dst = [(dx, sh_ * k / 2), (dx + nw, 0), (dx + nw, sh_), (dx, sh_ * (1 - k / 2))]
        src = [(0, 0), (sw_, 0), (sw_, sh_), (0, sh_)]
        sp = sp.transform(sp.size, Image.PERSPECTIVE, _persp_coeffs(src, dst), Image.BICUBIC)
    return sp, int(round(X)), int(round(Y))

def put(base, sp, X, Y, alpha, shadow=True):
    if alpha <= 0.01: return
    if alpha < 0.99: sp = fx.with_alpha(sp, alpha)
    if shadow:
        q = 4; sw_, sh_ = sp.size; pad = 96
        sm = Image.new("L", (sw_ // q + 2 * pad // q, sh_ // q + 2 * pad // q), 0)
        sm.paste(sp.getchannel("A").resize((max(1, sw_ // q), max(1, sh_ // q))), (pad // q, pad // q))
        sm = sm.filter(ImageFilter.GaussianBlur(7)).resize((sw_ + 2 * pad, sh_ + 2 * pad), Image.BILINEAR).point(lambda v: int(v * 0.62))
        base.paste(Image.new("RGB", sm.size, (0, 0, 0)), (X - pad, Y - pad + 18), sm)
    base.paste(sp, (X, Y), sp)

def label(L, lid, t_in, tc):
    """Etiqueta do layout: número + nome, entra deslizando e sai depois de ~3,5 s."""
    k_in = eo(pr(tc, t_in + 0.15, 0.4)); k_out = pr(tc, t_in + 3.8, 0.4); a = k_in * (1 - k_out)
    if a <= 0.01: return
    n = f"{NUM[lid]:02d}"; name = LAY[lid]["nome"]; fn, fs = F("Inter-Bold", 34), F("Inter-SemiBold", 30)
    wpill = 76 + tw(name, fs) + 34; x = 44 - 30 * (1 - k_in); y = 40
    d = ImageDraw.Draw(L)
    d.rounded_rectangle([x, y, x + wpill, y + 62], radius=31, fill=(14, 14, 18, int(215 * a)), outline=(255, 255, 255, int(40 * a)), width=2)
    d.ellipse([x + 9, y + 9, x + 53, y + 53], fill=ACC + (int(255 * a),))
    d.text((x + 31 - tw(n, fn) / 2, y + 12), n, font=fn, fill=(255, 255, 255, int(255 * a)))
    d.text((x + 70, y + 14), name, font=fs, fill=(240, 240, 245, int(255 * a)))

def brand(L, a, tc):
    if a <= 0.01: return
    d = ImageDraw.Draw(L); kk = " ".join(PL.get("brand_kicker", "DEMONSTRAÇÃO").upper()); fk = F("Inter-SemiBold", 22)
    d.text((58, 56), kk, font=fk, fill=(200, 200, 210, int(220 * a)))
    ft = F("Inter-Bold", 40); d.text((58, 86), PL.get("brand_title", ""), font=ft, fill=(255, 255, 255, int(255 * a)))
    d.rounded_rectangle([W - 300, 70, W - 58, 118], radius=24, fill=ACC + (int(235 * a),))
    fb = F("Inter-Bold", 24); s = PL.get("brand_tag", "AO VIVO NA TELA"); d.text((W - 179 - tw(s, fb) / 2, 81), s, font=fb, fill=(255, 255, 255, int(255 * a)))

def lower_third(L, tc):
    lt = PL.get("lower_third")
    if not lt: return
    t0, t1 = lt["t"]; a = eo(pr(tc, t0, 0.45)) * (1 - pr(tc, t1 - 0.4, 0.4))
    if a <= 0.01: return
    d = ImageDraw.Draw(L); f1, f2 = F("Inter-Bold", 44), F("Inter-Medium", 28); x = 80 - 40 * (1 - a); y = H - 210
    wbar = max(tw(lt["nome"], f1), tw(lt["sub"], f2)) + 70
    d.rounded_rectangle([x, y, x + wbar * a, y + 118], radius=18, fill=(14, 14, 18, int(205 * a)))
    d.rectangle([x, y + 18, x + 6, y + 100], fill=ACC + (int(255 * a),))
    d.text((x + 30, y + 14), lt["nome"], font=f1, fill=(255, 255, 255, int(255 * a))); d.text((x + 30, y + 70), lt["sub"], font=f2, fill=(205, 205, 215, int(255 * a)))

def compose(cam_im, tab_im, tc, t_out, with_label=True):
    st, lid, t_in, k = state(tc)
    base = STUDIO.copy()
    if st["bg"] > 0.01:
        b = cam_im.resize((96, 54), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2)).resize((W, H), Image.BICUBIC)
        b = Image.blend(b, Image.new("RGB", (W, H), (8, 8, 10)), 0.5); base = Image.blend(base, b, min(1, st["bg"]))
    els = [("cam", cam_im, cam_crop(st["cam"], tc), st["cam"]), ("tab", tab_im, tab_crop(st["tab"]), st["tab"])]
    if st["top"] == "cam": els = els[::-1]   # o de cima é desenhado por último
    for kind, im, crop, s in els:
        sp, X, Y = card(im, crop, s, kind)
        full = s["box"][2] >= W - 2 and s["box"][3] >= H - 2 and s["r"] < 1
        put(base, sp, X, Y, s["a"], shadow=not full)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    brand(L, st["brand"], tc); lower_third(L, tc)
    if with_label: label(L, lid, t_in, tc)
    base = base.convert("RGBA"); base.alpha_composite(L); out = base.convert("RGB")
    # emenda de trechos: "whip" (desfoque + leve zoom) para disfarçar o corte
    for s0 in SEG0[1:]:
        dt = t_out - s0
        if -0.22 < dt < 0.22:
            kk = 1 - abs(dt) / 0.22; z = 1 + 0.05 * kk
            o = out.resize((int(W * z), int(H * z)), Image.BILINEAR); ox, oy = (o.width - W) // 2, (o.height - H) // 2
            out = o.crop((ox, oy, ox + W, oy + H)).filter(ImageFilter.GaussianBlur(10 * kk))
    if t_out < 0.35: out = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), out, t_out / 0.35)
    return out

# ------------------------------------------------------------------ leitura dos vídeos
def reader(src, t0, dur, size, extra=""):
    w, h = size
    vf = (extra + "," if extra else "") + f"fps={FPS},scale={w}:{h}:flags=bicubic"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0, t0):.3f}", "-i", src, "-t", f"{dur + 0.5:.3f}", "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=10 ** 8)
    last = [None]
    def nxt():
        b = p.stdout.read(w * h * 3)
        if len(b) == w * h * 3: last[0] = Image.frombytes("RGB", (w, h), b)
        return last[0]
    return nxt

def frames_range(t_a, t_b):
    """Gera (t_out, quadro) de t_a a t_b (saída), abrindo leitores novos a cada trecho."""
    n0, n1 = int(round(t_a * FPS)), int(round(min(t_b, BODY) * FPS)); i = n0
    while i < n1:
        t = i / FPS; si = seg_of(t); a, b = SEGS[si]; s_end = SEG0[si] + (b - a)
        j1 = max(i + 1, min(n1, int(math.ceil(s_end * FPS - 1e-6)))); tc0 = cam_t(t)
        rc = reader(PL["cam"], tc0, (j1 - i) / FPS, (CW, CH)); rt = reader(PL["tab"], tc0 - OFF, (j1 - i) / FPS, (TW, TH))
        for j in range(i, j1):
            tt = j / FPS; ci, ti = rc(), rt()
            yield tt, compose(ci, ti, cam_t(tt), tt)
        i = j1

def final_card(t, thumbs):
    """Grade com os layouts numerados (miniaturas reais) — 'qual você quer?'."""
    base = STUDIO.copy().convert("RGBA"); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    k = eo(pr(t, 0, 0.5)); ft = F("Inter-Bold", 54); s = PL.get("final_title", "Qual layout você quer usar?")
    d.text((W / 2 - tw(s, ft) / 2, 150 - 20 * (1 - k)), s, font=ft, fill=(255, 255, 255, int(255 * k)))
    n = len(thumbs); cols = 5; rows = (n + cols - 1) // cols; tw_, th_ = 330, 186; gx, gy = 30, 92
    x0 = (W - cols * tw_ - (cols - 1) * gx) / 2; y0 = 300
    fn, fs = F("Inter-Bold", 26), F("Inter-Medium", 22)
    for i, (lid, im) in enumerate(thumbs):
        kk = eo(pr(t, 0.25 + 0.08 * i, 0.4))
        if kk <= 0: continue
        cx = x0 + (i % cols) * (tw_ + gx); cy = y0 + (i // cols) * (th_ + gy) + 30 * (1 - kk)
        sp = Image.new("RGBA", (tw_, th_)); sp.paste(im.resize((tw_, th_), Image.LANCZOS), (0, 0), rmask(tw_, th_, 14))
        base.alpha_composite(fx.with_alpha(sp, kk), (int(cx), int(cy)))
        d.ellipse([cx - 14, cy - 14, cx + 34, cy + 34], fill=ACC + (int(255 * kk),))
        nn = f"{NUM[lid]:02d}"; d.text((cx + 10 - tw(nn, fn) / 2, cy - 6), nn, font=fn, fill=(255, 255, 255, int(255 * kk)))
        nm = LAY[lid]["nome"]; f2 = fs if tw(nm, fs) <= tw_ else F("Inter-Medium", 19)
        d.text((cx, cy + th_ + 12), nm, font=f2, fill=(230, 230, 236, int(255 * kk)))
    base.alpha_composite(L); out = base.convert("RGB")
    if t > FINAL - 0.6: out = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), out, max(0, (FINAL - t) / 0.6))
    return out

def thumbs_load():
    return [(lid, Image.open(f"{WK}/thumb_{lid}.jpg")) for lid in ORDER if os.path.exists(f"{WK}/thumb_{lid}.jpg")]

def encode(path):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)

if MODE == "frame":   # um quadro para conferir
    t = float(sys.argv[3]); g = frames_range(t, t + 1 / FPS); tt, im = next(g); im.save(f"{WK}/frame_{t:.1f}.jpg", quality=90); print("ok", tt, cam_t(tt))
elif MODE == "thumbs":   # uma miniatura por layout, no meio de cada uso (depois da transformação)
    done = set()
    for i, (t0, lid) in enumerate(TL):
        if lid in done: continue
        t1 = TL[i + 1][0] if i + 1 < len(TL) else SEGS[-1][1]; t1 = min(t1, next(b for a, b in SEGS if a <= t0 < b)); tc = min(t0 + max(MORPH + 0.6, (t1 - t0) * 0.55), t1 - 0.2)
        to = next(SEG0[k] + (tc - a) for k, (a, b) in enumerate(SEGS) if a <= tc < b)
        g = frames_range(to, to + 1 / FPS); _, im = next(g)
        im.save(f"{WK}/thumb_{lid}.jpg", quality=90); done.add(lid); print("thumb", lid, round(tc, 1))
    th = thumbs_load(); sheet = final_card(FINAL / 2, th); sheet.save(f"{WK}/layouts.jpg", quality=92); print("folha de layouts ok")
elif MODE == "parte":   # parte k de n (paralelo)
    k, n = int(sys.argv[3]), int(sys.argv[4]); edges = np.linspace(0, TOTAL, n + 1); ta, tb = edges[k], edges[k + 1]
    ta, tb = round(ta * FPS) / FPS, round(tb * FPS) / FPS
    enc = encode(f"{WK}/parte_{k}.mp4"); th = thumbs_load() if tb > BODY else []
    cnt = 0
    for tt, im in frames_range(ta, min(tb, BODY)): enc.stdin.write(im.tobytes()); cnt += 1
    for j in range(int(round(max(ta, BODY) * FPS)), int(round(tb * FPS))):
        enc.stdin.write(final_card(j / FPS - BODY, th).tobytes()); cnt += 1
    enc.stdin.close(); enc.wait(); print("parte", k, cnt, "quadros")
elif MODE == "audio":
    vchain = "highpass=f=80,afftdn=nf=-30:nr=8,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=2," + PL.get("voice_eq", "") + ",loudnorm=I=-15:TP=-1.5:LRA=8"
    inp, fl, lab = [], [], []
    for j, (a, b) in enumerate(SEGS):
        inp += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", PL["cam"]]
        inp += ["-ss", f"{a - OFF:.3f}", "-t", f"{b - a:.3f}", "-i", PL["tab"]]
        fl.append(f"[{2 * j}:a:0]aresample=48000,afade=t=in:d=0.03,afade=t=out:st={b - a - 0.05:.3f}:d=0.05[v{j}]")
        fl.append(f"[{2 * j + 1}:a:{PL.get('tab_sys_track', 0)}]aresample=48000,volume={PL.get('sys_gain', 0.5)},afade=t=in:d=0.05,afade=t=out:st={b - a - 0.08:.3f}:d=0.08[s{j}]")
    fl.append("".join(f"[v{j}]" for j in range(len(SEGS))) + f"concat=n={len(SEGS)}:v=0:a=1,{vchain}[voz]")
    fl.append("".join(f"[s{j}]" for j in range(len(SEGS))) + f"concat=n={len(SEGS)}:v=0:a=1[sis]")
    fl.append(f"[voz][sis]amix=inputs=2:normalize=0,apad=pad_dur={FINAL + 0.5:.2f},afade=t=out:st={BODY + 0.2:.2f}:d=1.2[mix]")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", ";".join(fl), "-map", "[mix]", "-t", f"{TOTAL:.3f}", "-ar", "48000", f"{WK}/voz.wav"], check=True)
    # whoosh suave em cada troca de layout
    import soundfile as sf
    x, sr = sf.read(f"{WK}/voz.wav", dtype="float32"); x = x if x.ndim == 2 else np.stack([x, x], 1)
    rng = np.random.default_rng(1); d = int(0.5 * sr); nz = rng.normal(0, 1, d).astype(np.float32)
    env = np.sin(np.linspace(0, np.pi, d)) ** 2; ff = np.fft.rfft(nz); fr = np.fft.rfftfreq(d, 1 / sr)
    ws = np.fft.irfft(ff * np.exp(-((fr - 900) / 700) ** 2), d).astype(np.float32); ws = ws / (np.abs(ws).max() + 1e-9) * env * 0.11
    for t0, lid in TL:
        if any(abs(t0 - s) < 0.05 for s in SEG_STARTS): continue
        to = next((SEG0[k] + (t0 - a) for k, (a, b) in enumerate(SEGS) if a <= t0 < b), None)
        if to is None: continue
        i0 = int((to - 0.05) * sr); seg = ws[: max(0, min(d, len(x) - i0))]; x[i0:i0 + len(seg)] += seg[:, None]
    for s0 in SEG0[1:]:
        i0 = int((s0 - 0.25) * sr); seg = ws[: max(0, min(d, len(x) - i0))] * 1.4; x[i0:i0 + len(seg)] += seg[:, None]
    sf.write(f"{WK}/audio.wav", np.clip(x, -1, 1), sr); print("audio ok", round(len(x) / sr, 2))
elif MODE == "pack":
    n = int(sys.argv[3]); out = sys.argv[4]
    open(f"{WK}/partes.txt", "w").write("".join(f"file '{WK}/parte_{k}.mp4'\n" for k in range(n)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{WK}/partes.txt", "-i", f"{WK}/audio.wav",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    print("ok", out, round(os.path.getsize(out) / 2 ** 20, 1), "MiB")
