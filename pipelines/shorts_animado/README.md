# Curto animado Desenvolve Mais (ele na tela + animação em tela cheia)

Teste de formato (22/12/2026): "Deus guia quem anda", 48 s, 9:16. Voz original, legendas, cenas animadas (caminho, carro visto de cima, semáforo), efeitos sonoros sintetizados.

- Fonte: `VIdeo Bruto.mp4` no Drive (ID `1IsggdiJnZgyn4FAQhC3F6KatPQVsbjfS`). Áudio: clipagem leve (tratada com `adeclip`); o usuário aprovou editar.
- Depende de `pipelines/efeitos/` (`motion.py`, `fx.py`, fontes), que está no branch `claude/gracious-hamilton-jc8i9z`.
- `build.py <fonte.mp4> <checkout_do_acervo> <saida.mp4> [x t1,t2,...]` (com a lista de tempos, gera só a folha de quadros).
- `capa.py <quadro_em_131.6s.png> <selfie_multiclass.tflite> <pasta>`: capas com e sem rosto (precisa de `libegl1 libgles2`).
- Depois do render: capa A sobreposta nos 12 primeiros quadros e volume −2 dB:
  `ffmpeg -i saida.mp4 -loop 1 -i capa_A_com_rosto.jpg -filter_complex "[0:v][1:v]overlay=enable='lt(n\,12)':shortest=1,format=yuv420p[v]" -map "[v]" -map 0:a -af volume=-2dB -c:a aac -b:a 192k final.mp4`
- Pedido do usuário sobre capas: o 1º quadro tem que chamar a atenção (com ou sem rosto).

## Motor dos 8 curtos de "A linha da vida" (`linha_da_vida/`)
Roteiro: `pipelines/youtube_meet/dmais_1222/CURTOS_ANIMADOS.md` (branch `claude/gracious-hamilton-jc8i9z`), com os tempos em `CURTOS_ANIMADOS_palavras.json`.
1. `prep.py`: voz tratada em 1,15x sem silêncios, tempos das palavras e quadros dele com a imagem original, sem recortar a silhueta (`cN_ele.json` diz os trechos em que ele aparece).
2. `cN_cenas.js`: capa, cenas em SVG e sons do curto; `lib.js` tem as peças comuns (textos, varinha, legenda, encerramento).
3. `render.js ... sheet` gera a folha de quadros para conferir; `fazer.sh` renderiza e junta o som.

## Lote "A linha da vida" (8 curtos)

- `objetos.js`: peças comuns (boi, carro, termômetro, pratos, balança…), carregadas antes das cenas.
- `linha_da_vida/cN_cenas.js`: cena com `h:1` = ele aparece; `render.js … ele` tira daí os trechos a extrair.
- `linha_da_vida/cN_ele.json`: `capa` (s no bruto), `limiar` (dB abaixo da fala para cortar pausa; menor = corta mais), `corta` (trechos a tirar), `segura` (pausas a manter).
- `lote.sh <fonte> <palavras.json> <modelo> <pasta> <acervo> <n>` prepara tudo; depois `fazer.sh` renderiza.
- `linha_da_vida/textos.py <capas> <saida.html>` gera os textos (.md) e a página com botões.
- Faixas e títulos encolhem sozinhos para caber na largura (`slab`, `stamp`, `rise`).
