# Referências de 11/12/2026: dois Reels (snapgram) para os curtos do Seu Missias e da Desenvolve Mais

Pedido do Manoel: "analisa esses 2 vídeos para aplicar nos vídeos curtos do Seu Missias e da Desenvolve Mais".

Método: o da skill `rea-video` (`.claude/skills/rea-video`), feito à mão, porque o programa `rea-video` não pôde ser instalado. Passos: cortes por detecção de cena, folha de 1 quadro/s (`detail/*_1s.jpg`), quadros-chave ampliados (`detail/*_detalhes.jpg`) e medida do som (piso de volume nas pausas, picos).
- Os vídeos (`ref_a.mp4`, `ref_b.mp4`) ficam só nesta pasta, fora do git: são de terceiros.
- **Nenhum dos dois tem imagem gerada por IA.** Os dois são filmagem real com gráficos feitos em editor por cima. Evidência: rosto e mãos estáveis entre quadros, microfone e relógio sem deformação, troca de ângulo coerente com multicâmera.

---

## A) Pregação no palco (samuel_vagner), 81 s, 720×1280, 30 fps → base para o **Seu Missias**

**Conteúdo:** um trecho de pregação com uma ideia só ("você vai buscar a presença de Deus… Mostra-me a tua glória").
- Gancho falado nos primeiros 2 s: "Quer que eu seja sincero?".
- Fecha com um cartão animado de "seguir" no Instagram.

**Imagem (como foi feito):**
- Filmagem multicâmera de culto (plano aberto do palco, plano médio, close; a banda aparece atrás). O vertical é recortado do 16:9 e acompanha o pregador.
- **Troca de enquadramento a cada frase (1–3 s):**
  - alterna close (rosto e peito), médio (cintura) e aberto (palco com a banda);
  - parte das trocas é corte de câmera, parte é *punch-in* digital sobre o mesmo plano.
  - Isso dá o ritmo, já que a fala é contínua.
- **Desfoque de lente nas bordas:** centro nítido (rosto, mãos, microfone), mas a base e os cantos bem desfocados, como primeiro plano fora de foco. Dá profundidade de cinema e esconde a parte "suja" do palco.
- Cor: quente (laranja e vermelho do telão e dos refletores), contraste alto, pretos densos. O tom vem da luz do palco, mais uma curva quente leve.

**Legendas e textos:**
- **Legenda base:**
  - frases curtas de 2 a 4 palavras, uma linha, branca, sans negrito (próxima de Inter Bold);
  - ~5% da altura, centrada no peito, sombra suave, sem caixa;
  - entra com **desfoque → nítido** em ~0,15 s; troca a cada 0,6–1,2 s.
- **Frase de efeito empilhada** (31–33 s), montada palavra por palavra conforme a fala:
  - "você vai" pequeno;
  - "*buscar*" em **serifa itálica gigante** (~3× a legenda);
  - "a presença" pequeno, "de" pequeno;
  - "**Deus!**" em sans negrito gigante.
  - Mistura sans + serifa itálica, alinhamento em escada. É a identidade grafite / Instrument Serif itálico do Seu Missias, só que aplicada à legenda.
- **Destaque de uma linha** (15 s): "Eu não sou um" maior, com brilho suave vermelho/rosado. É uma ênfase sem trocar o layout.
- **Transições:**
  - 33,5 s: **flash de inversão/solarização** com meio-tom (2–3 quadros, "glitch" de cor), na virada de bloco;
  - 58 s: **flash branco** (superexposição de ~4 quadros);
  - o resto é corte seco.
- **Final** (78–81 s): tela preta com um **cartão de perfil do Instagram** (foto redonda, @nome, selo verificado). O **cursor clica em "Seguir"**, depois aparecem os ícones (curtir, comentar, enviar, salvar). O CTA é seguir.

**Som:**
- A fala não tem silêncio: o piso fica em −27 dB, com a banda ou o teclado ao vivo tocando por baixo (pad contínuo).
- Picos a cada ~0,4 s são as sílabas fortes da pregação; não há sinal claro de efeitos sonoros.
- Sem o vídeo-fonte, não dá para separar se a trilha foi posta na edição ou é o som do culto (*a confirmar*). O resultado é "pregação com fundo musical".

**Por que funciona:** gancho falado em 2 s, uma ideia só, ritmo de imagem sem cortar a fala, a palavra-chave vira tipografia grande no clímax e o fim pede uma ação simples (seguir).

---

## B) Nelmo (nelmoricalde), "4 certificados de IA de graça", 52 s → base para a **Desenvolve Mais**

**Conteúdo:**
- **Gancho:** promessa com número ("4 certificados de IA de graça").
- **Lista:** 4 itens, cada um com uma tela de prova.
- **CTA:** "comenta DIPLOMA" + resposta automática.
- **Fim:** propaganda do produto dele (SuperEditor IA). Esta parte não se aplica.

**Imagem:**
- Selfie fixa em estúdio, com luz ambiente azul/roxa (LED) e quarto escuro.
- Sem troca de ângulo. O ritmo vem dos gráficos e das telas de demonstração em tela cheia (17–40 s).

**Gráficos (em ordem):**
1. **Título em 2 camadas atrás da cabeça** (0–9 s):
   - kicker fino e leve ("4 certificados de IA") + palavra-chave enorme em sans black, letras apertadas ("de graça"), cortada pela cabeça;
   - entra com desfoque → nítido;
   - **muda a cada item** ("número um / AI Fluency", "número dois / AI Foundations"…). Já temos: `pro.depth_text` / `kinetic_title`.
2. **Cartas com "?" que viram** (1–8 s):
   - 4 cartas azul-escuras de vidro, com borda roxa, entram no peito uma a uma;
   - cada uma **gira e revela** o item (cartão branco: "Anthropic / AI Fluency", "OpenAI"…) na hora em que ele fala o nome. **Novo.**
3. **Pílulas com check** abaixo das cartas: "✓ quatro empresas gigantes", "✓ para o currículo". Cinza translúcido, entram uma por vez. **Novo** (próximo do `chip_list`).
4. **Tela de prova em tela cheia** (11–40 s):
   - fundo preto, título branco em negrito ("AI Fluency") + subtítulo colorido ("Anthropic Academy");
   - print da página num card arredondado, com uma **caixa de destaque roxa que anda pelo texto** acompanhando a fala;
   - legenda embaixo.
   - **Novo:** caixa de destaque animada. O resto lembra o `example_template`.
5. **Legenda:** 1–2 palavras, branca, sans média, abaixo do peito, entrada com desfoque.
6. **CTA** (41–45 s):
   - "comenta / DIPLOMA" atrás da cabeça;
   - campo de comentário digitando "DIPL…" e depois a **bolha de resposta** "@nelmoricalde Aqui estão os 4 links 🎁". Parte já existe no `comment_card`.

**Som:**
- Voz limpa, com silêncio de verdade nas pausas (piso −55 dB): sem trilha contínua.
- Os picos coincidem com as entradas das cartas e das pílulas, então provavelmente há efeitos curtos (*whoosh*, clique) nas revelações. É *a confirmar* de ouvido.

**Por que funciona:** a promessa concreta aparece no 1º quadro, que é a capa, já com o título completo. As cartas "?" criam curiosidade (quero ver as 4), cada revelação é sincronizada com a fala e há prova na tela (prints). O CTA tem recompensa clara: os links no direct.

---

## Como aplicar

### Seu Missias (receita "palco cinema", a partir de A)
- 9:16 em **tela cheia** (sai o quadrado com fundo grafite do `reel_palco`), recortado do palco e acompanhando o pregador.
- **Enquadramento troca a cada frase:** close ↔ médio ↔ aberto, com corte seco, de forma determinística, pelas pausas da fala.
- **Desfoque de lente nas bordas** + gradação quente sutil + grão.
- **Legenda:**
  - frases de 2–4 palavras, Inter Bold branca, no peito, entrada com desfoque;
  - nas **frases de efeito, empilhar** com a palavra-chave em Instrument Serif itálico gigante (dourado ou branco) e a última palavra em sans negrito gigante.
- **Título do gancho no 1º quadro** (capa) e flash branco na virada para a frase-tese.
- **Final:** cartão "Seguir" do @ do canal + "Comenta PALAVRA".
- **Som:** voz + pad suave por baixo (opcional, −28 dB), plim só na frase de efeito.

### Desenvolve Mais (receita "tech prova", a partir de B)
- Título em 2 camadas atrás da cabeça que **troca por item**.
- Cartas "?" que viram nas listas.
- Pílulas ✓ para os benefícios.
- Telas de prova com caixa de destaque animada.
- Legenda curta com entrada em desfoque.
- CTA "comenta PALAVRA" + bolha de resposta.
- Paleta da Desenvolve (azul #2B6BFB + amarelo) no lugar do roxo.
- Voz limpa + efeitos curtos nas revelações.

### Funções novas (`pipelines/efeitos/fx.py`)
| Técnica | Função |
|---|---|
| Desfoque de lente nas bordas (centro nítido) | `fx.lens_edge_blur` |
| Frase de efeito empilhada (sans pequeno + serifa itálica gigante + sans negrito gigante) | `fx.stack_phrase` |
| Flash branco / flash de inversão na transição | `fx.flash` |
| Cartão de perfil com cursor clicando em "Seguir" | `fx.follow_card` |
| Cartas "?" que viram e revelam | `fx.flip_cards` |
| Pílula com check | `fx.check_pill` |
| Caixa de destaque que anda sobre um print | `fx.highlight_box` |
