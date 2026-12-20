"""Post estático de Natal da G2B para o feed (25/12/2026), 1080x1350.
Mensagem diferente do story do dia 25: "Que o Natal entre por todas as portas e janelas da sua casa."
Uso: python3 g2b_post_natal.py <pasta_fotos> <saida.jpg>
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "efeitos")); sys.path.insert(0, os.path.join(HERE, "..", "reels_obra"))
from fx import F, tw  # noqa
from visual import NAVY, SKY, load_logo  # noqa

W, H = 1080, 1350
DEEP = (12, 22, 42); WHITE = (255, 255, 255); MUTED = (205, 215, 232); GOLD = (240, 196, 110)
FOT, OUT = sys.argv[1], sys.argv[2]
logo = load_logo(os.path.join(HERE, "..", "..", "assets", "logos", "g2b_logo_branco.png"))

def cover(img, w, h, fx=.5, fy=.5):
    s = max(w / img.width, h / img.height); im = img.resize((int(img.width * s + .5), int(img.height * s + .5)), Image.LANCZOS)
    x0 = int(min(max(im.width * fx - w / 2, 0), im.width - w)); y0 = int(min(max(im.height * fy - h / 2, 0), im.height - h))
    return im.crop((x0, y0, x0 + w, y0 + h))

# foto: porta pivotante de madeira (entrada), em tom de noite de Natal, ocupando o lado direito
p = Image.open(os.path.join(FOT, "galeria-porta-pivotante-entrada-puxador-full.webp")).convert("RGB")
PW = 470
ph = cover(p, PW, H, .5, .45)
a = np.asarray(ph).astype(np.float32); lum = (a @ np.array([.299, .587, .114], np.float32))[..., None] / 255
a = a + (np.array(NAVY, np.float32) - a) * (.38 * (1 - lum) ** 1.4); a = a + (np.array(GOLD, np.float32) - a) * (.12 * lum ** 2)
ph = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

img = Image.new("RGBA", (W, H), DEEP + (255,))
# grade técnica sutil + brilho
grid = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gdw = ImageDraw.Draw(grid)
for gx in range(0, W, 45): gdw.line([(gx, 0), (gx, H)], fill=(125, 184, 255, 18))
for gy in range(0, H, 45): gdw.line([(0, gy), (W, gy)], fill=(125, 184, 255, 18))
img.alpha_composite(grid)
img.paste(ph, (W - PW, 0))
fade = Image.new("L", (PW, H), 0); fd = ImageDraw.Draw(fade)
for x in range(PW): fd.line([(x, 0), (x, H)], fill=int(255 * max(0, 1 - x / 200) ** 1.6))
img.paste(Image.new("RGBA", (PW, H), DEEP + (255,)), (W - PW, 0), fade)

# luz quente "saindo" da porta + luzinhas
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([W - 470, 330, W + 80, 1150], fill=GOLD + (55,))
img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
rng = np.random.default_rng(12); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
for _ in range(34):
    x, y, s = rng.uniform(0, W), rng.uniform(0, 380), rng.uniform(10, 34); col = GOLD if rng.random() < .72 else SKY
    ld.ellipse([x - s, y - s, x + s, y + s], fill=col + (int(rng.uniform(50, 130)),))
img.alpha_composite(L.filter(ImageFilter.GaussianBlur(8)))
# varal de luzes
V = Image.new("RGBA", (W, H), (0, 0, 0, 0)); vd = ImageDraw.Draw(V); G = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(G)
pts = [(x, 60 + 46 * math.sin(math.pi * x / W)) for x in range(-20, W + 21, 12)]; vd.line(pts, fill=(255, 255, 255, 70), width=3)
for i, x in enumerate(range(28, W, 76)):
    y = 74 + 46 * math.sin(math.pi * x / W); col = GOLD if i % 3 else SKY
    gd.ellipse([x - 20, y - 20, x + 20, y + 20], fill=col + (110,)); vd.ellipse([x - 7, y - 9, x + 7, y + 9], fill=col + (255,))
img.alpha_composite(G.filter(ImageFilter.GaussianBlur(10))); img.alpha_composite(V)

# texto (lado esquerdo)
d = ImageDraw.Draw(img)
lg = logo(250); img.alpha_composite(lg, (70, 190))
f = F("Inter-Bold", 28); t = "  ".join("FELIZ NATAL"); d.text((72, 520), t, font=f, fill=GOLD)
d.line([(72, 566), (150, 566)], fill=GOLD, width=3)
y = 600; fb = F("InterDisplay-Black", 70)
for line, col in [("Que o Natal", WHITE), ("entre por todas", WHITE), ("as portas e", WHITE), ("janelas da", WHITE), ("sua casa.", SKY)]:
    d.text((70, y), line, font=fb, fill=col); y += 78
fm = F("Inter-Medium", 34)
for line in ["Obrigado pela confiança em 2026.", "Que 2027 venha com mais luz,", "vista livre e novos projetos."]:
    d.text((72, y + 34), line, font=fm, fill=MUTED); y += 46
fs = F("InterDisplay-Bold", 30); d.text((72, H - 110), "G2B Esquadrias e Vidros", font=fs, fill=WHITE)
d.text((72, H - 70), "São José dos Campos e região", font=F("Inter-Medium", 26), fill=MUTED)
img.convert("RGB").save(OUT, quality=95, subsampling=0); print("ok", OUT)
