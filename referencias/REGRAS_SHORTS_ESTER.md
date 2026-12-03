# Regras dos vídeos curtos — Ester Nunes | Simples Assim

Ajustadas por decisão do cliente em 03/12/2026 (3ª versão do layout). Onde houver conflito com o Manual
Mestre v1.0 (fontes, layout, motions, efeitos sonoros), **vale este arquivo para os shorts**.
O resto do manual segue valendo.

## Princípio
O olho tem **um só lugar para ler**: a legenda, embaixo. O topo é fixo, básico e calmo. Nada de frases
entrando em cima enquanto a legenda passa embaixo.

## Formato
- 9:16, 1080×1920 (prévia 720×1280). Fala a **1,10x** no geral.
- Shorts ≤ 59 s; Reels ≤ 90 s. Gancho nos primeiros 3 s.
- Vídeo da Ester no meio, com **margem lateral (33 px), cantos arredondados (30 px) e sombra suave**;
  recorte 972×1080 do bruto, seguindo o rosto. Proporção fixa (vídeo ≈ 1014×1127 px, topo em y=353).
- Nunca espelhar, reconstruir nem aplicar filtro de beleza na Ester. Nada cobre rosto, mão ou utensílio.
  Sem zoom/punch-in no vídeo (corta braços e mãos).

## Fundo: véu translúcido sobre o próprio vídeo desfocado (dá profundidade sem distrair)
Alternar os dois temas de corte em corte: **01 A · 02 B · 03 A · 04 B · 05 A · 06 B…**
(campo opcional `"tema"` no `cortes.json` força um tema).
- **A — papel creme translúcido:** véu creme `#F5EBDD` 80 % · título e legenda em café `#57392F` · palavra falada em terracota `#B96E50`.
- **B — café profundo:** véu café `#57392F` 72 % · título e legenda em creme `#F5EBDD` · palavra falada em terracota-claro `#E8A383`.

## Topo (fixo)
- Rótulo pequeno "SIMPLES ASSIM" (Archivo, espaçado) + **título do corte** o vídeo inteiro + linha curta terracota `#B96E50`.
- É também a **capa**: o 1º quadro já mostra o título completo.
- Fonte: **Archivo normal** (Regular) em CAIXA-ALTA; **Archivo Bold** nas palavras em destaque (marcar `*palavra*` em `cortes.json`).
- **Sem frases de impacto** entrando durante o vídeo.
- Nos **últimos 3 s**, a **pergunta final** (CTA) entra no lugar do título, por fade (mesma fonte e posição). Uma só pergunta ou convite; sem WhatsApp/@.

## Legenda (embaixo)
- **Source Serif 4** (Semibold), palavra a palavra; palavra falada na cor de destaque do tema.
- Até 2 linhas, ~30 caracteres, sem caixa-alta permanente. Não cobre rosto nem mãos.

## Motions
- Cada bloco de legenda entra com zoom curto (92→100 %) e fade rápido.
- Pergunta final entra por fade com leve subida (26 px); palavras em Bold dão um pequeno pulo.
- O topo não se mexe durante o vídeo.

## Efeitos sonoros (síntese própria em `assets/sfx/`, gerados por `pipelines/ester/gen_sfx.py`)
- `whoosh` suave na abertura do título e `ding` suave na pergunta final. Sem efeito por legenda.
- Sempre **discretos** (~12 dB abaixo da voz): a voz tem prioridade e o assunto é emocional.
- Mixados antes do loudnorm, para a medição já incluí-los.

## Áudio
- −14 LUFS integrado nos shorts, true peak ≤ −1 dBTP (alvo −1,5). Highpass 80 Hz, compressor leve.
- Trilha musical (`assets/musica/`) **só** quando o cliente disser onde usar.

## Fluxo e aprovação
1. `transcribe.py` (Parakeet) → `cortes.json` (trechos, título, pergunta) → `build.py --preview`.
2. Prévia 720p aprovada pelo cliente **antes** do render final 1080p.
3. Nada é publicado automaticamente. Brutos e renders ficam fora do Git (`previas/` e `edit/` ignorados).

## Fontes (arquivos em `assets/fontes/`, licença OFL)
- `Archivo-Regular.ttf` / `Archivo-Bold.ttf`: instâncias estáticas do Archivo variável (wght 400 / 700, wdth 100).
- `SourceSerif4-Semibold.ttf`: instância estática do Source Serif 4 (wght 600, opsz 24).
- Originais variáveis estão no Drive do cliente (`Archivo[wdth,wght].ttf`, `SourceSerif4[opsz,wght].ttf`).
- A fonte "Literature" citada para o Seu Missias **não foi usada**: o arquivo não foi encontrado.
