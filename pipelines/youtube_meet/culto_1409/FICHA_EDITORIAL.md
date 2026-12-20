# FICHA EDITORIAL — "A vida virou um scroll infinito" (culto de domingo 14/09, Seu Missias)

Método: `referencias/DOCUMENTO_MESTRE_EDITORIAL_Dmais_V2.md` (material gravado) + hook no padrão Zé Bruno (CLAUDE.md, 12/12/2026), identidade de pregação do Seu Missias (grafite, Inter + Instrument Serif, itálico dourado).

## Material
- **Fonte:** "Culto de Domingo - 14 de setembro", 64:20. É uma live em 720p a 440 kbps, com câmera fixa aberta, e o pregador ocupa ~200 px de altura.
  - O Manoel já sabia que a qualidade é baixa e pediu para trabalhar com ela.
- **Laudo do áudio: RUIM.**
  - Clipagem em 1,1% do trecho e voz abafada (pouco agudo acima de 3,5 kHz). O pior trecho fica em 53:50.
  - Tratamento: `adeclip` (reconstrói os picos cortados), redução de ruído, compressão, EQ de presença (`voice_eq.txt`) e loudnorm −16 LUFS.
  - O Adobe Enhance Speech não foi usado, porque o servidor da Adobe está bloqueado neste ambiente.
- **Imagem:**
  - Fonte limpa e ampliada: `hqdn3d`, lanczos para 1080p e nitidez `cas`.
  - Zoom do palco acompanhando o pregador. O rastreio usa um detector de pessoa em ladrilhos (`person_det.py`), porque o segmentador comum não enxerga uma pessoa tão pequena.
  - Nos curtos (refeitos em 20/12 a pedido do Manoel): plano médio da cintura para cima, que abre para o corpo inteiro quando ele anda. Sem close nem super-resolução, que deixavam a imagem borrada.
- **Pregação:**
  - Começa em 5:16 ("Abrir a sua Bíblia ou abrir o seu aplicativo") e termina em 57:54 ("Você quer que isso aconteça com você, sim ou não?").
  - Ficam de fora os avisos de antes e a oração e os avisos do fim. Na oração, o áudio está ruim demais para legendar.
- **Duração final:** ~43:45 (1,15x, sem cortar silêncios).
- **Textos:** Salmo 1 · Josué 1:8 · Mateus 13 · João 4:14 · Hebreus 13:8 · Hebreus 4:12.

## Público, dor e promessa
- **Público e situação:** cristão que vai ao culto, gosta da pregação, mas na quinta-feira não lembra de nada. Ele passa horas rolando a tela e sente a vida (emocional, casamento, filhos) "não prosperar".
- **Dor na linguagem do público:** "eu não consigo ler a Bíblia"; "não tenho tempo"; "fico no celular até de madrugada"; "não lembro a pregação de domingo".
- **Pergunta central:** por que a palavra não cria raiz em mim, se eu vou ao culto todo domingo?
- **Evidência de demanda:** não medida desta vez.
  - O vidIQ está com 1 crédito; a pesquisa custa 5.
  - O título usa termos comuns de busca ("meditar na palavra", "Salmo 1", "scroll infinito / vício em celular").
  - Conferir no D+7 as impressões vindas da pesquisa.
- **Promessa central:** entender o que é meditar de verdade (hagah: sussurrar, ruminar) e por que só o domingo e o scroll infinito deixam a semente sem raiz.
- **Ângulo:**
  - O inimigo em comum é o scroll infinito: dopamina, "você ainda está aí?" da Netflix.
  - Deus não está nem aí com o algoritmo.
  - O problema não está na semente, a terra sou eu.

## Embalagem (3 combinações)

| | Título | Thumb (kicker / linha 1 / *linha 2*) |
|---|---|---|
| **A (principal)** | A Vida Virou um Scroll Infinito (e Isso Está Te Afastando de Deus) | SALMO 1 / DEUS NÃO LIGA / *PRO ALGORITMO* (pregador apontando para o celular na mão) |
| B | Por Que Você Esquece a Pregação de Domingo · Salmo 1 e Josué 1:8 | ESQUECEU / *O CULTO?* (mão na cabeça, expressão de "sério?") |
| C | O Erro Que Faz a Palavra Não Criar Raiz em Você | A TERRA / *SOU EU* (Bíblia erguida, olhar sério) |

O texto da thumb é diferente do título em todas e mais forte que ele. Não fazer render da thumb (regra de 13/12/2026): os prompts para o GPT estão em `Informações para publicar.md`.

## Hooks (montagem real, tempos do vídeo original)

| | Mecanismo | Montagem | Rel. | Esp. | Tensão | Nat. | Alinh. | Total |
|---|---|---|---|---|---|---|---|---|
| **A** | espelho → denúncia → verdade dura → suspense | 28:53 "A vida virou um scroll infinito." · 18:13 "O que a gente falou mesmo domingo?… eu não lembro" · 32:57 "casamentos estão sendo destruídos… dentro da igreja" · 33:28 "estamos perdendo nossos filhos… para a balada" · 45:59 "Se demorar três segundos, eu pulo… Deus não está nem aí com o algoritmo." · 18:57 "Logo, quem não medita na lei dia e noite vai acontecer o quê?" | 2 | 2 | 2 | 2 | 2 | **10** |
| B | humor + contraste | 9:46 "O herói da palavra foi morto na cruz. Ele não subiu para o céu de Land Rover." | 2 | 2 | 1 | 2 | 1 | 8 |
| C | ilustração | 35:21 a história da escola ("Papai do Céu") → "Jesus não faz mal para ninguém" | 1 | 2 | 1 | 2 | 1 | 7 |

- **Escolhido: A.** É a única montagem que já entrega a dor ("não lembro"), a denúncia e a pergunta da pregação.
- **Duração e fim:** dura 0:00–1:09 no vídeo final e termina em suspense na pergunta "…vai acontecer o quê?". A resposta só vem dentro da pregação.
- **Depois do hook:** entra o título cinético "A vida virou *um scroll infinito*" (Salmo 1 · Josué 1:8 · Mateus 13) e logo em seguida a pregação. Não há ponte/avatar.

## Mapa de edição (IN/OUT do original)
- **Entra** em 5:16 e **termina** em 57:54.
- **Cortes (7 trechos, 223 palavras):**
  - Leitura de Josué 1:8 por um irmão, inaudível. O versículo entra na tela.
  - Respostas da plateia, inaudíveis: "pessoal desse lado…", "Desculpa, não entendi…", "Pê? Quem vocês falaram?…".
  - O aplicativo do celular falando sozinho ("A adoração obtenida se refere…").
  - A menção à Missão Sal, que se refere a um começo de culto que foi cortado.
  - "Tem até uma música… não vou lembrar agora."
- **Mantido:** o humor do pregador (Palio 2005, Land Rover, academia só no domingo, Netflix, "mini terremoto").
- **Versículos na tela (ARA):** Sl 1:1-2 · Js 1:8 · Mt 13:3-5 · Jo 4:14 · Sl 1:3 · Hb 13:8 · Hb 4:12 (e Js 1:8 curto).
- **Capítulos (15):**
  1. Meditar dia e noite
  2. Bem-sucedido para quê?
  3. Sussurrar e ruminar
  4. O semeador e o solo
  5. Arar a terra
  6. Só domingo não basta
  7. A vida virou um scroll infinito
  8. Ser intencional
  9. Jesus não faz mal a ninguém
  10. Encher-se da palavra
  11. A pressa por resultados
  12. Quando vierem os maus dias
  13. Dinheiro rápido
  14. Livres do algoritmo
  15. O Espírito Santo é o arado
- **Recursos novos usados:**
  - Fonte limpa e ampliada.
  - "Pull back" na abertura (o plano abre).
  - Vazamento de luz nos capítulos.
  - Versus, contador e lista animados.
  - Nos curtos: grão de filme leve e plano médio que abre quando ele anda.

## CTA (um principal)
"Quanto tempo por dia *você medita na palavra?*"
- Cartão logo no começo da pregação, quando ele pede "eu gostaria que você me falasse".
- Repetido no card final ("Você está ruminando *ou só rolando a tela?*") e no comentário fixado.

## Vídeos curtos (abertura que funciona sozinha nos 3 primeiros segundos)
1. **Scroll infinito:** "Você está num scroll infinito aí, ó." → "Não é só vir aqui. Prepara o solo."
2. **Land Rover:** "O herói da palavra foi morto na cruz. Ele não subiu para o céu de Land Rover."
3. **Algoritmo:** "Eu quero rir agora. Se demorar três segundos, eu pulo." → "Deus não está nem aí com o algoritmo."
4. **Começou com 20 reais:** o tigrinho e o gerente com R$ 300 mil de dívida → blindado pela palavra. O caso da empresa (R$ 250 mil) ficou só no longo, para o curto caber em 90 s.
5. **Academia só no domingo:** "Se eu for na academia só domingo… vou ficar do tamanho do leão?"
6. **Jesus não faz mal a ninguém:** a água viva × a Coca-Cola.
7. **A pregação de domingo:** "O que a gente falou mesmo domingo?" → a lógica do Salmo 1.

## Gate de aprovação
- [x] Dor/pergunta específica
- [ ] Demanda com dados: sem crédito no vidIQ; revisar no D+7
- [x] Título, thumb e hook com a mesma promessa
- [x] 3 hooks considerados e pontuados (A = 10/10)
- [x] Falas reais, nenhum fato inventado (os casos da empresa e do gerente são do pregador)
- [x] Mapa com IN/OUT reais
- [x] A conclusão entrega a promessa: "o problema não está na semente, a terra sou eu; o Espírito Santo é o arado"
- [ ] Aprovação do Manoel: entregue para revisão junto com o vídeo, porque ele pediu para seguir direto

## Hipótese e revisão
- **Hipótese:** o tema "scroll infinito" (vício em tela) aproxima a pregação de quem não costuma ver culto, e assim aumenta o CTR em relação aos títulos só bíblicos.
- **Revisão:** D+7 e D+28.
  - Impressões e CTR de A × B × C.
  - Retenção aos 30 s e a 1:09 (fim do hook).
  - Comentários na pergunta do CTA.
