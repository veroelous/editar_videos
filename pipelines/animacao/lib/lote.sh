#!/bin/bash
# Renderiza vários desenhos em paralelo e monta o vídeo final com som.
# Uso: lote.sh <rascunho> <saida> <pasta1>=<voz1.wav> [<pasta2>=<voz2.wav> ...]
S=$1; O=$2; shift 2; L=$(dirname "$0"); A=$L/..; mkdir -p "$S/r" "$O"; J="$S/r/jobs"; : > "$J"
for x in "$@"; do d=${x%%=*}; node "$L/render.js" "$A/$d" cues "$S/r/$d.json"
  python3 - "$S/r/$d.json" "$d" >> "$J" <<'P'
import json,sys,math
D=json.load(open(sys.argv[1]))['dur'];n=2;c=[round(math.floor(D*15*i/n)/15,4) for i in range(n)]+[D]
for i in range(n): print(sys.argv[2],i,c[i],c[i+1])
P
done
xargs -P4 -L1 sh -c 'node '"$L"'/render.js '"$A"'/$0 frames '"$S"'/r/$0_$1.mp4 $2 $3 > '"$S"'/r/$0_$1.log 2>&1' < "$J"
for x in "$@"; do d=${x%%=*}; v=${x#*=}; printf "file '%s'\nfile '%s'\n" "$S/r/${d}_0.mp4" "$S/r/${d}_1.mp4" > "$S/r/$d.txt"
  "$S/wenv/bin/python" "$L/sfx.py" "$S/r/$d.json" "$v" "$S/r/$d.wav" >/dev/null
  ffmpeg -v error -y -f concat -safe 0 -i "$S/r/$d.txt" -i "$S/r/$d.wav" -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=192000,alimiter=limit=0.7:level=false,aresample=48000" -c:a aac -aac_pns 0 -aac_tns 0 -b:a 192k -shortest -movflags +faststart "$O/$d.mp4"; done; echo PRONTO
