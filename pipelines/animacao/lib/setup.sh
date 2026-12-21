#!/usr/bin/env bash
# Prepara uma sessão nova para os desenhos. Uso: bash pipelines/animacao/lib/setup.sh <pasta_de_rascunho>
# Cria <pasta>/wenv (numpy, soundfile, sherpa-onnx) e baixa o modelo de fala Parakeet (multilíngue, entende português).
set -e; S="${1:?pasta de rascunho}"; mkdir -p "$S"; cd "$S"
[ -x wenv/bin/python ] || python3 -m venv --system-site-packages wenv
wenv/bin/pip install -q numpy soundfile sherpa-onnx
M=sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8
[ -d "$M" ] || { curl -sL -o pk.tar.bz2 "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$M.tar.bz2" && tar xjf pk.tar.bz2 && rm pk.tar.bz2; }
node -e "require('playwright')" && echo "playwright ok"
command -v ffmpeg >/dev/null && echo "ffmpeg ok"
echo "PRONTO: venv=$S/wenv modelo=$S/$M"
