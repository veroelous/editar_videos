#!/usr/bin/env python3
"""Pipeline Ester Nunes | Simples Assim — cortes verticais 9:16.

Fluxo (SKILL video-use + Manual Mestre da Ester):
  transcrição (transcribe.py) -> trechos em fronteira de palavra -> extração por segmento
  (recorte vertical + fundo discreto + velocidade) -> concat sem reencode -> legendas/headline
  (ASS, aplicadas por ÚLTIMO) -> áudio tratado e loudnorm (-14 LUFS) -> MP4.

Uso:
  python3 -I build.py --src bruto.mp4 --work <pasta com audio16k.wav e transcript.json> \
      --cuts cortes.json --out <pasta saida> [--preview] [--only 01 03]
--preview = 720x1280 (rápido). Sem --preview = 1080x1920 (final; só após aprovação).
"""
import argparse, json, math, os, re, subprocess, sys, wave
import numpy as np

PAL = dict(TERRACOTA="B96E50", CREME="F5EBDD", BEGE="D6B99B", OLIVA="737B4C", CAFE="57392F", BRANCO="FFFFFF")
DESTAQUE_CLARO = "E8A383"      # terracota clareada p/ destaque sobre fundo escuro (contraste ~5:1)
SRC_W, SRC_H = 1920, 1080
INSET_1080, FG_Y_1080, RAD_1080 = 33, 353, 30   # margem lateral, topo e raio dos cantos do vídeo (canvas 1080x1920)
FONTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fontes')
CROP_W = 972                   # largura útil recortada do bruto (altura 1080)


def bgr(hex_):                 # ASS usa BGR
    return f"&H00{hex_[4:6]}{hex_[2:4]}{hex_[0:2]}&"


def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.stderr.write(r.stderr[-3000:]); raise SystemExit(f"falhou: {' '.join(cmd[:4])}")
    return r


# ---------------------------------------------------------------- áudio / palavras
class Audio:
    def __init__(self, wav):
        w = wave.open(wav)
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        n = len(x) // 160
        fr = x[: n * 160].reshape(n, 160)
        self.env = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-6)   # dB a cada 10 ms

    def db(self, t):
        return float(self.env[min(max(int(t * 100), 0), len(self.env) - 1)])

    def valley(self, t0, t1, prefer):
        i0, i1 = max(int(t0 * 100), 0), max(int(t1 * 100), 1)
        seg = self.env[i0:i1 + 1]
        if len(seg) == 0:
            return t0
        m = seg.min()
        idx = np.where(seg <= m + 3)[0]
        k = idx[-1] if prefer == "late" else idx[0]
        return (i0 + int(k)) / 100


def resolve(cut, words, audio, cfg):
    drop_global = set(cfg["drop_words"])
    segs = []
    for r in cut["ranges"]:
        if r.get("nowords"):                       # trecho só de imagem (manuseio), sem palavras
            segs.append(dict(start=r["s"], end=r["e"], words=[], speed=r.get("speed"),
                             edge_db=(audio.db(r["s"]), audio.db(r["e"]))))
            continue
        fix_at = cut.get("fix_at", {})
        i0 = min(range(len(words)), key=lambda i: abs(words[i]["s"] - r["a"]))
        i1 = min(range(len(words)), key=lambda i: abs(words[i]["e"] - r["b"]))
        idx = []
        for i in range(i0, i1 + 1):
            w = words[i]
            if w["w"] in drop_global or any(abs(w["s"] - d) < 0.06 for d in r.get("drop", [])):
                continue
            if fix_at.get(f"{w['s']:.1f}") == "":
                continue
            idx.append(i)
        # divide em grupos nas pausas longas (a menos que "keep")
        groups, cur = [], []
        for i in idx:
            if cur and not r.get("keep") and words[i]["s"] - words[cur[-1]]["e"] > cfg["max_gap_s"]:
                groups.append(cur); cur = []
            cur.append(i)
        if cur:
            groups.append(cur)
        for gi, g in enumerate(groups):
            a, b = words[g[0]], words[g[-1]]
            prev_e = words[g[0] - 1]["e"] + 0.01 if g[0] > 0 else 0
            next_s = words[g[-1] + 1]["s"] - 0.01 if g[-1] + 1 < len(words) else 1e9
            if gi == 0 and "s" in r:
                st = r["s"]
            else:
                st = audio.valley(a["s"] - 0.13, a["s"] - 0.03, "late")
            en = audio.valley(b["e"] + 0.03, min(b["e"] + 0.16, next_s), "early")
            if "e" in r and gi == len(groups) - 1:
                en = r["e"]
            st = max(st, prev_e if not (gi == 0 and "s" in r) else st)
            en = min(en, next_s)
            ws = []
            for k, i in enumerate(g):
                t = words[i]["w"]
                t = fix_at.get(f"{words[i]['s']:.1f}", cfg["fix_words"].get(t, t))
                if t == "":
                    continue
                if k == 0 and r.get("prepend"):
                    t = r["prepend"] + " " + t.lower()
                ws.append((t, words[i]["s"], words[i]["e"]))
            segs.append(dict(start=st, end=en, words=ws, speed=r.get("speed"), edge_db=(audio.db(st), audio.db(en))))
    return segs


# ---------------------------------------------------------------- enquadramento (rosto)
def face_x(src, t0, t1):
    import cv2
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    cap = cv2.VideoCapture(src)
    xs = []
    t = t0
    while t < t1:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, fr = cap.read()
        if ok:
            sc = 0.5 if SRC_W >= 1400 else 1.0
            g = cv2.cvtColor(cv2.resize(fr, None, fx=sc, fy=sc), cv2.COLOR_BGR2GRAY)
            f = cas.detectMultiScale(g, 1.1, 6, minSize=(50, 50) if sc < 1 else (28, 28))
            if len(f):
                x, y, w, h = max(f, key=lambda r: r[2] * r[3])
                xs.append((x + w / 2) / sc)
        t += 0.5
    cap.release()
    return float(np.median(xs)) if xs else None


# ---------------------------------------------------------------- legendas / headline (ASS)
def ts(t):
    t = max(t, 0)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def build_blocks(words):
    blocks, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        txt = " ".join(x[0] for x in cur)
        end_sent = re.search(r"[.?!]$", w[0]) is not None
        gap = (words[i + 1][1] - w[2]) if i + 1 < len(words) else 9
        if len(cur) >= 5 or len(txt) >= 30 or end_sent or gap > 0.45:
            blocks.append(cur); cur = []
    if cur:
        blocks.append(cur)
    return blocks


def two_lines(ws):
    txt = " ".join(ws)
    if len(txt) <= 18 or len(ws) < 2:
        return ws, None
    best = min(range(1, len(ws)), key=lambda k: abs(len(" ".join(ws[:k])) - len(" ".join(ws[k:]))))
    return ws[:best], ws[best:]


FONT_REG, FONT_BOLD, FONT_CAP = "Archivo EsterReg", "Archivo EsterBold", "SourceSerif4 EsterLeg"


def plain(txt):
    return txt.replace("*", "")


def rich(txt, pop=True):
    """Converte 'texto *destaque* texto' em tags ASS: palavras marcadas em Archivo Bold (com um 'pulinho')."""
    out, bold = [], False
    for i, seg in enumerate(txt.split("*")):
        if i:
            bold = not bold
        if not seg:
            continue
        if bold:
            tag = "{\\fn" + FONT_BOLD + (("\\t(220,380,\\fscx108\\fscy108)\\t(380,600,\\fscx100\\fscy100)") if pop else "") + "}"
        else:
            tag = "{\\fn" + FONT_REG + "}"
        out.append(tag + seg.replace("\n", "\\N"))
    return "".join(out)


THEMES = {
    # A = papel creme translúcido | B = café profundo (alternam de corte em corte: 01 A, 02 B, 03 A, ...)
    "A": dict(veil=PAL["CREME"], alpha=0.80, blur=26, title=PAL["CAFE"], label=PAL["TERRACOTA"],
              cap=PAL["CAFE"], cap_hi=PAL["TERRACOTA"], cap_outline=PAL["CREME"], cap_ow=4, title_ow=0),
    "B": dict(veil=PAL["CAFE"], alpha=0.72, blur=34, title=PAL["CREME"], label=PAL["BEGE"],
              cap=PAL["CREME"], cap_hi=DESTAQUE_CLARO, cap_outline=PAL["CAFE"], cap_ow=5, title_ow=0),
}


def make_ass(path, out_words, total, headline, cta, theme="A", cap_mv=250):
    """Topo FIXO (título o vídeo todo; na reta final troca por fade pela pergunta) + legenda embaixo.
    Retorna a lista de efeitos sonoros [(tempo_s, nome)]."""
    th = THEMES[theme]
    cap_main, cap_hi = bgr(th["cap"]), bgr(th["cap_hi"])
    outline = bgr(th["cap_outline"])
    ev, sfx = [], []
    blocks = build_blocks(out_words)
    for bi, blk in enumerate(blocks):
        nxt_start = blocks[bi + 1][0][1] if bi + 1 < len(blocks) else total
        for j, w in enumerate(blk):
            s = (blk[0][1] - 0.04) if j == 0 else w[1]
            e = blk[j + 1][1] if j + 1 < len(blk) else min(w[2] + 0.28, nxt_start - 0.01)
            e = max(e, s + 0.05)
            toks = [x[0] for x in blk]
            l1, l2 = two_lines(toks)
            parts = []
            for k, t in enumerate(toks):
                col = cap_hi if k == j else cap_main
                parts.append("{\\1c" + col + "}" + t)
            if l2 is not None:
                n1 = len(l1)
                text = " ".join(parts[:n1]) + "\\N" + " ".join(parts[n1:])
            else:
                text = " ".join(parts)
            # motion discreto: cada bloco de legenda entra com zoom curto + fade
            anim = "{\\fscx92\\fscy92\\fad(70,0)\\t(0,130,\\fscx100\\fscy100)}" if j == 0 else ""
            ev.append(f"Dialogue: 2,{ts(s)},{ts(e)},Cap,,0,0,0,,{anim}{text}")

    # ---- TOPO FIXO: rótulo + título (+ linha terracota); capa = 1º quadro já com o título completo
    TOP, ZONE_BOTTOM = 92, 340     # área útil do texto (px, canvas 1080x1920)
    cta_t0 = max(total - 3.0, 1.0) if cta else total

    def fit(lines):
        n = max(len(plain(l)) for l in lines)
        return int(min(76, (ZONE_BOTTOM - TOP - 22) / (len(lines) * 1.18), 900 / (0.68 * n)))

    def block(t0, t1, txt, fade_in, fade_out, slide=False):
        lines = txt.split("\n")
        fs = fit(lines)
        hb = int(len(lines) * fs * 1.18)
        cy = TOP + hb // 2
        move = (f"\\move(540,{cy + 26},540,{cy},0,260)" if slide else f"\\pos(540,{cy})")
        ev.append(f"Dialogue: 3,{ts(t0)},{ts(t1)},Head,,0,0,0,,{{\\an5\\fs{fs}{move}\\fad({fade_in},{fade_out})}}{rich(chr(10).join(lines), pop=slide)}")
        by = TOP + hb + 12
        ev.append(f"Dialogue: 3,{ts(t0)},{ts(t1)},Bar,,0,0,0,,{{\\an7\\pos(500,{by})\\p1\\fad({fade_in},{fade_out})}}m 0 0 l 80 0 80 5 0 5")

    # rótulo fixo
    ev.append(f"Dialogue: 3,{ts(0)},{ts(total)},Label,,0,0,0,,{{\\an8\\pos(540,34)\\fad(0,0)}}SIMPLES ASSIM")
    t_end = (cta_t0 - 0.05) if cta else total
    block(0, t_end, headline, 0, 250 if cta else 0)
    sfx.append((0.05, "whoosh"))
    if cta:
        raw = cta.split(" ")
        nl = max(1, math.ceil(len(plain(cta)) / 26))
        lines_, rest = [], raw[:]
        for i_ in range(nl, 0, -1):          # quebra em linhas de tamanho parecido
            target = len(plain(" ".join(rest))) / i_
            cur = []
            while rest and (not cur or len(plain(" ".join(cur + [rest[0]]))) <= target + 3 or i_ == 1):
                cur.append(rest.pop(0))
            lines_.append(" ".join(cur))
        block(cta_t0 + 0.02, total, "\n".join(lines_), 250, 0, slide=True)
        sfx.append((cta_t0, "ding"))
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{FONT_CAP},72,{cap_main},{cap_main},{outline},&H00000000&,0,0,0,0,100,100,0,0,1,{th['cap_ow']},0,2,90,90,{cap_mv},1
Style: Head,{FONT_REG},76,{bgr(th['title'])},{bgr(th['title'])},{bgr(th['title'])},&H00000000&,0,0,0,0,100,100,0,0,1,0,0,5,60,60,0,1
Style: Label,{FONT_REG},28,{bgr(th['label'])},{bgr(th['label'])},{bgr(th['label'])},&H00000000&,0,0,0,0,100,100,6,0,1,0,0,8,0,0,0,1
Style: Bar,{FONT_REG},40,{bgr(PAL['TERRACOTA'])},{bgr(PAL['TERRACOTA'])},{bgr(PAL['TERRACOTA'])},&H00000000&,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    open(path, "w", encoding="utf-8").write(hdr + "\n".join(ev) + "\n")
    return sfx


# ---------------------------------------------------------------- efeitos sonoros
SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "sfx")
SFX_OFFSET_DB = dict(whoosh=-12, pop=-11, ding=-15)    # pico do efeito em relação ao pico da voz


def build_sfx_track(events, total, voice_peak_db, out_wav):
    sr = 48000
    track = np.zeros(int((total + 1.5) * sr), dtype=np.float32)
    cache = {}
    for t, name in events:
        if name not in cache:
            w = wave.open(os.path.join(SFX_DIR, name + ".wav"))
            cache[name] = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        x = cache[name] * 10 ** ((voice_peak_db + SFX_OFFSET_DB[name]) / 20)
        i = int(max(t, 0) * sr)
        track[i:i + len(x)] += x[: len(track) - i]
    pcm = (np.clip(track, -1, 1) * 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


# ---------------------------------------------------------------- render
def render_cut(cut, cfg, args, words, audio):
    speed = cfg["speed"]
    W, H = (720, 1280) if args.preview else (1080, 1920)
    k = W / 1080
    inset = round(INSET_1080 * k)
    fgw = W - 2 * inset
    crop_w, crop_h, crop_y = cfg.get("crop_w", CROP_W), cfg.get("crop_h", SRC_H), cfg.get("crop_y", 0)
    bgw = int(SRC_H * 9 / 16) // 2 * 2
    fgh = round(fgw * crop_h / crop_w / 2) * 2
    fgy, rad = round(cfg.get("fg_y", FG_Y_1080) * k / 2) * 2, round(RAD_1080 * k)
    last_fx = cfg.get("fx_default", SRC_W * 0.5)
    th = THEMES[cut.get("tema", "A")]
    mask = os.path.join(args.out, "_tmp", f"mask_{fgw}x{fgh}.png")
    os.makedirs(os.path.dirname(mask), exist_ok=True)
    if not os.path.exists(mask):
        from PIL import Image, ImageDraw
        m = Image.new("L", (fgw * 4, fgh * 4), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, fgw * 4 - 1, fgh * 4 - 1), rad * 4, fill=255)
        m.resize((fgw, fgh), Image.LANCZOS).save(mask)
    cid = cut["id"]
    tmp = os.path.join(args.out, "_tmp", cid)
    os.makedirs(tmp, exist_ok=True)
    segs = resolve(cut, words, audio, cfg)
    lst, off, out_words, smap = [], 0.0, [], []
    for n, sg in enumerate(segs):
        dur_in = sg["end"] - sg["start"]
        sp = sg.get("speed") or speed
        dur_out = dur_in / sp
        f = os.path.join(tmp, f"seg{n:02d}.mp4")
        reuse = args.reuse and os.path.exists(f)
        fx = float('nan')
        if not reuse:
            fx = face_x(args.src, sg["start"], sg["end"])
            if fx is None:
                fx = last_fx
            last_fx = fx
            x0 = int(min(max(fx - crop_w / 2, 0), SRC_W - crop_w))
            x0b = int(min(max(fx - bgw / 2, 0), SRC_W - bgw))
            fc = (
                f"[0:v]split=2[v1][v2];"
                f"[v1]crop={crop_w}:{crop_h}:{x0}:{crop_y},scale={fgw}:{fgh}:flags=lanczos,eq=contrast=1.03:saturation=1.05,unsharp=5:5:0.25,format=yuva420p[fg0];"
                f"[1:v]format=gray[m];[fg0][m]alphamerge[fg];"
                f"[v2]crop={bgw}:{SRC_H}:{x0b}:0,scale={W}:{H}:flags=bicubic,gblur=sigma={th['blur'] * k:.1f},"
                f"drawbox=x=0:y=0:w=iw:h=ih:color=0x{th['veil']}@{th['alpha']}:t=fill,"
                f"drawbox=x={inset}:y={fgy + round(10 * k)}:w={fgw}:h={fgh}:color=0x201510@0.30:t=fill,gblur=sigma={9 * k:.1f}[bg];"
                f"[bg][fg]overlay={inset}:{fgy},setpts=PTS/{sp},fps=30,format=yuv420p[v];"
                f"[0:a]highpass=f=80,atempo={sp},afade=t=in:st=0:d=0.03,afade=t=out:st={dur_out - 0.03:.3f}:d=0.03[a]"
            )
            sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{sg['start']:.3f}", "-t", f"{dur_in:.3f}", "-i", args.src,
                "-loop", "1", "-framerate", "30", "-t", f"{dur_in:.3f}", "-i", mask,
                "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
                "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", f])
        lst.append(f"file '{f}'")
        smap.append((sg['start'], sg['end'], off))
        for (t, s, e) in sg["words"]:
            out_words.append((t, (s - sg["start"]) / sp + off, (e - sg["start"]) / sp + off))
        off += dur_out
        print(f"  [{cid}] seg {n + 1}/{len(segs)} {sg['start']:.2f}-{sg['end']:.2f} ({dur_out:.1f}s) rosto x={fx if fx == fx else -1:.0f} "
              f"bordas {sg['edge_db'][0]:.0f}/{sg['edge_db'][1]:.0f} dB", flush=True)
    total = off
    open(os.path.join(tmp, "list.txt"), "w").write("\n".join(lst))
    base = os.path.join(tmp, "base.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"), "-c", "copy", base])
    ass = os.path.join(tmp, "legendas.ass")
    def raw2out(t):
        for (a_, b_, o_) in smap:
            if a_ - 0.25 <= t <= b_:
                return o_ + max(t - a_, 0) / speed
        nxt = [x for x in smap if x[0] > t]
        return nxt[0][2] if nxt else None
    sfx = make_ass(ass, out_words, total, cut["headline"], cut.get("cta"), cut.get("tema", "A"), cfg.get("cap_marginv", 250))
    comp = "acompressor=threshold=-20dB:ratio=2.5:attack=15:release=200:makeup=1.5"
    # 1) pico da voz (já comprimida) -> volume dos efeitos sonoros relativo à voz
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", base, "-vn", "-af", f"{comp},volumedetect",
                        "-f", "null", "-"], capture_output=True, text=True)
    mv = re.search(r"max_volume:\s*(-?[\d.]+) dB", r.stderr)
    voice_peak = float(mv.group(1)) if mv else -3.0
    sfx_wav, mix_wav = os.path.join(tmp, "sfx.wav"), os.path.join(tmp, "mix.wav")
    if args.no_sfx:
        sfx = []
    build_sfx_track(sfx, total, voice_peak, sfx_wav)
    # 2) voz tratada + efeitos -> mix (antes do loudnorm, p/ a medição já incluí-los)
    sh(["ffmpeg", "-v", "error", "-y", "-i", base, "-i", sfx_wav, "-filter_complex",
        f"[0:a]{comp}[v];[1:a]aformat=sample_rates=48000:channel_layouts=stereo[s];"
        "[v][s]amix=inputs=2:duration=first:normalize=0[m]", "-map", "[m]", "-c:a", "pcm_s16le", "-ar", "48000", mix_wav])
    # 3) loudnorm em 2 passes (-14 LUFS, TP -1.5) sobre o mix
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", mix_wav, "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    final = os.path.join(args.out, f"{cid} - {cut['slug']}{' (previa 720p)' if args.preview else ''}.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-i", base, "-i", mix_wav, "-map", "0:v:0", "-map", "1:a:0",
        "-vf", f"ass={ass}:fontsdir={FONTS_DIR}", "-af", ln,
        "-c:v", "libx264", "-preset", "medium", "-crf", "21" if args.preview else "17", "-pix_fmt", "yuv420p",
        "-r", "30", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", "-shortest", final])
    print(f"  [{cid}] pronto: {final}  ({total:.1f}s)", flush=True)
    return final, total, out_words


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True); ap.add_argument("--work", required=True)
    ap.add_argument("--cuts", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--preview", action="store_true"); ap.add_argument("--reuse", action="store_true"); ap.add_argument("--no-sfx", action="store_true"); ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    global SRC_W, SRC_H
    r = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", args.src])
    SRC_W, SRC_H = [int(x) for x in r.stdout.strip().split(",")]
    cfg = json.load(open(args.cuts))
    words = json.load(open(os.path.join(args.work, "transcript.json")))["words"]
    audio = Audio(os.path.join(args.work, "audio16k.wav"))
    os.makedirs(args.out, exist_ok=True)
    res = {}
    for idx, cut in enumerate(cfg["cortes"]):
        cut.setdefault("tema", "AB"[idx % 2])
        if args.only and cut["id"] not in args.only:
            continue
        print(f"== corte {cut['id']} — {cut['slug']}", flush=True)
        f, total, _ = render_cut(cut, cfg, args, words, audio)
        res[cut["id"]] = dict(file=f, duracao_s=round(total, 2))
    json.dump(res, open(os.path.join(args.out, "resultado.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
