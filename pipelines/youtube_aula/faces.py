"""Rosto a 2 fps no bruto.mp4 → edit/faces.json ([t, cx, cy, w, top], normalizado). Uso: PROJ=<pasta> faces.py <face_landmarker.task>
Rodar com o python que tem mediapipe (ex.: scratchpad/wenv). Quadros sem rosto repetem o último valor."""
import json, os, subprocess, sys
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

D = os.environ["PROJ"]; E = f"{D}/edit"
lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=sys.argv[1]), num_faces=1))
w, h, fps = 960, 540, 2
p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", f"{D}/bruto.mp4", "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
out, k, last = [], 0, [0.5, 0.4, 0.15, 0.25]
while True:
    b = p.stdout.read(w * h * 3)
    if len(b) < w * h * 3: break
    a = np.frombuffer(b, np.uint8).reshape(h, w, 3); t = k / fps; k += 1
    r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(a)))
    if r.face_landmarks:
        P = np.array([(q.x, q.y) for q in r.face_landmarks[0]])
        last = [float(P[:, 0].mean()), float(P[:, 1].mean()), float(P[:, 0].max() - P[:, 0].min()), float(P[:, 1].min())]
    out.append([round(t, 2)] + [round(v, 4) for v in last])
json.dump(out, open(f"{E}/faces.json", "w")); print("faces", len(out))
