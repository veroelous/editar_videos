#!/bin/bash
# fazer.sh <pasta_dados> <cenas.js> <acervo> <saida.mp4>: quadros + som + junção
set -e; H=$(dirname "$0"); F=$3/pipelines/efeitos/fonts/InstrumentSerif-Italic.ttf
node $H/render.js $2 $1 $F video $1/v & node $H/render.js $2 $1 $F cues $1/cues.json && python3 $H/som.py $1/cues.json $1/voz.wav $3 $1/trilha.wav; wait %1
ffmpeg -v error -y -f concat -safe 0 -i $1/v.txt -i $1/trilha.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000,alimiter=limit=0.75:level=false" -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$4"
