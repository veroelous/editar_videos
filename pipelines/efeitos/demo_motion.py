"""Demonstração 9:16 dos termos de motion (motion.py), na identidade D+ (azul + amarelo), no formato da referência:
título da seção no topo, "palco" (card escuro) no meio, legenda que se constrói embaixo.
Uso: demo_motion.py <dir_stills> <work> [parte k n | audio | pack n saída | frame t]"""
import os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx, motion as M
from fx import F, tw, eo, eio, pr, with_alpha

SD, WK = sys.argv[1], sys.argv[2]; MODE = sys.argv[3] if len(sys.argv) > 3 else "frame"; os.makedirs(WK, exist_ok=True)
W, H, FPS = 1080, 1920, 30
ACC, YEL, INK, MUT = M.ACC, M.YEL, M.INK, (150, 155, 172)
SX, SY, SW, SH = 60, 600, 960, 720   # palco

def cover(img, w, h, fx_=0.5, fy_=0.5):
    iw, ih = img.size; A = w / h
    if iw / ih > A: nw = ih * A; x0 = (iw - nw) * fx_; box = (x0, 0, x0 + nw, ih)
    else: nh = iw / A; y0 = (ih - nh) * fy_; box = (0, y0, iw, y0 + nh)
    return img.resize((w, h), Image.LANCZOS, box=box)
CAM = cover(Image.open(f"{SD}/cam.png").convert("RGB"), SW, SH, 0.45, 0.3)
LOUSA = cover(Image.open(f"{SD}/lousa.png").convert("RGB"), SW, SH, 0.0, 0.2)
YT = cover(Image.open(f"{SD}/yt.png").convert("RGB"), SW, SH, 0.5, 0.1)
TRAILER = cover(Image.open(f"{SD}/trailer.png").convert("RGB"), SW, SH)

def bg_make():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.5) / W) ** 2 + ((yy - H * 0.45) / H) ** 2); k = np.clip(d / 0.8, 0, 1)[..., None]
    img = np.array([20, 23, 34], np.float32) * (1 - k) + np.array([8, 9, 14], np.float32) * k
    img += np.exp(-(((xx - W * 0.8) / (W * 0.5)) ** 2 + ((yy - H * 0.05) / (H * 0.25)) ** 2))[..., None] * np.array(ACC, np.float32) * 0.18
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
BG = bg_make()
STAGE_MASK = Image.new("L", (SW, SH), 0); ImageDraw.Draw(STAGE_MASK).rounded_rectangle([0, 0, SW - 1, SH - 1], radius=34, fill=255)
def dark_scene(col=(14, 15, 20)):
    im = Image.new("RGB", (SW, SH), col); return im

# ---------------------------------------------------------------- seções: (num, grupo, termo, frase, função cena(t_local) -> RGB SWxSH, ui(layer, tl) opcional)
SEC = []
def sec(num, grupo, termo, frase, dur=3.6, keys=(), emph=()):
    def deco(fn): SEC.append(dict(num=num, grupo=grupo, termo=termo, frase=frase, dur=dur, fn=fn, keys=keys, emph=emph)); return fn
    return deco

@sec(1, "movimento", "easing", "o movimento sai devagar, acelera e freia antes de parar.", keys=("freia",))
def s_easing(tl, L):
    im = dark_scene(); d = ImageDraw.Draw(im); f = F("Inter-SemiBold", 26)
    rows = [("linear", "linear", (120, 124, 140)), ("easing", "inout", YEL), ("mola", "spring", ACC)]
    for i, (lab, kind, col) in enumerate(rows):
        y = 170 + i * 190; d.text((50, y - 60), lab, font=f, fill=(190, 192, 205)); d.line([(80, y), (880, y)], fill=(50, 52, 62), width=3)
        k = M.ease(pr((tl - 0.4) % 2.6, 0, 1.6), kind); x = 80 + 800 * k
        d.ellipse([x - 26, y - 26, x + 26, y + 26], fill=col)
    return im

@sec(2, "movimento", "motion blur", "o borrão que deixa a velocidade visível.", keys=("velocidade",))
def s_blur(tl, L):
    im = dark_scene().convert("RGBA"); sp = Image.new("RGBA", (150, 150), (0, 0, 0, 0)); ImageDraw.Draw(sp).rounded_rectangle([0, 0, 149, 149], radius=34, fill=YEL + (255,))
    ph = tl % 1.6; a, b = (190, 230), (770, 230)
    p0, p1 = (a, b) if (tl // 1.6) % 2 == 0 else (b, a)
    M.move(im, sp, p0, p1, ph, 0.2, 0.7, "inout", blur=0)   # sem borrão (em cima)
    M.move(im, sp, (p0[0], 500), (p1[0], 500), ph, 0.2, 0.7, "inout", blur=1.6)   # com borrão (embaixo)
    d = ImageDraw.Draw(im); f = F("Inter-SemiBold", 26); d.text((40, 40), "sem blur", font=f, fill=(170, 172, 185)); d.text((40, 360), "com blur", font=f, fill=YEL)
    return im.convert("RGB")

@sec(3, "movimento", "pull back", "a câmera começa num detalhe e se afasta até mostrar o todo.", keys=("detalhe", "todo"))
def s_pull(tl, L):
    return M.pullback(CAM, tl, 0.3, 1.6, focus=(SW * 0.47, SH * 0.36), z0=4.0)

@sec(4, "movimento", "parallax", "cada camada anda num ritmo, e a tela ganha profundidade.", keys=("profundidade",))
def s_par(tl, L):
    im = Image.new("RGBA", (SW, SH), (12, 16, 34, 255))
    def hills(col, amp, base, per, seed):
        w = SW * 2; sp = Image.new("RGBA", (w, SH), (0, 0, 0, 0)); rng = np.random.default_rng(seed); ph = rng.uniform(0, 6)
        pts = [(x, base + amp * math.sin(x / per * 2 * math.pi + ph) + amp * 0.4 * math.sin(x / per * 5 + ph)) for x in range(0, w + 1, 8)]
        ImageDraw.Draw(sp).polygon(pts + [(w, SH), (0, SH)], fill=col + (255,)); return sp
    moon = Image.new("RGBA", (140, 140), (0, 0, 0, 0)); ImageDraw.Draw(moon).ellipse([0, 0, 139, 139], fill=YEL + (255,))
    moon, _ = M.glow_sprite(moon, YEL, 30, 1.2)
    lay = [(moon, 0.05, (640, 80)), (hills((30, 44, 92), 40, 360, 480, 1), 0.25, (0, 0)), (hills((36, 70, 170), 50, 460, 380, 2), 0.55, (0, 0)),
           (hills(ACC, 46, 560, 300, 3), 1.0, (0, 0))]
    im.alpha_composite(M.parallax((SW, SH), lay, tl, speed=260)); return im.convert("RGB")

def scene_o():   # cena B do match cut: palavra com o "O" no centro do palco
    im = dark_scene(); f = F("InterDisplay-Black", 230); s = "FOCO"; b = f.getbbox(s)
    pre = f.getbbox("F")[2]; ow = f.getbbox("O"); ocx = pre + (ow[0] + ow[2]) / 2; x = SW / 2 - ocx; y = SH / 2 - (b[1] + b[3]) / 2
    ImageDraw.Draw(im).text((x, y), s, font=f, fill=INK)
    ob = (x + pre + ow[0], y + ow[1], x + pre + ow[2], y + ow[3]); return im, ob
SCENE_O, BOX_O = scene_o()
def scene_sun(r=70):
    im = dark_scene(); d = ImageDraw.Draw(im); cx, cy = SW / 2, SH / 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=YEL)
    for i in range(4): d.line([(cx - 260 + i * 40, cy + 150 + i * 18), (cx + 260 - i * 40, cy + 150 + i * 18)], fill=(60, 62, 74), width=3)
    return im, (cx - r, cy - r, cx + r, cy + r)
SCENE_SUN, BOX_SUN = scene_sun()

@sec(5, "transições", "match cut", "a forma que fecha uma cena abre a próxima.", keys=("forma",))
def s_match(tl, L):
    return M.match_cut(SCENE_SUN, SCENE_O, BOX_SUN, BOX_O, tl, 1.7, d=0.45, zoom=(BOX_O[2] - BOX_O[0]) / (BOX_SUN[2] - BOX_SUN[0]))

@sec(6, "transições", "track matte", "a palavra vira uma janela, e outra cena passa por dentro.", dur=4.0, keys=("janela",))
def s_matte(tl, L):
    return M.track_matte(dark_scene(), CAM, "VISUAL", tl, 0.2, d=1.6, font=F("InterDisplay-Black", 175), center_char=3)

@sec(7, "transições", "wipe", "uma cena entra varrendo a outra.", keys=("varrendo",))
def s_wipe(tl, L):
    return M.wipe(CAM, LOUSA, pr(tl, 1.0, 0.8), angle=-16)

@sec(8, "transições", "glitch", "a tela falha de propósito para avisar que mudou.", keys=("falha",))
def s_glitch(tl, L):
    return M.glitch_cut(LOUSA, YT, tl, 1.6, d=0.35, seed=int(tl * 30))

@sec(9, "textos", "mask reveal", "a palavra sobe de trás de uma linha.", keys=("linha",))
def s_mask(tl, L):
    im = dark_scene().convert("RGBA"); M.mask_reveal(im, "desenvolve", tl, 0.3, SW / 2, 420, font=F("InterDisplay-Black", 150), exit_t=2.9)
    return im.convert("RGB")

@sec(10, "textos", "split text", "cada palavra entra no ritmo da voz.", keys=("ritmo",))
def s_split(tl, L):
    im = dark_scene().convert("RGBA"); ws = "quem decide cedo não fica refém do medo".split()
    M.split_text(im, [(0.3 + i * 0.25, w) for i, w in enumerate(ws)], tl, 70, 200, 820, size=72, key_words=("decide",), emph=("medo",))
    return im.convert("RGB")

@sec(11, "acabamento", "grain", "o grão tira aquele liso de computador.", keys=("grão",))
def s_grain(tl, L):
    base = scene_sun(110)[0].filter(ImageFilter.GaussianBlur(0)); g = M.grain(base, tl, amount=14)
    x = int(SW * (0.5 + 0.2 * math.sin(tl * 1.5))); out = base.copy(); out.paste(g.crop((x, 0, SW, SH)), (x, 0))
    d = ImageDraw.Draw(out); d.line([(x, 0), (x, SH)], fill=INK, width=3); f = F("Inter-SemiBold", 24)
    d.text((30, SH - 60), "liso", font=f, fill=(170, 172, 185)); d.text((SW - 140, SH - 60), "com grão", font=f, fill=YEL)
    return out

@sec(12, "acabamento", "glow", "o brilho puxa o olho pro que importa.", keys=("importa",))
def s_glow(tl, L):
    base = scene_sun(90)[0]; k = eo(pr(tl, 0.5, 1.0)); return M.glow(base, threshold=180, radius=60, strength=1.4 * k, tint=YEL)

@sec(13, "acabamento", "som", "e o som dá peso a cada movimento.", keys=("peso",))
def s_som(tl, L):
    im = dark_scene().convert("RGBA"); sp = Image.new("RGBA", (130, 130), (0, 0, 0, 0)); ImageDraw.Draw(sp).ellipse([0, 0, 129, 129], fill=YEL + (255,))
    M.move(im, sp, (-80, 280), (SW / 2, 280), tl, 0.4, 0.7, "expo", blur=1.4)   # whoosh + hit na chegada
    d = ImageDraw.Draw(im)
    for i in range(60):   # onda do som
        x = 80 + i * 13.3; a = 8 + 110 * abs(math.sin(i * 0.7)) * math.exp(-abs(i - 30) / 18) * eo(pr(tl, 1.1, 0.3))
        d.line([(x, 560 - a / 2), (x, 560 + a / 2)], fill=ACC + (255,), width=6)
    return im.convert("RGB")

@sec(14, "bônus do reel", "preço que cai", "riscou o preço antigo, o novo cai por baixo.", keys=("riscou",))
def s_price(tl, L):
    im = dark_scene().convert("RGBA"); M.price_drop(im, 997, 0, tl, 0.3, 200, 200, size=120); return im.convert("RGB")

@sec(15, "bônus do reel", "pausa rapidinho", "uma pausa no meio para pedir o follow, combinado?", dur=4.0, keys=("follow",), emph=("combinado?",))
def s_pause(tl, L):
    im = dark_scene().convert("RGBA"); M.pause_break(im, tl, 0.2, 1.6, SW / 2, SH / 2, size=180)
    av = CAM.resize((200, 150)).crop((25, 0, 175, 150)); M.sticker_pill(im, "combinado?", tl, 1.9, SW / 2, SH / 2, avatar=av, size=48)
    return im.convert("RGB")

@sec(16, "bônus do reel", "círculo à mão", "um círculo feito à mão marca o que é de graça.", keys=("círculo",), emph=("graça.",))
def s_circle(tl, L):
    im = dark_scene().convert("RGBA"); f = M.fx_serif(150); s = "de graça"; d = ImageDraw.Draw(im); b = f.getbbox(s)
    x = SW / 2 - (b[2] - b[0]) / 2; y = SH / 2 - 90; d.text((x, y), s, font=f, fill=YEL + (255,))
    M.hand_circle(im, (x + b[0], y + b[1], x + b[2], y + b[3]), tl, 0.5, color=YEL, width=6)
    return im.convert("RGB")

@sec(17, "bônus do reel", "pedido", "junta tudo no pedido e a animação ganha cara própria.", dur=4.2, keys=("pedido",), emph=("própria.",))
def s_prompt(tl, L):
    im = dark_scene().convert("RGBA")
    chips = [(1.4 + i * 0.12, c, c in ("split text", "glow")) for i, c in enumerate(["easing", "motion blur", "pull back", "parallax", "match cut", "track matte", "wipe", "glitch", "mask reveal", "split text", "grain", "glow"])]
    M.prompt_card(im, (40, 120, SW - 40, SH - 120), "cria uma animação pro meu produto", chips, tl, 0.1)
    return im.convert("RGB")

@sec(18, "fechamento", "salvar", "salva pra copiar depois e comenta qual vai testar primeiro.", dur=4.4, keys=("salva",), emph=("comenta",))
def s_save(tl, L):
    im = dark_scene().convert("RGBA"); M.post_save(im, (230, 40, 730, 690), "@CanalDesenvolveMais", "termos de\nmotion.", tl, 0.2, 1.6, caption="salve pra copiar depois")
    return im.convert("RGB")

T0 = []; acc = 0.0
for s in SEC: T0.append(acc); acc += s["dur"]
TOTAL = acc

def frame(t):
    i = max(j for j, a in enumerate(T0) if a <= t); s = SEC[i]; tl = t - T0[i]
    base = BG.copy().convert("RGBA"); L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    M.section_title(L, s["num"], s["grupo"], s["termo"], tl, 0.0, s["dur"] - 0.4, x=70, y=250, size=118, dot=YEL)
    sc = s["fn"](tl, L)
    # palco: entra com mola na 1ª seção; sombra azul suave
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([SX + 30, SY + 50, SX + SW - 30, SY + SH + 40], radius=40, fill=ACC + (70,))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(40)))
    base.paste(sc, (SX, SY), STAGE_MASK)
    ws = s["frase"].split(); n = len(ws); tts = [0.25 + j * min(0.28, (s["dur"] - 1.2) / n) for j in range(n)]
    M.split_text(L, list(zip(tts, ws)), tl, 70, SY + SH + 80, 940, size=46, key_words=s["keys"], emph=s["emph"], t_out=s["dur"] - 0.25)
    # entre seções: glitch curto na 8, wipe nas demais é dentro do palco; aqui só um blur rápido no título (section_title já faz)
    base.alpha_composite(L); out = base.convert("RGB")
    out = M.grain(out, t, amount=4.5)
    if t < 0.3: out = Image.blend(Image.new("RGB", (W, H)), out, t / 0.3)
    if t > TOTAL - 0.4: out = Image.blend(Image.new("RGB", (W, H)), out, max(0, (TOTAL - t) / 0.4))
    return out

def encode(path):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)

if MODE == "frame":
    t = float(sys.argv[4]); frame(t).save(f"{WK}/f_{t:.2f}.jpg", quality=90); print("ok", t)
elif MODE == "parte":
    k, n = int(sys.argv[4]), int(sys.argv[5]); N = int(round(TOTAL * FPS)); a, b = N * k // n, N * (k + 1) // n
    e = encode(f"{WK}/parte_{k}.mp4")
    for j in range(a, b): e.stdin.write(frame(j / FPS).tobytes())
    e.stdin.close(); e.wait(); print("parte", k, b - a)
elif MODE == "audio":
    import soundfile as sf
    sr = 48000; X = np.zeros(int((TOTAL + 0.5) * sr), np.float32); S = M.SFX(sr)
    for s, t0 in zip(SEC, T0):
        M.mix(X, S.whoosh(0.45, 1200, 500), t0 - 0.1, -20)     # entrada de cada seção
        nm = s["termo"]
        if nm == "easing":
            for r in range(2): M.mix(X, S.swipe(), t0 + 0.4 + 2.6 * r, -24)
        if nm == "motion blur":
            for r in range(3): M.mix(X, S.whoosh(0.4, 1500, 600), t0 + 0.2 + 1.6 * r, -20)
        if nm == "pull back": M.mix(X, S.whoosh(1.4, 400, 1600), t0 + 0.3, -20)
        if nm == "parallax": M.mix(X, S.whoosh(3.0, 300, 300), t0, -30)
        if nm == "match cut": M.mix(X, S.whoosh(0.5), t0 + 1.25, -18); M.mix(X, S.hit(70, 0.5), t0 + 1.7, -16)
        if nm == "track matte": M.mix(X, S.riser(1.6), t0 + 0.6, -22); M.mix(X, S.hit(), t0 + 2.2, -16)
        if nm == "wipe": M.mix(X, S.swipe(0.6), t0 + 1.0, -16)
        if nm == "glitch": M.mix(X, S.glitch(0.6), t0 + 1.3, -20)
        if nm == "mask reveal": M.mix(X, S.whoosh(0.4, 2000, 700), t0 + 0.4, -20)
        if nm == "split text":
            for i in range(8): M.mix(X, S.tick(), t0 + 0.3 + i * 0.25, -26)
        if nm == "glow": M.mix(X, fx.chime(sr), t0 + 0.6, -24)
        if nm == "som": M.mix(X, S.whoosh(0.6, 900, 300), t0 + 0.3, -16); M.mix(X, S.hit(55, 0.7), t0 + 1.05, -12)
        if nm == "preço que cai":
            for i in range(18): M.mix(X, S.tick(1800), t0 + 0.3 + i * 0.033, -30)
            M.mix(X, S.swipe(0.25), t0 + 1.15, -18); M.mix(X, S.pop(), t0 + 1.45, -16)
        if nm == "pausa rapidinho": M.mix(X, S.pop(380), t0 + 0.2, -16); M.mix(X, S.pop(700), t0 + 1.9, -16)
        if nm == "círculo à mão": M.mix(X, S.whoosh(0.45, 3000, 900), t0 + 0.5, -24)
        if nm == "pedido":
            for i in range(30): M.mix(X, S.click(), t0 + 0.45 + i / 28, -30)
            for i in range(12): M.mix(X, S.pop(600 + i * 30, 0.08), t0 + 1.4 + i * 0.12, -26)
        if nm == "salvar": M.mix(X, S.pop(900), t0 + 1.6, -16); M.mix(X, fx.chime(sr, f=1568), t0 + 1.65, -24)
    X = np.tanh(X * 1.2) * 0.85; sf.write(f"{WK}/audio.wav", np.stack([X, X], 1), sr); print("audio ok", round(TOTAL, 2))
elif MODE == "pack":
    n = int(sys.argv[4]); out = sys.argv[5]
    open(f"{WK}/partes.txt", "w").write("".join(f"file '{WK}/parte_{k}.mp4'\n" for k in range(n)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{WK}/partes.txt", "-i", f"{WK}/audio.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("ok", out, round(os.path.getsize(out) / 2 ** 20, 1), "MiB")
