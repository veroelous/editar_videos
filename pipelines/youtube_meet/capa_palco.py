"""Capa dos reels de palco (regra: olhando para a câmera, olhos abertos, boca fechada, sério).
Varre o trecho de cada reel (0,5 s), recorta a cabeça pelo track do palco e pontua com o MediaPipe Face Landmarker.
Uso: capa_palco.py <folha.jpg> reel1.json reel2.json …  → imprime os melhores cover_at e grava folha com 4 candidatos por reel."""
import json, sys, re, unicodedata, subprocess, math
import numpy as np
from PIL import Image, ImageDraw
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
MODELS = "/tmp/claude-0/-home-user-editar-videos/0ca601e2-5ead-5526-97c2-0a2240f4e1d5/scratchpad/models"
LM = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=f"{MODELS}/face_landmarker.task"),
                                                                            output_face_blendshapes=True, output_facial_transformation_matrixes=True, num_faces=1))
def norm(s): return re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())

def segs_of(R):
    PLAN = json.load(open(R["plan"])); WK = f"{PLAN['proj']}/edit/work_{PLAN['id']}"; D = json.load(open(f"{WK}/dump.json"))
    ws = [w for w in D["words"] if w["blk"] in R["blks"]]
    def find(ph, last=False):
        n = norm(ph).split(); k = len(n)
        for i in range(len(ws) - k + 1):
            if [norm(w["text"]) for w in ws[i:i + k]] == n: return i + k - 1 if last else i
        raise KeyError(ph)
    a = find(R["from"]) if R.get("from") else 0; b = find(R["to"], True) if R.get("to") else len(ws) - 1
    drop = set()
    for f_, t_ in R.get("skip", []): drop |= set(range(find(f_), find(t_, True) + 1))
    ws = [w for j, w in enumerate(ws) if a <= j <= b and j not in drop]
    rg = D["ranges"]; segs = []
    for w in ws:
        r = rg[w["rk"]]; s0 = r["s"] + (w["start"] - r["o"]); s1 = r["s"] + (w["end"] - r["o"])
        if segs and segs[-1][3] == (w["rk"], w["i"] - 1): segs[-1][1] = s1; segs[-1][3] = (w["rk"], w["i"])
        else: segs.append([s0, s1, None, (w["rk"], w["i"])])
    o = 0.0; SEG = []
    for s0, s1, _, _ in segs: s0 -= 0.12; s1 += 0.25; SEG.append((s0, s1, o)); o += s1 - s0
    return D["src"], json.load(open(f"{WK}/track.json")), SEG, o

def score(img):
    r = LM.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(np.asarray(img))))
    if not r.face_blendshapes: return None
    b = {c.category_name: c.score for c in r.face_blendshapes[0]}; M = np.array(r.facial_transformation_matrixes[0])
    yaw = math.degrees(math.atan2(-M[2, 0], math.hypot(M[0, 0], M[1, 0]))); pitch = math.degrees(math.atan2(M[2, 1], M[2, 2]))
    tort = abs(b["mouthSmileLeft"] - b["mouthSmileRight"]) + abs(b["mouthLeft"] - b["mouthRight"])
    look = abs(b["eyeLookOutLeft"] - b["eyeLookInLeft"]) + abs(b["eyeLookOutRight"] - b["eyeLookInRight"])
    return (4 * max(b["eyeBlinkLeft"], b["eyeBlinkRight"]) + 6 * b["jawOpen"] + 2 * (b["mouthSmileLeft"] + b["mouthSmileRight"]) / 2 + 4 * tort
            + 2 * b["mouthFunnel"] + 2 * b["mouthPucker"] + 1.5 * look + abs(yaw) / 10 + abs(pitch) / 25)

rows = []
for f in sys.argv[2:]:
    R = json.load(open(f)); SRC, TRK, SEG, SPEECH = segs_of(R); cands = []; PLAN_ = json.load(open(R["plan"]))
    SW, SH_ = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", SRC],
                                       capture_output=True, text=True).stdout.strip().split(",")[:2]); KS = SW / 1920
    for u in np.arange(0.5, min(SPEECH - 0.5, 60.0), 0.5):
        ts = next((s0 + (u - oo) for s0, s1, oo in SEG if u < oo + (s1 - s0)), None)
        if ts is None: continue
        i = ts / TRK["dt"]; n = np.arange(len(TRK["x"])); x = float(np.interp(i, n, TRK["x"])); y = float(np.interp(i, n, TRK["y"]))
        # cover_crop (plano): [dy, lado] em px da fonte real; o track está em coordenadas 1920x1080
        dy, s = PLAN_.get("cover_crop", [90 * KS, 300 * KS]); cx, cy, s = int(x * KS), int(y * KS + dy), int(s)
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ts:.3f}", "-i", SRC, "-frames:v", "1", "-vf", f"crop={s}:{s}:{max(0, min(SW - s, cx - s // 2))}:{max(0, min(SH_ - s, cy - s // 2))}",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(b) < s * s * 3: continue
        im = Image.frombytes("RGB", (s, s), b[:s * s * 3]); sc = score(im.resize((600, 600)))
        if sc is not None: cands.append((sc, round(float(u), 2), im))
    cands.sort(key=lambda c: c[0]); top = []
    for c in cands:
        if all(abs(c[1] - t[1]) > 2 for t in top): top.append(c)
        if len(top) == 4: break
    print(f, [t[1] for t in top]); rows.append((f, top))
cell = 200; sheet = Image.new("RGB", (cell * 4, cell * len(rows)), (0, 0, 0))
for r, (f, top) in enumerate(rows):
    for c, (sc, u, im) in enumerate(top):
        t = im.resize((cell, cell)); d = ImageDraw.Draw(t); d.rectangle((0, 0, cell, 18), fill=(0, 0, 0)); d.text((3, 3), f"{f.split('/')[-1][:2]} u={u}", fill=(255, 220, 0)); sheet.paste(t, (c * cell, r * cell))
sheet.save(sys.argv[1], quality=85)
