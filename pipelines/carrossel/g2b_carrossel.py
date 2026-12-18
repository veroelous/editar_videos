"""Carrossel de vendas G2B (Instagram feed, 1080x1350, 10 telas) a partir das fotos da galeria do site.
Uso: python3 g2b_carrossel.py <pasta_fotos> <pasta_saida>
Fotos: Drive G2B GOLFINHO (galeria do site) — nomes de arquivo como no Drive.
Funil: gancho → prova (antes/depois) → portfólio por solução → processo → objeções → CTA com contatos.
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "efeitos")); sys.path.insert(0, os.path.join(HERE, "..", "reels_obra"))
from fx import F, tw, text_sprite  # noqa
from visual import NAVY, SKY, load_logo  # noqa

W, H = 1080, 1350
N_SLIDES = 10
DEEP = (12, 22, 42); WHITE = (255, 255, 255); MUTED = (190, 204, 226)
FOT, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
logo = load_logo(os.path.join(HERE, "..", "..", "assets", "logos", "g2b_logo_branco.png"))
CONTACTS = ["(12) 98146-2275", "(12) 99662-3231"]

def photo(name):
    return Image.open(os.path.join(FOT, name)).convert("RGB")

def cover(img, w, h, fx=0.5, fy=0.5):
    """Recorta a foto para cobrir w x h, centrando no ponto de interesse (fx, fy)."""
    s = max(w / img.width, h / img.height); im = img.resize((int(img.width * s + .5), int(img.height * s + .5)), Image.LANCZOS)
    x0 = int(min(max(im.width * fx - w / 2, 0), im.width - w)); y0 = int(min(max(im.height * fy - h / 2, 0), im.height - h))
    return im.crop((x0, y0, x0 + w, y0 + h))

def grade(im, k=0.25):
    """Leve tom frio da marca (mesma linguagem dos vídeos)."""
    a = np.asarray(im).astype(np.float32); lum = (a @ np.array([.299, .587, .114], np.float32))[..., None] / 255
    a = a + (np.array(NAVY, np.float32) * 1.2 - a) * (k * (1 - lum) ** 1.6); a = a * np.array([.97, .99, 1.04], np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def gradient(im, top=0.0, bottom=0.85, start=0.45, col=DEEP):
    """Degradê azul-marinho para leitura do texto (embaixo e, opcionalmente, em cima)."""
    a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, im.height)[:, None, None]
    gb = np.clip((y - start) / (1 - start), 0, 1) ** 1.3 * bottom; gt = np.clip((0.22 - y) / 0.22, 0, 1) * top
    c = np.array(col, np.float32); a = a + (c - a) * np.maximum(gb, gt)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def wrap(text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if tw(t, font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text_block(d, x, y, text, font, fill, maxw, lh=1.12, highlight=None):
    """Escreve parágrafo; palavras em `highlight` saem em azul-céu. Devolve o y final."""
    hl = set((highlight or "").upper().split())
    for line in wrap(text, font, maxw):
        cx = x
        for i, w in enumerate(line.split()):
            word = w + (" " if i < len(line.split()) - 1 else "")
            d.text((cx, y), word, font=font, fill=SKY if w.strip(".,:!?").upper() in hl else fill); cx += tw(word, font)
        y += int(font.size * lh)
    return y

def chrome(img, n, dark=True, show_logo=True):
    """Moldura comum: logo pequeno, numeração e indicador de deslizar."""
    d = ImageDraw.Draw(img)
    if show_logo: lg = logo(118); img.paste(lg, (56, 44), lg)
    f = F("InterDisplay-Bold", 26); s = f"{n:02d}/{N_SLIDES:02d}"
    d.rounded_rectangle([W - 56 - tw(s, f) - 32, 56, W - 56, 56 + 50], radius=25, fill=(14, 23, 40, 200) if dark else (255, 255, 255))
    d.text((W - 56 - tw(s, f) - 16, 64), s, font=f, fill=WHITE if dark else NAVY)
    if n < N_SLIDES:  # seta "arrasta"
        fa = F("Inter-Bold", 24); t = "ARRASTA"; x = W - 56 - tw(t, fa) - 60; y = H - 70
        d.text((x, y), t, font=fa, fill=(225, 233, 245)); ax = W - 56 - 44
        d.line([(ax, y + 15), (ax + 38, y + 15)], fill=SKY, width=5); d.polygon([(ax + 40, y + 15), (ax + 26, y + 5), (ax + 26, y + 25)], fill=SKY)
    # pontos de progresso
    for i in range(N_SLIDES):
        cx = 56 + i * 22; d.ellipse([cx, H - 58, cx + 10, H - 48], fill=SKY if i == n - 1 else (255, 255, 255, 90) if dark else (180, 190, 205))
    return img

def pill(d, x, y, text, fill=SKY, ink=NAVY, size=28):
    f = F("InterDisplay-ExtraBold", size); w = tw(text, f) + 40
    d.rounded_rectangle([x, y, x + w, y + size + 24], radius=(size + 24) // 2, fill=fill); d.text((x + 20, y + 9), text, font=f, fill=ink)
    return w

def rounded(img, r):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=r, fill=255)
    out = Image.new("RGBA", img.size); out.paste(img, (0, 0), m); return out

def shadow_paste(base, im, xy, r=28, blur=22):
    sh = Image.new("RGBA", (im.width + 80, im.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([40, 52, 40 + im.width, 52 + im.height], radius=r, fill=(0, 0, 0, 120))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)), (xy[0] - 40, xy[1] - 40)); base.alpha_composite(rounded(im, r), xy)

def navy_bg():
    """Fundo azul-marinho com grade de desenho técnico."""
    bg = Image.new("RGBA", (W, H), DEEP + (255,)); d = ImageDraw.Draw(bg)
    for gx in range(0, W, 45): d.line([(gx, 0), (gx, H)], fill=(125, 184, 255, 16))
    for gy in range(0, H, 45): d.line([(0, gy), (W, gy)], fill=(125, 184, 255, 16))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([W * .25, -300, W * 1.3, 500], fill=(70, 120, 200, 70))
    bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120))); return bg

def save(img, n):
    img.convert("RGB").save(f"{OUT}/G2B_carrossel_{n:02d}.jpg", quality=94, subsampling=0)

# ---------------------------------------------------------------- 01 capa
def s01():
    im = grade(cover(photo("galeria-entrada-casa-porta-preta-janela-aluminio-full.webp"), W, H, .5, .42))
    im = gradient(im, top=.55, bottom=.93, start=.38).convert("RGBA"); d = ImageDraw.Draw(im)
    pill(d, 70, 760, "ESQUADRIAS DE ALUMÍNIO E VIDRO")
    y = text_block(d, 70, 840, "Sua obra merece esquadria de projeto, não de catálogo.", F("InterDisplay-Black", 86), WHITE, 940, 1.04, "projeto,")
    text_block(d, 72, y + 22, "Veja o que a G2B entrega e como chegar lá →", F("Inter-SemiBold", 36), MUTED, 900)
    return chrome(im, 1)

# ---------------------------------------------------------------- 02 prova: antes | depois
def s02():
    bg = navy_bg(); d = ImageDraw.Draw(bg)
    pill(d, 70, 205, "PROVA REAL")
    y = text_block(d, 70, 282, "Mesmo vão. Outra casa.", F("InterDisplay-Black", 84), WHITE, 940, 1.04, "Outra casa.")
    text_block(d, 72, y + 14, "Área gourmet antes e depois da porta de correr em vidro com perfil preto.", F("Inter-Medium", 34), MUTED, 930)
    a = grade(cover(photo("porta-correr-vidro-area-gourmet-antes.webp"), 940, 380, .5, .55), .15)
    b = grade(cover(photo("porta-correr-vidro-area-gourmet-depois.webp"), 940, 380, .5, .55), .15)
    a = grade(cover(photo("porta-correr-vidro-area-gourmet-antes.webp"), 940, 330, .5, .55), .15)
    b = grade(cover(photo("porta-correr-vidro-area-gourmet-depois.webp"), 940, 330, .5, .55), .15)
    shadow_paste(bg, a.convert("RGBA"), (70, 590)); shadow_paste(bg, b.convert("RGBA"), (70, 944))
    d = ImageDraw.Draw(bg); pill(d, 96, 614, "ANTES", WHITE, NAVY, 26); pill(d, 96, 968, "DEPOIS", SKY, NAVY, 26)
    return chrome(bg, 2)

# ---------------------------------------------------------------- 03..07 portfólio por solução (foto grande + 2 menores)
def portfolio(n, kicker, title, hl, body, big, small, fbig=(.5, .5)):
    bg = navy_bg(); d = ImageDraw.Draw(bg)
    pill(d, 70, 205, kicker)
    y = text_block(d, 70, 282, title, F("InterDisplay-Black", 74), WHITE, 940, 1.05, hl)
    y = text_block(d, 72, y + 14, body, F("Inter-Medium", 34), MUTED, 930)
    top = max(y + 30, 520); hh = H - 110 - top
    bw = 600; sw = 940 - bw - 24; sh = (hh - 24) // 2
    shadow_paste(bg, grade(cover(photo(big), bw, hh, *fbig)).convert("RGBA"), (70, top))
    for i, (s, f) in enumerate(small):
        shadow_paste(bg, grade(cover(photo(s), sw, sh, *f)).convert("RGBA"), (70 + bw + 24, top + i * (sh + 24)))
    return chrome(bg, n)

def s03(): return portfolio(3, "PORTAS DE ENTRADA", "A fachada começa pela porta.", "porta.",
    "Pivotantes em alumínio, com puxador linear, painéis frisados e preparação para fechadura digital.",
    "galeria-porta-pivotante-preta-fechadura-digital-full.webp",
    [("galeria-porta-pivotante-branca-detalhes-espelhados-full.webp", (.5, .45)), ("galeria-porta-pivotante-entrada-puxador-full.webp", (.5, .45))], (.5, .45))
def s04(): return portfolio(4, "JANELAS", "Janelas que emolduram a vista.", "emolduram",
    "Alumínio preto de correr, maxim-ar e veneziana: linhas finas, vedação e vidro sob medida para cada vão.",
    "galeria-janela-correr-aluminio-preto-vista-cidade-full.webp",
    [("galeria-janela-aluminio-preto-vidro-boreal-full.webp", (.5, .4)), ("galeria-janela-veneziana-correr-aluminio-preto-full.webp", (.4, .5))], (.5, .45))
def s05(): return portfolio(5, "ÁREAS EXTERNAS", "Área externa usada o ano todo.", "ano todo.",
    "Pergolados, coberturas de garagem e fechamentos em vidro: luz natural com proteção contra a chuva.",
    "galeria-pergolado-aluminio-vidro-area-externa-full.webp",
    [("galeria-cobertura-aluminio-garagem-fechamento-vidro-full.webp", (.5, .55)), ("galeria-fechamento-vidro-area-externa-casa-full.webp", (.45, .5))], (.5, .55))
def s06(): return portfolio(6, "GUARDA-CORPOS", "Segurança sem bloquear a vista.", "sem bloquear",
    "Guarda-corpos e corrimãos em vidro para escadas, mezaninos, sacadas e decks.",
    "galeria-guarda-corpo-vidro-escada-madeira-full.webp",
    [("galeria-guarda-corpo-vidro-escada-corrimao-full.webp", (.5, .5)), ("galeria-guarda-corpo-vidro-varanda-deck-full.webp", (.5, .5))], (.5, .5))
def s07(): return portfolio(7, "CORPORATIVO", "Escritórios que trabalham com luz.", "luz.",
    "Divisórias em vidro com perfil preto para escritórios, clínicas e comércios: integração com privacidade onde precisa.",
    "galeria-divisoria-vidro-escritorio-perfil-preto-full.webp",
    [("galeria-divisoria-comercial-vidro-aluminio-full.webp", (.5, .5)), ("galeria-porta-vidro-perfil-preto-duas-folhas-full.webp", (.5, .45))], (.42, .5))

# ---------------------------------------------------------------- 08 processo
def s08():
    bg = navy_bg(); d = ImageDraw.Draw(bg)
    pill(d, 70, 205, "COMO FUNCIONA")
    y = text_block(d, 70, 282, "Do vão à entrega, sem improviso.", F("InterDisplay-Black", 78), WHITE, 940, 1.05, "sem improviso.")
    steps = [("Você envia", "Foto e medidas do vão, ou a planta do projeto, pelo WhatsApp."),
             ("Avaliação técnica", "A G2B analisa o local e indica o sistema e o vidro certos."),
             ("Proposta clara", "Orçamento detalhado, com o que será feito e o prazo."),
             ("Fabricação e instalação", "Peças sob medida, instaladas com prumo, nível e acabamento.")]
    y = max(y + 28, 525)
    for i, (t, b) in enumerate(steps):
        box_h = 158; d.rounded_rectangle([70, y, W - 70, y + box_h], radius=26, fill=(22, 36, 62), outline=(125, 184, 255, 70), width=2)
        d.rounded_rectangle([96, y + 35, 196, y + 135], radius=22, fill=SKY)
        fn = F("InterDisplay-Black", 60); s = str(i + 1); b0 = fn.getbbox(s)
        d.text((146 - (b0[2] - b0[0]) / 2 - b0[0], y + 85 - (b0[3] - b0[1]) / 2 - b0[1]), s, font=fn, fill=NAVY)
        d.text((226, y + 30), t, font=F("InterDisplay-ExtraBold", 42), fill=WHITE)
        text_block(d, 228, y + 80, b, F("Inter-Medium", 29), MUTED, W - 70 - 228 - 30, 1.15)
        y += box_h + 14
    return chrome(bg, 8)

# ---------------------------------------------------------------- 09 objeções / por que a G2B
def s09():
    im = grade(cover(photo("galeria-porta-vidro-correr-jardim-casa-moderna-full.webp"), W, H, .5, .5))
    im = Image.blend(im, Image.new("RGB", (W, H), DEEP), .78).convert("RGBA"); d = ImageDraw.Draw(im)
    pill(d, 70, 205, "POR QUE A G2B")
    y = text_block(d, 70, 282, "O que muda quando a esquadria é bem feita.", F("InterDisplay-Black", 74), WHITE, 940, 1.05, "bem feita.")
    items = [("Sob medida", "Cada peça é feita para o seu vão, não adaptada."),
             ("Alumínio", "Não enferruja, pede pouca manutenção e dura."),
             ("Para quem projeta", "Atende arquitetos, engenheiros e construtoras."),
             ("Perto de você", "São José dos Campos e região.")]
    y = max(y + 40, 560)
    for t, b in items:
        d.ellipse([70, y + 6, 124, y + 60], fill=SKY); d.line([(84, y + 34), (95, y + 46), (112, y + 22)], fill=NAVY, width=7, joint="curve")
        d.text((148, y), t, font=F("InterDisplay-ExtraBold", 44), fill=WHITE)
        y = text_block(d, 150, y + 56, b, F("Inter-Medium", 32), MUTED, W - 150 - 70) + 34
    return chrome(im, 9)

# ---------------------------------------------------------------- 10 CTA
def s10():
    im = grade(cover(photo("antes-depois-depois.jpg"), W, H, .5, .5))
    im = Image.blend(im, Image.new("RGB", (W, H), DEEP), .78).convert("RGBA"); d = ImageDraw.Draw(im)
    lg = logo(420); im.alpha_composite(lg, (int(W / 2 - lg.width / 2), 120))
    y = 120 + lg.height + 40; f = F("InterDisplay-Black", 80)
    for line in wrap("Seu projeto começa com uma foto.", f, 940):
        d.text((W / 2 - tw(line, f) / 2, y), line, font=f, fill=SKY if "foto" in line else WHITE); y += 86
    fb = F("Inter-Medium", 34)
    for line in wrap("Envie uma foto e as medidas do vão, ou a planta, pelo WhatsApp. A G2B avalia e envia a proposta.", fb, 900):
        d.text((W / 2 - tw(line, fb) / 2, y + 12), line, font=fb, fill=MUTED); y += 44
    y += 50
    for num in CONTACTS:
        w, h = 760, 108; x = (W - w) // 2
        d.rounded_rectangle([x, y, x + w, y + h], radius=54, fill=WHITE)
        cx, cy = x + 62, y + h / 2; d.ellipse([cx - 38, cy - 38, cx + 38, cy + 38], fill=(37, 211, 102))
        d.rounded_rectangle([cx - 14, cy - 24, cx + 14, cy + 24], radius=6, outline=WHITE, width=5); d.line([(cx - 5, cy + 16), (cx + 5, cy + 16)], fill=WHITE, width=4)
        fn = F("InterDisplay-ExtraBold", 56); b0 = fn.getbbox(num); d.text((x + 124, cy - (b0[3] - b0[1]) / 2 - b0[1]), num, font=fn, fill=NAVY)
        y += h + 22
    fl = F("InterDisplay-SemiBold", 36); t = "São José dos Campos e região"; x = W / 2 - (tw(t, fl) + 56) / 2
    d.ellipse([x, y + 18, x + 34, y + 52], fill=SKY); d.polygon([(x + 4, y + 44), (x + 30, y + 44), (x + 17, y + 70)], fill=SKY); d.ellipse([x + 11, y + 28, x + 23, y + 40], fill=DEEP)
    d.text((x + 56, y + 20), t, font=fl, fill=WHITE)
    return chrome(im, 10, show_logo=False)

for i, fn in enumerate([s01, s02, s03, s04, s05, s06, s07, s08, s09, s10], 1):
    save(fn(), i)
# prévia lado a lado
ims = [Image.open(f"{OUT}/G2B_carrossel_{i:02d}.jpg") for i in range(1, N_SLIDES + 1)]
pv = Image.new("RGB", (5 * 432 + 6 * 12, 2 * 540 + 3 * 12), (235, 238, 243))
for i, im in enumerate(ims): pv.paste(im.resize((432, 540), Image.LANCZOS), (12 + (i % 5) * 444, 12 + (i // 5) * 552))
pv.save(f"{OUT}/G2B_carrossel_PREVIA.jpg", quality=90)
print("ok")
