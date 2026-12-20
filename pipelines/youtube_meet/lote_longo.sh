#!/bin/bash
# Render completo do vídeo longo, retomável: N partes (padrão 16), 4 em paralelo; parte pronta ganha part<k>.ok e não é refeita
# (se o contêiner reiniciar, é só rodar de novo). Depois: áudio → SRT/capítulos → entrega em 2 passes (≤380 MiB).
# Uso: lote_longo.sh <plano.json> <saida.mp4> <saida.srt> [N]
S=/tmp/claude-0/-home-user-editar-videos/0ca601e2-5ead-5526-97c2-0a2240f4e1d5/scratchpad
V=$S/wenv; [ -d $V ] || V=/tmp/claude-0/s/445921001674/scratchpad/wenv; source $V/bin/activate
P=/home/user/editar_videos/pipelines/youtube_meet/longo_meet.py
N=${4:-16}
WK=$(python -c "import json,sys;p=json.load(open(sys.argv[1]));print(f\"{p['proj']}/edit/work_{p['id']}\")" $1)
[ -f $WK/mix.wav ] || python $P $1 audio
seq 0 $((N-1)) | xargs -P 4 -I{} bash -c "[ -f $WK/part{}.ok ] || (python $P $1 render {} $N && touch $WK/part{}.ok && echo PARTE_OK {})"
for k in $(seq 0 $((N-1))); do [ -f $WK/part$k.ok ] || { echo FALTA_PARTE $k; exit 1; }; done
python $P $1 srt $3 > "${3%.srt}_capitulos.txt"
python $P $1 pack $N $2
echo LOTE_OK
