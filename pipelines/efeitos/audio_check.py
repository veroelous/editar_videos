"""Checagem de qualidade do áudio de um vídeo-fonte, ANTES de editar (regra: avisar o usuário se o áudio estiver ruim).
Uso: audio_check.py <video_ou_audio> [t0 t1] [amostra.mp4]
Mede no trecho (padrão: arquivo inteiro): nível da fala, ruído de fundo entre as falas, relação sinal/ruído, clipagem,
largura de banda (áudio "abafado"/comprimido) e reverberação aproximada (cauda depois das sílabas).
Calibrado em 02/12/2026: culto 21/12/2025 (áudio da live, abafado e saturado) = RUIM; gravação de lapela do Desenvolve Mais = BOM.
Imprime um laudo (BOM / ATENÇÃO / RUIM) e, se pedido, grava uma amostra de 20 s do pior trecho para o usuário ouvir."""
import sys, subprocess, json
import numpy as np

src = sys.argv[1]; t0 = float(sys.argv[2]) if len(sys.argv) > 3 else 0.0; t1 = float(sys.argv[3]) if len(sys.argv) > 3 else None
SR = 16000
cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", str(t0)] + (["-t", str(t1 - t0)] if t1 else []) + ["-i", src, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)
n = 320; m = len(x) // n; fr = x[:m * n].reshape(m, n)
db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
speech = np.percentile(db, 90); floor = np.percentile(db, 10); snr = speech - floor
clip = float((np.abs(x) > 0.985).mean() * 100)
# largura de banda: frequência abaixo da qual estão 99% da energia nos quadros de fala
loud = fr[db > speech - 10][:4000]
spec = np.abs(np.fft.rfft(loud * np.hanning(n), axis=1)) ** 2 if len(loud) else np.zeros((1, n // 2 + 1))
cs = np.cumsum(spec.mean(0)); bw = float(np.searchsorted(cs, 0.99 * cs[-1]) * SR / n)
# reverberação aproximada: queda média (dB) 100 ms depois do fim de trechos de fala (quanto menor a queda, mais eco/sala)
falls = []
for i in range(5, m - 6):
    if db[i] > speech - 6 and db[i + 1] < db[i] - 6: falls.append(db[i] - db[i + 5])
fall = float(np.median(falls)) if falls else 0.0
# trecho de 20 s com pior SNR local (para amostra)
w = int(20 / 0.02); best = (99, 0)
for i in range(0, max(1, m - w), w // 2):
    seg = db[i:i + w]
    if len(seg) < w // 2: continue
    s = np.percentile(seg, 90) - np.percentile(seg, 10)
    if np.percentile(seg, 90) > speech - 8 and s < best[0]: best = (s, i)
worst = t0 + best[1] * 0.02

prob = []
if snr < 25: prob.append(f"ruído de fundo alto (SNR {snr:.0f} dB; bom ≥ 30)")
if speech < -32: prob.append(f"voz baixa/distante ({speech:.0f} dBFS)")
if clip > 0.5: prob.append(f"clipagem ({clip:.2f}% das amostras)")
if bw < 5000: prob.append(f"áudio abafado (banda até ~{bw / 1000:.1f} kHz; bom ≥ 6–7 kHz)")
if fall < 7: prob.append(f"sala com eco/reverberação (queda {fall:.0f} dB em 100 ms; bom ≥ 10)")
verdict = "BOM" if not prob else ("ATENÇÃO" if len(prob) == 1 else "RUIM")
print(json.dumps(dict(veredito=verdict, problemas=prob, fala_dbfs=round(float(speech), 1), ruido_dbfs=round(float(floor), 1), snr_db=round(float(snr), 1),
                      clip_pct=round(clip, 3), banda_khz=round(bw / 1000, 1), queda_reverb_db=round(fall, 1), pior_trecho_s=round(worst, 1)), ensure_ascii=False))
if len(sys.argv) > 4 or (len(sys.argv) == 3):
    out = sys.argv[-1]
    if out.endswith((".mp4", ".m4a", ".wav")):
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(worst), "-t", "20", "-i", src, "-c:v", "libx264", "-crf", "26", "-preset", "veryfast",
                        "-vf", "scale=-2:540", "-c:a", "aac", "-b:a", "128k", out], check=True); print("amostra:", out)
