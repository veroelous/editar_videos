#!/usr/bin/env python3
"""Cortes verticais (9:16) da Ester COM MOTION: mesmo layout do build.py (véu translúcido, título fixo, legenda embaixo)
mas com zoom/punch, palavras gigantes POR TRÁS dela e cartões de palavra-chave dentro do quadro do vídeo.

Uso:
  python3 -I motion_shorts.py --src bruto.mp4 --work work/ --cuts cortes.json --out out/ --rvm rvm.onnx [--preview] [--only 01 02]
Ver motion_longo.py para a mecânica (recorte de pessoa com RobustVideoMatting, sprites, easing).
Zoom limitado a 1,12x e centro sempre dentro do quadro (não corta braço/mão no limite do bruto).
"""
import argparse, json, os, re, subprocess, sys
from multiprocessing import Pool
import numpy as np
import cv2
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
import motion_longo as M

FPS = 30


def load_words(work, cfg):
    wd = json.load(open(os.path.join(work, "transcript.json")))["words"]
    for fx in cfg.get("fix_t", []):
        i = min(range(len(wd)), key=lambda k: abs(wd[k]["s"] - fx["t"]))
        if abs(wd[i]["s"] - fx["t"]) < 0.12:
            wd[i]["w"] = fx["w"] if fx["w"] else "__drop__"
    return wd


def render_cut(job):
    cut, cfg, a = job["cut"], job["cfg"], job["args"]
    B.SRC_W, B.SRC_H = 1920, 1080
    cid = cut["id"]
    W, H = (720, 1280) if a["preview"] else (1080, 1920)
    k = W / 1080
    inset = round(B.INSET_1080 * k)
    fgw = W - 2 * inset
    fgh = round(fgw * 1080 / 972 / 2) * 2
    fgy = round(cfg.get("fg_y", B.FG_Y_1080) * k / 2) * 2
    rad = round(B.RAD_1080 * k)
    sp = cfg["speed"]
    tmp = os.path.join(a["out"], "_tmp_motion", cid); os.makedirs(tmp, exist_ok=True)
    words = load_words(a["work"], cfg)
    cfg = dict(cfg); cfg["drop_words"] = list(cfg["drop_words"]) + ["__drop__"]
    audio = B.Audio(os.path.join(a["work"], "audio16k.wav"))
    segs = B.resolve(cut, words, audio, cfg)
    f0 = 0
    for s in segs:
        s["n"] = max(2, int(round((s["end"] - s["start"]) / sp * FPS)))
        s["f0"] = f0
        s["end"] = s["start"] + s["n"] * sp / FPS
        f0 += s["n"]
    total_f = f0

    def s2o(t):
        for s in segs:
            if s["start"] - 0.3 <= t <= s["end"] + 0.05:
                return s["f0"] + max(0.0, (t - s["start"]) / sp * FPS)
        nxt = [s for s in segs if s["start"] > t]
        return float(nxt[0]["f0"]) if nxt else float(total_f)

    def snap(e):
        if not e.get("w"):
            return e["t"]
        key = re.sub(r"[^\wÀ-ÿ]", "", e["w"]).lower()
        c = [x for x in words if abs(x["s"] - e["t"]) <= 2.0 and re.sub(r"[^\wÀ-ÿ]", "", x["w"]).lower() == key]
        return min(c, key=lambda x: abs(x["s"] - e["t"]))["s"] if c else e["t"]

    ev = []
    for i, e in enumerate(cut.get("behind", [])):
        t = snap(e); fa = s2o(t - 0.1)
        ev.append(dict(kind="behind", f0=fa, f1=fa + e.get("dur", 2.2) * FPS, text=e["text"], dir=1 if i % 2 == 0 else -1))
    for e in cut.get("pops", []):
        t = snap(e); fa = s2o(t - 0.05)
        ev.append(dict(kind="pop", f0=fa, f1=fa + e.get("dur", 1.5) * FPS, text=e["text"]))
    punch = [e["f0"] for e in ev]
    beats, lastb = [], 0
    for sg in segs:
        lastb = sg["f0"]
        for (t, ws, we) in sg["words"]:
            fo = sg["f0"] + (we - sg["start"]) / sp * FPS
            if re.search(r"[.?!]$", t) and fo - lastb >= 5.0 * FPS and sg["f0"] + sg["n"] - fo > 0.9 * FPS:
                beats.append(int(fo) + 3); lastb = fo
    # ---- palavras na linha do tempo de saída
    out_words = []
    for s in segs:
        for (t, ws, we) in s["words"]:
            out_words.append((t, (s["f0"] + (ws - s["start"]) / sp * FPS) / FPS, (s["f0"] + (we - s["start"]) / sp * FPS) / FPS))
    total = total_f / FPS
    # ---- legenda/topo (reaproveita build.make_ass) e efeitos sonoros
    th = B.THEMES[cut.get("tema", "A")]
    ass = os.path.join(tmp, "legendas.ass")
    sfx = B.make_ass(ass, out_words, total, cut["headline"], cut.get("cta"), cut.get("tema", "A"), cfg.get("cap_marginv", 250))
    for e in ev:
        sfx.append((e["f0"] / FPS - (0.05 if e["kind"] == "behind" else 0.0), "whoosh" if e["kind"] == "behind" else "pop"))
    # ---- áudio
    lines, labs = [], []
    for i, s in enumerate(segs):
        d_in = s["n"] * sp / FPS
        lines.append(f"[0:a]atrim=start={s['start']:.4f}:end={s['start'] + d_in:.4f},asetpts=PTS-STARTPTS,atempo={sp},"
                     f"afade=t=in:st=0:d=0.02,afade=t=out:st={max(s['n'] / FPS - 0.02, 0):.4f}:d=0.02[a{i}]")
        labs.append(f"[a{i}]")
    lines.append("".join(labs) + f"concat=n={len(segs)}:v=0:a=1,highpass=f=80[o]")
    gs = os.path.join(tmp, "ag.txt"); open(gs, "w").write(";\n".join(lines))
    voz = os.path.join(tmp, "voz.wav")
    B.sh(["ffmpeg", "-v", "error", "-y", "-i", a["src"], "-filter_complex_script", gs, "-map", "[o]", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", voz])
    comp = "acompressor=threshold=-20dB:ratio=2.5:attack=15:release=200:makeup=1.5"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", voz, "-af", f"{comp},volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    mv = re.search(r"max_volume:\s*(-?[\d.]+) dB", r.stderr); vp = float(mv.group(1)) if mv else -3.0
    sfxw, mix = os.path.join(tmp, "sfx.wav"), os.path.join(tmp, "mix.wav")
    B.build_sfx_track(sfx, total, vp, sfxw)
    B.sh(["ffmpeg", "-v", "error", "-y", "-i", voz, "-i", sfxw, "-filter_complex",
          f"[0:a]{comp}[v];[1:a]aformat=sample_rates=48000:channel_layouts=stereo[s];[v][s]amix=inputs=2:duration=first:normalize=0[m]",
          "-map", "[m]", "-c:a", "pcm_s16le", "-ar", "48000", mix])
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", mix, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.84:level=0")
    afin = os.path.join(tmp, "audio_final.wav")
    B.sh(["ffmpeg", "-v", "error", "-y", "-i", mix, "-af", ln, "-c:a", "pcm_s16le", "-ar", "48000", afin])
    # ---- peças estáticas do layout
    mask = Image.new("L", (fgw * 4, fgh * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, fgw * 4 - 1, fgh * 4 - 1), rad * 4, fill=255)
    mask = (np.array(mask.resize((fgw, fgh), Image.LANCZOS), np.float32) / 255)[..., None]
    shd = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shd).rounded_rectangle((inset, fgy + round(10 * k), inset + fgw, fgy + round(10 * k) + fgh), rad, fill=255)
    shd = (cv2.GaussianBlur(np.array(shd, np.float32) / 255, (0, 0), 9 * k) * 0.30)[..., None]
    veil = np.array([int(th["veil"][4:6], 16), int(th["veil"][2:4], 16), int(th["veil"][0:2], 16)], np.float32)
    va = th["alpha"]
    # ---- sprites (espaço do quadro fgw x fgh)
    spr = {}
    for i, e in enumerate(ev):
        if e["kind"] == "behind":
            size = 0.26 * fgh; txt = e["text"].upper(); f = M.font(True, size)
            while f.getbbox(txt)[2] - f.getbbox(txt)[0] > 0.76 * fgw and size > 30:
                size *= 0.94; f = M.font(True, size)
            spr[i] = M.to_bgra(M.text_sprite(txt, size, M.CLA if cut.get("tema", "A") == "A" else M.CLA, True, pad=4))
        else:
            txt = e["text"].upper(); size = 0.055 * fgh
            while True:
                im = M.pill_sprite(txt, size, M.TER, M.CRE)
                if im.size[0] <= 0.92 * fgw or size < 14:
                    break
                size *= 0.93
            spr[i] = M.to_bgra(im)
    matte = M.Matte(a["rvm"], 480 if a["preview"] else 720) if any(e["kind"] == "behind" for e in ev) else None
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    final = os.path.join(a["out"], f"{cid} - {cut['slug']}{' (previa 720p)' if a['preview'] else ''}.mp4")
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", afin, "-vf", f"ass={ass}:fontsdir={B.FONTS_DIR}", "-map", "0:v:0", "-map", "1:a:0",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "21" if a["preview"] else "17", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", "-shortest", final], stdin=subprocess.PIPE)
    piv = None
    for j, sg in enumerate(segs):
        fx = B.face_x(a["src"], sg["start"], sg["end"]) or cfg.get("fx_default", 800)
        x0 = int(min(max(fx - 486, 0), 1920 - 972))
        d_in = sg["n"] * sp / FPS
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{sg['start']:.3f}", "-t", f"{d_in + 0.2:.3f}", "-i", a["src"], "-vf",
               f"crop=972:1080:{x0}:0,scale={fgw}:{fgh}:flags=bicubic,setpts=PTS/{sp},fps={FPS}", "-frames:v", str(sg["n"]),
               "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=fgw * fgh * 3 * 4)
        if matte:
            matte.reset()
        piv = None
        last = None
        for kf in range(sg["n"]):
            raw = p.stdout.read(fgw * fgh * 3)
            if len(raw) < fgw * fgh * 3:
                fr = last if last is not None else np.zeros((fgh, fgw, 3), np.uint8)
            else:
                fr = np.frombuffer(raw, np.uint8).reshape(fgh, fgw, 3).copy()
            last = fr
            T = sg["f0"] + kf
            if kf % 10 == 0 or piv is None:
                g = cv2.cvtColor(cv2.resize(fr, (320, int(320 * fgh / fgw))), cv2.COLOR_BGR2GRAY)
                ff = cas.detectMultiScale(g, 1.1, 5, minSize=(24, 24))
                if len(ff):
                    x, y, w_, h_ = max(ff, key=lambda r: r[2] * r[3])
                    tg = np.array([(x + w_ / 2) / 320 * fgw, (y + h_ / 2) / g.shape[0] * fgh])
                    piv = tg if piv is None else piv * 0.6 + tg * 0.4
                elif piv is None:
                    piv = np.array([0.5 * fgw, 0.35 * fgh])
            nb = sum(1 for b in beats if sg["f0"] < b <= T)
            z = (1.0, 1.06, 1.03)[(j + nb) % 3] + 0.025 * kf / max(sg["n"] - 1, 1)
            for pf in punch:
                d = (T - pf) / FPS
                if 0 <= d < 2.0:
                    z += 0.06 * (M.ease_back(d / 0.22) if d < 0.22 else (1 - (d - 0.22) / 1.78))
            z = min(z, 1.12)
            if any(e_["kind"] == "behind" and e_["f0"] - 4 <= T < e_["f1"] for e_ in ev):
                z = min(z, 1.08)
            cx = 0.5 * fgw + 0.6 * (piv[0] - 0.5 * fgw)
            cy = 0.5 * fgh + 0.45 * (piv[1] + 0.10 * fgh - 0.5 * fgh)
            world = fr
            act = [i for i, e in enumerate(ev) if e["kind"] == "behind" and e["f0"] - 4 <= T < e["f1"]]
            if act and matte:
                i = act[0]; e = ev[i]
                al = matte.alpha(fr)
                if T >= e["f0"]:
                    d = (T - e["f0"]) / FPS; dur = (e["f1"] - e["f0"]) / FPS
                    fin_ = M.ease_out(d / 0.35); fout = 1 - M.ease_in((d - (dur - 0.3)) / 0.3); env = min(fin_, fout)
                    sp2 = M.scaled(spr[i], 0.88 + 0.12 * fin_)
                    amp = min(0.26 * fgw, max(0.0, (fgw - spr[i].shape[1]) / 2 - 0.03 * fgw))
                    xc = piv[0] + e["dir"] * (-amp + 2 * amp * M.ease_io(d / dur))
                    xc = min(max(xc, sp2.shape[1] / 2 + 0.02 * fgw), fgw - sp2.shape[1] / 2 - 0.02 * fgw)
                    sph = sp2.shape[0]
                    yc = max(piv[1] - 0.21 * fgh + 0.30 * sph - sph / 2, sph / 2 + 0.10 * fgh)
                    layer = (fr.astype(np.float32) * (1 - 0.20 * env)).astype(np.uint8)
                    M.blit(layer, sp2, xc - sp2.shape[1] / 2, yc - sp2.shape[0] / 2, alpha=min(1.0, env * 1.05))
                    world = (fr.astype(np.float32) * al + layer.astype(np.float32) * (1 - al)).astype(np.uint8)
            if z > 1.001:
                tx = min(0.0, max(0.5 * fgw - z * cx, fgw - z * fgw)); ty = min(0.0, max(0.5 * fgh - z * cy, fgh - z * fgh))
                img = cv2.warpAffine(world, np.float32([[z, 0, tx], [0, z, ty]]), (fgw, fgh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            else:
                img = world
            for i, e in enumerate(ev):
                if e["kind"] != "pop" or not (e["f0"] <= T < e["f1"]):
                    continue
                d = (T - e["f0"]) / FPS; dur = (e["f1"] - e["f0"]) / FPS
                s_in = 0.55 + 0.45 * M.ease_back(d / 0.30); s_out = 1 - 0.15 * M.ease_in((d - (dur - 0.2)) / 0.2)
                al_ = min(M.ease_out(d / 0.12), 1 - M.ease_in((d - (dur - 0.2)) / 0.2))
                sp2 = M.scaled(spr[i], s_in * s_out)
                x = (fgw - sp2.shape[1]) / 2
                M.blit(img, sp2, x, 0.035 * fgh, al_)
            # ---- canvas 9:16: fundo desfocado + véu + sombra + vídeo arredondado
            cw = int(fgh * 9 / 16)
            xs = (fgw - cw) // 2
            small = cv2.resize(world[:, xs:xs + cw], (54, 96), interpolation=cv2.INTER_AREA)
            bg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.2), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
            canvas = bg * (1 - va) + veil * va
            canvas = canvas * (1 - shd)
            roi = canvas[fgy:fgy + fgh, inset:inset + fgw]
            canvas[fgy:fgy + fgh, inset:inset + fgw] = img.astype(np.float32) * mask + roi * (1 - mask)
            wr.stdin.write(np.clip(canvas, 0, 255).astype(np.uint8).tobytes())
        p.stdout.close(); p.wait()
    wr.stdin.close(); wr.wait()
    return dict(id=cid, file=final, duracao_s=round(total, 2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True); ap.add_argument("--work", required=True)
    ap.add_argument("--cuts", required=True); ap.add_argument("--out", required=True); ap.add_argument("--rvm", required=True)
    ap.add_argument("--preview", action="store_true"); ap.add_argument("--only", nargs="*"); ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    cfg = json.load(open(a.cuts))
    os.makedirs(a.out, exist_ok=True)
    args = dict(src=a.src, work=a.work, out=a.out, rvm=a.rvm, preview=a.preview)
    jobs = []
    for idx, c in enumerate(cfg["cortes"]):
        c.setdefault("tema", "AB"[idx % 2])
        if a.only and c["id"] not in a.only:
            continue
        jobs.append(dict(cut=c, cfg={k: v for k, v in cfg.items() if k != "cortes"}, args=args))
    with Pool(min(a.workers, len(jobs))) as p:
        res = {}
        for r in p.imap_unordered(render_cut, jobs):
            print("pronto", r, flush=True); res[r["id"]] = r
    json.dump(res, open(os.path.join(a.out, "resultado.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
