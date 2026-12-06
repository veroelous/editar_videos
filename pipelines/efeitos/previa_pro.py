"""Prévia de 60 s com os efeitos "pro" (pro.py) sobre um vídeo já editado da Desenvolve Mais.
Uso (wenv): PROJ=brutos/dmais_1206 python3 previa_pro.py <chunk> <n_chunks> [dur=60]
Depois: previa_pro.sh junta as partes com o áudio. Lê edit/base_fast.mov (já a 1,15x), faces.json e transcripts/bruto.json."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from fx import F, eo, eio, pr, text_sprite, with_alpha, comment_card
import pro

E = os.path.join(os.environ["PROJ"], "edit"); W, H, FPS, SP = 1920, 1080, 30, 1.15
ck, nck = int(sys.argv[1]), int(sys.argv[2]); DUR = float(sys.argv[3]) if len(sys.argv) > 3 else 60.0
PAL = dict(bg=(14, 16, 26), ink=(255, 255, 255), accent=(43, 107, 251), cream=(255, 211, 77), muted=(170, 178, 200))
WS = json.load(open(f"{E}/transcripts/bruto.json"))["words"]
FA = json.load(open(f"{E}/faces.json"))
ft = np.array([f[0] / SP for f in FA]); k9 = np.ones(15) / 15
sm = lambda a: np.convolve(np.pad(a, (7, 7), mode="edge"), k9, mode="valid")
fcx, fcy = sm(np.array([f[1] for f in FA])), sm(np.array([f[2] for f in FA]))

# ---------------------------------------------------------------- roteiro da prévia (tempos de saída, s)
# câmera: (t0, duração da transição, zoom, deslocamento horizontal do enquadramento em fração da largura)
CAM = [(0.0, 6.9, 1.10, 0), (6.95, 0.25, 1.26, 0.15), (8.30, 0.0, 1.14, 0.14), (18.5, 0.8, 1.0, 0),
       (27.75, 0.0, 1.14, 0.14), (37.8, 0.7, 1.0, 0), (42.8, 0.6, 1.14, 0.14), (49.0, 0.8, 1.0, 0), (52.0, 8.0, 1.10, 0)]
CARDS = [  # (t0, t1, caixa, linhas, tamanho)
    (12.55, 18.3, (90, 360, 830, 650), [("Deus só guia", "ink"), ("quem está em", "ink"), ("movimento", "gold")], 66),
    (32.1, 37.7, (90, 390, 830, 620), [("carro parado", "ink"), ("não vira", "gold")], 74),
    (42.9, 48.8, (90, 340, 830, 680), [("pedindo direção", "ink"), ("pra Deus sem nem", "ink"), ("ligar o carro", "gold")], 64)]
LOWER = (18.0, 23.0, (80, 860, 820, 1000), [("Manoel Gonçalves", "ink"), ("Desenvolve Mais · desenvolvimento de pessoas", "small")], 46)
DEPTH = [  # texto atrás do palestrante (empilhado à esquerda; o rosto fica à direita): (t0, t1, kicker, título, x, y, tamanho, cor)
    (6.95, 8.3, "", "5", 0.30, 0.30, 330, PAL["cream"]), (7.05, 8.3, "", "ANOS", 0.30, 0.58, 230, PAL["cream"]),
    (8.3, 12.6, "Deus guia", "QUEM", 0.28, 0.33, 225, PAL["ink"]), (8.45, 12.6, "", "ANDA", 0.28, 0.56, 225, PAL["cream"]),
    (28.0, 31.2, "capítulo", "01", 0.33, 0.40, 400, PAL["ink"])]
CHAPTER = (28.0, 31.2, "O carro parado não vira")
LEAKS = [8.05, 27.75]
COMMENT = (52.6, 60.5, "Qual foi a última coisa que Deus mandou você fazer?")
HIDE_CAP = [(c[0] - 0.2, c[1]) for c in CARDS] + [(LOWER[0], LOWER[1]), (8.3, 12.6), (28.0, 31.2), (COMMENT[0] - 0.2, 99)]
PH = pro.phrases(WS, SP, DUR + 1)


def cam(t):
    z, ox = 1.0, 0.0
    for t0, d, zz, oo in CAM:
        if t < t0: break
        k = eio(pr(t, t0, d)); z, ox = z + (zz - z) * k, ox + (oo - ox) * k
    return z, ox


def frame_at(raw, t):
    z, ox = cam(t); cx = float(np.interp(t, ft, fcx)) * W; cy = float(np.interp(t, ft, fcy)) * H
    w, h = W / z, H / z; x0 = min(max(cx - w / 2 - ox * w, 0), W - w); y0 = min(max(cy - h * 0.42, 0), H - h)
    return raw.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.LANCZOS) if z > 1.001 else raw


def main():
    n = int(round(DUR * FPS)); a, b = ck * n // nck, (ck + 1) * n // nck
    TEST = [float(x) for x in os.environ.get("FRAMES", "").split(",") if x]
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a / FPS:.4f}", "-i", f"{E}/base_fast.mov", "-frames:v", str(b - a),
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    os.makedirs(f"{E}/previa", exist_ok=True)
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", f"{E}/previa/p{ck}.mp4"], stdin=subprocess.PIPE)
    seg, look = pro.Segmenter(), pro.Look(W, H)
    if TEST: rd.kill(); wr.kill()
    for fi in ([int(x * FPS) for x in TEST] or range(a, b)):
        if TEST:
            buf = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{fi / FPS:.3f}", "-i", f"{E}/base_fast.mov", "-frames:v", "1", "-f", "rawvideo",
                                  "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; seg.prev = None
        else: buf = rd.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        t = fi / FPS; img = frame_at(Image.frombuffer("RGB", (W, H), buf), t)
        m = seg(img); bg = look.background(img)
        for t0, t1, kk, title, xx, yy, size, col in DEPTH:
            if t0 - 0.1 <= t <= t1 + 0.1: pro.depth_text(bg, t, t0, t1, kk, title, W * xx, H * yy, PAL, size=size, color=col)
        out = look.finish(bg, img, m, fi)
        for tl in LEAKS: out = pro.light_leak(out, t, tl)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for t0, t1, box, lines, size in CARDS + [LOWER]:
            if t0 <= t <= t1: pro.beam_card(layer, out, box, t, t0, t1, lines, PAL, size=size)
        c0, c1, ctit = CHAPTER
        if c0 <= t <= c1:
            k = eo(pr(t, c0 + 0.35, 0.5)) * (1 - eio(pr(t, c1 - 0.4, 0.4)))
            s, p = text_sprite(ctit, F("InterDisplay-ExtraBold", 58), PAL["ink"] + (255,))
            layer.alpha_composite(with_alpha(s, k), (int(W * 0.33 - s.width / 2), int(H * 0.66 - p)))
        if COMMENT[0] <= t:
            tmp = Image.new("RGBA", (1000, 220), (0, 0, 0, 0))
            comment_card(tmp, "CanalDesenvolveMais", [(COMMENT[0] + 0.4, COMMENT[2], None)], t, COMMENT[0], 20, 20, PAL, w=930, avatar_col=PAL["accent"])
            s = 1.6; tmp = tmp.resize((int(1000 * s), int(220 * s)), Image.BICUBIC)
            layer.alpha_composite(tmp, (int(W / 2 - 490 * s), H - int(220 * s) - 30))
        if not any(h0 <= t <= h1 for h0, h1 in HIDE_CAP):
            for ph in PH:
                if ph[0][0] - 0.15 <= t <= ph[-1][1] + 0.35: pro.karaoke(layer, ph, t, W / 2, H - 86, PAL, size=60); break
        out.alpha_composite(layer)
        fade = 1 - pr(t, DUR - 0.6, 0.6)
        rgb = out.convert("RGB")
        if fade < 1: rgb = Image.eval(rgb, lambda v: int(v * fade))
        if TEST: rgb.save(f"{E}/previa/t{t:05.1f}.jpg", quality=88); continue
        wr.stdin.write(rgb.tobytes())
    if TEST: return
    wr.stdin.close(); wr.wait(); rd.kill()


if __name__ == "__main__":
    main()
