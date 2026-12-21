---
name: desenho-animado
description: Transforma um vídeo curto do Manoel (pregação do Seu Missias ou aula da Desenvolve Mais) num desenho animado 2D com a voz dele como narração, no padrão dos desenhos "Land Rover", "Academia", "Lembra da pregação" e "Água". Use sempre que o Manoel pedir desenho, animação, cartoon, "versão desenho" ou "faz com o personagem da Land Rover", ou quiser escolher quais curtos têm humor para virar desenho.
---

# Desenho animado com a voz do Manoel

Os 4 desenhos aprovados foram feitos com **código, não com IA de imagem/vídeo**: cada quadro é um SVG desenhado em JavaScript
(`pipelines/animacao/lib/base.js`) e fotografado no Chromium (Playwright). É isso que mantém o personagem igual em todo vídeo.
**Nunca** troque por geração de imagem/vídeo por IA (vidIQ, Veo, Canva, Adobe, etc.): é exatamente o que deixa "um desenho muito ruim".

Antes de começar, leia nesta ordem:
1. `CLAUDE.md` da raiz (regras gerais: 380 MiB, capa = 1º quadro, encerramento canal + inscrição, fontes Inter + Instrument Serif).
2. `pipelines/animacao/README.md` (comandos).
3. `pipelines/animacao/lib/base.js` inteiro (o personagem, poses, cenários prontos, legenda, título, CTA, fim).
4. Um desenho pronto como modelo, de ponta a ponta: `pipelines/animacao/academia/cenas.js` (mais curto) e `agua/cenas.js` (mais cenas).

## 0. Preparar a sessão (uma vez por conversa)

```bash
bash pipelines/animacao/lib/setup.sh <pasta_de_rascunho>
```
Cria `<rascunho>/wenv` (numpy, soundfile, sherpa-onnx) e baixa o modelo de fala Parakeet (~1 min). Playwright e ffmpeg já vêm na máquina.
Arquivos baixados/enviados ficam em `brutos/<projeto>/` (fora do git), cada um na sua pasta; rodar Python sobre eles com `-I`.

## 1. A voz (o que mais influencia a qualidade)

O desenho precisa da **voz limpa, sem música**, já na velocidade final (pregação: 1,15x). Duas fontes possíveis:
- **O vídeo original + IN/OUT do trecho** (melhor). Montar a voz com a mesma cadeia dos curtos:
  ```bash
  ffmpeg -ss IN -to OUT -i fonte.mp4 -vn -af "highpass=f=90,afftdn=nf=-28:nr=10,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=7,atempo=1.15" -ac 2 -ar 48000 voz.wav
  ```
  (live com áudio saturado: `adeclip` no começo da cadeia; sem 1,15x na D+ se a aula não foi acelerada.) Cortes internos (palavrão, fala de terceiros) = vários trechos com `concat`.
- **O curto já pronto (.mp4)**: só se ele não tiver trilha de fundo. Se tiver música, **pedir ao Manoel o link do vídeo original e o tempo do trecho** (a música entra na boca e no som do desenho).

Antes de desenhar: `python3 pipelines/efeitos/audio_check.py voz.wav` e avisar se o laudo não for BOM (regra do CLAUDE.md).

## 2. Palavras e dados

```bash
ffmpeg -v error -y -i voz.wav -ac 1 -ar 16000 v16.wav
<rascunho>/wenv/bin/python pipelines/reels_claude_style/asr.py <rascunho>/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8 v16.wav palavras.json
mkdir pipelines/animacao/<nome>
<rascunho>/wenv/bin/python pipelines/animacao/lib/prep.py voz.wav palavras.json pipelines/animacao/<nome>/dados.json > pipelines/animacao/<nome>/palavras.txt
```
`palavras.txt` lista `índice tempo palavra`: o índice é o `wt(i)` usado no `cenas.js`.
**Corrigir a transcrição à mão em `dados.json`** onde o reconhecimento errou (ex.: ele disse "o que eu comi ontem" e saiu "o que hoje eu tenho ontem"). Ouvir os trechos duvidosos; se não der para entender, perguntar ao Manoel. Nunca inventar fala.

## 3. Roteiro de cenas (antes de escrever código)

Ler a fala inteira e montar uma tabela `cena | palavras (wt) | o que se vê | piada visual | som`. Regras que deram certo:
- **Uma ideia por cena**, trocando a cada frase (3–6 s). Cada frase concreta vira imagem literal e exagerada: "tamanho do leão" → ele acorda musculoso com juba e um leão do lado; "viajando na maionese" → pote de maionese virando foguete; "não lembro nem o que comi ontem" → prato com "?".
- **Personagem fixo:** o Manoel é sempre `manoel(t, {...})` (camisa verde-acinzentada #a8b4a2, óculos, cabelo escuro, microfone de mão no palco). Outras pessoas com `person()`/`lady()`/`john()` variando pele, cabelo, roupa. Não desenhar Jesus como figura (usar cruz, luz, fonte de água).
- **Humor pelo exagero e pelo tempo da fala**, não por texto: carimbos (`stamp`), etiquetas (`sticker`/`label`), X vermelho (`bigX`), check, "?" dourado, balões (`bubble`), suor/rubor no rosto.
- Câmera com `cam(x, y, zoom, ...)`: plano aberto para situar, fechar no rosto na frase de efeito. Mexer devagar (ease), sem tremer à toa; `CFG.shakes` só no impacto.
- Texto na tela curto (1–3 palavras), em Inter Display Black ou Instrument Serif itálico dourado. A legenda já vem embaixo (`captions`).
- Palavras de ênfase da legenda em `CFG.emph` (as que carregam a piada ou a ideia).

## 4. Capa = 1º quadro (obrigatório)

A **cena 0 é a capa**, num cenário próprio que conta o tema (academia com leão no espelho; mercado com a irmã da igreja; computador e copo d'água; Land Rover subindo ao céu). **Nunca** abrir todos no mesmo palco.
- Manoel grande, olhando para a câmera, olhos abertos, boca fechada: `Object.assign({...}, coverFace(t))`.
- Título completo já no 1º quadro (`CFG.title`, 2–3 linhas, a última em itálico dourado), com `scrim(.5)` atrás para ler bem.
- O título não pode encostar na cabeça nem cobrir placas; o cenário não pode ficar cortado na borda.

## 5. Fim (obrigatório)

Últimos ~6 s: `ctaScene(CTA, FIM, "PALAVRA", "pergunta?")` ("Comenta PALAVRA", o mesmo do curto normal) e depois `endScene(FIM, DUR)` ("Assista a pregação completa no canal" + Inscreva-se, ≥ 2,5 s).
`endScene` está na identidade do Seu Missias (grafite + dourado). **Desenho da Desenvolve Mais:** criar a variante `endSceneDmais` em `base.js` na paleta azul #2B6BFB + amarelo, "Assista o vídeo COMPLETO" + Inscreva-se @CanalDesenvolveMais.

## 6. Som

Marcar com `cue(t, "tipo", ganho)` dentro do `cenas.js`, colado no evento da imagem: pop, thud, chime (revelação), coin, scratch, cough, click, boing, cricket, gulp, splash, chalk, moo, tick, rocket, type, poof, flip, choir. O `sfx.py` põe whoosh em cada corte e um pad bem baixo. Sem trilha musical. Tipo novo de som = acrescentar ao `lib/sfx.py`.

## 7. Conferir, renderizar, juntar

```bash
node pipelines/animacao/lib/render.js pipelines/animacao/<nome> sheet <rascunho>/sheet 0 2.5 5 ...   # 1 tempo por cena
```
**Olhar todos os PNGs** (Read) antes de renderizar e corrigir: objeto cortado na borda, texto encostando em rosto, balão fora do lugar, personagem virado para fora da tela, mão cobrindo os olhos, objeto que devia se mexer parado, rosto com cara de bravo sem querer. Repetir até ficar limpo. Erros já cometidos e corrigidos estão nos comentários dos `cenas.js`.
```bash
node pipelines/animacao/lib/render.js pipelines/animacao/<nome> frames <rascunho>/video.mp4
node pipelines/animacao/lib/render.js pipelines/animacao/<nome> cues <rascunho>/cues.json
<rascunho>/wenv/bin/python pipelines/animacao/lib/sfx.py <rascunho>/cues.json voz.wav <rascunho>/trilha.wav
ffmpeg -i <rascunho>/video.mp4 -i <rascunho>/trilha.wav -map 0:v -map 1:a -c:v copy -af "alimiter=limit=0.89:level=false" -c:a aac -b:a 192k -shortest -movflags +faststart brutos/<projeto>/entrega/animado/<nome>_desenho.mp4
```
Vídeo longo demais para uma vez só: renderizar em lotes (`frames video_a.mp4 0 40`, `frames video_b.mp4 40 80`) e juntar com concat.
Conferir no final: 1º quadro (`ffmpeg -ss 0 -frames:v 1 capa.jpg`), uns 6 quadros espalhados, loudness ≈ −14 LUFS (`ebur128`), tamanho < 380 MiB (fica ~20–35 MB).

## 8. Entrega

- Vídeo em `brutos/<projeto>/entrega/animado/`, enviado com SendUserFile.
- No `Informações para publicar.md` do projeto, seção "Versões em desenho animado": título + descrição do YouTube Shorts, legenda do Instagram e legenda do TikTok (prontos para colar, sem placeholder), e a regra de postar o desenho ~3 dias depois do curto normal do mesmo trecho.
- Commit de `pipelines/animacao/<nome>/` (cenas.js, dados.json, palavras.txt) e de qualquer melhoria em `lib/`. Os vídeos ficam fora do git.
- Resposta no formato Decisão aplicada → Entrega → Verificações → Pendências → Confiança.
