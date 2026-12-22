"""Capas 1080x1920 do curto "Deus guia quem anda": A (com rosto) e B (sem rosto).
Uso: capa.py <quadro_fonte.png> <modelo_segmentacao.tflite> <pasta_saida>
Texto dentro da faixa y 285..1635 (recorte 3:4 da grade do perfil)."""
import sys
import numpy as np, mediapipe as mp
from mediapipe.tasks import python as mpp
from mediapipe.tasks.python import vision
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance, ImageFont

FRAME, MODEL, OUT = sys.argv[1:4]
W, H = 1080, 1920
BLUE, YEL, WHITE, DARK, RED = (43, 107, 251), (255, 211, 77), (255, 255, 255), (12, 14, 24), (228, 38, 46)
def F(n, s): return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/{n}.otf", s)

def radial(c0, c1, cy):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.clip(np.sqrt((x - W / 2) ** 2 + (y - cy) ** 2) / (H * 0.55), 0, 1)[..., None]
    return Image.fromarray((np.array(c0, np.float32) * (1 - r) + np.array(c1, np.float32) * r).astype(np.uint8)).convert("RGBA")

def rays(im, cx, cy, col, n=18):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        a = 2 * np.pi * i / n; b = a + np.pi / n
        d.polygon([(cx, cy), (cx + 2600 * np.cos(a), cy + 2600 * np.sin(a)), (cx + 2600 * np.cos(b), cy + 2600 * np.sin(b))], fill=col)
    im.alpha_composite(lay)

def big(im, cy, s, size, col, maxw=1000, font="InterDisplay-Black", shadow=12):
    f = F(font, size)
    while f.getlength(s) > maxw: size -= 4; f = F(font, size)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((W / 2 + shadow, cy + shadow), s, font=f, fill=(0, 0, 0, 190), anchor="mm")
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(im).text((W / 2, cy), s, font=f, fill=col + (255,), anchor="mm")

def slab(im, cy, s, size, bg, fg, angle=-3, maxw=940):
    f = F("InterDisplay-Black", size)
    while f.getlength(s) > maxw: size -= 4; f = F("InterDisplay-Black", size)
    w, h = int(f.getlength(s)) + 80, int(size * 1.12)
    spr = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(spr)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=bg + (255,))
    d.text((w / 2, h / 2), s, font=f, fill=fg + (255,), anchor="mm")
    spr = spr.rotate(-angle, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", spr.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (0, 0), spr.getchannel("A"))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (int(W / 2 - spr.width / 2) + 10, int(cy - spr.height / 2) + 16))
    im.alpha_composite(spr, (int(W / 2 - spr.width / 2), int(cy - spr.height / 2)))

# ------------------------------------------------------------------ A: com rosto
src = Image.open(FRAME).convert("RGB")
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=mpp.BaseOptions(model_asset_path=MODEL), output_confidence_masks=True))
box = (260, 0, 1660, 1080)   # ele, sem a janela
cut = src.crop(box)
res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.asarray(cut).copy()))
m = 1 - np.squeeze(res.confidence_masks[0].numpy_view())
m = np.clip((m - 0.35) / 0.4, 0, 1)
import cv2
n, lab, st, _ = cv2.connectedComponentsWithStats((m > 0.5).astype(np.uint8))
keep = cv2.dilate((lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8), np.ones((9, 9), np.uint8))
m = Image.fromarray((m * keep * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
bbox = m.point(lambda v: 255 if v > 128 else 0).getbbox()
person = ImageEnhance.Contrast(ImageEnhance.Color(cut).enhance(1.12)).enhance(1.08).filter(ImageFilter.UnsharpMask(2, 70, 2)).convert("RGBA")
person.putalpha(m); person = person.crop(bbox)
head = m.crop((bbox[0], bbox[1], bbox[2], bbox[1] + 260)).getbbox()   # centraliza pela cabeça
hx = (head[0] + head[2]) / 2
s = (H - 800) / person.height
person = person.resize((int(person.width * s), int(person.height * s)), Image.LANCZOS); hx *= s
a = radial((52, 110, 255), (8, 12, 34), 1150); rays(a, W / 2, 1150, (255, 255, 255, 16))
px, py = int(W / 2 - hx), H - person.height
al = person.getchannel("A")
full = Image.new("L", (W, H), 0); full.paste(al, (px, py))
edge = full.point(lambda v: 255 if v > 110 else 0).filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(1.5))
a.paste(Image.new("RGB", (W, H), WHITE), (0, 0), edge)
a.alpha_composite(person, (px, py)) if px >= 0 and py >= 0 else a.paste(person, (px, py), person)
big(a, 345, "DEUS NÃO GUIA", 140, WHITE)
big(a, 515, "CARRO", 250, YEL)
slab(a, 715, "PARADO", 210, RED, WHITE)
slab(a, 1560, "e o seu, tá ligado?", 72, YEL, DARK, angle=2)
a.convert("RGB").save(f"{OUT}/capa_A_com_rosto.jpg", quality=95)

# ------------------------------------------------------------------ B: sem rosto
b = radial((255, 226, 110), (240, 168, 20), 1150); rays(b, W / 2, 1120, (255, 255, 255, 30))
d = ImageDraw.Draw(b)
d.polygon([(330, 820), (750, 820), (1010, H), (70, H)], fill=(34, 38, 52, 255))
for y0, y1, w in [(850, 900, 10), (960, 1040, 16), (1640, 1760, 34), (1830, H, 42)]:
    d.polygon([(540 - w / 3, y0), (540 + w / 3, y0), (540 + w / 2, y1), (540 - w / 2, y1)], fill=YEL + (255,))
car = Image.new("RGBA", (520, 640), (0, 0, 0, 0)); c = ImageDraw.Draw(car)   # carro visto de trás, parado
c.ellipse([20, 560, 500, 636], fill=(0, 0, 0, 90))
for x in (30, 390): c.rounded_rectangle([x, 420, x + 100, 600], radius=34, fill=(14, 15, 20, 255))
c.polygon([(110, 250), (170, 70), (350, 70), (410, 250)], fill=BLUE + (255,))
c.polygon([(145, 235), (190, 100), (330, 100), (375, 235)], fill=(22, 34, 70, 255))
c.rounded_rectangle([40, 230, 480, 510], radius=80, fill=BLUE + (255,))
for x in (62, 368): c.rounded_rectangle([x, 290, x + 90, 350], radius=22, fill=(255, 64, 64, 255))
c.rounded_rectangle([185, 390, 335, 460], radius=10, fill=WHITE + (255,)); c.text((260, 426), "PARADO", font=F("Inter-Bold", 34), fill=DARK + (255,), anchor="mm")
b.alpha_composite(car, (280, 915))
# balão de GPS
d = ImageDraw.Draw(b)
d.rounded_rectangle([600, 900, 1030, 1055], radius=40, fill=WHITE + (255,)); d.polygon([(640, 1045), (720, 1045), (620, 1120)], fill=WHITE + (255,))
d.text((815, 952), "Deus, pra onde?", font=F("Inter-Bold", 44), fill=DARK + (255,), anchor="mm")
d.text((815, 1010), "há 5 anos...", font=F("Inter-SemiBold", 36), fill=(110, 116, 134, 255), anchor="mm")
big(b, 360, "PEDINDO", 190, DARK, shadow=0)
big(b, 535, "DIREÇÃO", 210, DARK, shadow=0)
slab(b, 772, "PARADO?", 200, RED, WHITE)
slab(b, 1585, "DÊ O PRIMEIRO PASSO", 76, DARK, YEL, angle=0)
b.convert("RGB").save(f"{OUT}/capa_B_sem_rosto.jpg", quality=95)
