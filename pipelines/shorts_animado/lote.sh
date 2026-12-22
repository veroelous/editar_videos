#!/bin/bash
# lote.sh <fonte> <palavras.json> <modelo> <pasta_trabalho> <acervo> <n>: voz -> trechos em que ele aparece -> quadros dele
set -e; H=$(dirname "$0"); C=$H/linha_da_vida/c$6; O=$4/c$6; mkdir -p $O; echo '{}' > $O/x.json
python3 -c "import json,sys;c=json.load(open('${C}_ele.json'));c.setdefault('ele',[]);json.dump(c,open('$O/x.json','w'))"
python3 $H/prep.py $1 $2 $6 $3 $O $O/x.json so
node $H/render.js ${C}_cenas.js $O $5/pipelines/efeitos/fonts/InstrumentSerif-Italic.ttf ele $O/e.json
python3 -c "import json;c=json.load(open('${C}_ele.json'));c.update(json.load(open('$O/e.json')));json.dump(c,open('$O/x.json','w'))"
rm -f $O/ele/*.webp; python3 $H/prep.py $1 $2 $6 $3 $O $O/x.json 2>/dev/null
