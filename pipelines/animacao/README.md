# Desenho animado a partir de um curto (voz do Manoel como narração)

Pasta por desenho: `dados.json` (palavras com tempo final + boca) e `cenas.js` (as cenas). O resto é comum em `lib/`.

Guia completo (estilo, capa, fim, conferência): skill `.claude/skills/desenho-animado/SKILL.md`. Sessão nova: `bash lib/setup.sh <rascunho>`.

1. Palavras da própria voz (já em 1,15x): `asr.py` (em `pipelines/reels_claude_style/`) sobre a voz em 16 kHz → `palavras.json`
2. Dados: `python pipelines/animacao/lib/prep.py voz.wav palavras.json <pasta>/dados.json > <pasta>/palavras.txt` (índice = `wt(i)`)
3. Escrever `<pasta>/cenas.js` (ver `academia/`): `CFG` (título, ênfases, início do CTA), `scene(t0, t1, fn)` usando `wt(i)`,
   `cue(t, "pop"|"thud"|...)` para os sons, `ctaScene(...)` e `endScene(...)` no fim.
4. Conferir: `node pipelines/animacao/lib/render.js <pasta> sheet <dir> 0 3 6 ...` e olhar os PNGs.
5. Vídeo: `node pipelines/animacao/lib/render.js <pasta> frames video.mp4`
6. Som: `node ... cues cues.json` → `python pipelines/animacao/lib/sfx.py cues.json voz.wav trilha.wav`
7. Juntar: `ffmpeg -i video.mp4 -i trilha.wav -map 0:v -map 1:a -c:v copy -af "alimiter=limit=0.89:level=false" -c:a aac -b:a 192k -shortest out.mp4`

`land_rover/` é o primeiro desenho, autocontido (anterior à biblioteca).
