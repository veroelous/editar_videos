# Como funciona o editor (para replicar em outro canal)

Documento de referência sobre como o Claude edita os vídeos deste projeto: o que faz, em que ordem, com quais ferramentas e regras.
Foi escrito para servir de base a um editor para o canal da Ester. **Tudo o que é identidade do canal está separado na seção 8**:
é o que se troca. O processo, as ferramentas e as regras de qualidade (seções 1–7 e 9) valem para qualquer canal.

---

## 1. O que o editor é

Um assistente (Claude Code) trabalhando num computador na nuvem, com um repositório Git (`editar_videos`) que guarda:
- **regras** (`CLAUDE.md`): tudo o que o usuário já pediu e vale para sempre (tamanho máximo, capa, gancho, publicação…);
- **referências** (`referencias/`): análises de vídeos de referência, o acervo de efeitos com o "quando usar", o documento mestre editorial;
- **pipelines** (`pipelines/`): programas em Python que cortam, compõem os gráficos quadro a quadro e montam o áudio;
- **planos de cada vídeo** (`pipelines/.../<projeto>/`): o "roteiro de edição" em código (cortes, capítulos, frases na tela, versículos, reels).

Os vídeos brutos e as saídas ficam em `brutos/` (fora do Git, porque são grandes). Tudo o que é decisão (planos, scripts, fichas, textos)
é salvo no Git, para a próxima sessão continuar de onde parou.

**Entrada:** um link (Google Drive, YouTube via vidIQ) ou arquivo, mais um pedido ("vídeo longo + shorts", "cortes de até 90 s…").
**Saída:** vídeo longo (MP4 ≤ 380 MiB), cortes verticais 9:16, legendas `.srt`, capítulos e um `Informações para publicar.md` pronto para colar.

---

## 2. O fluxo, do link à entrega

| # | Etapa | O que acontece | Ferramenta |
|---|---|---|---|
| 1 | **Baixar** | Drive: download direto (link "qualquer pessoa com o link"). YouTube: importação pelo vidIQ (o download direto é bloqueado na nuvem). | `curl`, vidIQ |
| 2 | **Conferir a fonte** | Duração, resolução, fps, rotação. **Laudo do áudio** (abafado, saturado, eco, ruído, voz baixa). Se não estiver BOM ou se for baixa resolução, **para e avisa** com amostra de 20 s. | `ffprobe`, `audio_check.py` |
| 3 | **Transcrever** | Palavra por palavra, com início e fim de cada palavra, do áudio do próprio arquivo. | Parakeet TDT (sherpa-onnx) + refinamento |
| 4 | **Ler e mapear** | Lê a transcrição inteira e marca: início e fim do conteúdo, instruções faladas ("editor… pronto", "editor, pausa… play"), tomadas repetidas, problemas técnicos, conversas paralelas, silêncios de leitura. | leitura + scripts de busca de frases |
| 5 | **Ficha editorial** | 3 ganchos reais da gravação (com IN/OUT e nota 0–10), 3 combinações título + thumb, promessa, CTA principal, mapa de cortes, capítulos, ideias de cortes curtos, checklist (gate). | documento mestre editorial |
| 6 | **Aprovação** | Mostra ao usuário a lista de cortes, capítulos, gancho e reels **antes** de renderizar. | — |
| 7 | **Plano** | Transforma a ficha em código: trechos mantidos, bloco do gancho na abertura, capítulos ancorados em frases, eventos na tela ancorados em palavras. | `build.py` / `roteiro.py` / `cortes.json` |
| 8 | **Prévia** | Renderiza 9–18 quadros soltos e confere a olho (texto cortado, sobreposição, legibilidade). | modo `frames` |
| 9 | **Render** | Compõe cada quadro (vídeo + gráficos) em 4 partes paralelas. | Python + PIL + ffmpeg |
| 10 | **Áudio** | Voz limpa (filtro passa-alta, redução de ruído, compressor) nivelada (−14 LUFS reels; −16 longo) + efeitos sonoros discretos nos eventos. | ffmpeg `loudnorm` |
| 11 | **Empacotar** | Junta as partes + áudio e codifica em 2 passes com taxa calculada para ficar ≤ 380 MiB. Confere tamanho, duração, movimento (sem trecho congelado) e silêncios. | x264 2-pass, `mpdecimate`, `silencedetect` |
| 12 | **Cortes curtos** | Escolhe trechos de maior potencial, monta reels/shorts 9:16 com capa no 1º quadro, legenda sincronizada e CTA. | `reel_palco.py`, `shorts.py`, `capa.py` |
| 13 | **Publicação** | `Informações para publicar.md` sem nenhum campo para completar: títulos, thumb, descrição com capítulos, tags, comentário fixado, título e descrição de cada corte, ordem de postagem. | — |
| 14 | **Entrega** | Envia os arquivos, faz commit e push de planos e scripts. | Git |

---

## 3. Ferramentas técnicas (stack)

- **ffmpeg / ffprobe**: decodificar, cortar com precisão de quadro, acelerar (1,15x com `setpts` + `atempo`), nivelar áudio, codificar.
- **Python** com **Pillow** (desenho de gráficos e texto), **NumPy** (áudio, máscaras), **MediaPipe** (rosto, olhar, piscada, boca, mãos e silhueta), **OpenCV**.
- **Transcrição**: modelo Parakeet TDT 0,6B (multilíngue) via sherpa-onnx, roda local; depois um refinamento dos tempos de cada palavra.
- **Fontes**: Inter / Inter Display (títulos e interface), Instrument Serif com itálico (identidade das pregações), Caveat (letra de mão, exercícios).
- **Ícones 3D**: Fluent 3D Emoji (licença MIT).
- **Conectores**: Google Drive (busca e metadados; download pelo link; o conector só sobe arquivos de até 10 MB), vidIQ (importar do YouTube, pesquisa de títulos), Unsplash (imagens).

---

## 4. Formatos e pipelines

| Formato | Pipeline | Características |
|---|---|---|
| **Vídeo-aula / talking head 16:9** (YouTube) | `pipelines/youtube_aula/` (`corta.py` → `aula.py` → `audio_aula.py` → `pack_aula.sh`) | corta erros e silêncios de leitura; zoom alternado por frase; troca seca de enquadramento nos cortes (esconde o pulo); painel didático de vidro com ícones; folha de papel com escrita à mão; capítulos; frase-chave; inscreva-se animado; comentário fixado; card final de 20 s |
| **Shorts a partir do longo** (9:16) | `pipelines/shorts_desenvolve/` (`shorts.py`, `capa.py`) | recorte 9:16 centrado no rosto; título cinético no topo; legenda em duas camadas no peito **com as mãos passando na frente**; card de vidro com a frase-chave; números 1-2-3; CTA final |
| **Pregação no palco 16:9** | `pipelines/youtube_meet/longo_meet.py` (`layout="stage"`) | palco em tela cheia com zoom suave acompanhando o pregador; versículos e frases sobre o palco desfocado; capítulos; sem cortar silêncios; sem trilha |
| **Reels de pregação** (9:16) | `pipelines/youtube_meet/reel_palco.py` + `capa_palco.py` | quadrado do palco acompanhando o pregador, título fixo, legenda palavra a palavra, capa escolhida por análise do rosto, CTA "Comenta PALAVRA" |
| **Reel de reunião / Meet** | `pipelines/reels_meet/` | câmera em miniatura ampliada (super-resolução), moldura, blocos de texto, trilha e efeitos |
| **Reels estilo referência** | `pipelines/reels_claude_style/` | legenda cinética, máscara de mãos, efeitos da referência |

---

## 5. Biblioteca de efeitos (`pipelines/efeitos/fx.py`)

Regra principal (`referencias/ACERVO.md`): **o efeito é escolhido pelo que a fala pede, não por variedade.**

| Momento da fala | Efeito |
|---|---|
| gancho / título do vídeo | `kinetic_title` (kicker pequeno + título grande, entrada com desfoque) |
| frase de efeito / tese | card de vidro com linha branca + linha dourada (`glass_panel`), "plim" (`chime`) |
| lista, passos, perguntas | painel com itens que entram sincronizados, `number_badge` (1-2-3), `chip_list` |
| contraste A × B | versus (duas colunas) |
| sequência / processo | fluxo em passos (`c_flow`) |
| exemplo, demonstração | `example_template` + `shrink_to_card` (pessoa encolhe num card, conteúdo ao lado) |
| tema da seção | etiqueta persistente (`section_tag`) |
| CTA de comentário | `comment_card` (comentário simulado) + título cinético |
| exercício escrito | folha de papel com escrita à mão (Caveat), notas em vermelho, área circulada |
| metáfora | ícone 3D com brilho e rótulo ao lado do rosto |
| outros disponíveis | `toast`, `keycaps`, `object_float`, `phone_mockup`, `push_notification`, `evolving_card`, `cards_to_sphere`, `disintegrate`, `strike_x`, `orbit_recap` |

Legendas: `caption2` = frase inteira visível, cada palavra acende quando é falada; entrada com desfoque; no peito, **atrás das mãos**
(máscara de mãos e corpo para a mão passar na frente do texto).

---

## 6. Regras fixas de qualidade (valem para qualquer canal)

**Técnicas**
- Vídeo entregue ≤ **380 MiB**: calcular a taxa antes (`vídeo_kbps = 380·8388,608/duração − 128`) e codificar em 2 passes.
- **Checar o áudio e a resolução antes de editar** e avisar se não estiverem bons.
- Sincronia: sempre transcrever o áudio do próprio arquivo de origem.
- Conferir no final: tamanho, duração, ausência de trecho congelado e de silêncio longo, quadros do começo, do meio e do fim.

**Edição**
- **Gancho matador**: os 5–15 s iniciais são a frase mais forte da gravação (cold open), mesmo que tenha sido dita no meio; depois o título e a promessa. Nunca abrir com "olá, pessoal", apresentação ou contexto lento.
- Talking head: cortar silêncios de leitura (> 0,6 s, **medidos no áudio**, não só na transcrição), tomadas repetidas e instruções faladas.
- Pregação/evento ao vivo: não cortar silêncios (preservar o ritmo); cortar só conteúdo (conversas paralelas, problemas técnicos, falas de terceiros).
- Fala em 1,15x nos vídeos falados.
- Uma interrupção visual a cada ~30 s quando o raciocínio pede; nada de efeito vazio.
- Elegante, nunca "brega": poucos elementos por vez, muito espaço, tipografia limpa, cores da identidade.

**Cortes curtos**
- Os 3 primeiros segundos funcionam sozinhos (frase de impacto + título já na capa).
- **Capa = 1º quadro**: pessoa olhando para a câmera, séria, olhos abertos, boca fechada, imagem nítida, título completo (escolha automática pelo rosto + conferência a olho).
- Uma ideia por corte, com começo, meio e fim; descartar trechos só explicativos.
- Duração: até 59 s (Shorts) ou até 90 s (Reels), conforme o canal.

**Editorial** (documento mestre)
- Para material gravado: 3 ganchos reais com IN/OUT, nota 0–10 (relevância, especificidade, tensão, naturalidade, alinhamento), aprovar ≥ 8.
- 3 combinações título + thumb; promessa em uma frase; um CTA principal.
- Não inventar fatos, falas, links ou minutagens; citação de autor só na tela se verificada.
- Mostrar ao usuário cortes, capítulos e gancho **antes** do render final.

**Publicação**
- `Informações para publicar.md` **pronto para colar**, sem placeholders; cada título/descrição/tags em bloco de código.
- Cada corte curto com título e descrição próprios; ordem sugerida de postagem; instrução de "Vídeo relacionado".

---

## 7. Como o usuário grava para facilitar a edição

- **"editor … pronto"**: instrução falada no meio da gravação (ex.: "editor, coloca na tela: 3 erros de quem lidera, pronto"). O editor executa e remove a instrução.
- **"editor, corta desde 'X'"** / "corta a parte anterior": refaz a tomada; sem aviso, fica a última tomada.
- **"editor, pausa" … "play"**: momento de ler o roteiro; sai inteiro na edição.
- **"editor, essa é a capa"**: olhar sério para a câmera por 2 s.
- Gravar o gancho em 2–3 versões (pode ser no fim) e avisar qual é.
- Mandar o roteiro junto com a gravação.

---

## 8. O que é ESPECÍFICO do canal (trocar para a Ester)

Hoje existem duas identidades no projeto. Para um canal novo, preencher a ficha abaixo; o editor lê essas escolhas e aplica em todos os pipelines.

| Item | Desenvolve Mais (DHO) | Seu Missias (pregações) | **Canal da Ester (preencher)** |
|---|---|---|---|
| Tema e público | desenvolvimento humano e organizacional; "adulto em construção" | pregações; público cristão | |
| Tese / frase do canal | "Existe uma vida só" | — | |
| Paleta | fundo escuro (14,16,26), azul #2B6BFB, amarelo/dourado (255,211,77) | grafite + dourado | |
| Fontes | Inter / Inter Display; Caveat nos exercícios | Inter + Instrument Serif (itálico dourado) | |
| Kicker / nome na tela | "Manoel Gonçalves · Desenvolve Mais · desenvolvimento de pessoas" | "Manoel Gonçalves · pregação" | |
| Estilo dos gráficos | painéis de vidro escuro, ícones 3D, cards | serif elegante sobre palco desfocado | |
| Legenda dos cortes | `caption2` com mãos na frente | palavra a palavra | |
| Silêncios | corta pausas de leitura | não corta (ritmo do culto) | |
| Velocidade da fala | 1,15x | 1,15x | |
| Música | sem trilha nos longos; efeitos discretos | sem trilha | |
| CTA principal | comentário + WhatsApp com palavra-chave | "Comenta PALAVRA" | |
| Contato | `https://wa.me/5512991337474?text=PALAVRA` | — | |
| Handle / nome do canal | @CanalDesenvolveMais | Seu Missias | |
| Card final | "Existe uma vida só." + próximo vídeo | título da pregação + inscreva-se | |
| Duração dos cortes | até 59 s | até 90 s | |
| Documento editorial | `DOCUMENTO_MESTRE_EDITORIAL_Dmais_V2.md` | (método adaptado) | |

Onde isso mora no código (para trocar):
- paletas: `PAL` em `pipelines/youtube_aula/aula.py`, `PAL` em `pipelines/shorts_desenvolve/shorts.py` e `capa.py`, `PAL_*` em `pipelines/efeitos/fx.py`;
- fontes: `pipelines/efeitos/fonts/` e a função `F()` do `fx.py`; serif em `pipelines/youtube_meet/estilo16.py`;
- textos fixos: card final (`END_TXT` em `aula.py`; `kicker` do `endcard` em `estilo16.py`), "Inscreva-se", nome do canal no `comment_card` (`HANDLE` em `shorts.py`);
- regras do canal: uma seção própria no `CLAUDE.md` (como "Desenvolve Mais ≠ Seu Missias").

**Recomendação para a Ester:** criar `referencias/IDENTIDADE_ESTER.md` com a ficha preenchida (cores em hexadecimal, fontes com licença,
logo, exemplos de vídeos de que ela gosta) e uma paleta `PAL_ESTER` no `fx.py`. A partir daí, os mesmos pipelines servem: muda só a "roupa".

---

## 9. Lições aprendidas (erros que não devem se repetir)

| Problema | Causa | Como o editor evita agora |
|---|---|---|
| Download do Drive travou ("Quota exceeded") | muitas tentativas no mesmo arquivo grande; o Google bloqueou downloads deste servidor | baixar em uma tentativa contínua; se bloquear, pedir arquivo novo e mais leve, ou outra sessão |
| Pausas de leitura ficaram no vídeo | a transcrição "esticou" a última palavra antes da pausa (até 30 s) | silêncios medidos no áudio, não só na transcrição |
| Trecho final com imagem congelada | leitura de quadros quebrou em uma das fontes | corte feito pelo próprio ffmpeg + conferência automática de movimento |
| Áudio ruim só percebido depois | não havia checagem | laudo de áudio antes de editar, com aviso e amostra |
| Vídeo em 360p | importação do YouTube reduz a resolução | avisar e pedir o original em 1080p |
| Capa com olho fechado / boca aberta | quadro escolhido ao acaso | análise do rosto (piscada, boca, olhar, nitidez) + conferência a olho |
| Arquivo de publicação com `[link]` | dado faltando | nunca deixar placeholder; buscar o dado (ex.: WhatsApp em entregas anteriores) |
| Vídeo acima do limite de envio | taxa de bits não calculada | taxa calculada pela duração antes de codificar, 2 passes |

---

## 10. Para montar o editor da Ester (passo a passo sugerido)

1. Preencher a ficha da seção 8 e salvar como `referencias/IDENTIDADE_ESTER.md` (com logo e exemplos visuais).
2. Definir o tipo principal de vídeo dela (talking head? aulas? reels?) e escolher o pipeline correspondente da seção 4.
3. Criar a paleta e o conjunto de fontes dela no `fx.py` e, se necessário, uma variante do card final e do CTA.
4. Acrescentar ao `CLAUDE.md` uma seção "Canal da Ester" com as regras dela (o que difere dos outros canais).
5. Editar um primeiro vídeo-piloto, revisar com ela e registrar os ajustes como regra.
6. Se houver documento editorial próprio (público, tese, CTAs), salvar em `referencias/` como referência mestre do canal.
