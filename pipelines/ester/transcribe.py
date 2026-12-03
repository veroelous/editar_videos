#!/usr/bin/env python3
"""Transcreve um WAV 16 kHz mono com Parakeet TDT v3 (sherpa-onnx) e grava
palavras com tempo absoluto em JSON.  Uso:
  python3 -I transcribe.py <audio16k.wav> <pasta_modelo> <silero_vad.onnx> <saida.json>
"""
import json, sys, wave
import numpy as np
import sherpa_onnx

wav, model_dir, vad_path, out = sys.argv[1:5]
with wave.open(wav, "rb") as w:
    assert w.getframerate() == 16000 and w.getnchannels() == 1
    pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768

rec = sherpa_onnx.OfflineRecognizer.from_transducer(
    encoder=f"{model_dir}/encoder.int8.onnx", decoder=f"{model_dir}/decoder.int8.onnx",
    joiner=f"{model_dir}/joiner.int8.onnx", tokens=f"{model_dir}/tokens.txt",
    model_type="nemo_transducer", num_threads=4, decoding_method="greedy_search")

vc = sherpa_onnx.VadModelConfig()
vc.silero_vad.model = vad_path
vc.silero_vad.min_silence_duration = 0.30
vc.silero_vad.max_speech_duration = 24.0
vc.sample_rate = 16000
vad = sherpa_onnx.VoiceActivityDetector(vc, buffer_size_in_seconds=60)

segs = []
win = vc.silero_vad.window_size
for i in range(0, len(pcm) - win + 1, win):
    vad.accept_waveform(pcm[i:i + win])
    while not vad.empty():
        segs.append((vad.front.start / 16000, vad.front.samples)); vad.pop()
vad.flush()
while not vad.empty():
    segs.append((vad.front.start / 16000, vad.front.samples)); vad.pop()

words = []
for k, (t0, s) in enumerate(segs):
    st = rec.create_stream(); st.accept_waveform(16000, s); rec.decode_stream(st)
    r = st.result
    toks, ts = list(r.tokens), list(r.timestamps)
    dur = list(getattr(r, "durations", [])) or None
    cur = None
    for j, (tk, t) in enumerate(zip(toks, ts)):
        a = t0 + t
        e = a + (dur[j] if dur and j < len(dur) else 0.0)
        if tk.startswith("▁") or tk.startswith(" ") or cur is None:
            if cur: words.append(cur)
            cur = {"w": tk.lstrip("▁ "), "s": a, "e": e}
        else:
            cur["w"] += tk; cur["e"] = max(cur["e"], e)
    if cur: words.append(cur)
    print(f"seg {k+1}/{len(segs)} {t0:7.1f}s {len(s)/16000:5.1f}s  {r.text[:70]}", flush=True)

# fim da palavra = início da próxima (limitado a 0,6 s) quando o modelo não dá duração
for i, w in enumerate(words):
    nxt = words[i + 1]["s"] if i + 1 < len(words) else w["s"] + 0.4
    if w["e"] <= w["s"] + 0.02:
        w["e"] = min(nxt, w["s"] + 0.6)
json.dump({"segments": len(segs), "words": words}, open(out, "w"), ensure_ascii=False, indent=0)
print("palavras:", len(words))
