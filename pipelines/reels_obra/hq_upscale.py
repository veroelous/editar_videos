"""Super-resolução (Real-ESRGAN general x4v3, ONNX/CPU) dos quadros usados de um bruto de baixa qualidade.
Uso: python3 hq_upscale.py <PROJ> <parte> <n_partes> <threads>  — lê PROJ/need.txt e PROJ/stab_frames/, grava PROJ/src_hq/ (1080 px de largura).
Fluxo HQ (ver README): vidstab 2 passagens (zoom fixo 6%, crop=keep) + hqdn3d -> quadros 30 fps -> este script -> render com CRF=16.
Modelo: huggingface.co/CoderViking/realesr-general-x4v3-onnx em /root/models/realesr/."""
import sys, os, numpy as np, onnxruntime as ort
from PIL import Image, ImageFilter
proj, part, nparts, thr = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
so = ort.SessionOptions(); so.intra_op_num_threads = thr
s = ort.InferenceSession('/root/models/realesr/realesr-general-x4v3.onnx', so, providers=['CPUExecutionProvider'])
need = [int(x) for x in open(f"{proj}/need.txt").read().split()]
os.makedirs(f"{proj}/src_hq", exist_ok=True)
for i in need[part::nparts]:
    out = f"{proj}/src_hq/{i:05d}.jpg"
    if os.path.exists(out): continue
    a = np.asarray(Image.open(f"{proj}/stab_frames/{i:05d}.jpg").convert('RGB'), np.float32).transpose(2, 0, 1)[None] / 255
    o = s.run(None, {'input': a})[0][0]
    im = Image.fromarray((np.clip(o, 0, 1).transpose(1, 2, 0) * 255 + 0.5).astype(np.uint8))
    im = im.resize((1080, int(im.height * 1080 / im.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
    im.save(out, quality=95)
