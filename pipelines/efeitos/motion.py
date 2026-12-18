"""Termos de motion (referência "Animação genérica não dá", 18/12/2026 — ver referencias/anima_motion/ANALISE.md).
Os 12 termos do vídeo + os recursos de edição que ele próprio usa, prontos para qualquer pipeline (PIL, por quadro).

MOVIMENTO   ease()/spring()   curvas de aceleração (sai devagar, acelera, freia antes de parar; mola com overshoot)
            move()            desenha um sprite indo de A para B com a curva escolhida E motion blur proporcional à velocidade
            motion_blur()     borrão direcional (deixa a velocidade visível)
            pullback()        câmera começa num detalhe e se afasta até mostrar o todo
            parallax()        camadas andando em ritmos diferentes (profundidade)
TRANSIÇÕES  match_cut()       a forma que fecha uma cena abre a próxima (zoom alinhado nas duas formas)
            track_matte()     a palavra vira janela e a outra cena passa por dentro (a palavra cresce até tomar a tela)
            wipe()            uma cena entra varrendo a outra (diagonal, borda com fio de cor)
            glitch()          a tela falha de propósito para avisar que mudou (RGB separado + fatias deslocadas)
TEXTOS      mask_reveal()     a palavra sobe de trás de uma linha
            split_text()      cada palavra entra no ritmo da voz (legenda que se constrói, palavra-chave colorida, ênfase serifada)
            section_title()   "(05) transições" + título grande com ponto colorido; sai com borrão de movimento
ACABAMENTO  grain()           grão de filme animado (tira o "liso de computador")
            glow()            brilho nos pontos claros (puxa o olho para o que importa)
            SFX               som que dá peso a cada movimento: whoosh, pop, click, hit, glitch, tick, riser + mix()
RECURSOS    hand_circle()     círculo feito à mão em volta de uma palavra ("de graça", "salva")
DO REEL     price_drop()      preço que gira, é riscado e cai ("R$ 997 → R$ 0")
            pause_break()     "pausa rapidinho": ícone de pausa no meio do vídeo para pedir o follow (quebra de retenção)
            sticker_pill()    pílula com avatar ("combinado?") que pula na tela
            prompt_card()     caixa de pedido com texto digitando + chips entrando (recapitulação)
            post_save()       post do Instagram com o ícone "salvar" acendendo (CTA de salvar)
Todas recebem cores (padrão: D+ azul/amarelo); nada aqui é a identidade do autor da referência."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from fx import F, cl, eo, eio, back, pr, tw, with_alpha, text_sprite, blur_reveal

ACC = (43, 107, 251); YEL = (255, 211, 77); INK = (255, 255, 255); DARK = (16, 17, 22)

# ============================================================== MOVIMENTO
def ease(x, kind="inout"):
    """Curvas: linear | out (cubic) | in | inout (cubic) | expo (out exponencial, freia forte) | back (passa e volta) | spring."""
    x = cl(x)
    if kind == "linear": return x
    if kind == "in": return x ** 3
    if kind == "out": return 1 - (1 - x) ** 3
    if kind == "expo": return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)
    if kind == "back": return back(x, 1.7)
    if kind == "spring": return spring(x)
    return eio(x)

def spring(x, freq=2.4, damp=5.5):
    """Mola amortecida: chega, passa um pouco e assenta (x 0..1 → 0..~1.1..1)."""
    x = cl(x)
    return 1 - math.exp(-damp * x) * math.cos(2 * math.pi * freq * x) if x < 1 else 1.0

def motion_blur(sprite, dx, dy, max_len=90, steps=9):
    """Borrão direcional ao longo de (dx, dy) px (deslocamento num quadro). Funciona em RGB ou RGBA."""
    L = math.hypot(dx, dy)
    if L < 1.5: return sprite
    s = min(1.0, max_len / L); dx, dy = dx * s, dy * s
    pad = int(math.ceil(max(abs(dx), abs(dy)) / 2)) + 2
    mode = sprite.mode; im = sprite.convert("RGBA")
    base = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    acc = np.zeros((base.height, base.width, 4), np.float32)
    for i in range(steps):
        f = i / (steps - 1) - 0.5; b = base.copy(); b.paste(im, (int(round(pad + dx * f)), int(round(pad + dy * f))))
        a = np.asarray(b).astype(np.float32); a[..., :3] *= a[..., 3:4] / 255; acc += a   # pré-multiplicado
    acc /= steps; al = acc[..., 3:4]; rgb = np.where(al > 0, acc[..., :3] * 255 / np.maximum(al, 1e-3), 0)
    out = Image.fromarray(np.clip(np.concatenate([rgb, al], 2), 0, 255).astype(np.uint8), "RGBA").crop((pad, pad, pad + im.width, pad + im.height))
    return out if mode == "RGBA" else out.convert(mode)

def move(layer, sprite, p0, p1, t, t0, d, kind="inout", blur=1.0, fps=30, scale=(1.0, 1.0), alpha=(1.0, 1.0)):
    """Sprite (centro) indo de p0 a p1 entre t0 e t0+d com a curva `kind`, borrado na direção do movimento
    (a força do borrão acompanha a velocidade: zero na saída e na chegada, máximo no meio)."""
    k = ease(pr(t, t0, d), kind); kp = ease(pr(t - 1 / fps, t0, d), kind)
    x, y = p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k
    vx, vy = (p1[0] - p0[0]) * (k - kp) * blur, (p1[1] - p0[1]) * (k - kp) * blur
    s = scale[0] + (scale[1] - scale[0]) * k; a = alpha[0] + (alpha[1] - alpha[0]) * k
    sp = sprite if abs(s - 1) < 1e-3 else sprite.resize((max(1, int(sprite.width * s)), max(1, int(sprite.height * s))), Image.BICUBIC)
    sp = motion_blur(sp, vx * 1.6, vy * 1.6)
    layer.alpha_composite(with_alpha(sp, a), (int(x - sp.width / 2), int(y - sp.height / 2)))

def pullback(img, t, t0, d, focus, z0=3.2, kind="expo", blur=True):
    """Começa ampliado z0× no ponto `focus` (x, y em px) e recua até o quadro inteiro. Borrão radial leve na velocidade."""
    W, H = img.size; k = ease(pr(t, t0, d), kind); z = z0 + (1 - z0) * k
    if z <= 1.001: return img
    cw, ch = W / z, H / z; fx_, fy_ = focus
    cx = fx_ + (W / 2 - fx_) * k; cy = fy_ + (H / 2 - fy_) * k     # o centro migra do detalhe para o meio
    x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
    out = img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    if blur:
        kp = ease(pr(t - 1 / 30, t0, d), kind); v = abs(k - kp) * (z0 - 1)
        if v > 0.02:   # zoom blur: mistura com cópias levemente ampliadas
            acc = np.asarray(out).astype(np.float32); n = 4
            for i in range(1, n):
                s = 1 + v * 0.06 * i; o = out.resize((int(W * s), int(H * s)), Image.BILINEAR)
                ox, oy = (o.width - W) // 2, (o.height - H) // 2; acc += np.asarray(o.crop((ox, oy, ox + W, oy + H))).astype(np.float32)
            out = Image.fromarray((acc / n).astype(np.uint8), out.mode)
    return out

def parallax(size, layers, t, speed=60.0, axis="x", t0=0.0):
    """layers: [(sprite RGBA, profundidade 0..1, (x, y))] — profundidade 1 = mais perto (anda mais).
    Devolve uma camada RGBA; a "câmera" anda `speed` px/s na profundidade 1."""
    out = Image.new("RGBA", size, (0, 0, 0, 0)); dt = t - t0
    for sp, depth, (x, y) in layers:
        off = -speed * dt * depth
        if axis == "x":
            xx = (x + off) % sp.width - sp.width if sp.width >= size[0] else x + off   # faixas largas repetem (loop)
            for k in range(3):
                if sp.width < size[0] and k: break
                out.alpha_composite(sp, (int(xx + k * sp.width), int(y)))
        else: out.alpha_composite(sp, (int(x), int(y + off)))
    return out

# ============================================================== TRANSIÇÕES
def match_cut(a, b, box_a, box_b, t, t_cut, d=0.35, zoom=1.6):
    """A forma que fecha A abre B: A dá zoom para dentro de box_a (x0,y0,x1,y1) até o corte, B começa ampliado em box_b
    (mesma posição/tamanho na tela) e volta ao normal. Use formas parecidas (círculo → 'o', tela → janela)."""
    W, H = a.size
    def zoom_into(img, box, z):
        bx, by = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; cw, ch = W / z, H / z
        x0 = bx - (bx / W) * cw; y0 = by - (by / H) * ch   # o centro da forma fica parado na tela
        return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    if t < t_cut:
        k = eio(pr(t, t_cut - d, d)); return zoom_into(a, box_a, 1 + (zoom - 1) * k ** 2)
    k = eo(pr(t, t_cut, d * 1.3)); img = b
    # alinha a forma de B com a de A (mesmo centro na tela no instante do corte)
    sa = (box_a[2] - box_a[0]) * zoom / max(1, box_b[2] - box_b[0])
    z = sa + (1 - sa) * k
    if abs(z - 1) < 1e-3: return img
    if z < 1:   # B menor que A: preenche com fundo de B desfocado
        return zoom_into(img, box_b, max(z, 1.0))
    return zoom_into(img, box_b, z)

def text_mask(text, font, size_wh, xy):
    m = Image.new("L", size_wh, 0); ImageDraw.Draw(m).text(xy, text, font=font, fill=255); return m

def track_matte(bg, scene, text, t, t0, d=1.4, font=None, cx=None, cy=None, grow=26.0, center_char=None):
    """A palavra (em bg) vira janela para `scene`; depois a palavra cresce (zoom no meio dela) até a cena tomar a tela.
    center_char: índice da letra que serve de 'porta' (o zoom mira nela)."""
    W, H = bg.size; font = font or F("InterDisplay-Black", int(W * 0.2)); cx = W / 2 if cx is None else cx; cy = H / 2 if cy is None else cy
    k_in = eo(pr(t, t0, 0.3)); k = ease(pr(t, t0 + 0.45, d), "in") if t >= t0 + 0.45 else 0.0
    b = font.getbbox(text); tw_ = b[2] - b[0]; th_ = b[3] - b[1]
    m = Image.new("L", (W, H), 0); x = cx - tw_ / 2 - b[0]; y = cy - th_ / 2 - b[1]
    ImageDraw.Draw(m).text((x, y), text, font=font, fill=int(255 * k_in))
    if k > 0:
        if center_char is not None:
            pre = font.getbbox(text[:center_char])[2] if center_char else 0; w1 = font.getbbox(text[center_char])
            px = x + pre + (w1[2] - w1[0]) / 2 + w1[0]; py = cy
        else: px, py = cx, cy
        z = 1 + (grow - 1) * k; m = m.resize((int(W * z), int(H * z)), Image.BICUBIC)
        ox, oy = px * z - px, py * z - py; m = m.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
        if k > 0.85: m = Image.blend(m, Image.new("L", (W, H), 255), (k - 0.85) / 0.15)
    return Image.composite(scene.convert(bg.mode), bg, m)

def wipe(a, b, k, angle=-18, soft=8, edge=YEL, edge_w=10, kind="io"):
    """Varre de A para B com uma borda inclinada (angle graus) e um fio de cor na frente. k 0..1."""
    W, H = a.size; k = eio(k) if kind == "io" else eo(k)
    sl = math.tan(math.radians(angle)) * H; x = -abs(sl) - edge_w + (W + 2 * abs(sl) + 2 * edge_w) * k
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    d.polygon([(-10, -10), (x + sl / 2, -10), (x - sl / 2, H + 10), (-10, H + 10)], fill=255)
    if soft: m = m.filter(ImageFilter.GaussianBlur(soft))
    out = Image.composite(b.convert(a.mode), a, m)
    if edge and 0 < k < 1:
        e = Image.new("L", (W, H), 0); ImageDraw.Draw(e).line([(x + sl / 2, -10), (x - sl / 2, H + 10)], fill=255, width=edge_w)
        out = Image.composite(Image.new(a.mode, (W, H), edge if a.mode == "RGB" else edge + (255,)), out, e.filter(ImageFilter.GaussianBlur(1)))
    return out

def glitch(img, k, seed=0, rgb=18, slices=14, blocks=True):
    """k 0..1 = intensidade. RGB separado, fatias horizontais deslocadas e blocos de ruído."""
    if k <= 0.01: return img
    W, H = img.size; rng = np.random.default_rng(seed); a = np.asarray(img.convert("RGB")).copy()
    s = int(rgb * k); out = a.copy()
    if s: out[..., 0] = np.roll(a[..., 0], s, 1); out[..., 2] = np.roll(a[..., 2], -s, 1)
    for _ in range(int(slices * k) + 1):
        y0 = rng.integers(0, H - 4); h = int(rng.integers(4, max(6, H // 12))); dx = int(rng.normal(0, W * 0.06 * k))
        out[y0:y0 + h] = np.roll(out[y0:y0 + h], dx, 1)
    if blocks:
        for _ in range(int(6 * k)):
            x0, y0 = rng.integers(0, W - 40), rng.integers(0, H - 20); w, h = rng.integers(20, W // 4), rng.integers(6, 30)
            out[y0:y0 + h, x0:x0 + w] = out[y0:y0 + h, x0:x0 + w][:, ::-1] if rng.random() < 0.5 else 255 - out[y0:y0 + h, x0:x0 + w] // 3
    return Image.fromarray(out).convert(img.mode)

def glitch_cut(a, b, t, t_cut, d=0.28, seed=0):
    """Corte com falha: A falha cada vez mais até o corte, B entra falhando e estabiliza. (Troque o seed por quadro.)"""
    if t < t_cut: return glitch(a, eio(pr(t, t_cut - d, d)), seed)
    return glitch(b, 1 - eo(pr(t, t_cut, d * 1.2)), seed + 7)

# ============================================================== TEXTOS
def mask_reveal(layer, text, t, t0, x, base_y, font=None, color=INK, line_col=YEL, d=0.55, line=True, align="center", exit_t=None):
    """A palavra sobe de trás de uma linha (tudo abaixo de base_y fica escondido). A linha se desenha antes.
    exit_t: a palavra desce de volta para trás da linha."""
    font = font or F("InterDisplay-Black", 160); b = font.getbbox(text); w, h = b[2] - b[0], b[3] - b[1]
    x0 = x - w / 2 if align == "center" else x
    kl = eo(pr(t, t0, 0.3)); d_ = ImageDraw.Draw(layer)
    if line and kl > 0:
        lw = (w + 60) * kl; d_.rectangle([x0 + w / 2 - lw / 2, base_y + 8, x0 + w / 2 + lw / 2, base_y + 14], fill=line_col + (255,))
    k = ease(pr(t, t0 + 0.15, d), "expo")
    if exit_t: k *= 1 - ease(pr(t, exit_t, d * 0.8), "in")
    if k <= 0: return
    sp = Image.new("RGBA", (int(w + 20), int(h + 20)), (0, 0, 0, 0)); ImageDraw.Draw(sp).text((10 - b[0], 10 - b[1]), text, font=font, fill=color + (255,))
    dy = (1 - k) * (h + 30); clip = Image.new("RGBA", sp.size, (0, 0, 0, 0))
    top = int(base_y - h - 10)   # posição final do sprite
    clip.alpha_composite(sp, (0, int(dy)))
    clip = clip.crop((0, 0, sp.width, int(sp.height)))   # tudo que passou da linha some
    layer.alpha_composite(clip, (int(x0 - 10), top))

def split_text(layer, words, t, x, y, maxw, size=46, col=(235, 236, 242), dim=None, key=YEL, key_words=(), emph=(), emph_font=None,
               line_h=1.25, align="left", d=0.22, rise=18, t_out=None):
    """Legenda que se constrói no ritmo da voz: words = [(t_ini, texto)]. Cada palavra entra subindo, de desfocada para nítida.
    key_words: palavras na cor `key` (sem pontuação, minúsculas). emph: palavras em serifa itálica, maiores (ênfase).
    Quebra de linha automática em maxw. Devolve a altura usada."""
    f = F("Inter-SemiBold", size); fe = emph_font or ("serif", int(size * 1.35))
    ko = pr(t, t_out, 0.2) if t_out else 0
    if ko >= 1: return 0
    def font_for(w):
        return fx_serif(fe[1]) if _norm(w) in emph else f
    # layout
    lines, cur, cw = [], [], 0.0
    for ts, w in words:
        ff = font_for(w); ww = tw(w, ff); sp = tw(" ", f)
        if cur and cw + sp + ww > maxw: lines.append((cur, cw)); cur, cw = [], 0.0
        cw += (sp if cur else 0) + ww; cur.append((ts, w, ff, ww))
    if cur: lines.append((cur, cw))
    yy = y; asc = f.getmetrics()[0]
    for row, rw in lines:
        lh = max(ff.getmetrics()[0] for _, _, ff, _ in row); xx = x if align == "left" else x - rw / 2
        for ts, w, ff, ww in row:
            if t >= ts - 0.04:
                k = eo(pr(t, ts - 0.04, d)) * (1 - ko)
                c = key if _norm(w) in key_words or _norm(w) in emph else col
                spr, pad = text_sprite(w, ff, c + (255,), shadow=False, pad=20, ref=_REF)
                spr = blur_reveal(spr, k, 8)
                oy = yy + lh - ff.getmetrics()[0] - (pad - ff.getbbox(_REF)[1])   # mesma linha de base para todas as palavras
                layer.alpha_composite(spr, (int(xx - pad), int(oy + rise * (1 - k))))
            xx += ww + tw(" ", f)
        yy += lh * line_h
    return yy - y

_REF = "ÁÇgjpqy|"
def _norm(w): return w.lower().strip(".,!?;:\"'")

_SERIF = {}
# Tipografia padrão aprovada (18/12/2026): papel -> fonte. Usar font(papel, tamanho) nos próximos vídeos.
TIPO = {
    "impacto": "InterDisplay-Black",   # palavra gigante, track matte, mask reveal, preço
    "titulo": "InterDisplay-Bold",     # título de seção / card (ponto final no acento)
    "texto": "Inter-SemiBold",         # legenda, texto corrido
    "apoio": "Inter-Medium",           # kicker, rótulo
    "botao": "Inter-Bold",             # pílula, botão, @handle
    "enfase": "serif",                 # Instrument Serif Italic
}

def font(papel, size):
    """Fonte do sistema tipográfico padrão pelo papel (ver TIPO)."""
    nome = TIPO[papel]
    return fx_serif(size) if nome == "serif" else F(nome, size)

def fx_serif(size):
    """Serifa itálica para ênfase (Instrument Serif Italic se existir; senão DejaVu Serif Italic)."""
    from PIL import ImageFont
    if size not in _SERIF:
        for p in ["/home/user/editar_videos/pipelines/efeitos/fonts/InstrumentSerif-Italic.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]:
            try: _SERIF[size] = ImageFont.truetype(p, size); break
            except OSError: continue
    return _SERIF[size]

def section_title(layer, num, kicker, title, t, t0, t1, x=70, y=150, ink=INK, dot=YEL, muted=(150, 152, 165), size=120, w=None):
    """"(05) transições" + régua fina + título grande com ponto colorido. Entra subindo de trás da régua; sai borrando para cima."""
    if t < t0 or t > t1 + 0.4: return
    W = layer.width; w = w or W - 2 * x; d = ImageDraw.Draw(layer)
    ka = eo(pr(t, t0, 0.35)); ko = pr(t, t1, 0.35)
    fk = F("Inter-Medium", int(size * 0.2)); k_txt = f"({num:02d}) {kicker}" if num is not None else f"({kicker})"
    d.text((x, y), k_txt, font=fk, fill=muted + (int(255 * ka * (1 - ko)),))
    d.line([(x, y + size * 0.34), (x + w * ka, y + size * 0.34)], fill=muted + (int(120 * (1 - ko)),), width=2)
    ft = F("InterDisplay-Bold", size); spr = Image.new("RGBA", (int(tw(title + ".", ft) + 60), int(size * 1.5)), (0, 0, 0, 0)); ds = ImageDraw.Draw(spr)
    ds.text((10, 10), title, font=ft, fill=ink + (255,)); ds.text((10 + tw(title, ft) + 4, 10), ".", font=ft, fill=dot + (255,))
    k = ease(pr(t, t0 + 0.1, 0.5), "expo"); yy = y + size * 0.45 + (1 - k) * size * 0.6
    sp = with_alpha(spr, k)
    if ko > 0:   # saída: sobe com borrão vertical (motion blur) e some
        sp = motion_blur(with_alpha(spr, 1 - ko), 0, -60 * ko); yy -= 40 * ease(ko, "in")
    elif k < 1:
        sp = motion_blur(sp, 0, -40 * (1 - k))
    layer.alpha_composite(sp, (int(x - 10), int(yy - 10)))

# ============================================================== ACABAMENTO
_GR = {}
def grain(img, t, amount=7.0, fps=30, mono=True, scale=2):
    """Grão de filme que muda a cada quadro (8 padrões em ciclo). amount ~5–9 é sutil."""
    W, H = img.size; key = (W, H, scale)
    if key not in _GR:
        rng = np.random.default_rng(11); _GR[key] = [rng.standard_normal((H // scale + 1, W // scale + 1)).astype(np.float32) for _ in range(8)]
    g = _GR[key][int(t * fps) % 8]; g = np.repeat(np.repeat(g, scale, 0), scale, 1)[:H, :W]
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    lum = a.mean(2, keepdims=True) / 255; wgt = 0.6 + 0.8 * lum * (1 - lum) * 4 / 4   # mais grão nos meios-tons
    a += g[..., None] * amount * wgt
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert(img.mode)

def glow(img, threshold=200, radius=28, strength=0.9, tint=None):
    """Bloom: pega as áreas claras (> threshold), desfoca e soma em 'screen'. tint colore o brilho."""
    rgb = img.convert("RGB"); a = np.asarray(rgb).astype(np.float32); lum = a.mean(2)
    m = np.clip((lum - threshold) / (255 - threshold + 1e-3), 0, 1)[..., None]; hi = a * m
    if tint is not None: hi = hi * 0.4 + m * np.array(tint, np.float32) * 0.6
    small = Image.fromarray(np.clip(hi, 0, 255).astype(np.uint8)).resize((max(1, rgb.width // 4), max(1, rgb.height // 4)), Image.BILINEAR)
    bl = np.asarray(small.filter(ImageFilter.GaussianBlur(radius / 4)).resize(rgb.size, Image.BILINEAR)).astype(np.float32) * strength
    out = 255 - (255 - a) * (255 - bl) / 255
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert(img.mode)

def glow_sprite(sprite, color, radius=18, strength=1.0):
    """Brilho atrás de um sprite (texto/forma) na cor dada."""
    pad = radius * 2; out = Image.new("RGBA", (sprite.width + 2 * pad, sprite.height + 2 * pad), (0, 0, 0, 0))
    g = Image.new("RGBA", out.size, color + (0,)); al = Image.new("L", out.size, 0); al.paste(sprite.getchannel("A"), (pad, pad))
    g.putalpha(al.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: int(min(255, v * strength))))
    out.alpha_composite(g); out.alpha_composite(sprite, (pad, pad)); return out, pad

class SFX:
    """Sons sintetizados (sem banco externo). Todos float32 mono, normalizados. sr padrão 48 kHz."""
    def __init__(self, sr=48000, seed=1): self.sr = sr; self.rng = np.random.default_rng(seed)
    def _t(self, d): return np.arange(int(d * self.sr)) / self.sr
    def _band(self, x, f0, bw):
        ff = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / self.sr); return np.fft.irfft(ff * np.exp(-((fr - f0) / bw) ** 2), len(x)).astype(np.float32)
    def _n(self, s): return (s / (np.abs(s).max() + 1e-9)).astype(np.float32)
    def whoosh(self, d=0.5, f0=900, f1=None, bw=700):
        """Sopro de ar (transições). f1: varre a frequência de f0 a f1."""
        n = int(d * self.sr); nz = self.rng.normal(0, 1, n).astype(np.float32); env = np.sin(np.linspace(0, np.pi, n)) ** 2
        if f1 is None: return self._n(self._band(nz, f0, bw) * env)
        out = np.zeros(n, np.float32); k = 8
        for i in range(k):
            a, b = i * n // k, (i + 1) * n // k; out[a:b] = self._band(nz, f0 + (f1 - f0) * i / (k - 1), bw)[a:b]
        return self._n(out * env)
    def pop(self, f=520, d=0.12):
        t = self._t(d); fq = f * (1 + 1.5 * np.exp(-t * 60)); return self._n(np.sin(2 * np.pi * np.cumsum(fq) / self.sr) * np.exp(-t * 35))
    def click(self, d=0.03):
        t = self._t(d); return self._n(self.rng.normal(0, 1, len(t)) * np.exp(-t * 400) + np.sin(2 * np.pi * 3000 * t) * np.exp(-t * 300))
    def hit(self, f=58, d=0.6):
        """Pancada grave (peso na chegada de algo grande)."""
        t = self._t(d); fq = f * (1 + 2.5 * np.exp(-t * 25)); body = np.sin(2 * np.pi * np.cumsum(fq) / self.sr) * np.exp(-t * 6)
        return self._n(body + 0.25 * self.rng.normal(0, 1, len(t)) * np.exp(-t * 80))
    def glitch(self, d=0.25):
        t = self._t(d); sq = np.sign(np.sin(2 * np.pi * (300 + 900 * self.rng.random()) * t))
        gate = np.repeat(self.rng.random(int(d * 60) + 1) > 0.4, int(self.sr / 60) + 1)[: len(t)]
        return self._n((0.6 * sq + 0.5 * self.rng.normal(0, 1, len(t))) * gate * 0.8)
    def tick(self, f=2200, d=0.025):
        t = self._t(d); return self._n(np.sin(2 * np.pi * f * t) * np.exp(-t * 250))
    def riser(self, d=1.2, f0=300, f1=2400):
        t = self._t(d); fq = f0 * (f1 / f0) ** (t / d); s = np.sin(2 * np.pi * np.cumsum(fq) / self.sr) * 0.4
        s += self._band(self.rng.normal(0, 1, len(t)).astype(np.float32), 1500, 1200) * 0.6
        return self._n(s * (t / d) ** 2)
    def swipe(self, d=0.22): return self.whoosh(d, 2200, 600, 900)

def mix(track, sig, at, db=-18, sr=48000):
    """Soma sig (mono) em track (n,) ou (n,2) no instante `at` com ganho em dB."""
    i = int(at * sr)
    if i < 0 or i >= len(track): return track
    s = sig[: len(track) - i] * 10 ** (db / 20)
    if track.ndim == 2: track[i:i + len(s)] += s[:, None]
    else: track[i:i + len(s)] += s
    return track

# ============================================================== RECURSOS DE EDIÇÃO DO REEL
def hand_circle(layer, box, t, t0, d=0.45, color=YEL, width=5, seed=2, pad=(18, 12)):
    """Elipse feita à mão (levemente irregular, ponta passando do início) desenhada em volta de box (x0,y0,x1,y1)."""
    if t < t0: return
    k = eo(pr(t, t0, d)); rng = np.random.default_rng(seed)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; rx, ry = (box[2] - box[0]) / 2 + pad[0], (box[3] - box[1]) / 2 + pad[1]
    n = 90; a0 = -2.3; tot = 2 * math.pi * 1.12; wob = rng.normal(0, 0.035, 6)
    pts = []
    for i in range(int(n * k) + 1):
        a = a0 + tot * i / n; r = 1 + sum(wob[j] * math.sin((j + 1) * a + j) for j in range(6)) + 0.06 * i / n
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a) - 4 * i / n))
    if len(pts) > 1: ImageDraw.Draw(layer).line(pts, fill=color + (255,), width=width, joint="curve")

def price_drop(layer, old, new, t, t0, x, y, size=84, color=INK, accent=YEL, prefix="R$ ", spin=0.6):
    """Preço: gira (números aleatórios) e para no antigo, é riscado, e o novo cai por baixo com pop."""
    if t < t0: return
    f = F("InterDisplay-Black", size); d = ImageDraw.Draw(layer); rng = np.random.default_rng(int(t * 30))
    val = old if t >= t0 + spin else int(rng.integers(10, max(11, old * 1.2)))
    s = f"{prefix}{val}"; d.text((x, y), s, font=f, fill=color + (255,))
    ks = eo(pr(t, t0 + spin + 0.25, 0.3))
    if ks > 0:
        w = tw(s, f); yy = y + size * 0.58; d.line([(x - 6, yy), (x - 6 + (w + 12) * ks, yy - 6 * ks)], fill=accent + (255,), width=max(4, size // 14))
    kn = back(pr(t, t0 + spin + 0.55, 0.3), 2.0)
    if kn > 0:
        sp, pad = text_sprite(f"{prefix}{new}", f, accent + (255,), shadow=False); s_ = 0.6 + 0.4 * kn
        sp = sp.resize((max(1, int(sp.width * s_)), max(1, int(sp.height * s_))), Image.BICUBIC)
        layer.alpha_composite(with_alpha(sp, cl(kn)), (int(x - pad * s_), int(y + size * 1.05 - pad * s_)))

def pause_break(layer, t, t0, t1, cx, cy, size=150, col=DARK, icon=INK):
    """Ícone de pausa (quadrado arredondado escuro) que pipoca no meio do vídeo: 'pausa rapidinho'. Bom antes de um CTA de follow."""
    if not (t0 <= t < t1 + 0.25): return
    k = back(pr(t, t0, 0.25), 2.2); ko = pr(t, t1, 0.25); s = size * k
    im = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = size
    d.rounded_rectangle([c - s / 2 + 4, c - s / 2 + 12, c + s / 2 + 4, c + s / 2 + 12], radius=s * 0.26, fill=(0, 0, 0, 90))
    im = im.filter(ImageFilter.GaussianBlur(10)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([c - s / 2, c - s / 2, c + s / 2, c + s / 2], radius=s * 0.26, fill=col + (255,))
    bw, bh = s * 0.12, s * 0.42
    for sx in (-1, 1): d.rounded_rectangle([c + sx * s * 0.11 - bw / 2, c - bh / 2, c + sx * s * 0.11 + bw / 2, c + bh / 2], radius=bw / 2, fill=icon + (255,))
    layer.alpha_composite(with_alpha(im, 1 - ko), (int(cx - size), int(cy - size)))

def sticker_pill(layer, text, t, t0, x, y, fill=ACC, ink=INK, avatar=None, size=42, rot=-4):
    """Pílula colorida com avatar redondo à esquerda ('combinado?'), entra com mola e leve rotação."""
    if t < t0: return
    k = spring(pr(t, t0, 0.6)); f = F("Inter-Bold", size); h = int(size * 2.1); w = tw(text, f) + int(size * 1.6) + (h if avatar else 0)
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 28, w + 20, h + 28], radius=h / 2, fill=(0, 0, 0, 80)); im = im.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20 + (h * 0.55 if avatar else 0), 20, w + 20, h + 20], radius=h / 2, fill=fill + (255,))
    tx = 20 + (h + size * 0.4 if avatar else size * 0.8); d.text((tx, 20 + h / 2), text, font=f, fill=ink + (255,), anchor="lm")
    if avatar is not None:
        av = avatar.convert("RGBA").resize((h + 10, h + 10), Image.LANCZOS); m = Image.new("L", av.size, 0); ImageDraw.Draw(m).ellipse([0, 0, av.width - 1, av.height - 1], fill=255)
        ring = Image.new("RGBA", (av.width + 10, av.height + 10), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse([0, 0, ring.width - 1, ring.height - 1], fill=(255, 255, 255, 255))
        ring.paste(av, (5, 5), m); im.alpha_composite(ring, (8, 10))
    s = max(0.05, k); im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC).rotate(rot * (2 - k), expand=True, resample=Image.BICUBIC)
    layer.alpha_composite(with_alpha(im, cl(k * 1.5)), (int(x - im.width / 2), int(y - im.height / 2)))

def prompt_card(layer, box, prompt, chips, t, t0, cps=28, col=DARK, ink=INK, chip_col=(44, 46, 56), hl=YEL, hl_ink=DARK, title="novo pedido", send=ACC):
    """Caixa de pedido: o texto digita (cps letras/s) com cursor; depois os chips entram um a um.
    chips = [(t_aparece, rótulo, destaque:bool)]. Quebra os chips em linhas dentro do card."""
    if t < t0: return
    x0, y0, x1, y1 = box; k = eo(pr(t, t0, 0.35)); d = ImageDraw.Draw(layer)
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 24, x1, y1 + 24], radius=34, fill=(0, 0, 0, int(110 * k)))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
    d.rounded_rectangle([x0, y0 + 30 * (1 - k), x1, y1 + 30 * (1 - k)], radius=34, fill=col + (int(250 * k),), outline=(255, 255, 255, int(28 * k)), width=2)
    oy = 30 * (1 - k); ft, fp, fc = F("Inter-Medium", 24), F("Inter-SemiBold", 38), F("Inter-SemiBold", 28)
    d.text((x0 + 40, y0 + 34 + oy), title, font=ft, fill=(150, 152, 165, int(255 * k)))
    n = int(max(0, t - t0 - 0.3) * cps); s = prompt[:n]; cur = "|" if (int(t * 2.5) % 2 == 0 and n < len(prompt) + 8) else ""
    d.text((x0 + 40, y0 + 80 + oy), s + cur, font=fp, fill=ink + (int(255 * k),))
    cx, cy = x0 + 40, y0 + 150 + oy
    for ta, lab, on in chips:
        if t < ta: continue
        kc = back(pr(t, ta, 0.22), 2.0); w = tw(lab, fc) + 62; h = 52
        if cx + w > x1 - 40: cx = x0 + 40; cy += h + 14
        fillc = hl if on else chip_col; inkc = hl_ink if on else (225, 226, 232)
        cxm, cym = cx + w / 2, cy + h / 2; s = 0.5 + 0.5 * cl(kc); ww, hh = w * s, h * s
        d.rounded_rectangle([cxm - ww / 2, cym - hh / 2, cxm + ww / 2, cym + hh / 2], radius=hh / 2, fill=fillc + (int(255 * cl(kc)),))
        if kc > 0.6:
            d.ellipse([cx + 18, cym - 5, cx + 28, cym + 5], fill=(inkc if on else hl) + (255,))
            d.text((cx + 38, cym), lab, font=fc, fill=inkc + (255,), anchor="lm")
        cx += w + 12
    r = 30; bx, by = x1 - 40 - r, y1 - 40 - r + oy; d.ellipse([bx - r, by - r, bx + r, by + r], fill=send + (int(255 * k),))
    d.line([(bx, by + 12), (bx, by - 12)], fill=(255, 255, 255, int(255 * k)), width=5); d.line([(bx - 10, by - 2), (bx, by - 12), (bx + 10, by - 2)], fill=(255, 255, 255, int(255 * k)), width=5)

def post_save(layer, box, handle, title, t, t0, save_at, bg_top=ACC, ink=INK, saved=YEL, avatar_col=YEL, caption="salve pra ver depois"):
    """Post do Instagram (cabeçalho, arte colorida com título, barra de ícones). Em save_at o ícone de salvar acende e pula."""
    if t < t0: return
    x0, y0, x1, y1 = box; W_ = x1 - x0; H_ = y1 - y0; k = eo(pr(t, t0, 0.4)); oy = 40 * (1 - k)
    card = Image.new("RGBA", (int(W_), int(H_)), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, W_ - 1, H_ - 1], radius=30, fill=(18, 18, 22, 255))
    hh = 96; d.ellipse([28, 24, 76, 72], fill=avatar_col + (255,)); d.text((92, 48), handle, font=F("Inter-Bold", 28), fill=ink + (255,), anchor="lm")
    d.text((W_ - 50, 40), "···", font=F("Inter-Bold", 30), fill=ink + (255,), anchor="mm")
    art_h = H_ - hh - 120; art = Image.new("RGB", (int(W_), int(art_h)), bg_top); ad = ImageDraw.Draw(art)
    yy = np.linspace(0, 1, int(art_h))[:, None, None]; grad = (np.array(bg_top, np.float32) * (1 - 0.35 * yy)).astype(np.uint8)
    art = Image.fromarray(np.broadcast_to(grad, (int(art_h), int(W_), 3)).copy()); ad = ImageDraw.Draw(art)
    ft = F("InterDisplay-Bold", int(W_ * 0.1)); lines = title.split("\n"); ty = art_h - len(lines) * W_ * 0.105 - 40
    for i, ln in enumerate(lines): ad.text((40, ty + i * W_ * 0.105), ln, font=ft, fill=ink)
    card.paste(art, (0, hh))
    by = hh + art_h + 44; ic = (235, 235, 240, 255)
    d.ellipse([34, by - 14, 62, by + 14], outline=ic, width=3); d.ellipse([86, by - 14, 114, by + 14], outline=ic, width=3)
    d.polygon([(140, by - 14), (170, by), (140, by + 14)], outline=ic)
    ks = back(pr(t, save_at, 0.3), 2.4) if t >= save_at else 0
    bx = W_ - 56; s = 1 + 0.35 * math.sin(math.pi * cl(pr(t, save_at, 0.3))) if ks else 1
    pts = [(bx - 13 * s, by - 18 * s), (bx + 13 * s, by - 18 * s), (bx + 13 * s, by + 18 * s), (bx, by + 7 * s), (bx - 13 * s, by + 18 * s)]
    d.polygon(pts, fill=(saved + (255,)) if ks else None, outline=(saved + (255,)) if ks else ic)
    d.text((34, by + 44), caption, font=F("Inter-Medium", 24), fill=(170, 172, 182, 255), anchor="lm")
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 30 + oy, x1, y1 + 30 + oy], radius=30, fill=(0, 0, 0, int(120 * k)))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24))); layer.alpha_composite(with_alpha(card, k), (int(x0), int(y0 + oy)))
