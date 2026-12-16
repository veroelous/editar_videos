# Regras deste repositório

## Tamanho dos vídeos entregues (regra do usuário, vale para qualquer projeto)
- **Todo vídeo final entregue deve ter no máximo 380 MiB.** O envio de arquivos para o usuário tem limite (já recusou 466 MiB com limite de 400 MiB, e outra vez com 500 MiB). Use 380 MiB como teto, com folga.
- Calcule a taxa de bits **antes** de codificar o produto final, a partir da duração:
  `vídeo_kbps = (380 * 8388.608 / duração_s) - áudio_kbps` (áudio AAC 128 kbps).
  Ex.: 30 min → ~1.600 kbps de vídeo; 10 min → ~5.100 kbps; até ~3 min, CRF 18–20 normalmente já fica abaixo.
- Para vídeos longos use x264 em 2 passes (`-pass 1` / `-pass 2`, `-preset medium`), com `-maxrate` ≈ 2× a taxa e `-bufsize` ≈ 4×.
- Masters intermediários podem ser maiores, mas ficam só em `brutos/` (fora do git) e nunca são o arquivo entregue.
- Confira o tamanho (`ls -l`) antes de enviar. Se passar de 380 MiB, recodifique; não tente enviar.

## Trilhas sonoras (regra do usuário, vale para os próximos vídeos)
- Use **somente** as músicas de `assets/musicas/` (MokkaMusic, "No Copyright"); **alterne** entre elas de um vídeo para o outro e registre qual foi usada na tabela abaixo.
- No roteiro do trabalho/episódio: `MUSIC = "assets/musicas/<arquivo>.mp3"` e `MUSIC_START = <s>` (escolha o início para o refrão/entrada forte cair no fim da capa, ~1,2 s). SFX continuam por cima.
- Créditos: a MokkaMusic pede crédito na descrição ("Music by MokkaMusic"); sugira isso na legenda do post.

| Arquivo | Clima | Entrada forte | Usada em |
|---|---|---|---|
| `mokka_inspiring_corporate_stares_to_the_sky.mp3` | inspirador, corporativo | 16,85 s | Repost instalação de vidro (2026-11-30); EP.03 concretagem (2026-12-14) |
| `mokka_corporate_official.mp3` | corporativo animado, constante | desde ~2 s | Paredão de vidro industrial (2026-12-07) |
| `mokka_future_technologies_pray_for_u.mp3` | tecnológico, forte | 1,70 s | Divisórias em vidro corporativo (2026-12-02); Porta camarão (2026-12-16) |
| `mokka_ambient_cinematic_soft_light.mp3` | ambiente/cinemático, calmo | 14,2 s | Janelas alumínio preto (2026-12-07) |

## Padrões de edição (usar por padrão nas próximas edições)
- **Antes de editar, leia `referencias/ACERVO.md`**: é o guia de decisão (qual efeito para cada momento da fala), com regras de bom gosto e paletas. Escolha os efeitos pelo que a fala pede, não por variedade.
- Biblioteca de efeitos: `pipelines/efeitos/fx.py` (ver o README da pasta). Reúne todas as referências.
- **Toda nova referência de vídeo:** analisar em `referencias/<nome>/ANALISE.md`, acrescentar as técnicas novas ao `ACERVO.md` (com status) e implementar no `fx.py` as que forem reaproveitáveis.
- **Reels:**
  - legenda `caption2` (duas camadas, entrada com desfoque), no peito, com as **mãos passando na frente** (`HandMasker`);
  - título do gancho com `kinetic_title`;
  - listas com `number_badge`, seções com `example_template` + `shrink_to_card`;
  - CTA "Comenta PALAVRA" com `kinetic_title` + `comment_card`;
  - "plim" (`chime`) nas revelações.
- **YouTube longo:**
  - painéis laterais podem usar `glass_panel` (vidro) no lugar do painel creme opaco;
  - versículos e demonstrações no layout `example_template` (16:9 adaptado);
  - etiqueta de seção persistente (`section_tag`).
- Paletas: `PAL_EBO` (creme/preto/azul #2B6BFB) para o EBO; `PAL_TECH` (azul-marinho, laranja, creme) para conteúdo de tecnologia.

## Onde ficam as coisas
- `referencias/reels_claude/ANALISE.md`: estilo de edição de referência (reels).
- `referencias/nelmoricalde_meet/ANALISE.md`: estilo "tech premium" (vidro, desfoque, template Exemplo N, badges, CTA de comentário).
- `referencias/nelmoricalde_chatgpt/ANALISE.md`: estilo cinematográfico (objetos na mão, partículas, mockup 3D, card que evolui, bastidor no editor, recap).
- `referencias/ACERVO.md`: **acervo unificado + guia de decisão**.
- `pipelines/efeitos/`: biblioteca de efeitos reutilizável + demo.
- `pipelines/reels_claude_style/`: pipeline de reels vertical.
- `pipelines/youtube_longo/`: pipeline de vídeo longo 16:9 + cortes verticais.
- `brutos/`: vídeos brutos e saídas de edição (ignorado pelo git; **some quando o computador da sessão é trocado**).
- `assets/logos/g2b_logo_branco.png`: logo branco da G2B (copie para `brutos/<proj>/logo/1.png`). Original no Drive: G2B GOLFINHO / LOGO GOLFINHO G2B v11.
