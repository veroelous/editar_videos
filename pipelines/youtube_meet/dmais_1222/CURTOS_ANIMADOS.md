# Curtos animados: "A linha da vida" (Desenvolve Mais)

Material para fazer os curtos no formato do teste **"Deus guia quem anda"**:
- vertical, com a voz dele e legenda;
- alternando ele na tela (gancho e frases de efeito) com a tela toda animada (desenho 2D em código, explicando a fala);
- efeitos sonoros e capa no 1º quadro;
- no fim, "Assista o vídeo COMPLETO" + **Inscreva-se** (@CanalDesenvolveMais).

**Nada aqui foi renderizado.** A edição será feita em outra conversa.

## Dados da fonte

| | |
|---|---|
| **Canal** | **Desenvolve Mais** (paleta azul #2B6BFB + amarelo #FFD34D, Inter + Instrument Serif) |
| **Vídeo BRUTO (sem legendas nem gráficos)** | https://drive.google.com/open?id=1ijgEXc0O4EaEk2F9CKY2-BKfEVH9C3bu (`A LINHA DA VIDA.mp4`, 62:02, 854×480, palestra de 2018 com plateia) |
| **Transcrição palavra a palavra do bruto** | `brutos/dmais_1222/edit/transcripts/fonte_words.json` (fora do git). Os trechos abaixo estão em `CURTOS_ANIMADOS_palavras.json`, nesta pasta |
| **Data da gravação** | Início de 2018 (fim de janeiro ou fevereiro), em São José dos Campos (SP). Na fala ele diz "agora já foi janeiro, já está quase indo fevereiro"; o arquivo tem data de 20/02/2018. Toda legenda cita a época, para mostrar o tempo de experiência |
| **Vídeo completo publicado?** | **Ainda não.** Está agendado para **segunda, 28/12/2026, às 19h** (São Paulo), com o título principal **"Como mudar de vida: pare de ser termômetro e vire termostato"**. Tem teste A/B com mais 2 títulos: "Palestra motivacional: pare de dar desculpas e assuma a sua vida" e "Hábitos para mudar de vida: de que lado da linha você vive?". Postar os curtos a partir de 28/12 e marcar o vídeo completo como "Vídeo relacionado" |

### Laudo do áudio e tratamento
- **Laudo: ATENÇÃO** (não é BOM). O Manoel aprovou o uso em 22/12.
  - Na fala: SNR de ~30 dB e um pouco de eco de sala (microfone de mão, sala com plateia), mas a voz é clara.
  - A saturação forte (5% das amostras) está só nos trechos de música alta do fim (53:40–60:05), que **não entram** em nenhum curto.
  - Amostra antes/depois: `brutos/dmais_1222/entrega/amostra_audio_antes_depois.mp4`.
- **Tratamento usado no vídeo longo** (repetir nos curtos):
  1. `highpass=f=80,afftdn=nf=-30:nr=8`;
  2. a cadeia padrão do `longo_meet.py`: `highpass=f=90,afftdn=nf=-28:nr=10,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=2`;
  3. `loudnorm` I=-16 na voz, e a mixagem final a I=-14, TP=-1.
- **Imagem:** 480p de câmera de plateia. Não fechar close nele, porque fica borrado (regra de 20/12). Nos trechos com ele, usar o plano como está (a câmera às vezes já dá zoom). A explicação fica com a animação.
- **Velocidade:** o longo saiu em 1,15x. Abaixo vão as duas durações (1x e 1,15x).

### Como ler os tempos
- Todos os tempos estão em **segundos do vídeo BRUTO** (não do editado).
- Os trechos estão **na ordem de montagem**: quando o 1º trecho vem de um ponto mais à frente da palestra, é porque ele é o gancho.
- A fala de cada trecho está completa no JSON, com o início e o fim de cada palavra (`palavras: [{w, ini, fim}]`).
- O JSON é gerado por `curtos_animados.py` (nesta pasta).
- Algumas correções da transcrição já estão aplicadas: Manoel, matadouro, "pra pagar lá o pão".

---

## 1. "A desculpa não lava a louça" (mais forte)
**Duração:** 81,8 s (71,2 s em 1,15x)

**Trechos, na ordem de montagem:**

| # | Início | Fim | Fala |
|---|---|---|---|
| 1 | 271,44 | 274,08 | "Quando a gente quer, a gente dá um jeito." |
| 2 | 276,56 | 281,92 | "E quando a gente não quer, a gente dá desculpas." (tira "É um jargão já antigo isso daí") |
| 3 | 285,28 | 296,25 | "Depois que inventaram desculpa, muita gente parou de apanhar. Porque parece que a desculpa ela é algo. Como se fosse aquela varinha." |
| 4 | 298,64 | 348,18 | "É incrível o que aquela varinha faz… Eu bato num carro… desculpa, mas não vai desamassar o carro… A desculpa não vai lavar a louça. Não vai secar. Vai ter que fazer… Chega atrasado no serviço. Dá desculpa. Não vai voltar o relógio… Não bateu a meta. Eu sou vendedor," (tira a menção ao Harry Potter) |
| 5 | 352,18 | 365,51 | "Vai falar pro chefe… desculpa. Não bati a meta… Quem bateu vai ganhar mais e a sua desculpa não vai fazer o seu salário aumentar." |

- **Gancho (3 primeiros segundos):** "Quando a gente quer, a gente dá um jeito." Na tela, já na capa: **A DESCULPA NÃO LAVA A LOUÇA**.
- **Por que é forte:**
  - **compartilhar**: todo mundo conhece alguém que vive de desculpa;
  - **comentar**: "qual desculpa você mais usa?";
  - humor reconhecível (a louça, o carro amassado).
- **Animação:**
  - uma **varinha mágica** escrita "DESCULPA" (genérica, nada de Harry Potter) é apontada para um carro amassado e solta faíscas, mas o carro continua amassado;
  - a mesma varinha sobre uma pia cheia de louça: nada acontece;
  - um relógio de parede que a varinha não consegue fazer voltar;
  - um gráfico de metas: quem bateu sobe e ganha a moeda, e a "desculpa" fica parada;
  - no fecho, ele na tela: "a sua desculpa não vai fazer o seu salário aumentar".
- **Capa:**
  - texto: **A DESCULPA NÃO LAVA A LOUÇA** (com "LOUÇA" em amarelo);
  - rosto: **363,06** (de frente, quadro-chave, plano aberto); alternativa **288,32**.
- **Título:** `A desculpa não lava a louça 🍽️ #desenvolvimentopessoal #shorts`
- **Legenda:**
  ```
  Quando a gente quer, dá um jeito. Quando não quer, dá desculpa. 🍽️ A desculpa não desamassa o carro, não lava a louça e não aumenta o salário.

  Qual desculpa você mais usa? Conta aqui 👇

  🎤 Trecho da palestra "A linha da vida", gravada no início de 2018.
  ▶ Vídeo completo no @CanalDesenvolveMais
  💬 Me chama no WhatsApp e escreve DESCULPA:
  https://wa.me/5512991337474?text=DESCULPA

  #desenvolvimentopessoal #mindset #autorresponsabilidade #desenvolvemais
  ```
- **Palavra do WhatsApp:** DESCULPA

---

## 2. "Não siga a boiada"
**Duração:** 84,0 s (73,0 s em 1,15x)

**Trechos, na ordem de montagem:**

| # | Início | Fim | Fala |
|---|---|---|---|
| 1 | 2921,12 | 2937,84 | "Acompanhar a boiada é fácil. Cresça, estude, faça qualquer faculdade, entre em qualquer emprego, tenha qualquer aposentadoria e acabou e pague suas contas e morra. Pronto." |
| 2 | 2857,45 | 2912,33 | "A boiada já tá indo… monte de boi pro matadouro… uma aposentadoriazinha vagabunda… esses bicos de papagaio vão virar as asas e a perna inteira da arara… para não acompanhar a boiada, exige um esforço. Você tem que virar e começar a enfrentar aquele monte de boi… É pra lá que eu quero ir." |
| 3 | 2938,16 | 2940,48 | "Não deixou legado nenhum." |
| 4 | 2956,12 | 2966,16 | "Eu penso o que vão falar de mim quando eu estiver no meu velório. Um dia eu vou estar lá no meu velório. Eu espero não faltar." |

- **Gancho:** "Acompanhar a boiada é fácil." Capa: **NÃO SIGA A BOIADA**.
- **Por que é forte:**
  - **compartilhar**: a frase "pague suas contas e morra" incomoda e vira citação;
  - termina com humor ("eu espero não faltar") e reflexão (o velório), o que leva ao **inscrever**.
- **Animação:**
  - uma fila de bois andando em linha reta numa estrada que termina numa placa "MATADOURO";
  - balões sobre a fila: "faculdade qualquer", "emprego qualquer", "aposentadoria";
  - um boi de óculos (o "papagaio e a arara" viram uma piada visual com o boi curvado de dor nas costas);
  - **um boi para, vira e anda contra a fila**, com esforço (efeito de vento contrário), até uma placa "LEGADO";
  - fecho com ele na tela no "eu espero não faltar".
- **Capa:**
  - texto: **NÃO SIGA A BOIADA** (com "BOIADA" em amarelo);
  - rosto: **2941,64** (de frente, boca fechada, 1 s depois do trecho 3); alternativa **2930,96** (close, olhando de lado).
- **Título:** `Pague suas contas e morra? 🐂 #mindset #shorts`
- **Legenda:**
  ```
  Acompanhar a boiada é fácil: estude qualquer coisa, entre em qualquer emprego, pague suas contas e… pronto. Sair da boiada exige esforço. Mas é pra lá que eu quero ir.

  E você, está indo com a boiada ou contra ela? 👇

  🎤 Trecho da palestra "A linha da vida", gravada no início de 2018.
  ▶ Vídeo completo no @CanalDesenvolveMais
  💬 Me chama no WhatsApp e escreve BOIADA:
  https://wa.me/5512991337474?text=BOIADA

  #mindset #proposito #legado #desenvolvemais
  ```
- **Palavra do WhatsApp:** BOIADA

---

## 3. "Termômetro ou termostato?"
**Duração:** 80,0 s (69,6 s em 1,15x)

**Trechos, na ordem de montagem:**

| # | Início | Fim | Fala |
|---|---|---|---|
| 1 | 1642,70 | 1659,58 | "Lá fora está pegando fogo. Lá fora o pau está quebrando… Mas aqui dentro, aqui dentro está 18 graus." |
| 2 | 830,50 | 860,68 | "Termômetro mede como que está o ambiente. Ah, está calor. E ele informa, está calor… ele mede que estamos em crise, e aí ele informa, estamos em crise… É isso que o termômetro faz. Ele informa." |
| 3 | 1714,88 | 1716,48 | "O termostato," |
| 4 | 1720,56 | 1730,72 | "ele controla a temperatura do ambiente onde ele está. Independente do ambiente." (tira o "ele regula a temperatura que ele") |
| 5 | 1691,33 | 1712,52 | "Lá fora tá a crise, o pau tá quebrando… Mas aqui dentro eu tô legal, eu tô a 18 graus, eu tô trabalhando, eu tô prosperando, eu tô crescendo, Deus está me abençoando," |

- **Gancho:** "Lá fora está pegando fogo. Mas aqui dentro está 18 graus." Capa: **VOCÊ É TERMÔMETRO OU TERMOSTATO?**
- **Por que é forte:**
  - é a ideia central do vídeo longo, com uma imagem fácil de lembrar, o que leva a **clicar** no vídeo completo;
  - **comentar**: "termômetro ou termostato?" pede resposta de uma palavra.
- **Animação:**
  - tela dividida: lá fora (rua pegando fogo, 47°, manchete "CRISE") × aqui dentro (sala azul com um controle de ar-condicionado marcando 18°);
  - um **termômetro** com carinha que só repete o que vê: balões "está calor", "está ruim", "estamos em crise";
  - um **termostato** com botão que gira e muda a cor da sala, mesmo com o fogo lá fora;
  - no trecho 5, a sala azul fica cheia de ícones (trabalho, crescimento, bênção) enquanto lá fora continua o caos.
- **Capa:**
  - texto: **VOCÊ É TERMÔMETRO OU TERMOSTATO?** (com "TERMOSTATO" em amarelo);
  - rosto: **854,22** (de frente, boca fechada, dentro do trecho 2); alternativa **1724,42** (dentro do trecho 4).
- **Título:** `Você é termômetro ou termostato? 🌡️ #mindset #shorts`
- **Legenda:**
  ```
  Lá fora está pegando fogo. Mas aqui dentro está 18 graus. 🌡️ O termômetro só informa a temperatura. O termostato controla o ambiente onde ele está, independente do que acontece lá fora.

  E você, é termômetro ou termostato? Responde com uma palavra 👇

  🎤 Trecho da palestra "A linha da vida", gravada no início de 2018.
  ▶ Vídeo completo no @CanalDesenvolveMais
  💬 Me chama no WhatsApp e escreve TERMOSTATO:
  https://wa.me/5512991337474?text=TERMOSTATO

  #mindset #inteligenciaemocional #desenvolvimentopessoal #desenvolvemais
  ```
- **Palavra do WhatsApp:** TERMOSTATO

---

## 4. "O carro de R$ 599 por mês"
**Duração:** 75,1 s (65,3 s em 1,15x)

**Trechos, na ordem de montagem:**

| # | Início | Fim | Fala |
|---|---|---|---|
| 1 | 523,15 | 574,60 | "A pessoa ganha R$ 1.500 por mês. Gasta 1.900 por mês… mas aparece uma chance imperdível… O quê? R$ 599 por mês? Ah não, tá muito barato… Não precisa pôr gasolina, não precisa pôr no seguro, não precisa trocar pneu. É só R$ 599 por mês… Vai deixar ele guardado durante 72 meses e não vai mexer nele, vai só pagar 599 reais por mês." |
| 2 | 574,84 | 598,44 | "Pessoas vivem em negação, por quê? Porque daí compra e fala assim: deixa comigo, eu vou conseguir pagar isso aí… Vai conseguir, gente?… R$ 1.500 por mês, R$ 1.900 de dívida… e mais R$ 599, porque o carro é bom." |

- **Gancho:** "A pessoa ganha R$ 1.500 por mês. Gasta 1.900." Capa: **SÓ R$ 599 POR MÊS?**
- **Por que é forte:**
  - **comentar e marcar alguém**: a situação é muito comum e engraçada;
  - **compartilhar** com o amigo que "precisa" do carro novo;
  - a conta é visual.
- **Animação:**
  - uma carteira com R$ 1.500 entrando e R$ 1.900 saindo (a carteira fica vermelha);
  - um vendedor com a placa "SÓ R$ 599/MÊS ✨";
  - o carro novo vai para a garagem, e os ícones de gasolina, seguro e pneu aparecem um a um com o "não precisa", riscados com ironia;
  - um calendário passando 72 meses com o carro parado;
  - no fecho, a conta final em balança (1.500 × 1.900 + 599) desabando.
- **Capa:**
  - texto: **SÓ R$ 599 POR MÊS?** (com "R$ 599" em amarelo);
  - rosto: **560,59** (close, de frente); alternativa **587,29** (close, gesto com a mão).
- **Título:** `"É só R$ 599 por mês" 🚗💸 #financaspessoais #shorts`
- **Legenda:**
  ```
  Ganha R$ 1.500, gasta R$ 1.900… e ainda compra o carro "porque é só R$ 599 por mês". 🚗💸 Isso tem nome: viver em negação.

  Marca aqui aquele amigo que precisa ver isso 👇

  🎤 Trecho da palestra "A linha da vida", gravada no início de 2018.
  ▶ Vídeo completo no @CanalDesenvolveMais
  💬 Me chama no WhatsApp e escreve NEGAÇÃO:
  https://wa.me/5512991337474?text=NEGA%C3%87%C3%83O

  #financaspessoais #dividas #mindset #desenvolvemais
  ```
- **Palavra do WhatsApp:** NEGAÇÃO

---

## 5. "A fila da padaria"
**Duração:** 62,5 s (54,3 s em 1,15x)

**Trecho, na ordem de montagem:**

| # | Início | Fim | Fala |
|---|---|---|---|
| 1 | 2212,80 | 2275,28 | "Por que não é fácil? Porque conforme você vai querendo melhorar de vida, você ainda convive com pessoas que não estão nem aí com nada. Você pega uma fila de uma padaria pra pagar lá o pão, aí a pessoa da frente começa a puxar a conversa… Rapaz, vai chover hoje, hein?… Já morreu não sei quantos… cai galho em cima dos carros. Você fez seguro do seu carro?… é capaz que seu carro já esteja todo amassado lá… Pelo amor de Deus!… Oh meu Deus, eu tô tentando ser uma pessoa melhor. Não deixe esse cara me influenciar, não. É difícil você tentar se manter ali em cima. Mas não é impossível." |

- **Gancho:** "Você pega uma fila de padaria…" Se o gancho tiver que ficar mais curto, comece em 2226,3 ("Você pega uma fila…") e deixe o "por que não é fácil" para depois.
  - Capa: **TEM GENTE QUE SÓ TRAZ DESGRAÇA**, ou, mais leve, **O PESSIMISTA DA FILA**.
- **Por que é forte:**
  - humor puro, todo mundo já encontrou essa pessoa, o que leva a **compartilhar** e **marcar alguém**;
  - a virada final ("não é impossível") dá esperança.
- **Animação:**
  - fila de padaria; o homem da frente vira com uma nuvem de chuva sobre a cabeça;
  - cada frase dele faz a nuvem crescer (raios, árvore caindo em cima de um carro, manchete de tragédia);
  - o Manoel animado, com o pão na mão, faz força para não ser puxado para dentro da nuvem (uma linha amarela "ACIMA DA LINHA" sob os pés dele);
  - no fecho, ele sai da padaria com sol e o pão quentinho.
- **Capa:**
  - texto: **O PESSIMISTA DA FILA DA PADARIA** (com "PESSIMISTA" em amarelo);
  - rosto: **2231,60** (close, olhando para cima, expressão de "pelo amor de Deus", combina com o humor); alternativa **2274,30** (close, olhando para baixo).
  - Nenhum quadro desse trecho está de frente para a câmera. Se a capa precisar de um olhar direto, use **1916,61** (fora do trecho, de frente).
- **Título:** `Todo mundo tem esse pessimista na fila 😩 #humor #shorts`
- **Legenda:**
  ```
  Você só quer pagar o pão… e a pessoa da frente já começa: "vai chover, vai cair árvore, seu carro já deve estar amassado". 😩 É difícil se manter acima da linha. Mas não é impossível.

  Marca aqui quem é o pessimista da sua fila 👇

  🎤 Trecho da palestra "A linha da vida", gravada no início de 2018.
  ▶ Vídeo completo no @CanalDesenvolveMais
  💬 Me chama no WhatsApp e escreve ACIMA:
  https://wa.me/5512991337474?text=ACIMA

  #mindset #positividade #desenvolvimentopessoal #desenvolvemais
  ```
- **Palavra do WhatsApp:** ACIMA

---

## 6. "Qual é a mentira que você vem contando?"
**Duração:** 55,1 s (47,9 s em 1,15x)

**Trechos, na ordem de montagem:**

| # | Início | Fim | Fala |
|---|---|---|---|
| 1 | 1395,07 | 1401,39 | "Qual é a mentira que você vem contando para justificar essa vida que você tem?" |
| 2 | 1191,50 | 1240,26 | "Até um marginal, em algum momento na vida, pode ter um momento de iluminação. E assumir a responsabilidade de falar, não. Se eu estou aqui, eu estou aqui porque fui eu que fiz isso. Eu que escolhi essa vida… Tem um lado muito bom… O lado bom é que, se eu sou o responsável por ter deixado a minha vida assim, só depende de mim para essa minha vida melhorar também." |

O trecho 2 começa em "que até um marginal"; dá para cortar o "Ao contrário," inicial.

- **Gancho:** a própria pergunta "Qual é a mentira que você vem contando para justificar essa vida que você tem?" Capa: **QUAL É A SUA MENTIRA?**
- **Por que é forte:**
  - **comentar**: é a mesma pergunta do CTA do vídeo longo e do comentário fixado;
  - fecha com uma virada positiva ("só depende de mim"), boa para **inscrever**.
- **Animação:**
  - um espelho em que a pessoa vê balões de desculpa ("a culpa é do chefe", "do governo", "da crise");
  - os balões estouram um a um;
  - um homem saindo de trás de grades (o "marginal" que tem a iluminação), com um sol nascendo;
  - uma setinha "VOCÊ ESTÁ AQUI" vira um volante na mão da pessoa;
  - no fecho, ele na tela: "só depende de mim".
- **Capa:**
  - texto: **QUAL É A SUA MENTIRA?** (com "MENTIRA" em amarelo);
  - rosto: **1206,57** (de frente, plano aberto, dentro do trecho 2); alternativa **1217,25**.
- **Título:** `Qual é a mentira que você vem contando? 🤥 #autorresponsabilidade #shorts`
- **Legenda:**
  ```
  Qual é a mentira que você vem contando para justificar a vida que você tem? 🤥 O lado bom: se fui eu que deixei a minha vida assim, só depende de mim para ela melhorar.

  Escreve aqui embaixo, sem medo 👇

  🎤 Trecho da palestra "A linha da vida", gravada no início de 2018.
  ▶ Vídeo completo no @CanalDesenvolveMais
  💬 Me chama no WhatsApp e escreve MENTIRA:
  https://wa.me/5512991337474?text=MENTIRA

  #autorresponsabilidade #mindset #mudancadevida #desenvolvemais
  ```
- **Palavra do WhatsApp:** MENTIRA

---

## 7. "De 20 para 60 ligações: triplicar sem trocar de emprego"
**Duração:** 83,9 s (73,0 s em 1,15x)

**Trechos, na ordem de montagem:**

| # | Início | Fim | Fala |
|---|---|---|---|
| 1 | 2081,89 | 2087,17 | "Não tive que mudar de emprego, não tive que mudar de chefe, não tive que sair do lugar onde eu estava." |
| 2 | 2005,05 | 2081,20 | "A cada 20 ligações eu consigo fazer uma venda… se eu reconfigurar esse meu modelo mental, eu posso alterar essas minhas ações… por que só 20 ligações? Por que eu não faço 60?… o tanto de tempo que eu perco com o WhatsApp, com o Facebook, duas horas de almoço… a cada 60 contatos, eu vou fazer três… Eu vou triplicar os meus ganhos. Porque eu mudei alguma coisa aqui dentro." |
| 3 | 2091,73 | 2094,21 | "E o aqui fora mudou também." |

- **Gancho:** "Não tive que mudar de emprego, não tive que mudar de chefe…" Capa: **TRIPLIQUEI SEM TROCAR DE EMPREGO**.
- **Por que é forte:**
  - promessa concreta com números, que gera **salvar** e **inscrever**;
  - é o capítulo "mindset" do longo, o que leva a **clicar** no vídeo completo.
- **Animação:**
  - um contador de ligações (telefone tocando) indo de 20 para 60;
  - ícones de "ladrões de tempo" (balão de mensagem, rede social, prato de almoço com relógio) sendo arrancados de um dia;
  - fluxo de 3 blocos: modelo mental → ações → resultados;
  - uma moeda que vira três;
  - no fecho, uma cabeça com uma engrenagem girando, e o mundo lá fora muda de cor.
  - Use ícones genéricos de mensagem e rede social, sem logos de marcas.
- **Capa:**
  - texto: **TRIPLIQUEI SEM TROCAR DE EMPREGO** (com "TRIPLIQUEI" em amarelo);
  - rosto: **2044,74** (close, de frente, boca fechada, olhos abertos; é o melhor quadro de rosto da gravação); alternativa **2066,10**.
- **Título:** `Como triplicar resultados sem trocar de emprego 📈 #mindset #shorts`
- **Legenda:**
  ```
  Não precisei mudar de emprego, de chefe nem de cidade. 📈 Eu fazia 20 ligações e 1 venda. Cortei o tempo perdido, fui para 60 ligações… e 3 vendas. Mudou aqui dentro, mudou lá fora.

  Qual é o seu "ladrão de tempo" hoje? 👇

  🎤 Trecho da palestra "A linha da vida", gravada no início de 2018.
  ▶ Vídeo completo no @CanalDesenvolveMais
  💬 Me chama no WhatsApp e escreve MINDSET:
  https://wa.me/5512991337474?text=MINDSET

  #mindset #produtividade #vendas #desenvolvemais
  ```
- **Palavra do WhatsApp:** MINDSET

---

## 8. "O malabarista de pratos"
**Duração:** 63,7 s (55,4 s em 1,15x)

**Trechos, na ordem de montagem:**

| # | Início | Fim | Fala |
|---|---|---|---|
| 1 | 2768,23 | 2775,19 | "A ruim ela é automática. É assim, se você não escolher a boa, já vem a ruim." |
| 2 | 2777,99 | 2834,72 | "Imagina aquele malabarista dos pratos… exige um esforço para aquele prato ficar ali em cima. Se ele parar de mexer aquela haste, o que acontece com o prato?… O prato cai e quebra. Gente, para você se manter acima da linha da vida… exige um esforço… Ah, não preciso mais me preocupar com nada. Não preciso mais estudar. Não preciso mais cuidar da família… da minha saúde. Parei. O que vai acontecer? Cai." |

- **Gancho:** "A ruim ela é automática. Se você não escolher a boa, já vem a ruim." Capa: **SE VOCÊ PARAR, CAI**.
- **Por que é forte:** imagem simples e verdadeira; quem está acomodado se reconhece, o que leva a **compartilhar** e **salvar**.
- **Animação:**
  - um malabarista com pratos girando em hastes; cada prato tem um rótulo (ESTUDO, FAMÍLIA, SAÚDE, TRABALHO);
  - quando ele diz "não preciso mais…", o malabarista senta no sofá e os pratos começam a balançar;
  - no "Parei. O que vai acontecer?", pausa (silêncio de 0,5 s);
  - no "Cai.", os pratos caem e quebram (som de louça quebrando).
- **Capa:**
  - texto: **SE VOCÊ PARAR, CAI** (com "CAI" em amarelo);
  - rosto: **2813,51** (close, de frente, boca aberta, gesto); alternativa **2824,19**.
- **Título:** `Se você parar, cai 🍽️ #mindset #shorts`
- **Legenda:**
  ```
  A escolha ruim é automática: se você não escolhe a boa, a ruim vem sozinha. 🍽️ Manter a vida acima da linha é como girar pratos: no dia em que você para de cuidar do estudo, da família e da saúde… cai.

  Qual prato você deixou parar de girar? 👇

  🎤 Trecho da palestra "A linha da vida", gravada no início de 2018.
  ▶ Vídeo completo no @CanalDesenvolveMais
  💬 Me chama no WhatsApp e escreve PRATOS:
  https://wa.me/5512991337474?text=PRATOS

  #mindset #disciplina #equilibrio #desenvolvemais
  ```
- **Palavra do WhatsApp:** PRATOS

---

## Ficaram de fora (e por quê)
- **A história do cruzeiro:** quem conta é o narrador de um vídeo de terceiros que passou no telão, não o Manoel. Ele só comenta depois ("esse navio é o mundo… está tudo incluso", 2453–2530). Sem a narração de outra pessoa, a fala dele não se sustenta sozinha.
- **O professor Batman × a sala bagunçada** (1862–1935): a graça depende de personagens com direitos autorais (Batman, Homem-Aranha, Superman), que não podem ser desenhados.
- **Os trechos com música** (52:40–60:05): Content ID, e o áudio está saturado.
- **O doce/negação** (1422–1445): a ideia é boa, mas curta demais e já coberta pelo curto 4.

## Ordem sugerida de postagem (a partir de 28/12, um por dia)
1. Termômetro ou termostato? (curto 3, o mesmo tema do título do longo)
2. A desculpa não lava a louça (1)
3. O carro de R$ 599 (4)
4. Não siga a boiada (2)
5. Qual é a mentira? (6)
6. A fila da padaria (5)
7. De 20 para 60 ligações (7)
8. O malabarista de pratos (8)

O curto 3 vai primeiro porque repete a promessa do vídeo longo, e quem gostar cai direto no vídeo completo. Os outros seguem a ordem de força.

## Lembretes para a edição
- **1º quadro = capa:** o rosto dele no quadro indicado, com o texto da capa já completo (regra de todos os curtos).
- **Fim de todos os curtos:** "Assista o vídeo COMPLETO" no @CanalDesenvolveMais + selo **Inscreva-se**, paleta azul/amarelo, ≥ 2,5 s. Se houver "Comenta PALAVRA", ele vem antes.
- **Sem IA de imagem:** os desenhos são em SVG desenhado em código (skill `desenho-animado`), e as marcas (Harry Potter, Batman, WhatsApp, Facebook) não aparecem nos desenhos.
- **No máximo 90 s:** todos os curtos ficam entre 48 e 73 s em 1,15x.
