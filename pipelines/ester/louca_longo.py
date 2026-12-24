#!/usr/bin/env python3
"""Longo SEM FALA da Ester (demonstração: lavar louça com uma mão só). 16:9.

Estrutura: cold open (melhores gestos, 1x) → cartão de título com a mãozinha → capítulos. Em cada capítulo o bruto passa
ACELERADO (3x, selo "ACELERADO 3x") e os gestos que mostram a técnica ficam em TEMPO REAL (selo "TEMPO REAL", som original).
Enquadramento fechado nas mãos (a câmera do bruto corta o topo da cabeça; aqui não se reconstrói nada, só reenquadra).
Textos na tela: só nome do capítulo, selos de velocidade, pílulas de convite e a assinatura da marca. Nenhuma dica inventada.
Música StockWaves por baixo, som original (água/louça) normalizado nos trechos em tempo real. Fecha com a mãozinha + INSCREVA-SE.

Uso: python3 -I louca_longo.py --src raw.mp4 --music musica.m4a --out saida.mp4 --tmp tmp [--preview] [--jobs 4]
     --plan-only | --stills "t1,t2" (tempos do bruto, quadros de teste)
"""
import argparse, json, math, os, subprocess, sys, tempfile
from multiprocessing import Pool
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "efeitos"))
import build_berinjela as BB
from build_berinjela import crop_to, load_audio, sfx, src_iter, SR
from motion_longo import (FPS, TER, CRE, CAF, BEG, CLA, ease_out, ease_in, ease_io, ease_back, font, pill_sprite, banner_sprite,
                          to_bgra, blit, scaled, TitleCard, ASSETS)

FAST = 3.0
CTA_COMENT_AT = 0.86   # fração do vídeo para a pílula de comentário

# (título, início, fim, [(início, duração) dos gestos em tempo real]) — tempos do bruto, em segundos
CHAPTERS = [
    ("Copos e canecas", 0, 180, [(6, 11), (150, 10)]),
    ("Pratos", 180, 250, [(222, 12)]),
    ("Esponja e detergente", 250, 330, [(276, 12)]),
    ("Potes e marmitas", 330, 480, [(384, 11), (462, 11)]),
    ("Enxágue e escorredor", 480, 660, [(528, 11), (582, 11)]),
    ("Pano e pia limpa", 660, 889, [(738, 11), (792, 11)]),
]
OPEN_CLIPS = [(8, 3.0), (153, 3.0), (225, 3.0), (279, 3.0), (465, 3.0)]   # cold open, 1x
TITLE = dict(title="Como eu lavo louça com uma mão só", kicker="ESTER NUNES · SIMPLES ASSIM", hi=["mão", "só"], dur=4.2)
ENDCARD = dict(title="Uma mão. Muitas possibilidades.", kicker="ESTER NUNES · SIMPLES ASSIM", hi=["possibilidades"], dur=6.5)
FRAME = dict(z=1.0, fx=0.50, fy=0.0)   # quadro inteiro como gravado (âncora no topo: nunca corta a cabeça além do que o bruto já corta)


def build_plan():
    segs = []
    for (s, d) in OPEN_CLIPS:
        segs.append(dict(kind="clip", s=s, src_d=d, speed=1.0, n=int(round(d * FPS)), tag=None, open=True))
    segs.append(dict(kind="card", cfg=TITLE, n=int(TITLE["dur"] * FPS)))
    nch = len(CHAPTERS)
    for ci, (title, a, b, hls) in enumerate(CHAPTERS):
        cur = a; first = True
        parts = []
        for (hs, hd) in sorted(hls):
            if hs - cur >= 4:
                parts.append((cur, hs, FAST))
            parts.append((hs, hs + hd, 1.0)); cur = hs + hd
        if b - cur >= 4: parts.append((cur, b, FAST))
        for (s, e, sp) in parts:
            segs.append(dict(kind="clip", s=s, src_d=e - s, speed=sp, n=max(4, int(round((e - s) / sp * FPS))), tag="fast" if sp > 1 else "real",
                             banner=(ci + 1, nch, title) if first else None, chapter=ci))
            first = False
    segs.append(dict(kind="end", cfg=ENDCARD, n=int(ENDCARD["dur"] * FPS)))
    o = 0
    for i, sg in enumerate(segs):
        sg["i"] = i; sg["out0"] = o; o += sg["n"]
    return segs


def total_frames(segs): return sum(s["n"] for s in segs)


# ------------------------------------------------------------------ composição
def mao_chip(H):
    from PIL import Image as I, ImageDraw as D
    d = int(0.092 * H); ss = 3
    im = I.new("RGBA", (d * ss, d * ss), (0, 0, 0, 0)); dr = D.Draw(im)
    dr.ellipse((2, 2, d * ss - 3, d * ss - 3), fill=(0xFB, 0xF5, 0xEC, 250), outline=TER + (255,), width=max(3, d * ss // 26))
    hand = I.open(os.path.join(ASSETS, "marca", "mao.png")).convert("RGBA"); hand = hand.crop(hand.getbbox())
    hh = int(d * ss * 0.58); hw = int(hand.width * hh / hand.height); hand = hand.resize((hw, hh), I.LANCZOS)
    im.alpha_composite(hand, ((d * ss - hw) // 2, (d * ss - hh) // 2))
    return to_bgra(im.resize((d, d), I.LANCZOS))


def sprites(W, H, cache={}):
    key = (W, H)
    if key not in cache:
        cache[key] = dict(
            fast=to_bgra(pill_sprite(f"ACELERADO {int(FAST)}x", 0.030 * H, CAF, CRE)),
            real=to_bgra(pill_sprite("TEMPO REAL", 0.030 * H, TER, CRE)),
            chip=mao_chip(H),
            com=to_bgra(pill_sprite("Deixe seu comentário", 0.040 * H, TER, CRE)),
            sub=to_bgra(pill_sprite("INSCREVA-SE NO CANAL", 0.042 * H, TER, CRE)))
    return cache[key]


def compose_clip(fr, sg, tl, ctx):
    W, H = ctx["W"], ctx["H"]; k = H / 1080.0; sp = sprites(W, H)
    d = sg["n"] / FPS
    punch = 1 + 0.05 * (1 - ease_out(tl / 0.35)) if sg.get("tag") else 1.0
    z = (FRAME["z"] + (0.06 if sg.get("tag") == "real" else 0.0) * (tl / max(d, 0.1)) + (0.0 if sg.get("tag") == "real" else 0.03 * math.sin(tl * 0.5))) * punch
    img = crop_to(fr, W, H, z, FRAME["fx"], FRAME["fy"])
    # selo de velocidade
    if sg.get("tag"):
        a = ease_out(tl / 0.3) * (1 - ease_in((tl - (d - 0.25)) / 0.25))
        s_ = sp[sg["tag"]]; blit(img, s_, W - s_.shape[1] - 0.025 * W, H - s_.shape[0] - 0.035 * H, a)
    # mãozinha da marca
    c = sp["chip"]; blit(img, c, 0.028 * W, H - c.shape[0] - 0.045 * H, 0.95)
    # banner do capítulo
    if sg.get("banner") and tl < 2.9:
        n, of, title = sg["banner"]
        bs = to_bgra(banner_sprite(f"PARTE {n} DE {of}", title.upper(), 0.050 * H))
        e = ease_out(tl / 0.45) * (1 - ease_in((tl - 2.4) / 0.5))
        blit(img, bs, -bs.shape[1] * (1 - ease_out(tl / 0.45)) + 0.0 * W + (0.03 * W) * ease_out(tl / 0.45), 0.065 * H, min(1.0, e * 1.4))
    # pílula de comentário
    cm = ctx.get("com_at")
    if cm is not None and sg["out0"] / FPS + tl >= cm and sg["out0"] / FPS + tl < cm + 4.5:
        t0 = sg["out0"] / FPS + tl - cm
        e = ease_back(t0 / 0.5) * (1 - ease_in((t0 - 3.9) / 0.6)); s_ = sp["com"]
        sc_ = scaled(s_, max(e, 0.05)); blit(img, sc_, W / 2 - sc_.shape[1] / 2, 0.82 * H, min(1, e * 1.5))
    # dip creme nas pontas dos capítulos/cartões
    for edge, dd in (("dip_in", tl), ("dip_out", d - tl)):
        if sg.get(edge) and dd < 0.25:
            a = 1 - dd / 0.25; img = (img.astype(np.float32) * (1 - a) + np.array(CRE[::-1], np.float32) * a).astype(np.uint8)
    return img


def compose_end(card, kf, ctx):
    W, H = ctx["W"], ctx["H"]; sp = sprites(W, H)
    img = card.frame(kf)
    t = kf / FPS
    if t > 2.2:
        e = ease_back((t - 2.2) / 0.5); s_ = sp["sub"]; s2 = scaled(s_, max(e, 0.05))
        blit(img, s2, W / 2 - s2.shape[1] / 2, 0.80 * H - 0.0 * H, min(1, e * 1.5))
    return img


# ------------------------------------------------------------------ render
def render_seg(job):
    sg, a = job["sg"], job["args"]
    W, H = (1280, 720) if a["preview"] else (1920, 1080)
    ctx = dict(W=W, H=H, com_at=a.get("com_at"))
    path = os.path.join(a["tmp"], f"s{sg['i']:03d}.mp4")
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23" if a["preview"] else "19", "-maxrate", "7000k" if a["preview"] else "11000k", "-bufsize", "14000k", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    if sg["kind"] == "clip":
        for i, fr in enumerate(src_iter(a["src"], sg["s"], sg["src_d"] + 0.1, sg["speed"], (1920, 1080), sg["n"])):
            enc.stdin.write(compose_clip(fr, sg, i / FPS, ctx).tobytes())
    else:
        card = TitleCard(sg["cfg"], W, H)
        for i in range(sg["n"]):
            img = compose_end(card, i, ctx) if sg["kind"] == "end" else card.frame(i)
            if i < 6 and sg["kind"] == "card":
                pass
            enc.stdin.write(img.tobytes())
    enc.stdin.close(); enc.wait()
    return path


# ------------------------------------------------------------------ áudio
RAWAF = "highpass=f=90,lowpass=f=9000,afftdn=nr=6:nf=-50,dynaudnorm=f=250:g=25:p=0.75:m=40:s=8"


def build_audio(segs, a, tmp):
    total = total_frames(segs); N = int(total / FPS * SR) + SR
    raw = np.zeros((N, 2), np.float32); fx = np.zeros((N, 2), np.float32); env = np.zeros(N, np.float32)
    wh, po, di = sfx("whoosh"), sfx("pop"), sfx("ding")

    def put_(buf, x, at, g=1.0):
        i = int(at * SR); j = min(i + len(x), len(buf))
        if i < 0 or j <= i: return
        buf[i:j] += x[:j - i] * g
    for sg in segs:
        t0 = sg["out0"] / FPS; dur = sg["n"] / FPS
        i, j = int(t0 * SR), min(int((t0 + dur) * SR), N)
        if sg["kind"] == "clip":
            sp = sg["speed"]
            af = RAWAF + ("" if sp == 1.0 else ",atempo=2.0,atempo=1.5" if sp == 3.0 else f",atempo={sp}")
            x = load_audio(a["src"], sg["s"], sg["src_d"] + 0.1, af)[: int(dur * SR)]
            e = int(0.02 * SR)
            if len(x) > 2 * e: x[:e] *= np.linspace(0, 1, e)[:, None]; x[-e:] *= np.linspace(1, 0, e)[:, None]
            g = 1.0 if sp == 1.0 else 0.32
            put_(raw, x, t0, g)
            env[i:j] = 0.35 if sp == 1.0 else 0.85
            if sg.get("open"): env[i:j] = 0.5
            put_(fx, wh, t0 - 0.05, 0.22 if sp == 1.0 else 0.28)
            if sg.get("banner"): put_(fx, po, t0 + 0.35, 0.22)
        elif sg["kind"] == "card":
            env[i:j] = 0.7; put_(fx, wh, t0 - 0.05, 0.30); put_(fx, di, t0 + 1.45, 0.38)
        else:
            env[i:j] = 1.0; put_(fx, wh, t0 - 0.05, 0.28); put_(fx, di, t0 + 2.3, 0.35)
    cm = a.get("com_at")
    if cm: put_(fx, po, cm + 0.1, 0.30)
    m = load_audio(a["music"], 0, 400)
    m *= 10 ** (-20 / 20) / max(float(np.sqrt((m ** 2).mean())), 1e-6)
    xf = int(2.5 * SR); bed = m.copy()
    while len(bed) < N + SR:
        ramp = np.linspace(0, 1, xf)[:, None]
        bed = np.concatenate([bed[:-xf], bed[-xf:] * (1 - ramp) + m[:xf] * ramp, m[xf:]])
    bed = bed[:N]
    ker = np.ones(int(0.6 * SR)) / int(0.6 * SR)
    envs = np.convolve(env, ker, mode="same").astype(np.float32)
    end_t = total / FPS; fo = np.clip((end_t - np.arange(N) / SR) / 2.5, 0, 1).astype(np.float32)
    mus = bed * (envs * fo * 0.30)[:, None]
    mix = (raw * 0.9 + fx + mus)[: int(total / FPS * SR)]
    rawf = os.path.join(tmp, "mix.f32"); mix.astype(np.float32).tofile(rawf)
    wav = os.path.join(tmp, "mix.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", rawf, wav], check=True)
    lufs = a.get("lufs", -16)
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", wav, "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,alimiter=limit=0.84:level=0")
    fin = os.path.join(tmp, "final.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-af", ln, "-ar", "48000", fin], check=True)
    return fin


def fmt(t): return f"{int(t // 60)}:{int(t % 60):02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True); ap.add_argument("--music", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--tmp"); ap.add_argument("--preview", action="store_true"); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--plan-only", action="store_true"); ap.add_argument("--stills"); ap.add_argument("--remux", action="store_true")
    a = ap.parse_args()
    segs = build_plan()
    tot = total_frames(segs) / FPS
    # dips nas pontas dos capítulos
    for i, s in enumerate(segs):
        if s["kind"] == "clip" and s.get("banner"):
            s["dip_in"] = True
            if i > 0 and segs[i - 1]["kind"] == "clip": segs[i - 1]["dip_out"] = True
        if s["kind"] == "end" and segs[i - 1]["kind"] == "clip": segs[i - 1]["dip_out"] = True
    com_at = tot * CTA_COMENT_AT
    for s in segs:
        if s["kind"] == "clip" and s["out0"] / FPS <= com_at < (s["out0"] + s["n"]) / FPS: pass
    ch = [(fmt(s["out0"] / FPS), s["banner"][2]) for s in segs if s["kind"] == "clip" and s.get("banner")]
    print(f"{len(segs)} segmentos, total {tot:.1f}s ({fmt(tot)})"); print("capítulos:", ch)
    if a.plan_only: return
    tmp = a.tmp or tempfile.mkdtemp(prefix="louca_"); os.makedirs(tmp, exist_ok=True)
    args = dict(src=a.src, tmp=tmp, preview=a.preview, music=a.music, com_at=com_at, lufs=-16)
    W, H = (1280, 720) if a.preview else (1920, 1080)
    if a.stills:
        ctx = dict(W=W, H=H, com_at=None)
        for t in [float(x) for x in a.stills.split(",")]:
            fr = next(src_iter(a.src, t, 1.0, 1.0, (1920, 1080), 1))
            sg = dict(kind="clip", s=t, n=int(10 * FPS), tag="real", banner=(1, 6, "Copos e canecas"), out0=0, speed=1.0)
            cv2.imwrite(os.path.join(tmp, f"still_{t:g}.png"), compose_clip(fr, sg, 1.2, ctx))
        return
    vid = os.path.join(tmp, "video.mp4")
    if not a.remux:
        with Pool(a.jobs) as pool:
            paths = pool.map(render_seg, [dict(sg=s, args=args) for s in segs], chunksize=1)
        lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in paths))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    aud = build_audio(segs, args, tmp)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", "-movflags", "+faststart", a.out], check=True)
    json.dump(dict(chapters=ch, total_s=tot), open(a.out + ".plano.json", "w"), ensure_ascii=False)
    print("OK", a.out)


CTA_COMENT_AT = 0.86

if __name__ == "__main__":
    main()
