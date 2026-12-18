"""Thumbnail 1920x1080 da Desenvolve Mais: foto real (quadro do vídeo), fundo desfocado e escurecido, pessoa nítida à
direita, texto à esquerda em Inter ExtraBold (linha 1 branca, linha 2 amarela #FFD34D), kicker azul #2B6BFB espaçado,
fio amarelo curto. Paleta D+ (azul + amarelo), diferente do padrão Seu Missias (Instrument Serif dourado).
Uso: thumb_dmais.py <video> <t> <cx_norm> <saida.jpg> "<linha1>" "<linha2>" [kicker] [flip=1] [zoom=1.15]
cx_norm = centro x do rosto (0–1) no quadro; flip espelha o quadro para o rosto ir para a direita."""
import sys, os, io, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
sys.path.insert(0, "/home/user/editar_videos/pipelines/efeitos")
from fx import F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from thumb_palco import frame_at, person_mask
W, H = 1920, 1080
YEL, BLUE = (255, 211, 77), (110, 160, 255)

def build(video, t, cx, out, l1, l2, kicker="", flip=1, zoom=1.15):
    fr = frame_at(video, t)
    if flip: fr = ImageOps.mirror(fr); cx = 1 - cx
    fr = fr.resize((int(W * zoom), int(H * zoom)), Image.LANCZOS)
    fx_ = cx * fr.width; x0 = int(0.68 * W - fx_); y0 = int(-0.05 * fr.height)          # rosto em x≈0.68, um pouco acima do centro
    base = fr.filter(ImageFilter.GaussianBlur(30)).resize((W, H))                          # preenche sobras com o próprio quadro desfocado
    base.paste(fr, (x0, y0))
    mask = person_mask(base).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(3))
    soft = Image.composite(base.filter(ImageFilter.GaussianBlur(40)), base, mask.filter(ImageFilter.MaxFilter(15)))
    bg = ImageEnhance.Brightness(soft.filter(ImageFilter.GaussianBlur(22))).enhance(0.40)
    m = np.asarray(mask).astype(np.float32)[..., None] / 255; edge = np.clip(1 - np.abs(m - 0.5) * 2, 0, 1)
    person = Image.fromarray((np.asarray(base).astype(np.float32) * (1 - 0.45 * edge)).astype(np.uint8))
    img = ImageEnhance.Contrast(ImageEnhance.Color(Image.composite(person, bg, mask)).enhance(0.92)).enhance(1.08)
    a = np.asarray(img).astype(np.float32) / 255; lum = a.mean(2, keepdims=True)
    a += (1 - lum) * np.array([-0.02, 0.0, 0.04]) + lum * np.array([0.02, 0.01, -0.02])     # sombras azuladas (D+)
    xs = np.linspace(0, 1, W)[None, :, None]; ys = np.linspace(-1, 1, H)[:, None, None]
    a *= 1 - 0.90 * np.clip((0.60 - xs) / 0.42, 0, 1) ** 1.3
    a *= 1 - 0.35 * np.clip(((xs - 0.5) * 2) ** 2 * 0.5 + ys ** 2 * 0.6 - 0.15, 0, 1)
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); x = 110
    def fit(txt, size, maxw=900):
        while F("InterDisplay-ExtraBold", size).getlength(txt) > maxw and size > 60: size -= 4
        return F("InterDisplay-ExtraBold", size)
    f1, f2 = fit(l1, 150), fit(l2, 170)
    h1, h2 = f1.size * 1.02, f2.size * 1.02; block = (64 if kicker else 0) + h1 + h2 + 50
    y = (H - block) / 2
    if kicker:
        fk = F("Inter-Bold", 30); d.text((x + 4, y), " ".join(kicker.upper()), font=fk, fill=BLUE + (255,)); y += 64
    d.text((x, y), l1, font=f1, fill=(255, 255, 255, 255)); y += h1
    d.text((x, y), l2, font=f2, fill=YEL + (255,)); y += h2 + 30
    d.rounded_rectangle([x + 6, y, x + 6 + 220, y + 8], 4, fill=YEL + (255,))
    sh = L.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.65))
    img.alpha_composite(Image.merge("RGBA", [Image.new("L", (W, H), 0)] * 3 + [sh])); img.alpha_composite(L)
    img.convert("RGB").save(out, quality=90, optimize=True); print(out, round(os.path.getsize(out) / 1024), "KB")

if __name__ == "__main__":
    v, t, cx, out, l1, l2 = sys.argv[1:7]; r = sys.argv[7:]
    build(v, float(t), float(cx), out, l1, l2, r[0] if r else "", int(r[1]) if len(r) > 1 else 1, float(r[2]) if len(r) > 2 else 1.15)
