#!/usr/bin/env python3
"""Gera os efeitos sonoros dos shorts da Ester (síntese própria, sem direitos autorais).

Saída: assets/sfx/{whoosh,pop,ding}.wav  (48 kHz, mono, pico normalizado em 1.0;
o build.py ajusta o volume relativo à voz ao misturar).
  whoosh : entrada do título (ruído filtrado, cutoff sobe e desce)
  pop    : entrada de cada frase de impacto (toque curto e macio)
  ding   : pergunta final (duas notas suaves)
"""
import os, wave
import numpy as np

SR = 48000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "sfx")


def save(name, x):
    x = x / (np.max(np.abs(x)) + 1e-9)
    pcm = (x * 32767 * 0.98).astype(np.int16)
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


def whoosh(dur=0.55):
    n = int(SR * dur)
    rng = np.random.default_rng(7)
    x = rng.standard_normal(n)
    t = np.linspace(0, 1, n)
    a = 0.02 + 0.40 * np.sin(np.pi * t) ** 2          # coeficiente do passa-baixa: abre e fecha
    y = np.zeros(n); p = 0.0
    for i in range(n):
        p += a[i] * (x[i] - p); y[i] = p
    env = np.sin(np.pi * t) ** 1.6
    y = y * env
    y -= np.convolve(y, np.ones(400) / 400, mode="same")   # tira o grave excessivo
    return y


def pop(dur=0.16):
    t = np.arange(int(SR * dur)) / SR
    return (np.sin(2 * np.pi * 620 * t) * np.exp(-t / 0.035) + 0.5 * np.sin(2 * np.pi * 1240 * t) * np.exp(-t / 0.02))


def ding(dur=0.9):
    t = np.arange(int(SR * dur)) / SR
    def note(f, t0):
        tt = np.clip(t - t0, 0, None)
        return np.where(t >= t0, np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.18) + 0.3 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt / 0.1), 0)
    return note(880, 0.0) + 0.8 * note(1318.5, 0.09)


if __name__ == "__main__":
    for n, f in (("whoosh", whoosh), ("pop", pop), ("ding", ding)):
        x = f()
        k = int(SR * 0.004)                       # micro-fade p/ evitar clique
        x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
        save(n, x)
        print("ok", n)
