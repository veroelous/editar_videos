"""Curto animado Desenvolve Mais: "Deus guia quem anda" (ele na tela + cenas em tela cheia, voz original).
Uso: build.py <video_fonte> <pasta_acervo> <saida.mp4> [quadros t1,t2,...]
<pasta_acervo> = checkout com pipelines/efeitos/ (motion.py e fontes)."""
import sys, os, math, subprocess
import numpy as np, soundfile as sf, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, ACERVO, OUT = sys.argv[1:4]
PREVIEW = [float(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
sys.path.insert(0, f"{ACERVO}/pipelines/efeitos")
import motion
from fx import F

W, H, FPS, SR = 1080, 1920, 30, 48000
BLUE, YEL, WHITE, DARK, NAVY = (43, 107, 251), (255, 211, 77), (255, 255, 255), (12, 14, 24), (16, 22, 44)
RED, GREEN, GREY = (232, 64, 64), (52, 211, 108), (148, 156, 178)
WK = os.path.dirname(os.path.abspath(OUT)) + "/wk"; os.makedirs(WK, exist_ok=True)
_sf = {}
def serif(s):
    if s not in _sf: _sf[s] = ImageFont.truetype(f"{ACERVO}/pipelines/efeitos/fonts/InstrumentSerif-Italic.ttf", s)
    return _sf[s]
def cl(x): return min(1.0, max(0.0, x))
def eo(x): return 1 - (1 - cl(x)) ** 3
def eio(x): x = cl(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def back(x): x = cl(x) - 1; return 1 + 2.7 * x ** 3 + 1.7 * x ** 2
def pr(t, t0, d): return cl((t - t0) / d)

# ---------------------------------------------------------------- roteiro: (nome, início, fim) no vídeo-fonte
BLOCKS = [("hook", 126.10, 132.90), ("move", 89.76, 92.72), ("mexer", 99.96, 104.16), ("carro", 110.60, 117.20),
          ("anda", 118.12, 126.14), ("anos", 142.18, 146.60), ("deus", 149.88, 153.60), ("fe", 682.74, 691.15)]
# legendas (grupo de palavras, início, fim, palavras fortes) no tempo do vídeo-fonte
CAPS = [
 ("Tem gente pedindo", 126.14, 128.04, ""), ("direção pra Deus", 128.04, 130.14, "direção Deus"), ("sem nem ter", 130.14, 131.36, ""), ("ligado o carro,", 131.36, 132.82, "carro,"),
 ("ele só direciona", 89.80, 91.54, "direciona"), ("quem tá em movimento.", 91.54, 92.70, "movimento."),
 ("porque ele só vai", 100.02, 101.78, ""), ("mostrar o caminho", 101.78, 102.56, "caminho"), ("se você se mexer.", 102.56, 104.10, "mexer."),
 ("o carro tá parado,", 110.64, 112.20, "parado,"), ("eu posso virar o volante", 112.50, 113.78, ""), ("pra direita,", 113.78, 115.00, "direita,"), ("eu posso virar o volante", 115.48, 116.46, ""), ("pra esquerda.", 116.46, 117.12, "esquerda."),
 ("Ele não vai sair", 118.16, 119.10, "não"), ("do lugar,", 119.10, 119.75, "lugar,"), ("ele só vai pra direita", 120.76, 122.00, ""), ("ou pra esquerda", 122.00, 122.64, ""), ("se ele tiver em movimento.", 122.64, 123.95, "movimento."), ("A vida da gente", 124.56, 125.18, "vida"), ("é a mesma coisa.", 125.18, 126.14, ""),
 ("Tá pedindo direção", 142.22, 143.40, ""), ("pra Deus", 143.40, 144.04, ""), ("há 5 anos.", 144.04, 146.52, "5 anos."),
 ("Vamos fazer?", 149.92, 150.60, ""), ("Não sei, tô pensando,", 150.82, 152.50, "pensando,"), ("Deus não falou nada.", 152.58, 153.55, "nada."),
 ("A fé não é pedir", 682.78, 684.26, "fé"), ("mais sinal,", 684.26, 685.60, "sinal,"), ("é andar no sinal", 686.06, 688.32, "andar"), ("que você já recebeu.", 688.32, 691.05, "recebeu."),
]
TAIL = 3.6
# posição de cada bloco no vídeo final
POS, off = {}, 0.0
for n, a, b in BLOCKS:
    nf = round((b - a) * FPS); POS[n] = (off, off + nf / FPS, a, nf); off += nf / FPS
T_SPEECH = off; TOTAL = off + TAIL
def T(block, ts): o, _, a, _ = POS[block]; return o + ts - a
def block_of(ts): return next(n for n, a, b in BLOCKS if a - 0.05 <= ts < b)
CAPT = []
for txt, a, b, key in CAPS:
    bl = block_of(a); CAPT.append((T(bl, a), min(T(bl, b), POS[bl][1]), txt.split(), key.split(), bl))

# ---------------------------------------------------------------- quadros do apresentador (recorte 9:16 no rosto)
det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
def grab(a, nf):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", SRC, "-vf", f"fps={FPS}", "-frames:v", str(nf), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    for _ in range(nf):
        b = p.stdout.read(1920 * 1080 * 3)
        if len(b) < 1920 * 1080 * 3: break
        yield np.frombuffer(b, np.uint8).reshape(1080, 1920, 3)
    p.stdout.close(); p.wait()
CROP = {}
def crop_x(n):
    if n not in CROP:
        o, e, a, nf = POS[n]; xs, ys = [], []
        for i, fr in enumerate(grab(a, nf)):
            if i % 8: continue
            g = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY), (960, 540))
            f = det.detectMultiScale(g, 1.1, 5, minSize=(90, 90))
            if len(f): x, y, w, h = max(f, key=lambda r: r[2]); xs.append((x + w / 2) * 2); ys.append((y + h / 2) * 2)
        CROP[n] = (float(np.median(xs)) if xs else 760.0, float(np.median(ys)) if ys else 400.0)
        print("rosto", n, CROP[n], len(xs), flush=True)
    return CROP[n]
def him(fr, n, zoom):
    fx_, fy_ = crop_x(n); ch = 1080 / zoom; cw = ch * 9 / 16
    x0 = min(max(fx_ - cw / 2, 0), 1920 - cw); y0 = min(max(fy_ - ch * 0.38, 0), 1080 - ch)
    im = Image.fromarray(fr).resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    return im.filter(ImageFilter.UnsharpMask(2, 60, 2)).convert("RGBA")

# ---------------------------------------------------------------- texto
def tw(s, f): return f.getlength(s)
def text(im, xy, s, f, col=WHITE, a=1.0, anchor="mm", shadow=True, scale=1.0):
    if a <= 0.01: return
    l, t_, r, b = f.getbbox(s, anchor="ls"); pad = 30
    spr = Image.new("RGBA", (int(r - l) + 2 * pad, int(b - t_) + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(spr)
    if shadow:
        d.text((pad - l, pad - t_ + 5), s, font=f, fill=(0, 0, 0, 170), anchor="ls"); spr = spr.filter(ImageFilter.GaussianBlur(7)); d = ImageDraw.Draw(spr)
    d.text((pad - l, pad - t_), s, font=f, fill=col + (255,), anchor="ls")
    if abs(scale - 1) > 1e-3: spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BICUBIC)
    if a < 1: spr.putalpha(spr.getchannel("A").point(lambda v: int(v * a)))
    x, y = xy
    if anchor == "mm": x -= spr.width / 2; y -= spr.height / 2
    elif anchor == "bm": x -= spr.width / 2; y -= (pad - t_) * scale
    im.alpha_composite(spr, (int(x), int(y)))
def word_in(im, xy, s, f, t, t0, col=WHITE, d=0.28):
    k = pr(t, t0, d)
    if k > 0: text(im, (xy[0], xy[1] + 40 * (1 - eo(k))), s, f, col, a=eo(k * 1.4), scale=0.85 + 0.15 * back(k))
def fit(s, name, size, maxw=980):
    while tw(s, F(name, size)) > maxw: size -= 4
    return F(name, size)
def pill(im, cx, cy, s, f, bg, fg, a=1.0, scale=1.0):
    if a <= 0.01: return
    w, h = tw(s, f) + 70, f.size + 40
    spr = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0)); d = ImageDraw.Draw(spr)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h / 2, fill=bg + (int(255 * a),))
    d.text((w / 2, h / 2), s, font=f, fill=fg + (int(255 * a),), anchor="mm")
    spr = spr.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.BICUBIC)
    im.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))
def captions(im, t, y):
    for a, b, words, key, _ in CAPT:
        if a <= t < b + 0.12:
            size = 66; f = F("InterDisplay-Bold", size)
            lines, cur = [], []
            for w in words:
                if cur and tw(" ".join(cur + [w]), f) > 900: lines.append(cur); cur = []
                cur.append(w)
            lines.append(cur)
            k = eo(pr(t, a, 0.16)); tot = sum(len(w) + 1 for w in words); spoken = (t - a) / max(0.2, (b - a) * 0.85) * tot; n = 0
            for li, ln in enumerate(lines):
                x = W / 2 - tw(" ".join(ln), f) / 2; yy = y + li * 84 + 14 * (1 - k)
                for w in ln:
                    on = w in key
                    col = YEL if on else (WHITE if spoken >= n else (196, 200, 214))
                    text(im, (x + tw(w, f) / 2, yy + 24), w, f, col, a=k, anchor="bm")
                    x += tw(w + " ", f); n += len(w) + 1
            return

# ---------------------------------------------------------------- fundo das cenas animadas
yy_, xx_ = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt((xx_ - W / 2) ** 2 + (yy_ - H * 0.42) ** 2) / (H * 0.62)
_bg = np.array(DARK, np.float32) + (np.array((28, 42, 92), np.float32) - np.array(DARK, np.float32)) * np.clip(1 - _r, 0, 1)[..., None]
BG = Image.fromarray(_bg.astype(np.uint8)).convert("RGBA"); del yy_, xx_, _r, _bg
def background(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    for i in range(46):   # poeira de luz subindo
        x = (i * 263) % W; y = (i * 419 - t * (18 + i % 5 * 9)) % H; r = 2 + i % 3
        d.ellipse([x - r, y - r, x + r, y + r], fill=(46, 66, 128))
    return im
def glow_dot(im, x, y, r, col):
    g = Image.new("RGBA", (int(r * 6), int(r * 6)), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([r * 2, r * 2, r * 4, r * 4], fill=col + (200,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.8)), (int(x - r * 3), int(y - r * 3)))
    ImageDraw.Draw(im).ellipse([x - r * .7, y - r * .7, x + r * .7, y + r * .7], fill=WHITE + (255,))

# ---------------------------------------------------------------- cena: caminho que se revela enquanto anda
def path_pt(u): return (W / 2 + 260 * math.sin(u * 2.4 * math.pi) * (0.35 + 0.65 * u), 1560 - 1000 * u)
PATH = [path_pt(i / 200) for i in range(201)]
def scene_move(t):
    im = background(t); d = ImageDraw.Draw(im); o = POS["move"][0]
    k = eio(pr(t, o + 0.35, POS["move"][1] - o - 0.45)) * 0.9; n = int(200 * k)
    for i in range(0, 200, 6): d.line([PATH[i], PATH[min(200, i + 3)]], fill=(70, 82, 130), width=8)
    if n > 1: d.line(PATH[:n + 1], fill=BLUE, width=30, joint="curve"); d.line(PATH[:n + 1], fill=(150, 185, 255), width=8, joint="curve")
    glow_dot(im, *PATH[n], 34, YEL)
    word_in(im, (W / 2, 250), "Deus direciona", F("InterDisplay-Bold", 92), t, o + 0.05)
    word_in(im, (W / 2, 360), "quem está em", F("InterDisplay-Bold", 70), t, T("move", 91.55))
    word_in(im, (W / 2, 500), "movimento", serif(200), t, T("move", 92.0), YEL)
    return im

# ---------------------------------------------------------------- cena: o carro
def car_sprite(wheel, lights):
    s = Image.new("RGBA", (360, 620), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    for cx, cy, front in [(62, 150, True), (298, 150, True), (62, 470, False), (298, 470, False)]:
        wh = Image.new("RGBA", (60, 130), (0, 0, 0, 0)); ImageDraw.Draw(wh).rounded_rectangle([8, 6, 52, 124], radius=16, fill=(14, 15, 20), outline=(150, 160, 190), width=4)
        if front and wheel: wh = wh.rotate(-wheel * 34, resample=Image.BICUBIC, expand=True)
        s.alpha_composite(wh, (int(cx - wh.width / 2), int(cy - wh.height / 2)))
    d.rounded_rectangle([75, 40, 285, 590], radius=82, fill=BLUE, outline=(170, 200, 255), width=5)
    d.rounded_rectangle([102, 190, 258, 290], radius=36, fill=(18, 26, 52))
    d.rounded_rectangle([108, 305, 252, 440], radius=24, fill=(34, 86, 210))
    d.rounded_rectangle([108, 450, 252, 505], radius=22, fill=(18, 26, 52))
    for x in (105, 215):
        d.rounded_rectangle([x, 52, x + 40, 72], radius=9, fill=(255, 246, 200) if lights else (90, 100, 130))
        d.rounded_rectangle([x, 560, x + 40, 578], radius=8, fill=RED)
    return s
def steering(angle):
    s = Image.new("RGBA", (400, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.ellipse([20, 20, 380, 380], outline=(232, 236, 248), width=34)
    d.line([200, 200, 40, 200], fill=(232, 236, 248), width=30); d.line([200, 200, 360, 200], fill=(232, 236, 248), width=30); d.line([200, 200, 200, 362], fill=(232, 236, 248), width=30)
    d.ellipse([140, 140, 260, 260], fill=BLUE); d.ellipse([186, 36, 214, 64], fill=YEL)
    return s.rotate(-angle * 105, resample=Image.BICUBIC)
def scene_car(t):
    im = background(t); d = ImageDraw.Draw(im)
    o = POS["carro"][0]; R = T("carro", 113.78); L = T("carro", 116.3); G = T("anda", 122.55)
    moving = t >= G
    if t < POS["anda"][0]:
        wheel = eio(pr(t, R - 0.25, 0.55)) - 2 * eio(pr(t, L - 0.25, 0.55))
    else:
        wheel = -1 + 2 * eio(pr(t, POS["anda"][0], 0.5)) - eio(pr(t, T("anda", 119.8), 0.7))
        wheel += eio(pr(t, T("anda", 121.45), 0.45)) - 2 * eio(pr(t, T("anda", 122.2), 0.45)) + eio(pr(t, T("anda", 122.6), 0.3))
    dist, x_off, tilt = 0.0, 0.0, 0.0
    if moving:
        u = t - G; dist = 260 * u + 420 * u * u
        x_off = 190 * math.sin(u * 2.9) * eo(u / 0.5); tilt = -11 * math.cos(u * 2.9) * eo(u / 0.5); wheel = math.cos(u * 2.9) * eo(u / 0.4)
    # pista
    d.rectangle([150, 0, 930, H], fill=(24, 28, 42)); d.line([150, 0, 150, H], fill=(90, 100, 140), width=8); d.line([930, 0, 930, H], fill=(90, 100, 140), width=8)
    for k in range(-2, 12):
        y = k * 220 + (dist % 220); d.rounded_rectangle([530, y, 550, y + 110], radius=8, fill=YEL if moving else (120, 124, 144))
    shake = 3 * math.sin(t * 90) * (1 - cl((t - G) / 0.3)) if t > G - 0.55 else 0
    car = car_sprite(wheel, lights=t > G - 0.55).rotate(tilt, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(car, (int(W / 2 + x_off + shake - car.width / 2), int(850 - car.height / 2)))
    sw = steering(wheel).resize((330, 330), Image.BICUBIC); im.alpha_composite(sw, (int(W / 2 - 165), 1215))
    # topo: estado
    if not moving:
        pill(im, W / 2, 190, "MOTOR DESLIGADO" if t < G - 0.55 else "LIGANDO…", F("InterDisplay-Bold", 56), RED if t < G - 0.55 else (235, 160, 40), WHITE, scale=back(pr(t, o + 0.1, 0.35)))
        for t0, lab, sx in [(R, "DIREITA →", 860), (L, "← ESQUERDA", 220)]:
            if t0 <= t < t0 + 1.0: pill(im, sx, 1380, lab, F("Inter-Bold", 36), YEL, DARK, scale=back(pr(t, t0, 0.3)))
    else:
        pill(im, W / 2, 190, "EM MOVIMENTO", F("InterDisplay-Bold", 60), GREEN, DARK, scale=back(pr(t, G, 0.35)))
    kmh = 0 if not moving else min(40, int((t - G) * 30))
    text(im, (W / 2, 340), f"{kmh} km/h", F("InterDisplay-ExtraBold", 110), YEL if moving else GREY)
    if T("anda", 118.3) <= t < G - 0.55:
        k = pr(t, T("anda", 118.3), 0.3); pill(im, W / 2, 500, "NÃO SAI DO LUGAR", F("InterDisplay-ExtraBold", 64), WHITE, RED, scale=back(k))
    return im

# ---------------------------------------------------------------- cena: semáforo / frase final
def scene_fe(t):
    im = background(t); d = ImageDraw.Draw(im); o = POS["fe"][0]; go = T("fe", 686.06)
    rise = 1 - eo(pr(t, o, 0.45))
    bx, by = W // 2, int(690 + 500 * rise)
    d.rectangle([bx - 16, by + 250, bx + 16, by + 420], fill=(60, 66, 92))
    d.rounded_rectangle([bx - 130, by - 330, bx + 130, by + 270], radius=90, fill=(8, 9, 16), outline=(90, 100, 140), width=6)
    for i, (col, on) in enumerate([(RED, t < go - 0.35), ((255, 190, 40), go - 0.35 <= t < go), (GREEN, t >= go)]):
        cy = by - 215 + i * 190
        if on: glow_dot(im, bx, cy, 110, col); ImageDraw.Draw(im).ellipse([bx - 74, cy - 74, bx + 74, cy + 74], fill=col + (255,))
        else: ImageDraw.Draw(im).ellipse([bx - 74, cy - 74, bx + 74, cy + 74], fill=tuple(c // 5 for c in col) + (255,))
    word_in(im, (W / 2, 130), "A fé não é pedir", F("InterDisplay-Bold", 80), t, o + 0.1)
    word_in(im, (W / 2, 245), "mais sinal.", F("InterDisplay-Bold", 80), t, T("fe", 684.3), GREY)
    if t >= T("fe", 684.6):
        k = eo(pr(t, T("fe", 684.6), 0.3)); w = tw("mais sinal.", F("InterDisplay-Bold", 80))
        ImageDraw.Draw(im).line([W / 2 - w / 2, 255, W / 2 - w / 2 + w * k, 255], fill=RED, width=12)
    word_in(im, (W / 2, 1215), "É andar", serif(190), t, go, YEL)
    word_in(im, (W / 2, 1370), "no sinal que você", F("InterDisplay-Bold", 80), t, T("fe", 687.1))
    word_in(im, (W / 2, 1480), "já recebeu.", F("InterDisplay-ExtraBold", 110), t, T("fe", 688.9), GREEN)
    return im

# ---------------------------------------------------------------- composição
def card(im, y0, y1, a):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([50, y0, W - 50, y1], radius=44, fill=(12, 16, 32, int(225 * a)), outline=(90, 130, 255, int(200 * a)), width=3)
    im.alpha_composite(lay)
def shade(im, top=True, h=760, a=190):
    g = np.linspace(a, 0, h).astype(np.uint8)
    if not top: g = g[::-1]
    lay = Image.new("RGBA", (W, h), DARK + (0,)); lay.putalpha(Image.fromarray(np.repeat(g[:, None], W, 1)))
    im.alpha_composite(lay, (0, 0 if top else H - h))

def overlay_him(im, n, t):
    o = POS[n][0]
    if n == "hook":
        shade(im, True, 700, 225)
        f1 = fit("PEDINDO DIREÇÃO", "InterDisplay-ExtraBold", 112)
        text(im, (W / 2, 210), "PEDINDO DIREÇÃO", f1, WHITE)
        text(im, (W / 2, 350), "sem ligar o carro?", serif(132), YEL)
        k = pr(t, T("hook", 128.2), 0.4)
        if k > 0:
            f = F("InterDisplay-ExtraBold", 38)
            pill(im, 880, 560 + 8 * math.sin(t * 3), "pra onde, Deus?", f, WHITE, DARK, scale=back(k))
        captions(im, t, 1500)
    elif n == "mexer":
        shade(im, False, 700, 200)
        k = eo(pr(t, o, 0.35)); y0 = int(1180 + 120 * (1 - k)); card(im, y0, y0 + 330, k)
        d = ImageDraw.Draw(im); prog = eio(pr(t, T("mexer", 100.4), 3.4))
        pts = [(120 + 840 * u, y0 + 190 + 70 * math.sin(u * 9)) for u in np.linspace(0, 1, 120)]
        m = max(2, int(120 * prog)); d.line(pts, fill=(60, 70, 110), width=8); d.line(pts[:m], fill=BLUE, width=20, joint="curve")
        glow_dot(im, *pts[m - 1], 26, YEL)
        text(im, (W / 2, y0 + 58), "o caminho aparece enquanto você anda", F("Inter-SemiBold", 40), WHITE, a=k)
        captions(im, t, 1590)
    elif n == "anos":
        shade(im, False, 760, 215)
        k = eo(pr(t, o, 0.35)); y0 = int(1110 + 140 * (1 - k)); card(im, y0, y0 + 360, k)
        year = min(5, 1 + int(pr(t, T("anos", 143.5), 1.5) * 5))
        text(im, (W / 2, y0 + 62), "ESPERANDO DIREÇÃO", F("Inter-Bold", 40), GREY, a=k)
        text(im, (W / 2, y0 + 185), f"{year} ano{'s' if year > 1 else ''}", F("InterDisplay-ExtraBold", 140), YEL, a=k, scale=1 + 0.05 * math.sin(math.pi * pr(t, T("anos", 144.9), 0.3)))
        d = ImageDraw.Draw(im)
        for i in range(5):
            x = 210 + i * 138; on = i < year
            d.rounded_rectangle([x, y0 + 270, x + 108, y0 + 318], radius=12, fill=BLUE if on else (48, 54, 82))
            if on: d.line([x + 34, y0 + 294, x + 50, y0 + 308, x + 76, y0 + 280], fill=WHITE, width=7)
        captions(im, t, 1580)
    elif n == "deus":
        shade(im, False, 900, 215)
        for t0, msg, right, y in [(T("deus", 149.95), "Vamos fazer?", False, 1080), (T("deus", 150.85), "Não sei, tô pensando…", True, 1220), (T("deus", 152.6), "Deus não falou nada", True, 1360)]:
            k = pr(t, t0, 0.3)
            if k > 0:
                f = F("Inter-SemiBold", 48); w = tw(msg, f) + 70
                pill(im, (W - 70 - w / 2) if right else (70 + w / 2), y, msg, f, BLUE if right else WHITE, WHITE if right else DARK, scale=back(k))
        captions(im, t, 1600)

def endcard(t):
    im = background(t); o = T_SPEECH
    word_in(im, (W / 2, 480), "assista o vídeo", F("InterDisplay-Bold", 78), t, o + 0.05)
    word_in(im, (W / 2, 620), "COMPLETO", F("InterDisplay-ExtraBold", 170), t, o + 0.2, YEL)
    word_in(im, (W / 2, 760), "no canal", serif(110), t, o + 0.35)
    k = pr(t, o + 0.55, 0.4)
    if k > 0:
        clicked = t >= o + 1.8
        pill(im, W / 2, 1000, "Inscrito ✓" if clicked else "▶  Inscreva-se", F("Inter-Bold", 66), (70, 72, 84) if clicked else (204, 24, 30), WHITE,
             scale=back(k) * (1 + 0.1 * math.sin(math.pi * pr(t, o + 1.8, 0.25))))
    word_in(im, (W / 2, 1180), "@CanalDesenvolveMais", F("Inter-SemiBold", 56), t, o + 0.8, (170, 200, 255))
    return im

FULL = {"move": scene_move, "carro": scene_car, "anda": scene_car, "fe": scene_fe}
def anim_spans():   # quando a animação toma a tela (tempo final)
    return [("move", POS["move"][0], POS["move"][1]), ("carro", POS["carro"][0], T("anda", 124.45)), ("fe", POS["fe"][0], POS["fe"][1]), ("end", T_SPEECH, TOTAL)]
def render(n, t, fr):
    scene = None
    for name, a, b in anim_spans():
        if a <= t < b: scene = (name, a, b)
    zoom = {"hook": 1.0 + 0.08 * eo(pr(t, T("hook", 130.1), 0.35)), "mexer": 1.05 + 0.012 * (t - POS["mexer"][0]),
            "anda": 1.06, "anos": 1.0 + 0.03 * (t - POS["anos"][0]), "deus": 1.07}.get(n, 1.0)
    if scene is None:
        im = him(fr, n, zoom); overlay_him(im, n, t)
        if n == "anda": shade(im, False, 700, 200); captions(im, t, 1480)
    else:
        name, a, b = scene
        im = endcard(t) if name == "end" else FULL[n](t)
        if name == "carro": captions(im, t, 1640)
        if name == "move": captions(im, t, 1690)
        # entrada da animação: cortina diagonal sobre o apresentador
        k = pr(t, a, 0.22)
        if k < 1 and fr is not None and name != "end":
            base = him(fr, n, zoom); mk = Image.new("L", (W, H), 0); x = int((W + 400) * eio(k))
            ImageDraw.Draw(mk).polygon([(0, 0), (x, 0), (x - 400, H), (0, H)], fill=255)
            base.paste(im, (0, 0), mk); ImageDraw.Draw(base).line([(x, 0), (x - 400, H)], fill=YEL, width=14); im = base
    # barra de progresso
    ImageDraw.Draw(im).rectangle([0, 0, W * t / TOTAL, 8], fill=YEL)
    return im.convert("RGB")

# ---------------------------------------------------------------- áudio
def audio():
    parts = []
    for n, a, b in BLOCKS:
        o, e, a, nf = POS[n]; d = nf / FPS
        x = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{d + 0.1:.3f}", "-i", SRC, "-vn", "-ac", "1", "-ar", str(SR),
                            "-af", "adeclip,highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120", "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(x, np.float32); N = int(round(d * SR)); x = np.pad(x, (0, max(0, N - len(x))))[:N].copy()
        r = int(0.025 * SR); x[:r] *= np.linspace(0, 1, r); x[-r:] *= np.linspace(1, 0, r); parts.append(x)
    v = np.concatenate(parts + [np.zeros(int(TAIL * SR), np.float32)])
    sf.write(f"{WK}/voice_raw.wav", v, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{WK}/voice_raw.wav", "-af", "loudnorm=I=-15:TP=-2:LRA=8", "-ar", str(SR), f"{WK}/voice.wav"], check=True)
    v, _ = sf.read(f"{WK}/voice.wav", dtype="float32"); mix = np.stack([v, v], 1)
    S = motion.SFX(SR)
    def add(sig, at, db): motion.mix(mix, sig, at, db, SR)
    add(S.hit(), 0.0, -16)
    add(S.pop(), T("hook", 128.2), -22)
    for _, a, b in anim_spans(): add(S.whoosh(0.45, 500, 2200), a - 0.12, -18)
    for n in ("mexer", "anda", "anos", "deus"): add(S.swipe(), POS[n][0] - 0.05, -24)
    add(S.pop(700), T("move", 92.0), -20)
    for t0 in (T("carro", 113.78), T("carro", 116.3)):   # seta do carro
        for i in range(4): add(S.tick(1500 if i % 2 == 0 else 1100, 0.04), t0 + i * 0.22, -20)
    add(S.hit(75, 0.45), T("anda", 118.3), -17)
    G = T("anda", 122.55)
    # motor: partida + aceleração
    def engine(d, f0, f1, rough=0.0):
        tt = np.arange(int(d * SR)) / SR; fq = f0 + (f1 - f0) * (tt / d); ph = 2 * np.pi * np.cumsum(fq) / SR
        s = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3.02 * ph) + 0.2 * np.sin(5 * ph)
        if rough: s *= 0.55 + 0.45 * (np.sin(2 * np.pi * rough * tt) > 0)
        env = np.minimum(1, tt / 0.05) * np.minimum(1, (d - tt) / 0.25)
        return (s / np.abs(s).max() * env).astype(np.float32)
    add(engine(0.55, 42, 55, rough=13), G - 0.58, -19)
    add(engine(T("anda", 124.45) - G, 58, 150), G, -23)
    for i in range(5): add(S.tick(2400), T("anos", 143.5) + i * 0.3, -20)
    for t0 in (T("deus", 149.95), T("deus", 150.85), T("deus", 152.6)): add(S.pop(620), t0, -19)
    add(S.tick(900, 0.08), T("fe", 686.06) - 0.35, -16)
    import fx
    add(fx.chime(SR, f=1175), T("fe", 686.06), -19); add(fx.chime(SR, f=1568), T("fe", 688.9), -20)
    add(S.pop(), T_SPEECH + 0.55, -20); add(S.click(), T_SPEECH + 1.8, -14); add(fx.chime(SR, f=1319), T_SPEECH + 1.85, -22)
    sf.write(f"{WK}/mix.wav", np.clip(mix, -0.97, 0.97), SR)

# ---------------------------------------------------------------- render
if PREVIEW is not None:
    tiles = []
    for t in PREVIEW:
        fr = None; n = None
        for name, (o, e, a, nf) in POS.items():
            if o <= t < e: n = name; fr = next(grab(a + t - o, 1))
        tiles.append(render(n, t, fr).resize((360, 640), Image.LANCZOS))
    cols = 5; sheet = Image.new("RGB", (cols * 370, ((len(tiles) - 1) // cols + 1) * 650))
    for i, im in enumerate(tiles): sheet.paste(im, (i % cols * 370, i // cols * 650))
    sheet.save(OUT, quality=90); sys.exit()

audio()
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", f"{WK}/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
g = 0
for n, a, b in BLOCKS:
    o, e, a, nf = POS[n]; crop_x(n); i = 0
    for i, fr in enumerate(grab(a, nf)):
        if n == "hook" and i < 3:   # capa: quadro dele olhando para a câmera, com o título completo
            enc.stdin.write(render(n, 0.0, next(grab(132.85, 1))).tobytes()); continue
        enc.stdin.write(render(n, o + i / FPS, fr).tobytes())
    print("ok", n, i + 1, "/", nf, flush=True)
for i in range(int(round(TAIL * FPS))):
    enc.stdin.write(render("end", T_SPEECH + i / FPS, None).tobytes())
enc.stdin.close(); enc.wait(); print("total", round(TOTAL, 2))
