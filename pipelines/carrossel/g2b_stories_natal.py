"""5 stories G2B com contexto natalino (semana 21–25/12/2026). O assunto é o trabalho da G2B; o Natal é o cenário.
Uso: python3 g2b_stories_natal.py <pasta_fotos> <pasta_saida>   (1080x1920, zonas seguras do Instagram respeitadas)
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "efeitos")); sys.path.insert(0, os.path.join(HERE, "..", "reels_obra"))
from fx import F, tw  # noqa
from visual import NAVY, SKY, load_logo  # noqa

W, H = 1080, 1920
DEEP = (12, 22, 42); WHITE = (255, 255, 255); MUTED = (200, 212, 232); GOLD = (240, 196, 110)
FOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
logo = load_logo(os.path.join(HERE, "..", "..", "assets", "logos", "g2b_logo_branco.png"))
CONTACTS = ["(12) 98146-2275", "(12) 99662-3231"]
rng = np.random.default_rng(25)

def photo(n): return Image.open(os.path.join(FOT, n)).convert("RGB")
def cover(img, w, h, fx=.5, fy=.5):
    s = max(w / img.width, h / img.height); im = img.resize((int(img.width * s + .5), int(img.height * s + .5)), Image.LANCZOS)
    x0 = int(min(max(im.width * fx - w / 2, 0), im.width - w)); y0 = int(min(max(im.height * fy - h / 2, 0), im.height - h))
    return im.crop((x0, y0, x0 + w, y0 + h))

def warm_night(im, k=.35):
    """Tom de noite de Natal: sombras azul-marinho, luzes levemente quentes."""
    a = np.asarray(im).astype(np.float32); lum = (a @ np.array([.299, .587, .114], np.float32))[..., None] / 255
    a = a + (np.array(NAVY, np.float32) * 1.1 - a) * (k * (1 - lum) ** 1.4)
    a = a + (np.array(GOLD, np.float32) - a) * (.10 * lum ** 2.5)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def gradient(im, top=.6, bottom=.92, start=.42):
    a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H)[:, None, None]; c = np.array(DEEP, np.float32)
    g = np.maximum(np.clip((y - start) / (1 - start), 0, 1) ** 1.3 * bottom, np.clip((.24 - y) / .24, 0, 1) * top)
    return Image.fromarray(np.clip(a + (c - a) * g, 0, 255).astype(np.uint8))

def bokeh(img, n=26, area=(0, 0, W, 760), seed=0):
    """Luzinhas de Natal desfocadas (douradas e azuis) — o toque natalino, sem tema infantil."""
    r = np.random.default_rng(seed); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for _ in range(n):
        x, y = r.uniform(area[0], area[2]), r.uniform(area[1], area[3]); s = r.uniform(14, 46)
        col = GOLD if r.random() < .7 else SKY; a = int(r.uniform(60, 150))
        d.ellipse([x - s, y - s, x + s, y + s], fill=col + (a,))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(9)))
    return img

def string_lights(img, y0=300, sag=60, seed=1):
    """Varal de luzes atravessando o topo (fio fino + lâmpadas com brilho)."""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    pts = [(x, y0 + sag * math.sin(math.pi * x / W)) for x in range(-20, W + 21, 12)]
    d.line(pts, fill=(255, 255, 255, 70), width=3)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    for i, x in enumerate(range(30, W, 78)):
        y = y0 + sag * math.sin(math.pi * x / W) + 14; col = GOLD if i % 3 else SKY
        g.ellipse([x - 22, y - 22, x + 22, y + 22], fill=col + (120,)); d.ellipse([x - 7, y - 9, x + 7, y + 9], fill=col + (255,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12))); img.alpha_composite(L)
    return img

def wrap(text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if tw(t, font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def block(d, x, y, text, font, fill, maxw, lh=1.1, hl="", center=False):
    hls = set(w.strip(".,:!?") for w in hl.upper().split())
    for line in wrap(text, font, maxw):
        cx = (W - tw(line, font)) / 2 if center else x
        for i, w in enumerate(line.split()):
            wd = w + (" " if i < len(line.split()) - 1 else "")
            d.text((cx, y), wd, font=font, fill=SKY if w.strip(".,:!?").upper() in hls else fill); cx += tw(wd, font)
        y += int(font.size * lh)
    return y

def tag(d, x, y, text, fill=GOLD, ink=DEEP, size=30, center=False):
    f = F("InterDisplay-ExtraBold", size); w = tw(text, f) + 44
    if center: x = (W - w) / 2
    d.rounded_rectangle([x, y, x + w, y + size + 26], radius=(size + 26) // 2, fill=fill); d.text((x + 22, y + 10), text, font=f, fill=ink)

def header(img, day):
    """Logo no alto (abaixo da barra do Instagram) + selo do dia."""
    lg = logo(150); img.alpha_composite(lg, (70, 250))
    d = ImageDraw.Draw(img); f = F("InterDisplay-Bold", 28); w = tw(day, f) + 36
    d.rounded_rectangle([W - 70 - w, 264, W - 70, 264 + 52], radius=26, fill=(14, 23, 40, 210), outline=GOLD + (200,), width=2)
    d.text((W - 70 - w + 18, 273), day, font=f, fill=WHITE)

def sticker_hint(d, y, text):
    """Área reservada (tracejada) para o adesivo interativo do Instagram — remova ao postar, ou poste por cima."""
    x0, x1 = 170, W - 170
    for x in range(x0, x1, 28): d.line([(x, y), (x + 14, y)], fill=(255, 255, 255, 120), width=3); d.line([(x, y + 150), (x + 14, y + 150)], fill=(255, 255, 255, 120), width=3)
    for yy in range(y, y + 150, 28): d.line([(x0, yy), (x0, yy + 14)], fill=(255, 255, 255, 120), width=3); d.line([(x1, yy), (x1, yy + 14)], fill=(255, 255, 255, 120), width=3)
    f = F("Inter-SemiBold", 28); d.text(((W - tw(text, f)) / 2, y + 60), text, font=f, fill=(230, 236, 246))

def phones(img, y):
    d = ImageDraw.Draw(img)
    for num in CONTACTS:
        w, h = 780, 112; x = (W - w) // 2
        d.rounded_rectangle([x, y, x + w, y + h], radius=56, fill=WHITE)
        cx, cy = x + 64, y + h / 2; d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=(37, 211, 102))
        d.rounded_rectangle([cx - 14, cy - 25, cx + 14, cy + 25], radius=6, outline=WHITE, width=5); d.line([(cx - 5, cy + 17), (cx + 5, cy + 17)], fill=WHITE, width=4)
        fn = F("InterDisplay-ExtraBold", 58); b = fn.getbbox(num); d.text((x + 128, cy - (b[3] - b[1]) / 2 - b[1]), num, font=fn, fill=NAVY)
        y += h + 24
    return y

def base(name, fx=.5, fy=.5, seed=0, lights=True):
    im = gradient(warm_night(cover(photo(name), W, H, fx, fy))).convert("RGBA")
    bokeh(im, n=18, seed=seed, area=(0, 60, W, 420))
    if lights: string_lights(im, y0=120, sag=50, seed=seed)
    return im

def save(img, n, slug): img.convert("RGB").save(f"{OUT}/G2B_story_natal_{n}_{slug}.jpg", quality=94, subsampling=0)

# 1 — SEG 21/12: porta de entrada
im = base("galeria-porta-pivotante-preta-fechadura-digital-full.webp", .5, .42, 1); header(im, "SEG • 21/12"); d = ImageDraw.Draw(im)
tag(d, 70, 1010, "A FAMÍLIA VEM AÍ")
y = block(d, 70, 1090, "No Natal, a primeira coisa que todo mundo vê é a sua porta.", F("InterDisplay-Black", 78), WHITE, 940, 1.06, "porta.")
block(d, 72, y + 20, "Portas pivotantes em alumínio, feitas sob medida pela G2B.", F("Inter-Medium", 38), MUTED, 920)
save(im, 1, "porta")

# 2 — TER 22/12: ceia na área gourmet
im = base("porta-correr-vidro-area-gourmet-depois.webp", .5, .5, 2); header(im, "TER • 22/12"); d = ImageDraw.Draw(im)
tag(d, 70, 1010, "CEIA COM VISTA")
y = block(d, 70, 1090, "A ceia é na área gourmet. A chuva fica do lado de fora.", F("InterDisplay-Black", 78), WHITE, 940, 1.06, "do lado de fora.")
block(d, 72, y + 20, "Portas de correr em vidro com perfil preto: protegem sem esconder a vista.", F("Inter-Medium", 38), MUTED, 920)
save(im, 2, "area_gourmet")

# 3 — QUA 23/12: amigo secreto no quintal
im = base("galeria-pergolado-aluminio-vidro-area-externa-full.webp", .5, .55, 3); header(im, "QUA • 23/12"); d = ImageDraw.Draw(im)
tag(d, 70, 1010, "AMIGO SECRETO NO QUINTAL")
y = block(d, 70, 1090, "Faça sol ou faça chuva, a festa continua lá fora.", F("InterDisplay-Black", 78), WHITE, 940, 1.06, "continua")
block(d, 72, y + 20, "Pergolados e coberturas em alumínio e vidro para usar a área externa o ano todo.", F("Inter-Medium", 38), MUTED, 920)
save(im, 3, "pergolado")

# 4 — QUI 24/12 (véspera): planos para 2027 + contatos
im = base("galeria-janela-correr-aluminio-preto-vista-cidade-full.webp", .5, .45, 4)
im.alpha_composite(Image.new("RGBA", (W, H), DEEP + (150,))); string_lights(im, y0=120, sag=50); header(im, "QUI • 24/12"); d = ImageDraw.Draw(im)
tag(d, 70, 760, "LISTA DE DESEJOS 2027")
y = block(d, 70, 840, "Na lista para 2027: a reforma que a casa está pedindo.", F("InterDisplay-Black", 76), WHITE, 940, 1.06, "reforma")
y = block(d, 72, y + 18, "Mande hoje uma foto e as medidas do vão. Em janeiro, seu projeto já sai na frente.", F("Inter-Medium", 38), MUTED, 920)
phones(im, y + 50)
save(im, 4, "planos_2027")

# 5 — SEX 25/12: Natal — mensagem da G2B
im = gradient(warm_night(cover(photo("galeria-entrada-casa-porta-preta-janela-aluminio-full.webp"), W, H, .5, .45), .5), top=.5, bottom=.95, start=.3).convert("RGBA")
im.alpha_composite(Image.new("RGBA", (W, H), DEEP + (90,))); bokeh(im, n=30, area=(0, 60, W, 460), seed=5); string_lights(im, y0=120, sag=50)
d = ImageDraw.Draw(im); lg = logo(460); im.alpha_composite(lg, ((W - lg.width) // 2, 470))
y = 470 + lg.height + 70
tag(d, 0, y, "25 DE DEZEMBRO", center=True); y += 110
f = F("InterDisplay-Black", 92)
for line in ["Feliz Natal!"]: d.text(((W - tw(line, f)) / 2, y), line, font=f, fill=GOLD); y += 110
y = block(d, 0, y + 10, "Obrigado por abrir as portas da sua casa para a G2B em 2026.", F("InterDisplay-SemiBold", 46), WHITE, 900, 1.15, "portas", center=True)
block(d, 0, y + 24, "Que 2027 venha com novos projetos, vista livre e muita luz.", F("Inter-Medium", 38), MUTED, 880, 1.2, center=True)
save(im, 5, "feliz_natal")

ims = sorted(f for f in os.listdir(OUT) if f.startswith("G2B_story_natal_"))
pv = Image.new("RGB", (5 * 360 + 6 * 14, 640 + 28), (235, 238, 243))
for i, fn in enumerate(ims): pv.paste(Image.open(f"{OUT}/{fn}").resize((360, 640), Image.LANCZOS), (14 + i * 374, 14))
pv.save(f"{OUT}/G2B_stories_natal_PREVIA.jpg", quality=90); print("ok", ims)
