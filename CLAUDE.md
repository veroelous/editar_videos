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
| `mokka_ambient_cinematic_soft_light.mp3` | ambiente/cinemático, calmo | 14,2 s | Janelas alumínio preto (2026-12-07); Reel box de banheiro 23/12 (2026-12-20) |

## G2B (vidros, esquadrias e reformas) — recursos compartilhados (juntados em 18/12/2026)
- Os vídeos da G2B usam `pipelines/reels_obra/` (Diário da Reforma, portfólio, logo da G2B, paleta azul da marca) e `pipelines/carrossel/`.
- Todo o arsenal do editor do Manoel abaixo também serve para a G2B: `pipelines/efeitos/fx.py`, `pro.py`, **`motion.py`** (easing, motion blur, pull back, parallax, match cut, track matte, wipe, glitch, mask reveal, split text, grain, glow, SFX sintetizados, círculo à mão…), `pipelines/telas/` (câmera + tela), o `referencias/ACERVO.md` (qual efeito para cada momento) e as análises de referência. **Usar a técnica, nunca a identidade:** na G2B valem o logo, as cores e os contatos da G2B; as funções de `motion.py` aceitam cor e fonte.
- Regras marcadas "D+", "Seu Missias" ou "do Manoel" (encerramento "assista o vídeo completo + inscreva-se", hook Zé Bruno, thumbs, WhatsApp da D+) **não valem** para a G2B, salvo pedido. Valem para todos: vídeo ≤ 380 MiB, checar o áudio, horários em São Paulo, brutos fora do Git, bom gosto do ACERVO.

## Qualidade do áudio: checar e AVISAR antes de editar (regra do usuário, 02/12/2026)
- Logo depois de baixar qualquer vídeo-fonte, rodar `python3 pipelines/efeitos/audio_check.py <fonte> [ini fim] amostra.mp4` no trecho que será usado.
- **Se o laudo não for BOM** (áudio abafado, saturado/clipado, voz distante, eco, ruído), **parar e avisar o usuário antes de qualquer edição**, com o laudo em linguagem simples e a amostra de 20 s do pior trecho, e perguntar se ele quer usar esse material. Ele não assiste a pregação inteira para conferir.
- Também avisar quando o vídeo vier em baixa resolução (ex.: 640×360 do vidIQ).

## Horários (regra do Manoel, 13/12/2026)
- Sempre falar horários no fuso de **São Paulo (America/Sao_Paulo, UTC−3)**. A máquina está em UTC: converter (`TZ=America/Sao_Paulo date`) antes de dizer qualquer hora.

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
- **Capa = 1º quadro (todo vídeo curto, Reels/Shorts, qualquer canal):** o primeiro quadro precisa ser uma boa capa — ele olhando para a câmera, de preferência sério, olhos abertos (sem piscar), boca fechada e reta, imagem nítida, com o título já completo. Na Desenvolve Mais: `pipelines/shorts_desenvolve/capa.py` (`scan` → `sheet` para conferir a olho → `make <sid> <t>`).
- **Encerramento de TODOS os vídeos curtos (regra do Manoel, 14/12/2026, Seu Missias E Desenvolve Mais):** vale para qualquer vídeo curto — Shorts, Reels, TikTok, cortes verticais ou horizontais, de pregação, aula ou qualquer outro conteúdo. Todo vídeo curto sempre termina com um convite para a pessoa **ir ao canal no YouTube assistir o conteúdo completo** e **se inscrever no canal**. Os dois pedidos aparecem juntos no fim, na identidade de cada canal:
  - D+: "Assista o vídeo COMPLETO" no canal + botão/selo **Inscreva-se** (@CanalDesenvolveMais), paleta azul/amarelo; o WhatsApp com palavra-chave continua na descrição;
  - Seu Missias: o mesmo convite no padrão grafite/Instrument Serif, com o nome do canal;
  - o "Comenta PALAVRA" (quando houver) vem antes; o fechamento é sempre canal completo + inscrição. Dar tempo para ler (≥ 2,5 s).
- **Efeitos "pro" (Desenvolve Mais, regra do Manoel 06/12/2026):** `pipelines/efeitos/pro.py` — gradação de cinema, cards de vidro com borda de luz, legenda karaokê, texto atrás dele.
  - **não desfocar o fundo** por padrão: ele sempre prepara o cenário para ser gravável. Desfoque/escurecimento do fundo só se for estritamente necessário (fundo bagunçado, distração); a segmentação continua sendo usada para o texto passar atrás dele;
  - **texto atrás dele só no gancho e em frases de efeito**: ele de um lado da tela (zoom ≥ 1,14) e a frase empilhada do outro, passando só um pouco por trás da cabeça (`pro.depth_text`);
  - **capítulos em tela inteira**, como no vídeo longo (`pro.chapter_full` / `chapter` do `aula.py`), não atrás dele.
- **Desenvolve Mais ≠ Seu Missias:** Shorts da Desenvolve usam `pipelines/shorts_desenvolve/` (paleta azul #2B6BFB + amarelo, legenda `caption2` com mãos na frente, `kinetic_title`, card de vidro, CTA "assista o vídeo completo" + WhatsApp com palavra-chave). Pregações/Seu Missias usam o padrão grafite/Instrument Serif.
- **YouTube longo:**
  - painéis laterais podem usar `glass_panel` (vidro) no lugar do painel creme opaco;
  - versículos e demonstrações no layout `example_template` (16:9 adaptado);
  - etiqueta de seção persistente (`section_tag`).
- **Vídeo-aula (YouTube, bruto já cortado):** pipeline `pipelines/youtube_aula/` — zoom por frase, painel de aula com ícones 3D, frases-chave, capítulos, inscreva-se/curtir animado, card final de 20 s.
- **Pregações (culto no palco), padrão do vídeo "O altar antes dos muros" (culto 18/01/2026):**
  - vídeo longo: `pipelines/youtube_meet/longo_meet.py` com `layout="stage"` (plano de exemplo: `pipelines/youtube_meet/exemplo_build_culto_audio.py`);
  - **não cortar silêncios** (`gap=999`): cortar só conteúdo (conversas paralelas, falas de terceiros, palavrões);
  - fala em **1,15x** (`speed=1.15`, `fps=600/23` → saída a 30 fps);
  - palco em tela cheia como base, zoom suave acompanhando o pregador, painel de vidro do lado oposto, frases e versículos sobre o palco desfocado, capítulos sobreposto, sem trilha (só efeitos), mesma identidade (grafite, Inter + Instrument Serif com itálico dourado);
  - **sincronia:** sempre transcrever o áudio do próprio vídeo-fonte. Se a transcrição veio de outro arquivo, realinhar com `pipelines/youtube_meet/alinha_transcricao.py`;
  - **reels/shorts:** `pipelines/youtube_meet/reel_palco.py` (no máximo 90 s, 1,15x, capa no 1º quadro, legenda sincronizada, CTA "Comenta PALAVRA");
    - **câmera acompanha o pregador (regra do Manoel, 13/12/2026):**
      - se fechar o close nele, o recorte tem que segui-lo quando ele anda de um lado para o outro; a tela nunca pode ficar vazia nem com ele cortado na borda;
      - andando rápido, abrir o plano (amplo, ele aparece andando);
      - o `reel_palco2.py` faz isso com rastreio fino (5/s) nos trechos do reel e plano que abre com a velocidade;
      - conferir com `reel_palco2.py <reel.json> sheet 60` antes de entregar. Se o log disser "AVISO: pregador fora do quadro", cortar esse trecho do reel;
    - escolher **só os trechos com mais potencial de engajamento**: gancho forte nos 3 primeiros segundos, ideia completa sozinha, frase de efeito, contraste, ilustração ou humor;
    - descartar trechos explicativos ou históricos sem aplicação, mesmo que sobrem poucos reels;
    - entregar também título de Shorts e descrição única (Reels e Shorts).
- **NÃO FAZER THUMBNAIL (regra do Manoel, 13/12/2026, vale para todos os canais):** ele faz as thumbs no GPT ("fica muito melhor lá"). Não gastar tempo renderizando thumb. Entregar só:
  - as 3 ideias (conceito, expressão/gesto, texto da thumb ≠ título, palavra-chave em destaque);
  - os tempos dos quadros da gravação que servem de foto, se ajudar (opcional, sem montar a arte);
  - **um prompt pronto para colar no GPT** por versão, no `Informações para publicar.md`.
  Os padrões abaixo (Seu Missias e D+) passam a valer como **guia para as ideias e os prompts**, não para render. Os scripts `thumb_palco.py` / `thumb_dmais2.py` só se ele pedir.
- **Thumb do Seu Missias (padrão do canal, print de 04/12/2026):** `pipelines/thumbnails/thumb_palco.py` — foto real do palco com fundo desfocado e escuro, pregador grande à direita com gesto (braço erguido, celular na mão, apontando), kicker pequeno espaçado (ex.: "JOÃO 15"), linha 1 branca + linha 2 em itálico dourado, fio dourado curto. Nada de recorte flutuando com contorno brilhante nem enfeites. Escolher o quadro varrendo a pregação (rosto de frente, olhos abertos, gesto) e entregar 3 versões para o "Testar e comparar" do YouTube.
- **Thumb da Desenvolve Mais (regra de 06/12/2026, depois do "não me fazem parar"):** `pipelines/thumbnails/thumb_dmais2.py`.
  - varrer a gravação por **emoção forte** (sobrancelha erguida/"sério?", olhos arregalados, mão na cabeça, gesto). Rosto neutro não serve;
  - **cenário visível**, sem desfoque (o cenário conta a história, ex.: o carro), só um degradê escuro do lado do texto;
  - **título = o que a pessoa digita na busca** (pesquisar no vidIQ `keyword_research`, país BR, termos com nexo com a fala; citar volume e data). **Não usar frase do vídeo como título nem como texto da thumb**;
  - **texto da thumb = o que quem pesquisa está sentindo** (a dúvida ou o medo dele). Modelo aprovado pelo Manoel: "Como saber se devo esperar em Deus ou agir?" → "DEVO ESPERAR OU AGIR?"; "Como começar mesmo com medo?" → "VAI COM MEDO MESMO"; "Por que minha vida não sai do lugar?" → "MINHA VIDA NÃO ANDA", até 5 palavras, enorme, sem repetir o título. Palavra-chave em caixa amarela;
  - as 3 versões com conceitos diferentes (expressão e texto), não a mesma foto com outra frase.
- **Tipografia padrão (aprovada pelo Manoel em 18/12/2026, demo de motion: "mantém essas fontes"), D+ e Seu Missias:** só a família Inter + Instrument Serif, cada uma com seu papel (`motion.TIPO`):
  - título de impacto / palavra gigante: **Inter Display Black**;
  - título de seção e título de card: **Inter Display Bold** (com ponto final na cor de acento);
  - legenda e texto corrido: **Inter SemiBold**;
  - kicker, rótulo e texto de apoio: **Inter Medium**;
  - pílulas, botões e @: **Inter Bold**;
  - palavra de ênfase: **Instrument Serif Italic** (maior que o texto em volta).
  Não misturar outras famílias (nada de Montserrat, Bebas, fontes manuscritas em texto). A Caveat fica só para anotações à mão, se pedirem.
- Paletas: `PAL_EBO` (creme/preto/azul #2B6BFB) para o EBO; `PAL_TECH` (azul-marinho, laranja, creme) para conteúdo de tecnologia.

## Hook no padrão Zé Bruno (regra do Manoel, 12/12/2026: Seu Missias E Desenvolve Mais)
Modelo: "Servo ou rei?" (Drive: `servo_ou_rei_preview_720p.mp4` + `SEO_servo_ou_rei.md`, canal Chamados por Deus). Todo vídeo longo abre assim:
1. **Hook de ~60–70 s** (capítulo "0:00 <pergunta/tema>"): montagem das frases mais fortes da própria gravação, de pontos diferentes, em ordem de tensão crescente (provocação → contraste/denúncia → verdade dura). Termina num **corte em suspense**: a última frase para antes da conclusão (ex.: "Se eu quero um Deus para me dar o que eu quero, é porque eu sou—" e corta).
2. **Sem ponte/avatar nos vídeos do Manoel** (Seu Missias e D+, decisão de 12/12/2026): depois do corte em suspense, entra direto o título cinético e a pregação/aula.
3. A pregação/aula começa (leitura do texto ou abertura), sem apresentação lenta.
- Título no padrão **afirmação-mistério** ("A Tentação Oculta de Querer Ser Deus | Pr. Zé Bruno"), 2 alternativas no mesmo padrão; **texto da thumb diferente do título** e mais forte ("O DIABO NÃO QUER / QUE VOCÊ O ADORE").
- Capítulos contam o hook (0:00 hook · ~1:10 início do conteúdo).
- Título, thumb e hook com processo cuidadoso (pesquisa, 3 opções, escolha justificada): é isso que decide o clique.

## Gancho matador em TODO vídeo (meta do canal: DHO no lugar da música)
- **Referência mestre: `referencias/DOCUMENTO_MESTRE_EDITORIAL_Dmais_V2.md`** (prevalece sobre o `ROTEIRO_DHO.md`). Ler antes de editar. O método vale para todo vídeo editado, inclusive pregações do Seu Missias (adaptando a identidade):
  - para material já gravado: propor **3 hooks reais da gravação** (com IN/OUT), pontuar 0–2 em relevância, especificidade, tensão, naturalidade e alinhamento (aprovar ≥ 8/10), e escolher um;
  - **3 combinações título + thumb**, uma principal; promessa em uma frase; o hook cumpre a promessa nos primeiros segundos;
  - mapa de edição com IN/OUT reais; um CTA principal; não inventar fatos, falas, links ou minutagens; citações (ex.: autores) só na tela se verificadas;
  - preencher a **ficha editorial** (seção 14) e o **gate de aprovação** (seção 15) antes do render final; registrar hipótese e revisão D+7/D+28.
- Guia anterior (resumo): `referencias/ROTEIRO_DHO.md`.
- **Vídeo longo:** abrir com **cold open** de 5–15 s com a frase mais forte da gravação (entrada `"hook": true` no início de `cortes.json`), depois título cinético + promessa. Nunca abrir com apresentação, "olá, pessoal" ou contexto lento.
- **Shorts:** os 3 primeiros segundos funcionam sozinhos (frase de impacto + título já na capa); reordenar trechos se a melhor frase estiver no meio.
- Gancho, título e thumb contam a mesma história com palavras diferentes; CTA de comentário cedo (~1–2 min), não só no fim.
- Ao entregar, dizer qual é o gancho escolhido (frase e tempo) e, se a gravação não tiver um gancho forte, sugerir a frase para ele regravar.

## Arquivo "Informações para publicar.md" (antes PUBLICACAO.md) — sempre pronto para colar
- **Nome do arquivo, a partir de 06/12/2026:** `Informações para publicar.md` (pedido do Manoel). Não usar mais `PUBLICACAO.md`.
- **Nunca deixar placeholders** (`[link]`, "coloque aqui"…): o usuário não completa nada. Cada título, descrição e tags em bloco de código pronto para copiar.
- **WhatsApp da Desenvolve Mais:** `https://wa.me/5512991337474?text=PALAVRA` (palavra-chave do vídeo; acentos codificados, ex. `DECIS%C3%83O`). Linha: "💬 Me chama no WhatsApp e escreve PALAVRA:".
- **Link do vídeo longo nos Shorts:** não existe ainda; usar "▶ Vídeo completo no @CanalDesenvolveMais" e orientar a marcar o vídeo completo como **"Vídeo relacionado"**.
- Shorts: título + descrição própria por Short (não uma descrição genérica), ordem sugerida de postagem.
- **Escrito para quem vai publicar (a irmã do Manoel):** passo a passo explicado (arquivos, teste A/B com tabela título × thumb, descrição, tags, comentário fixado, legendas, checklist, Shorts). Modelo: `pipelines/youtube_aula/dmais_1206/Informações para publicar.md`.

## Instruções faladas na gravação ("editor … pronto")
- O usuário pode gravar com erros e dar instruções no meio da fala: começa com **"editor"** e termina com **"pronto"**, com pausa antes e depois.
- Na transcrição, localizar cada "editor … pronto", **executar** o pedido e **remover** a instrução (e as pausas em volta) do vídeo final.
- "corta a parte anterior" = cortar a última frase antes da instrução; "corta desde 'X'" = cortar a partir da palavra X até a instrução. Sem instrução, tomadas repetidas: ficar com a última.
- Pedidos comuns: texto/título na tela, zoom, plim, imagem (Unsplash ou arquivo enviado), "bom corte para Reels" (marcar trecho), "essa é a capa" (usar esse quadro na capa).
- Se uma instrução for ambígua ou a transcrição não estiver clara, perguntar antes de renderizar.
- **"editor, pausa" … "play"**: trecho em que ele lê o roteiro; cortar tudo entre os dois (incluindo as palavras). Sem aviso, cortar também silêncios longos com olhar fora da câmera (leitura), mas manter pausas dramáticas olhando para a câmera. Disfarçar o corte com punch-in/troca de enquadramento.

## Onde ficam as coisas
- `referencias/reels_claude/ANALISE.md`: estilo de edição de referência (reels).
- `referencias/nelmoricalde_meet/ANALISE.md`: estilo "tech premium" (vidro, desfoque, template Exemplo N, badges, CTA de comentário).
- `referencias/nelmoricalde_chatgpt/ANALISE.md`: estilo cinematográfico (objetos na mão, partículas, mockup 3D, card que evolui, bastidor no editor, recap).
- `referencias/ACERVO.md`: **acervo unificado + guia de decisão**.
- `pipelines/efeitos/`: biblioteca de efeitos reutilizável + demo. `motion.py` = termos de motion (easing, motion blur, pull back, parallax, match cut, track matte, wipe, glitch, mask reveal, split text, grain, glow, SFX) + recursos de reel (preço que cai, pausa rapidinho, círculo à mão, card de prompt, salvar post); demo `demo_motion.py`, guia em `referencias/anima_motion/ANALISE.md`.
- `pipelines/reels_claude_style/`: pipeline de reels vertical.
- `pipelines/youtube_longo/`: pipeline de vídeo longo 16:9 + cortes verticais.
- `pipelines/youtube_aula/`: vídeo-aula 16:9 sem cortes (ritmo, painéis didáticos, ícones).
- `pipelines/telas/`: câmera + gravação de tela (tablet/celular/PC) sincronizadas pelo áudio. `compor.py` = 16:9 com 10 layouts que se transformam (demo: `demo_1217/plano.json`); `curto.py` = 9:16 (Reels/Shorts) com 10 formatos, título fixo, legenda karaokê, destaque sobre a tela, recorte dele na frente da tela, grade "comenta o número" e encerramento canal + inscreva-se (demo: `demo_1217/curto.json`; versão 2 com os termos de motion — som em cada movimento, motion blur, wipe, pull back, círculo à mão, grão — em `demo_1217/curto_v2.json`, gerado por `curto_build.py v2`). Os números dos formatos são os que o Manoel usa para escolher.
- `pipelines/reels_meet/`: reel 9:16 a partir de Meet com câmera em miniatura (moldura + super-resolução, trilha e SFX).
- `.claude/skills/rea-video/`: skill **rea-video** (Apache-2.0, JuneYaooo) — engenharia reversa de um vídeo de referência plano a plano (tipo de imagem, legendas/títulos, som, ritmo) e plano de reprodução. Usar quando o Manoel mandar uma referência de estilo. O CLI `rea-video` não está instalado (instalação de pacote de terceiros bloqueada no ambiente); sem ele, fazer a análise à mão seguindo o método (quadros, legendas, ritmo).
- `.claude/skills/youtube/`: skill **claude-youtube** (MIT, AgriciDaniel) — `/youtube thumbnail`, `seo`, `metadata`, `script`, `hook`, `shorts`… Usar `/youtube thumbnail` (+ `references/thumbnail-ctr-guide.md`) para planejar thumbnails e `/youtube metadata` para título/descrição/tags.
- `brutos/`: vídeos brutos e saídas de edição (ignorado pelo git; **some quando o computador da sessão é trocado**).
- `assets/logos/g2b_logo_branco.png`: logo branco da G2B (copie para `brutos/<proj>/logo/1.png`). Original no Drive: G2B GOLFINHO / LOGO GOLFINHO G2B v11.
