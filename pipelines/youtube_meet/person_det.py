"""Detector de pessoa para plano aberto de palco (pregador pequeno na imagem).

O segmentador de selfie não enxerga uma pessoa de ~200 px num plano geral de 720p.
Aqui: EfficientDet-Lite0 (MediaPipe) em ladrilhos quadrados da faixa do palco,
o que aumenta a pessoa para o detector. Escolhe a caixa mais perto da anterior.

Uso nos pipelines (plano: "track_mode": "det", "track_band": [y0, y1] em fração da altura):
    D = PersonDet(models_dir, band=(0.19, 0.72))
    r = D(im_rgb, prev_x)   # -> (cx, topo, largura) em pixels da imagem, ou None
"""
import numpy as np


class PersonDet:
    def __init__(self, models, band=(0.19, 0.72), score=0.3):
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        self.mp = mp; self.band = band
        self.det = vision.ObjectDetector.create_from_options(vision.ObjectDetectorOptions(
            base_options=BaseOptions(model_asset_path=f"{models}/efficientdet_lite0.tflite"),
            score_threshold=score, category_allowlist=["person"], max_results=5))

    def boxes(self, im):
        H, W = im.shape[:2]; y0 = int(self.band[0] * H); y1 = int(self.band[1] * H); s = y1 - y0
        n = max(1, int(np.ceil((W - s) / (0.75 * s))) + 1); xs = np.linspace(0, W - s, n).astype(int) if W > s else [0]
        out = []
        for x0 in xs:
            tile = np.ascontiguousarray(im[y0:y1, x0:x0 + s])
            for d in self.det.detect(self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=tile)).detections:
                b = d.bounding_box
                if b.height < 0.25 * s: continue   # pedaços (cabeça de quem está na plateia, braço)
                out.append((x0 + b.origin_x + b.width / 2, y0 + b.origin_y, b.width, b.height, d.categories[0].score))
        return out

    def __call__(self, im, prev_x=None):
        bs = self.boxes(im)
        if not bs: return None
        if prev_x is not None:
            near = [b for b in bs if abs(b[0] - prev_x) < 0.2 * im.shape[1]]
            if near: bs = near
            b = min(bs, key=lambda b: abs(b[0] - prev_x) - 200 * b[4])
        else:
            b = max(bs, key=lambda b: b[4])
        return b[0], b[1], b[2]
