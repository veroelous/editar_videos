#!/usr/bin/env python3
"""Vídeo longo 16:9 da Ester — cortes de pausa + legenda queimada + áudio normalizado (-16 LUFS).

Uso:  python3 -I build_longo.py --src bruto.mp4 --work work/ --cfg longo_novo.json --out out/ [--preview]
O --work precisa ter transcript.json e audio16k.wav (gerados por transcribe.py).
Estrutura do cfg: {"max_gap_s":0.7, "speed":1.0, "drop_words":[...], "fix_words":{...}, "cap_marginv":46,
                   "ranges":[{"a":..,"b":..} | {"nowords":true,"s":..,"e":..}, ...]}
Os trechos "nowords" (ex.: vinheta do canal já presente no bruto) entram intactos e sem legenda.
"""
import argparse, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B          # reaproveita Audio, resolve, ts, bgr, PAL, FONTS_DIR, sh


def blocks(words, max_chars=42):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        txt = " ".join(x[0] for x in cur)
        nxt = words[i + 1] if i + 1 < len(words) else None
        end_sent = re.search(r"[.?!…]$", w[0]) is not None
        gap = (nxt[1] - w[2]) if nxt else 9
        too_long = nxt is not None and len(txt) + 1 + len(nxt[0]) > max_chars
        if end_sent or gap > 0.5 or too_long or len(cur) >= 9:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def make_ass(path, out_words, total, cap_mv, W=1920, H=1080):
    cap, outline = B.bgr(B.PAL["CREME"]), B.bgr(B.PAL["CAFE"])
    ev = []
    bl = blocks(out_words)
    for bi, blk in enumerate(bl):
        s = blk[0][1] - 0.03
        nxt = bl[bi + 1][0][1] if bi + 1 < len(bl) else total
        e = min(blk[-1][2] + 0.35, nxt - 0.02)
        e = max(e, s + 0.4)
        ev.append(f"Dialogue: 2,{B.ts(s)},{B.ts(e)},Cap,,0,0,0,,{{\\fad(60,60)}}" + " ".join(x[0] for x in blk))
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{B.FONT_CAP},60,{cap},{cap},{outline},&H00000000&,0,0,0,0,100,100,0,0,1,4,0,2,160,160,{cap_mv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    open(path, "w", encoding="utf-8").write(hdr + "\n".join(ev) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True); ap.add_argument("--work", required=True)
    ap.add_argument("--cfg", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--preview", action="store_true"); ap.add_argument("--reuse", action="store_true")
    ap.add_argument("--name", default="video_longo")
    a = ap.parse_args()
    cfg = json.load(open(a.cfg))
    cfg.setdefault("drop_words", []); cfg.setdefault("fix_words", {}); cfg.setdefault("max_gap_s", 0.7)
    words = json.load(open(os.path.join(a.work, "transcript.json")))["words"]
    audio = B.Audio(os.path.join(a.work, "audio16k.wav"))
    W, H = (1280, 720) if a.preview else (1920, 1080)
    tmp = os.path.join(a.out, "_tmp_longo"); os.makedirs(tmp, exist_ok=True)
    segs = B.resolve(dict(ranges=cfg["ranges"], fix_at=cfg.get("fix_at", {})), words, audio, cfg)
    lst, off, out_words = [], 0.0, []
    for n, sg in enumerate(segs):
        dur = sg["end"] - sg["start"]
        f = os.path.join(tmp, f"seg{n:03d}.mp4")
        if not (a.reuse and os.path.exists(f)):
            vf = f"scale={W}:{H}:flags=lanczos,fps=30,format=yuv420p"
            af = f"highpass=f=80,afade=t=in:st=0:d=0.03,afade=t=out:st={max(dur - 0.03, 0):.3f}:d=0.03"
            B.sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{sg['start']:.3f}", "-t", f"{dur:.3f}", "-i", a.src,
                  "-vf", vf, "-af", af, "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-r", "30",
                  "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", f])
        lst.append(f"file '{f}'")
        for (t, s, e) in sg["words"]:
            out_words.append((t, s - sg["start"] + off, e - sg["start"] + off))
        print(f"  seg {n + 1}/{len(segs)} {sg['start']:.2f}-{sg['end']:.2f} -> {off:.2f}", flush=True)
        off += dur
    total = off
    open(os.path.join(tmp, "list.txt"), "w").write("\n".join(lst))
    base = os.path.join(tmp, "base.mp4")
    B.sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"), "-c", "copy", base])
    ass = os.path.join(tmp, "legendas.ass")
    make_ass(ass, out_words, total, cfg.get("cap_marginv", 46))
    json.dump([dict(w=w, s=round(s, 2), e=round(e, 2)) for (w, s, e) in out_words],
              open(os.path.join(a.out, a.name + "_palavras_saida.json"), "w"), ensure_ascii=False)
    # áudio: compressão leve + loudnorm 2 passes (-16 LUFS, TP -1.5)
    comp = "acompressor=threshold=-22dB:ratio=2:attack=20:release=250:makeup=1"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", base, "-vn", "-af",
                        f"{comp},loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    ln = (f"{comp},loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
          "alimiter=limit=0.84:level=0")
    final = os.path.join(a.out, f"{a.name}{' (previa 720p)' if a.preview else ''}.mp4")
    B.sh(["ffmpeg", "-v", "error", "-y", "-i", base, "-vf", f"ass={ass}:fontsdir={B.FONTS_DIR}", "-af", ln,
          "-c:v", "libx264", "-preset", "medium", "-crf", "22" if a.preview else "18", "-pix_fmt", "yuv420p", "-r", "30",
          "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", final])
    print(f"pronto: {final}  ({total:.1f}s = {total / 60:.1f} min)", flush=True)


if __name__ == "__main__":
    main()
