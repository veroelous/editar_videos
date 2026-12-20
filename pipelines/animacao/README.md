# Desenho animado a partir de um curto (voz do Manoel como narração)

Pasta por desenho: `dados.json` (palavras com tempo final + boca) e `cenas.js` (as cenas). O resto é comum em `lib/`.

1. Palavras do curto: `python pipelines/youtube_meet/reel_palco2.py <reel.json> words > <pasta>/palavras.txt`
2. Dados: `python pipelines/animacao/land_rover/prep.py <pasta>/palavras.txt <tmp2>/voz.wav <pasta>/dados.json`
3. Escrever `<pasta>/cenas.js` (ver `academia/`): `CFG` (título, ênfases, início do CTA), `scene(t0, t1, fn)` usando `wt(i)`,
   `cue(t, "pop"|"thud"|...)` para os sons, `ctaScene(...)` e `endScene(...)` no fim.
4. Conferir: `node pipelines/animacao/lib/render.js <pasta> sheet <dir> 0 3 6 ...` e olhar os PNGs.
5. Vídeo: `node pipelines/animacao/lib/render.js <pasta> frames video.mp4`
6. Som: `node ... cues cues.json` → `python pipelines/animacao/lib/sfx.py cues.json voz.wav trilha.wav`
7. Juntar: `ffmpeg -i video.mp4 -i trilha.wav -map 0:v -map 1:a -c:v copy -af "alimiter=limit=0.89:level=false" -c:a aac -b:a 192k -shortest out.mp4`

`land_rover/` é o primeiro desenho, autocontido (anterior à biblioteca).
