# Regras dos vídeos curtos — Ester Nunes | Simples Assim

Ajustadas por decisão do cliente em 03/12/2026. Onde houver conflito com o Manual Mestre v1.0
(fontes, motions, efeitos sonoros), **vale este arquivo para os shorts**. O resto do manual segue valendo.

## Formato
- 9:16, 1080×1920 (prévia 720×1280). Fala a **1,10x** no geral.
- Shorts ≤ 59 s; Reels ≤ 90 s. Gancho nos primeiros 3 s.
- Layout: vídeo no meio (recorte 972 px de largura, rosto seguido), faixa **superior** e **inferior** com fundo desfocado em café/terracota.
- Nunca espelhar, reconstruir nem aplicar filtro de beleza na Ester. Nada cobre rosto, mão ou utensílio.

## Faixa superior (útil o vídeo inteiro)
1. **Título** (capa): aparece já no 1º quadro, ~4,2 s, depois sai.
2. **Frases de impacto**: entram logo após o título, uma após a outra, citando a fala (ficam até a próxima entrar, máx. 6 s).
3. **Pergunta final** (CTA): cartão creme nos últimos 3 s. Uma só pergunta ou convite, sem WhatsApp/@.
- Fonte: **Archivo normal** (Regular) em CAIXA-ALTA; **Archivo Bold** nas palavras em destaque (marcar com `*palavra*` no `cortes.json`).
- Cor: creme `#F5EBDD` com contorno café `#57392F`; linha fina terracota `#B96E50` acima do texto.

## Faixa inferior
- Legenda palavra a palavra em **Source Serif 4** (Semibold), creme; palavra falada em terracota-claro `#E8A383`.
- Até 2 linhas, ~30 caracteres, sem caixa-alta permanente.

## Motions (animação de texto)
- Título: sai com fade; palavras em Bold dão um pequeno "pulo" (escala 100→108→100).
- Frases: sobem ~38 px com leve zoom (94→100%) e fade; a linha terracota "cresce" da esquerda para a direita.
- Legenda: cada bloco entra com zoom curto (90→100%) e fade rápido.
- Cartão final: cresce na vertical (40→100%).
- Não aplicar zoom/punch-in no vídeo da Ester (corta braços e mãos).

## Efeitos sonoros (síntese própria em `assets/sfx/`, gerados por `pipelines/ester/gen_sfx.py`)
- `whoosh`: entrada do título. `pop`: entrada de cada frase. `ding`: pergunta final.
- Sempre **discretos**: ~12 dB abaixo da voz; a voz tem prioridade e o assunto é emocional (nada de impacto/boom).
- Mixados antes do loudnorm, para a medição já incluí-los.

## Áudio
- −14 LUFS integrado nos shorts, true peak ≤ −1 dBTP (alvo −1,5). Highpass 80 Hz, compressor leve.
- Trilha musical (`assets/musica/`) **só** quando o cliente disser onde usar.

## Fluxo e aprovação
1. `transcribe.py` (Parakeet) → `cortes.json` (trechos, título, frases, pergunta) → `build.py --preview`.
2. Prévia 720p aprovada pelo cliente **antes** do render final 1080p.
3. Nada é publicado automaticamente. Brutos e renders ficam fora do Git (`previas/` e `edit/` ignorados).

## Fontes (arquivos em `assets/fontes/`, licença OFL)
- `Archivo-Regular.ttf` / `Archivo-Bold.ttf`: instâncias estáticas do Archivo variável (wght 400 / 700, wdth 100).
- `SourceSerif4-Semibold.ttf`: instância estática do Source Serif 4 (wght 600, opsz 24).
- Originais variáveis estão no Drive do cliente (`Archivo[wdth,wght].ttf`, `SourceSerif4[opsz,wght].ttf`).
- A fonte "Literature" citada para o Seu Missias **não foi usada**: o arquivo não foi encontrado.
