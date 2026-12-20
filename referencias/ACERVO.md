# Acervo de efeitos e guia de decisão

Consolidado das referências:
- **R1** `reels_claude`: tipografia chapada (creme, preto e azul), palavra-herói atrás da cabeça, cartões em tela cheia.
- **R2** `nelmoricalde_meet`: desfoque, vidro, template "Exemplo N", badges, toasts, demo de interface.
- **R3** `nelmoricalde_chatgpt`: objetos na mão, partículas, mockup 3D, card que evolui, bastidor no editor, recap.

Status: ✅ implementado em `pipelines/efeitos/fx.py` · 🟡 parcial · ⬜ catalogado (implementar quando for usado pela primeira vez).

---

## 1. Guia de decisão: o que a fala pede → qual efeito usar

| Quando a fala… | Use | Ref | Status |
|---|---|---|---|
| **Abre o vídeo** (gancho) | Título cinético letra a letra no topo + legenda em 2 camadas | R2/R3 | ✅ `kinetic_title`, `caption2` |
| Tem **uma palavra que é a tese** ("impossível", "dinheiro") | Palavra-herói gigante atrás da cabeça (se houver espaço acima) | R1 | ✅ (compose do reels) |
| **Nega/corrige** algo ("não é sobre dinheiro") | Risco azul na palavra, ou ✕ vermelho sobre um objeto | R1/R3 | ✅ risco · ✅ `strike_x` |
| Cita um **número impressionante** ("4 bilhões", "50%") | Kicker + número gigante amarelo/creme no topo; contador animado em tela cheia, se couber | R1/R3 | 🟡 título ✅ · contador ✅ (reels) |
| Diz **"muita gente / muita coisa"** | Chuva de cartões que converge numa esfera entre as mãos | R3 | ✅ `cards_to_sphere`, `disintegrate` |
| **Enumera** ("primeiro, dois, três") | Badge numérico no canto + contagem nos dedos; se cada item tem exemplo, use o template de lista | R2/R3 | ✅ `number_badge`, `example_template` |
| **Explica como algo funciona** / mostra produto | Interface recriada e animada, sincronizada com a palavra (digitação, itens em cascata) | R2/R3 | 🟡 (cards no reels e no longo) |
| Mostra **resultado num celular/app** | Mockup de celular 3D na mão ou ao lado; troca de tela girando no eixo Y | R3 | ✅ `phone_mockup`, `y_flip` |
| Fala de **um objeto que muda de estado** ao longo da frase | Card que evolui (foto → selo → badge → tira) em vez de trocar de gráfico | R3 | ✅ `evolving_card` |
| Cita **versículo/referência/fonte** | Card de versículo (vidro ou creme) no topo + pessoa em card embaixo (R2), ou painel lateral (16:9) | R1/R2 | ✅ |
| Dá um **aviso / ressalva** | Lista de chips no canto ("1 Em teste…") ou toast com ponto pulsando | R2 | ✅ `chip_list`, `toast` |
| Entra num **bloco de opinião** ("minha aposta") | Etiqueta persistente no canto enquanto durar o bloco | R2 | ✅ `section_tag` |
| **Algo está sendo gerado / processado** | Painel de vidro translúcido sobre o vídeo | R2 | ✅ `glass_panel` |
| Fala de **novidade chegando / lançamento** | Notificação push descendo do topo | R3 | ✅ `push_notification` |
| Usa uma **metáfora** ("a ata acabou") | Objeto ilustrado que sofre a ação (riscado, picotado, quebrado) | R2 | ⬜ |
| Mostra **bastidor / "como foi feito"** | Quadro perde a cor, inclina e recua para dentro de uma interface | R3 | ⬜ |
| **Revela** algo importante | "Plim" + objeto que pipoca (overshoot) ou objeto flutuando sobre a mão | R2 | ✅ `chime`, `object_float` |
| **Muda de assunto** (Reels) | Desfoque → encolher para card (entrar em demo) e o inverso para sair | R2 | ✅ `shrink_to_card` |
| **Muda de assunto** (YouTube) | Cartão de capítulo numerado (tela cheia curta) | R1 | ✅ (pipeline longo) |
| **Recapitula** antes do final | Elementos do vídeo em órbita ao redor da pessoa, com linhas de velocidade | R3 | ✅ `orbit_recap` |
| "Eu **só fiz X**" (contraste antigo × novo) | UI apoiada nas mãos: o antigo riscado em uma, o novo com ✓ na outra | R3 | 🟡 `strike_x` (falta apoiar nas mãos) |
| **Ensina** em vídeo-aula (explica, compara, lista, conta história) | Painel de aula: pessoa encolhe para card à direita; painel de vidro à esquerda com itens (ícone 3D + texto, numerados, chips, balões, diagrama) entrando na palavra | Aula | ✅ `youtube_aula/aula.py` (`compose_panel`) |
| Diz uma **frase-tese** curta ("estar ocupado não é estar avançando") | Card de vidro embaixo, linha branca + linha dourada, plim | Aula | ✅ `draw_statement` |
| Usa uma **metáfora simples** ("apagar incêndio", "cabeça de dono") | Emoji 3D com brilho + rótulo, ao lado do rosto | Aula | ✅ `draw_pop` |
| Precisa de **ritmo** em fala longa sem cortes | Zoom por frase: aberto ↔ médio a cada ~7 s; *punch-in* rápido nas frases enfáticas | Aula | ✅ `zoom_at` |
| Pede **inscrição/curtida** | Botão "Inscreva-se" com cursor clicando → "Inscrito ✓" + sino balançando + joia | Aula | ✅ `draw_subscribe` |
| **CTA** | Título "COMENTA / PALAVRA" + comentário fixado simulado; saída com letras se espalhando | R2/R3 | ✅ `kinetic_title(exit_t)`, `comment_card` |

## 2. Regras de bom gosto (valem para tudo)
1. **Uma ideia visual por vez.** Nunca dois elementos novos entrando no mesmo instante; espaçar ~0,3 s.
2. **Toda entrada sincronizada com a palavra falada.** O elemento chega 1–3 frames antes da palavra.
3. **Reaproveite o objeto** (card que evolui) em vez de empilhar gráficos novos.
4. **Densidade conforme o formato:** Reels, algo novo a cada 0,5–1,5 s; YouTube longo, um elemento de destaque a cada 20–60 s, e o resto do tempo a pessoa limpa na tela.
5. **No máximo 2 cores de acento** por vídeo (ex.: EBO = azul + creme; tech = laranja/amarelo + verde-água).
6. **Legenda nunca sob objetos.** Legenda no peito, UI no terço superior ou nas laterais. Mãos podem passar na frente da legenda.
7. **Easing sempre** (ease-out para entrar, overshoot leve para "pop"). Nada linear.
8. **Respeite o enquadramento:** sem espaço acima da cabeça, nada de título atrás da cabeça. Use o título na frente, no topo, menor.
9. **Conteúdo sério (estudo bíblico):** prefira os efeitos "limpos": legenda em 2 camadas, cards de versículo, badges, vidro, capítulos. Use **com parcimônia** os efeitos de espetáculo (partículas, esfera, órbita): só em ganchos e recapitulações.

## 3. Paletas
| Nome | Uso | Fundo | Acento 1 | Acento 2 | Bordas |
|---|---|---|---|---|---|
| `PAL_EBO` | EBO / conteúdo bíblico | creme #F2EEE6 / escuro #0A0A0E | azul #2B6BFB | creme | branco |
| `PAL_TECH` | tecnologia/IA | azul-marinho #0C0C1C | laranja #E8734A | creme #F3E3B0 | roxo #8460FF |
| `PAL_GOLD` | impacto/números (R3) | quarto desfocado | amarelo-ouro #F5C542 | branco | verde-água #5EE6C8 |

### Tipografia padrão (aprovada em 18/12/2026, D+ e Seu Missias)
| Papel | Fonte |
|---|---|
| Título de impacto / palavra gigante (track matte, mask reveal, preço) | Inter Display Black |
| Título de seção / título de card | Inter Display Bold (ponto final na cor de acento) |
| Legenda e texto corrido | Inter SemiBold |
| Kicker, rótulo, apoio | Inter Medium |
| Pílula, botão, @ | Inter Bold |
| Ênfase dentro da frase | Instrument Serif Italic (~1,35× o tamanho do texto) |
No código: `motion.TIPO` + `motion.font(papel, tamanho)`.

## 4. Aprendizados de produção (por tipo de material)
| Material | O que fazer | Onde |
|---|---|---|
| Vídeo longo 16:9 → Shorts | Recorte 9:16 por segmento, centrado na mediana do rosto (OpenCV a 2 fps); título no espaço de parede acima da cabeça; cards de vidro na parte de baixo; legenda no peito com as mãos na frente | `pipelines/shorts_desenvolve/` |
| Selfie vertical (rosto ocupa o quadro) | Objetos no peito e nas laterais, nunca na altura do rosto; órbita com `front_layer` | `pipelines/efeitos/README.md` |
| Gravação de Meet | Detectar layout (participante vertical vs. câmera principal); participante com fundo desfocado; cortar pedidos pessoais | `pipelines/youtube_longo/` |
| Títulos letra a letra | Corrigido: `kinetic_title` alinha as letras pela linha de base (`text_sprite(ref=...)`); antes as acentuadas desciam | `fx.kinetic_title` |
| Vídeo-aula já cortada pelo autor (16:9) | Não cortar; acelerar a fala (1,15x com `atempo`); títulos cinéticos embaixo sobre degradê (no topo cobrem o rosto quando há zoom); painéis seguidos se emendam sem voltar à tela cheia | `pipelines/youtube_aula/` |
| Meet com slide (câmera em miniatura) → Reel | Rosto ampliado x4 com super-resolução numa moldura limpa; **estilo elegante** (grafite + grão, Inter + Instrument Serif itálico dourado, 1 acento, sem emojis/neon/carimbos); blocos editoriais sincronizados à fala; **quadro 0 = capa**; trilha piano/pad com ducking | `pipelines/reels_meet/` |
| Pedido de "elegante, não brega" | Evitar: fundo com estrelas/partículas, neon, emojis 3D, carimbos vermelhos, raios/explosões, muitas cores. Usar: fundo liso com grão, serifa + sans, um acento, traços finos, entradas suaves com desfoque | `pipelines/reels_meet/estilo.py` |

## 5. Efeitos "pro" de destaque do palestrante (`pipelines/efeitos/pro.py`, 06/12/2026, status: **em teste**, prévia em `dmais_1206`)
| Técnica | Quando usar | Função |
|---|---|---|
| Subject pop | **Só se estritamente necessário** (regra do Manoel: ele prepara o fundo para ser gravável; por padrão não desfocar). Quando usar: fundo levemente desfocado, mais escuro e menos saturado, pessoa nítida com luz de recorte quente | `pro.Segmenter` + `pro.Look` |
| Texto atrás do palestrante | **Só** no gancho e em frases de efeito (nunca em capítulo: capítulo é `pro.chapter_full`, tela inteira). Enquadrar com o rosto de um lado (zoom ≥ 1,14) e empilhar o texto do outro, passando só um pouco por trás da cabeça | `pro.depth_text` |
| Gradação de cinema + vinheta + grão | Acabamento geral (sutil) | `pro.Look.finish` |
| Card de vidro com Border Beam (estilo 21st.dev/Magic UI) | Frases-chave, lower third; o card fica do lado oposto ao rosto | `pro.beam_card` |
| Text Shimmer | Linha dourada dos cards e títulos de profundidade | `pro.shimmer` |
| Legenda karaokê | Palavra falada em amarelo; esconder quando houver card com o mesmo texto | `pro.karaoke` + `pro.phrases` |
| Light leak | Transição de capítulo e virada gancho → título | `pro.light_leak` |

## 6. Referências snapgram (11/12/2026, `referencias/snapgram_2026_12/ANALISE.md`), status: **em teste**
R4 = pregação em tela cheia (ref. A, nova identidade dos curtos do Seu Missias) · R5 = lista com cartas e prova (ref. B, Desenvolve Mais).
| O que a fala pede | Efeito | Ref | Função |
|---|---|---|---|
| Pregação no palco → Reel | Recorte 9:16 do palco em tela cheia; troca de enquadramento (fechado/médio/aberto) a cada frase de 1–3 s; desfoque de lente nas bordas e na base; gradação quente | R4 | ✅ `fx.lens_edge_blur` |
| **Frase de efeito** na pregação | Frase empilhada no peito: sans pequeno + palavra-chave em serifa itálica gigante + palavra final em black gigante, cada linha entra na palavra | R4 | ✅ `fx.stack_phrase` |
| Virada forte / clímax | Flash branco (superexposição) ou 2–3 quadros invertidos | R4 | ✅ `fx.flash` (usar no máx. 1–2 por reel) |
| Final pedindo para seguir | Cartão de perfil com cursor clicando "Seguir" → "Seguindo" | R4 | ✅ `fx.follow_card` |
| **Lista de itens a revelar** ("4 certificados") | Cartas "?" que viram e mostram cada item | R5 | ✅ `fx.flip_cards` |
| Benefício curto de um item | Pílula translúcida com ✓ | R5 | ✅ `fx.check_pill` |
| **Prova** (site, print) | Tela cheia preta com título + print em card e caixa de destaque roxa que anda pelos pontos citados | R5 | ✅ `fx.highlight_box` |

## 7. Termos de motion (18/12/2026, `referencias/anima_motion/ANALISE.md`), status: ✅ implementado em `pipelines/efeitos/motion.py`
Demo com tudo: `pipelines/efeitos/demo_motion.py` (9:16, D+). Os nomes são os termos que o Manoel pode usar ao pedir ("põe um match cut aqui").
| O que a fala pede | Efeito | Função |
|---|---|---|
| Qualquer movimento de elemento | **Easing** (sai devagar, acelera, freia; `back`/`spring` para "pop") | ✅ `motion.ease`, `motion.spring` |
| Algo rápido entrando/saindo, troca de título | **Motion blur** proporcional à velocidade | ✅ `motion.move`, `motion.motion_blur` |
| Revelar o contexto ("olha o tamanho disso") | **Pull back**: começa no detalhe e abre até o todo | ✅ `motion.pullback` |
| Cena estática que precisa de vida (foto, fundo) | **Parallax**: camadas em velocidades diferentes | ✅ `motion.parallax` |
| Passar de uma ideia para outra que "rima" visualmente | **Match cut**: a forma que fecha uma cena abre a próxima | ✅ `motion.match_cut` |
| Palavra-tema que abre a próxima cena | **Track matte**: vídeo dentro das letras, que crescem até a tela cheia | ✅ `motion.track_matte` |
| Virar a página, antes → depois | **Wipe** diagonal com borda de acento | ✅ `motion.wipe` |
| Mudança brusca, "mas atenção" (com parcimônia; nunca em pregação) | **Glitch** de corte | ✅ `motion.glitch_cut` |
| Palavra-chave nascendo | **Mask reveal**: sobe detrás de um fio | ✅ `motion.mask_reveal` |
| Legenda/frase no ritmo da voz (lista de dicas) | **Split text**: palavra a palavra, chave na cor de acento, ênfase em serifa itálica | ✅ `motion.split_text` |
| Acabamento de todo gráfico chapado | **Grain** sutil (4–6) | ✅ `motion.grain` |
| Puxar o olho para o principal | **Glow** (bloom) no elemento | ✅ `motion.glow`, `motion.glow_sprite` |
| Peso nos movimentos | **SFX** sintetizados: whoosh, pop, click, hit, glitch, tick, riser, swipe | ✅ `motion.SFX` + `motion.mix` |
| Vídeo de lista/termos por seções | Título de seção "(05) kicker / Título." com saída borrada | ✅ `motion.section_title` |
| Oferta, "de graça", "isso custa caro" | Preço riscado caindo para R$0 | ✅ `motion.price_drop` (no máx. 1 por vídeo) |
| Retenção no meio do reel + pedido de seguir | "Pausa rapidinho" + pílula-adesivo "combinado?" | ✅ `motion.pause_break` + `motion.sticker_pill` (+ `fx.follow_card`) |
| Destacar UMA palavra na tela | Círculo desenhado à mão | ✅ `motion.hand_circle` |
| Recap de termos/passos | Card de prompt digitando + chips acendendo | ✅ `motion.prompt_card` |
| CTA "salva pra depois" | Mockup de post com o ícone de salvar mudando de estado | ✅ `motion.post_save` (antes do encerramento canal + inscrição) |

## 8. Desenho animado a partir da pregação (20/12/2026, `referencias/animacao_biblica/ANALISE.md`), status: **em teste**
- Pipeline `pipelines/animacao/land_rover/` (exemplo: curto "Jesus não subiu ao céu de Land Rover"): cenas em SVG desenhadas em código
  (`anim.html`), renderizadas no Chromium a 15 desenhos/s (`render.js`), voz do próprio curto como narração (`voz.wav` do `reel_palco2`),
  efeitos sonoros sintetizados nos cortes (`sfx.py`). Personagem do Manoel: cabelo curto escuro, óculos, camiseta verde-acinzentada, microfone.
- **Biblioteca comum (20/12, para os próximos):** `pipelines/animacao/lib/` — `base.js` (personagem com poses e objetos na mão: copo, comprimido,
  Bíblia, cesta, halter; versão "maromba" com juba; sentado; irmã da igreja; leão, vaca, grilo, academia, mercado, quadro-negro, igreja, água, maionese),
  `page.html`, `render.js <pasta> sheet|frames|cues`, `sfx.py` (sons marcados com `cue()` nas cenas). Cada desenho é só uma pasta com `dados.json`
  (de `land_rover/prep.py`) e `cenas.js`. Exemplos: `academia/` (curto 05), `lembra/` (07), `agua/` (06).
- Quando usar: trecho com **ilustração, contraste ou humor** que dá para "mostrar" (carro, helicóptero, igreja da prosperidade); fonte com imagem
  fraca (live de baixa resolução) ganha muito com o desenho.
- Regras: traço tremido + cores chapadas; troca de plano a cada 2–4 s; sobrancelhas contam a emoção; cenas sérias em silhueta/luz;
  nada de caricatura de Jesus; legenda e encerramento na identidade do canal (Comenta PALAVRA → canal completo + Inscreva-se).
