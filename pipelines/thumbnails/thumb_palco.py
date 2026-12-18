"""Thumbnail 1920x1080 no padrão do canal Seu Missias (print do canal, 04/12/2026):
foto REAL do palco (não recorte flutuando), pregador grande à direita com gesto, fundo do palco desfocado e escurecido
(profundidade de campo), gradação cinematográfica, texto à esquerda: kicker pequeno espaçado, linha 1 branca em
Instrument Serif, linha 2 em itálico dourado, fio dourado curto embaixo. Sem contorno brilhante, sem enfeites.
Uso: thumb_palco.py <video> <t> <cx,cy,fh> <saida.jpg> "<linha1>" "<linha2 com *destaque*>" [kicker] [face_x=0.70] [face_h=0.16]
cx,cy,fh = centro e altura do rosto no quadro original (pixels)."""
import sys, os, io, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
sys.path.insert(0, "/home/user/editar_videos/pipelines/youtube_meet"); sys.path.insert(0, "/home/user/editar_videos/pipelines/reels_meet")
sys.path.insert(0, "/home/user/editar_videos/pipelines/efeitos")
import estilo16 as st
from estilo import GOLD
MODELS = "/tmp/claude-0/-home-user-editar-videos/0ca601e2-5ead-5526-97c2-0a2240f4e1d5/scratchpad/models"
W, H = 1920, 1080

def frame_at(video, t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert("RGB")

def person_mask(img):
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=BaseOptions(model_asset_path=f"{MODELS}/selfie_multiclass.tflite"), output_category_mask=True))
    cat = np.squeeze(seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.asarray(img))).category_mask.numpy_view()).copy(); seg.close()
    m = (cat > 0).astype(np.uint8)
    import cv2   # fica só a maior região (o pregador): flores/objetos claros às vezes entram na máscara
    nl, lab, stt, _ = cv2.connectedComponentsWithStats(m, 8)
    if nl > 2: m = (lab == 1 + int(np.argmax(stt[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    return Image.fromarray(m * 255)

def build(video, t, face, out, l1, l2, kicker="", face_x=0.70, face_h=0.16):
    cx, cy, fh = face
    fr = frame_at(video, t); FW, FH = fr.size
    ch = min(FH, fh / face_h); cw = ch * 16 / 9                       # recorte 16:9 com o rosto em (face_x, 0.30)
    x0 = min(max(0, cx - face_x * cw), FW - cw); y0 = min(max(0, cy - 0.30 * ch), FH - ch)
    crop = fr.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    from sr import Upscaler
    big = Image.fromarray(Upscaler(MODELS, threads=4)(np.asarray(crop))).resize((W, H), Image.LANCZOS)
    mask = person_mask(crop).resize((W, H), Image.LANCZOS).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(3))   # encolhe a borda: sem halo da parede
    # fundo: mesmo quadro, desfocado e escurecido (a pessoa fica nítida)
    bgm = mask.filter(ImageFilter.MaxFilter(15))
    soft = Image.composite(big.filter(ImageFilter.GaussianBlur(40)), big, bgm)   # tira a pessoa do fundo antes de desfocar
    bg = ImageEnhance.Brightness(soft.filter(ImageFilter.GaussianBlur(22))).enhance(0.42)
    # borda da pessoa um pouco mais escura (some a franja clara do recorte)
    m = np.asarray(mask).astype(np.float32)[..., None] / 255; edge = np.clip(1 - np.abs(m - 0.5) * 2, 0, 1)
    big = Image.fromarray((np.asarray(big).astype(np.float32) * (1 - 0.45 * edge)).astype(np.uint8))
    img = Image.composite(big, bg, mask)
    # gradação: contraste, menos saturação, sombras frias, luzes quentes
    img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(0.9)).enhance(1.08)
    a = np.asarray(img).astype(np.float32) / 255; lum = a.mean(2, keepdims=True)
    a += (1 - lum) * np.array([-0.025, 0.0, 0.03]) + lum * np.array([0.03, 0.01, -0.03])
    # escurece a esquerda para o texto e vinheta
    xs = np.linspace(0, 1, W)[None, :, None]; ys = np.linspace(-1, 1, H)[:, None, None]
    a *= 1 - 0.88 * np.clip((0.58 - xs) / 0.40, 0, 1) ** 1.3
    a *= 1 - 0.35 * np.clip(((xs - 0.5) * 2) ** 2 * 0.5 + ys ** 2 * 0.6 - 0.15, 0, 1)
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    # grão leve
    rng = np.random.default_rng(3); g = Image.fromarray(np.dstack([np.full((H, W), 255, np.uint8)] * 3 + [(rng.random((H, W)) * 10).astype(np.uint8)]), "RGBA")
    img.alpha_composite(g)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); x = 120
    # mede a altura do bloco para centralizar na vertical
    tmp = Image.new("RGBA", (W, H)); s1 = st.line_rich(tmp, l1, x, 0, 210, 1.0, maxw=880); s2 = st.line_rich(tmp, l2, x, 0, s1, 1.0, maxw=880)
    block = (70 if kicker else 0) + s1 * 0.98 + s2 * 1.1 + 60
    y = (H - block) / 2 - 20 + float(os.environ.get("THUMB_DY", 0))   # THUMB_DY<0 sobe o texto (ex.: mão na frente)
    if kicker: st.kicker(L, kicker, x + 4, y, 0.95, size=30); y += 70
    st.line_rich(L, l1, x, y, s1, 1.0, maxw=880); y += s1 * 0.98
    st.line_rich(L, l2, x, y, s2, 1.0, maxw=880); y += s2 * 1.1 + 40
    ImageDraw.Draw(L).line([(x + 6, y), (x + 6 + 300, y)], fill=GOLD + (220,), width=3)
    sh = L.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.6))   # sombra suave do texto
    img.alpha_composite(Image.merge("RGBA", [Image.new("L", (W, H), 0)] * 3 + [sh]))
    img.alpha_composite(L)
    img.convert("RGB").save(out, quality=90, optimize=True)
    print(out, round(os.path.getsize(out) / 1024), "KB")

if __name__ == "__main__":
    v, t, face, out, l1, l2 = sys.argv[1:7]; rest = sys.argv[7:]
    build(v, float(t), tuple(float(c) for c in face.split(",")), out, l1, l2, *(rest[:1]), *[float(r) for r in rest[1:3]])
