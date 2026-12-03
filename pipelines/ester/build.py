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
FG_H_1080 = 1200               # altura do vídeo dentro do canvas 1080x1920
FG_Y_1080 = 300
FONTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fontes')
CROP_W = round(1080 * 1080 / FG_H_1080)   # 972 px de largura útil no bruto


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
        i0 = min(range(len(words)), key=lambda i: abs(words[i]["s"] - r["a"]))
        i1 = min(range(len(words)), key=lambda i: abs(words[i]["e"] - r["b"]))
        idx = []
        for i in range(i0, i1 + 1):
            w = words[i]
            if w["w"] in drop_global or any(abs(w["s"] - d) < 0.06 for d in r.get("drop", [])):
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
            st = max(st, prev_e if not (gi == 0 and "s" in r) else st)
            en = min(en, next_s)
            ws = []
            for k, i in enumerate(g):
                t = words[i]["w"]
                t = cfg["fix_words"].get(t, t)
                if k == 0 and r.get("prepend"):
                    t = r["prepend"] + " " + t.lower()
                ws.append((t, words[i]["s"], words[i]["e"]))
            segs.append(dict(start=st, end=en, words=ws, edge_db=(audio.db(st), audio.db(en))))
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
            g = cv2.cvtColor(cv2.resize(fr, None, fx=0.5, fy=0.5), cv2.COLOR_BGR2GRAY)
            f = cas.detectMultiScale(g, 1.1, 6, minSize=(50, 50))
            if len(f):
                x, y, w, h = max(f, key=lambda r: r[2] * r[3])
                xs.append((x + w / 2) * 2)
        t += 0.5
    cap.release()
    return float(np.median(xs)) if xs else SRC_W * 0.5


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


def make_ass(path, out_words, total, headline, cta, phrases=None):
    cap_main, cap_hi = bgr(PAL["CREME"]), bgr(DESTAQUE_CLARO)
    outline = bgr(PAL["CAFE"])
    ev = []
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
            ev.append(f"Dialogue: 2,{ts(s)},{ts(e)},Cap,,0,0,0,,{text}")
    # ---- FAIXA SUPERIOR (útil o vídeo todo): título -> frases de impacto -> pergunta final
    CY = 150                       # centro vertical da faixa (0..300 px)
    hold = 4.2                     # tempo do título (capa = 1º quadro)

    def fit(lines, cap=132):
        n = max(len(l) for l in lines)
        return int(min(cap, 250 / (len(lines) * 1.05), 820 / (0.40 * n)))

    def bar(t0, t1, fade):
        return (f"Dialogue: 3,{ts(t0)},{ts(t1)},Bar,,0,0,0,,{{\\an7\\pos(440,{CY - 140})\\p1{fade}}}"
                "m 0 0 l 120 0 120 8 0 8")

    def top_text(t0, t1, txt, fade):
        lines = txt.split("\n")
        fs = fit(lines)
        ev.append(f"Dialogue: 3,{ts(t0)},{ts(t1)},Head,,0,0,0,,{{\\an5\\pos(500,{CY})\\fs{fs}{fade}}}{'\\N'.join(lines)}")
        ev.append(bar(t0, t1, fade))

    top_text(0, hold, headline, "\\fad(0,350)")
    cta_t0 = max(total - 3.0, hold + 0.3) if cta else total
    pts = sorted(phrases or [], key=lambda x: x[0])
    for i, (t, txt) in enumerate(pts):
        st = max(t - 0.15, hold + 0.15)
        nxt = (pts[i + 1][0] - 0.25) if i + 1 < len(pts) else 1e9
        en = min(st + 6.0, nxt, cta_t0 - 0.2)
        if en - st >= 1.4:
            top_text(st, en, txt, "\\fad(250,250)")
    if cta:
        words_ = cta.split()
        k = min(range(1, len(words_)), key=lambda i: abs(len(" ".join(words_[:i])) - len(" ".join(words_[i:])))) if len(cta) > 24 else len(words_)
        cl = [" ".join(words_[:k])] + ([" ".join(words_[k:])] if k < len(words_) else [])
        cl = [c.upper() for c in cl]
        cfs = int(min(84, 840 / (0.40 * max(len(c) for c in cl)), 250 / (len(cl) * 1.05) ))
        ch = int(len(cl) * cfs * 1.05 + 50)
        top = CY - ch // 2
        ev.append(f"Dialogue: 3,{ts(cta_t0)},{ts(total)},Card,,0,0,0,,{{\\an7\\pos(80,{top})\\p1\\fad(300,200)}}m 0 0 l 840 0 840 {ch} 0 {ch}")
        ev.append(f"Dialogue: 4,{ts(cta_t0)},{ts(total)},Cta,,0,0,0,,{{\\an5\\pos(500,{CY})\\fs{cfs}\\fad(300,200)}}{'\\N'.join(cl)}")
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter SemiBold,64,{cap_main},{cap_main},{outline},&H70000000&,0,0,0,0,100,100,0,0,1,6,2,2,80,170,275,1
Style: Head,Bebas Neue,100,{bgr(PAL['CREME'])},{bgr(PAL['CREME'])},{outline},&H70000000&,0,0,0,0,100,100,1.5,0,1,5,3,5,60,170,0,1
Style: Bar,Inter SemiBold,40,{bgr(PAL['TERRACOTA'])},{bgr(PAL['TERRACOTA'])},{bgr(PAL['TERRACOTA'])},&H00000000&,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Card,Inter SemiBold,40,{bgr(PAL['CREME'])},{bgr(PAL['CREME'])},{bgr(PAL['CREME'])},&H00000000&,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Cta,Bebas Neue,60,{bgr(PAL['CAFE'])},{bgr(PAL['CAFE'])},{bgr(PAL['CAFE'])},&H00000000&,0,0,0,0,100,100,1,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    open(path, "w", encoding="utf-8").write(hdr + "\n".join(ev) + "\n")


# ---------------------------------------------------------------- render
def render_cut(cut, cfg, args, words, audio):
    speed = cfg["speed"]
    W, H = (720, 1280) if args.preview else (1080, 1920)
    k = W / 1080
    fgh, fgy = round(FG_H_1080 * k / 2) * 2, round(FG_Y_1080 * k / 2) * 2
    cid = cut["id"]
    tmp = os.path.join(args.out, "_tmp", cid)
    os.makedirs(tmp, exist_ok=True)
    segs = resolve(cut, words, audio, cfg)
    lst, off, out_words, smap = [], 0.0, [], []
    for n, sg in enumerate(segs):
        dur_in = sg["end"] - sg["start"]
        dur_out = dur_in / speed
        f = os.path.join(tmp, f"seg{n:02d}.mp4")
        reuse = args.reuse and os.path.exists(f)
        fx = float('nan')
        if not reuse:
            fx = face_x(args.src, sg["start"], sg["end"])
            x0 = int(min(max(fx - CROP_W / 2, 0), SRC_W - CROP_W))
            x0b = int(min(max(fx - 304, 0), SRC_W - 607))
            fc = (
                f"[0:v]split=2[v1][v2];"
                f"[v1]crop={CROP_W}:{SRC_H}:{x0}:0,scale={W}:{fgh}:flags=lanczos,eq=contrast=1.03:saturation=1.05,unsharp=5:5:0.25[fg];"
                f"[v2]crop=607:{SRC_H}:{x0b}:0,scale={W}:{H}:flags=bicubic,gblur=sigma={25 * k:.1f},"
                f"eq=brightness=-0.12:saturation=0.9,drawbox=x=0:y=0:w=iw:h=ih:color=0x{PAL['CAFE']}@0.5:t=fill[bg];"
                f"[bg][fg]overlay=0:{fgy},setpts=PTS/{speed},fps=30,format=yuv420p[v];"
                f"[0:a]highpass=f=80,atempo={speed},afade=t=in:st=0:d=0.03,afade=t=out:st={dur_out - 0.03:.3f}:d=0.03[a]"
            )
            sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{sg['start']:.3f}", "-t", f"{dur_in:.3f}", "-i", args.src,
                "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
                "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", f])
        lst.append(f"file '{f}'")
        smap.append((sg['start'], sg['end'], off))
        for (t, s, e) in sg["words"]:
            out_words.append((t, (s - sg["start"]) / speed + off, (e - sg["start"]) / speed + off))
        off += dur_out
        print(f"  [{cid}] seg {n + 1}/{len(segs)} {sg['start']:.2f}-{sg['end']:.2f} ({dur_out:.1f}s) rosto x={fx:.0f} "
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
    phr = []
    for fr in cut.get("frases", []):
        to = raw2out(fr["at"])
        if to is not None:
            phr.append((to, fr["texto"]))
    make_ass(ass, out_words, total, cut["headline"], cut.get("cta"), phr)
    # áudio: compressor leve + loudnorm 2 passes (-14 LUFS, TP -1.5)
    comp = "acompressor=threshold=-20dB:ratio=2.5:attack=15:release=200:makeup=1.5"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", base, "-vn", "-af",
                        f"{comp},loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    final = os.path.join(args.out, f"{cid} - {cut['slug']}{' (previa 720p)' if args.preview else ''}.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-i", base, "-vf", f"ass={ass}:fontsdir={FONTS_DIR}", "-af", f"{comp},{ln}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "21" if args.preview else "17", "-pix_fmt", "yuv420p",
        "-r", "30", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", final])
    print(f"  [{cid}] pronto: {final}  ({total:.1f}s)", flush=True)
    return final, total, out_words


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True); ap.add_argument("--work", required=True)
    ap.add_argument("--cuts", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--preview", action="store_true"); ap.add_argument("--reuse", action="store_true"); ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    cfg = json.load(open(args.cuts))
    words = json.load(open(os.path.join(args.work, "transcript.json")))["words"]
    audio = Audio(os.path.join(args.work, "audio16k.wav"))
    os.makedirs(args.out, exist_ok=True)
    res = {}
    for cut in cfg["cortes"]:
        if args.only and cut["id"] not in args.only:
            continue
        print(f"== corte {cut['id']} — {cut['slug']}", flush=True)
        f, total, _ = render_cut(cut, cfg, args, words, audio)
        res[cut["id"]] = dict(file=f, duracao_s=round(total, 2))
    json.dump(res, open(os.path.join(args.out, "resultado.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
