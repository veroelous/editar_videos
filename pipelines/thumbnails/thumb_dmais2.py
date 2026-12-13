"""Thumbnail D+ v2 (06/12/2026, depois do "não me fazem parar"): rosto com EMOÇÃO forte, cenário visível (o cenário conta
a história; só escurece em degradê do lado do texto), texto curto (≤ 4 palavras) e ENORME que não repete o título,
com opção de palavra em caixa amarela e de texto atrás da cabeça (mesma linguagem do vídeo).
Uso: thumb_dmais2.py <video> <t> <cx_norm> <saida.jpg> '<json linhas>' [zoom=1.35] [fx_rosto=0.68]
linhas: [{"t": "5 ANOS", "c": "y|w|k", "s": 260, "st": "plain|box|behind"}, ...] empilhadas à esquerda, centradas na vertical."""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
sys.path.insert(0, "/home/user/editar_videos/pipelines/efeitos")
from fx import F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from thumb_palco import frame_at, person_mask
W, H = 1920, 1080
COL = {"y": (255, 211, 77), "w": (255, 255, 255), "k": (14, 16, 26), "b": (43, 107, 251)}


def build(video, t, cx, out, lines, zoom=1.35, fxr=0.68):
    fr = frame_at(video, t).resize((int(W * zoom), int(H * zoom)), Image.LANCZOS)
    x0 = int(fxr * W - cx * fr.width); x0 = min(0, max(W - fr.width, x0)); y0 = int(-0.06 * fr.height)
    base = fr.filter(ImageFilter.GaussianBlur(30)).resize((W, H)); base.paste(fr, (x0, y0))
    base = ImageEnhance.Color(ImageEnhance.Contrast(base).enhance(1.12)).enhance(1.08)
    mask = person_mask(base).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(2))
    a = np.asarray(base).astype(np.float32) / 255; xs = np.linspace(0, 1, W)[None, :, None]; ys = np.linspace(-1, 1, H)[:, None, None]
    m = np.asarray(mask).astype(np.float32)[..., None] / 255
    BGD = float(os.environ.get("THUMB_BGDIM", 0))                        # >0: escurece/desfoca só o fundo (marca de outro contexto atrás dele)
    if BGD > 0:
        ab = np.asarray(base.filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255
        a = a * m + ab * (1 - m) * (1 - BGD)
    dark = 1 - 0.62 * np.clip((0.62 - xs) / 0.5, 0, 1) ** 1.2            # degradê só do lado do texto (cenário continua visível)
    a = a * (m + (1 - m) * dark)
    a *= 1 - 0.25 * np.clip(((xs - 0.5) * 2) ** 2 * 0.5 + ys ** 2 * 0.6 - 0.2, 0, 1)
    person = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    bgimg = person.copy()
    # texto: layout empilhado à esquerda
    fonts = [F("InterDisplay-Black", L.get("s", 200)) for L in lines]
    hs = [f.getbbox("ÁNg")[3] - f.getbbox("ÁNg")[1] for f in fonts]
    gap = 26; total = sum(hs) + gap * (len(lines) - 1); y = (H - total) / 2; xL = 100
    front, behind = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for L, f, h in zip(lines, fonts, hs):
        lay = behind if L.get("st") == "behind" else front; d = ImageDraw.Draw(lay); c = COL[L.get("c", "w")]
        top = f.getbbox("ÁNg")[1]
        if L.get("st") == "box":
            w = f.getlength(L["t"]); d.rounded_rectangle([xL - 22, y - 14, xL + w + 22, y + h + 18], 18, fill=COL["y"] + (255,))
            d.text((xL, y - top), L["t"], font=f, fill=COL["k"] + (255,))
        else:
            d.text((xL, y - top), L["t"], font=f, fill=c + (255,))
        y += h + gap
    for lay, tgt in ((behind, bgimg), (front, None)):
        sh = lay.split()[3].filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.7))
        shadow = Image.merge("RGBA", [Image.new("L", (W, H), 0)] * 3 + [sh])
        if tgt is not None: tgt.alpha_composite(shadow); tgt.alpha_composite(lay)
    img = Image.composite(person, bgimg, mask)                           # pessoa por cima do texto "behind"
    sh = front.split()[3].filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.7))
    img.alpha_composite(Image.merge("RGBA", [Image.new("L", (W, H), 0)] * 3 + [sh])); img.alpha_composite(front)
    img.convert("RGB").save(out, quality=90, optimize=True); print(out, round(os.path.getsize(out) / 1024), "KB")


if __name__ == "__main__":
    v, t, cx, out, js = sys.argv[1:6]; r = sys.argv[6:]
    build(v, float(t), float(cx), out, json.loads(js), float(r[0]) if r else 1.35, float(r[1]) if len(r) > 1 else 0.68)
