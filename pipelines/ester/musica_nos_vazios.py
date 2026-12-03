#!/usr/bin/env python3
"""Coloca música nos trechos SEM fala de um vídeo já editado (ex.: manuseio na cozinha).

Fluxo: VAD (silero) acha onde ela fala -> vazios >= --min-gap viram "janelas de música"
-> a música sobe nas janelas e fica bem baixinha sob a fala (sem liga/desliga brusco)
-> mix com a voz original -> loudnorm 2 passes -> vídeo copiado (só o áudio é refeito).

Uso:
  python3 -I musica_nos_vazios.py --video in.mp4 --music trilha.mp3 --out out.mp4 \
      --vad silero_vad.onnx [--min-gap 1.5] [--duck-db 18] [--music-lu -4] [--lufs -16]
--music-lu: loudness da música nas janelas, em LU em relação à voz (negativo = mais baixa que a voz).
--duck-db : quanto a música desce sob a fala (a partir do nível das janelas).
"""
import argparse, json, os, subprocess, sys, tempfile, wave
import numpy as np


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.stderr.write(r.stderr[-2500:]); raise SystemExit("falhou: " + " ".join(cmd[:3]))
    return r


def load_wav(path):
    w = wave.open(path)
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return x.reshape(-1, w.getnchannels()), w.getframerate()


def speech_segments(wav16, vad_model):
    import sherpa_onnx
    cfg = sherpa_onnx.VadModelConfig()
    cfg.silero_vad.model = vad_model
    cfg.silero_vad.min_silence_duration = 0.25
    cfg.silero_vad.min_speech_duration = 0.2
    cfg.silero_vad.threshold = 0.5
    cfg.sample_rate = 16000
    vad = sherpa_onnx.VoiceActivityDetector(cfg, buffer_size_in_seconds=60)
    x, _ = load_wav(wav16)
    x = x[:, 0]
    win, segs = cfg.silero_vad.window_size, []

    def drain():
        while not vad.empty():
            s = vad.front
            segs.append((s.start / 16000, (s.start + len(s.samples)) / 16000))
            vad.pop()
    for i in range(0, len(x) - win, win):
        vad.accept_waveform(x[i:i + win]); drain()
    vad.flush(); drain()
    return segs, len(x) / 16000


def lufs(path_or_filter_in, af="anull"):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path_or_filter_in, "-vn", "-af", f"{af},ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True)
    L = [l.strip() for l in r.stderr.splitlines()]
    i = [x for x in L if x.startswith("I:")][-1].split()[1]
    return float(i)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True); ap.add_argument("--music", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--vad", required=True)
    ap.add_argument("--min-gap", type=float, default=1.5)
    ap.add_argument("--duck-db", type=float, default=18.0)
    ap.add_argument("--music-lu", type=float, default=-4.0)
    ap.add_argument("--lufs", type=float, default=-16.0)
    ap.add_argument("--report", default=None)
    a = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="mus_")
    sr = 48000

    # 1) voz: wav 16k p/ VAD e wav 48k estéreo p/ mix
    run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vn", "-ac", "1", "-ar", "16000", f"{tmp}/a16.wav"])
    run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vn", "-ac", "2", "-ar", str(sr), f"{tmp}/voz.wav"])
    segs, dur = speech_segments(f"{tmp}/a16.wav", a.vad)
    voz, _ = load_wav(f"{tmp}/voz.wav")
    n = len(voz)

    # 2) janelas de música = vazios >= min-gap (termina um pouco antes da fala voltar)
    gaps, prev = [], 0.0
    for s, e in segs + [(dur, dur)]:
        if s - prev >= a.min_gap:
            gaps.append((prev, max(prev, s - 0.15)))
        prev = e
    # 3) envelope de ganho (linear) com ataque lento (entra suave) e release rápido (sai antes da fala)
    t = np.arange(n) / sr
    target = np.full(n, 10 ** (-a.duck_db / 20), dtype=np.float64)
    for s, e in gaps:
        target[int(s * sr):int(e * sr)] = 1.0
    g = np.empty(n); cur = target[0]
    att, rel = 1 - np.exp(-1 / (sr * 1.0)), 1 - np.exp(-1 / (sr * 0.35))
    # filtro de 1 polo em blocos (rápido o bastante p/ ~6 min de áudio)
    blk = 480
    for i in range(0, n, blk):
        tg = target[i]
        k = att if tg > cur else rel
        k_blk = 1 - (1 - k) ** blk
        cur += (tg - cur) * k_blk
        g[i:i + blk] = cur
    # fade-out final de 3 s
    fo = int(3 * sr)
    g[-fo:] *= np.linspace(1, 0, fo)

    # 4) música: converte, mede, escala e repete (com crossfade) até cobrir o vídeo
    run(["ffmpeg", "-v", "error", "-y", "-i", a.music, "-ac", "2", "-ar", str(sr), f"{tmp}/mus.wav"])
    mus, _ = load_wav(f"{tmp}/mus.wav")
    voz_lufs = lufs(f"{tmp}/voz.wav")
    mus_lufs = lufs(f"{tmp}/mus.wav")
    gain = 10 ** ((voz_lufs + a.music_lu - mus_lufs) / 20)
    mus = mus * gain
    xf = int(2.0 * sr)
    track = mus.copy()
    while len(track) < n + xf:
        fade = np.linspace(0, 1, xf)[:, None]
        track = np.concatenate([track[:-xf], track[-xf:] * (1 - fade) + mus[:xf] * fade, mus[xf:]])
    track = track[:n] * g[:, None]
    mix = np.clip(voz + track, -1, 1)
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(f"{tmp}/mix.wav", "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())

    # 5) loudnorm 2 passes (linear) e mux (vídeo copiado)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f"{tmp}/mix.wav", "-af",
                        f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    ln = (f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.84:level=disabled")
    run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-i", f"{tmp}/mix.wav", "-map", "0:v:0", "-map", "1:a:0",
         "-c:v", "copy", "-af", ln, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", a.out])
    rep = dict(duracao=round(dur, 2), janelas_de_musica=[(round(s, 1), round(e, 1)) for s, e in gaps],
               total_com_musica_s=round(sum(e - s for s, e in gaps), 1), voz_lufs_original=voz_lufs, musica_lufs_original=mus_lufs)
    if a.report:
        json.dump(rep, open(a.report, "w"), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
