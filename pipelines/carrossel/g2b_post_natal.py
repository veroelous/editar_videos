"""Post estático de Natal da G2B para o feed (25/12/2026), 1080x1350 — versão 2.
Foto real da G2B em destaque (fachada com porta pivotante preta, janela preta e degraus iluminados), cores naturais,
sem efeitos por cima da porta. Faixa azul-marinho com o texto aprovado.
Uso: python3 g2b_post_natal.py <pasta_fotos> <saida.jpg>
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "efeitos")); sys.path.insert(0, os.path.join(HERE, "..", "reels_obra"))
from fx import F, tw  # noqa
from visual import SKY, load_logo  # noqa

W, H = 1080, 1350
DEEP = (12, 22, 42); WHITE = (255, 255, 255); MUTED = (200, 212, 230); GOLD = (236, 192, 108)
FOT, OUT = sys.argv[1], sys.argv[2]
logo = load_logo(os.path.join(HERE, "..", "..", "assets", "logos", "g2b_logo_branco.png"))
PH = 850   # altura da foto

def cover(img, w, h, fx=.5, fy=.5):
    s = max(w / img.width, h / img.height); im = img.resize((int(img.width * s + .5), int(img.height * s + .5)), Image.LANCZOS)
    x0 = int(min(max(im.width * fx - w / 2, 0), im.width - w)); y0 = int(min(max(im.height * fy - h / 2, 0), im.height - h))
    return im.crop((x0, y0, x0 + w, y0 + h))

# foto: só um ajuste leve (contraste e calor), nada por cima da porta
p = Image.open(os.path.join(FOT, "galeria-entrada-casa-porta-preta-janela-aluminio-full.webp")).convert("RGB")
# recorte só da porta, janela e degraus (à esquerda da foto original há ferramentas da obra)
cx0 = int(p.width * .30); cw = p.width - cx0; chh = int(cw * PH / W); cy0 = int(p.height * .552 - chh / 2)
ph = p.crop((cx0, cy0, cx0 + cw, cy0 + chh)).resize((W, PH), Image.LANCZOS)
ph = ImageEnhance.Contrast(ph).enhance(1.06); ph = ImageEnhance.Color(ph).enhance(1.05)
a = np.asarray(ph).astype(np.float32) * np.array([1.02, 1.0, .97], np.float32)
ph = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

img = Image.new("RGBA", (W, H), DEEP + (255,))
img.paste(ph, (0, 0))
# transição suave foto → faixa azul (só na borda de baixo da foto)
g = Image.new("RGBA", (W, 170), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for y in range(170): gd.line([(0, y), (W, y)], fill=DEEP + (int(255 * (y / 170) ** 1.7),))
img.alpha_composite(g, (0, PH - 170))

d = ImageDraw.Draw(img)
x = 70; y = PH - 6
fk = F("Inter-Bold", 28); d.text((x, y), "  ".join("FELIZ NATAL"), font=fk, fill=GOLD)
d.line([(x, y + 44), (x + 78, y + 44)], fill=GOLD, width=3)
y += 66; ft = F("InterDisplay-Black", 60)
for line, col in [("Que o Natal entre por todas", WHITE), ("as portas e janelas", WHITE), ("da sua casa.", SKY)]:
    d.text((x, y), line, font=ft, fill=col); y += 67
y += 16; fm = F("Inter-Medium", 31)
for line in ["Obrigado pela confiança em 2026. Que 2027 venha", "com mais luz, vista livre e novos projetos."]:
    d.text((x, y), line, font=fm, fill=MUTED); y += 41
# assinatura + logo
fb = F("InterDisplay-Bold", 28); d.text((x, H - 66), "G2B Esquadrias e Vidros", font=fb, fill=WHITE)
d.text((x + tw("G2B Esquadrias e Vidros", fb) + 14, H - 62), "·  São José dos Campos e região", font=F("Inter-Medium", 24), fill=MUTED)
lg = logo(118); img.alpha_composite(lg, (W - 60 - lg.width, H - 26 - lg.height))
img.convert("RGB").save(OUT, quality=95, subsampling=0); print("ok", OUT)
