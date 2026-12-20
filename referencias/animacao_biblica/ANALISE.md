# Animação bíblica em desenho (referências do Manoel, 20/12/2026)

Três Reels verticais (720×1280, 30 qps) enviados como referência para transformar um corte de pregação em desenho animado
com a voz original como narração. Quadros de conferência em `quadros/` (folhas a cada 2 s e detalhes).

## 1. "TODA a Bíblia é inspirada por Deus" (@feliz7play, série ConTexto Bíblico / Camelo na Agulha), 89 s
- **Traço:** contorno preto grosso e irregular (cara de feito à mão), cores chapadas e dessaturadas (cinza, lilás, marrom), sem sombra.
- **Personagem:** cabeça grande, sobrancelhas enormes e expressivas (o humor está nelas), olhos meio fechados, boca simples que abre e fecha.
- **Ritmo:** troca de plano a cada ~2 s; vai do close de rosto ao plano aberto (quarto, igreja com púlpito e plateia de costas).
  Animação "em 2s" (~16 desenhos novos por segundo nos primeiros 20 s, contando câmera).
- **Gags visuais:** arrancar página da Bíblia, papel picado caindo, Bíblia "brava" com olhos; cartão preto "MAIS TARDE…" em letra de mão.
- **Texto:** legenda pequena amarela com contorno preto, no meio da tela; marca d'água pequena no topo.
- **Melhor coisa:** expressão facial + plano/contraplano (pregador no púlpito × ouvinte na plateia) contam a história sem precisar de muito movimento.

## 2. "Como eu imaginava João escrevendo sobre Pedro" (meme), 80 s
- **Cena única**, câmera parada, enquadramento quadrado no meio da tela vertical com faixas pretas; texto fixo branco no topo.
- **Luz:** lamparina com halo quente e vinheta escura em volta (clima íntimo, de noite).
- **Animação limitada** (~9 desenhos/s): só cabeça, olhos, boca e mão com a pena se mexem; o humor vem da pausa e do olhar para a câmera.
- **Melhor coisa:** a lamparina + vinheta (ótima para momentos de reflexão) e o "olhar para a câmera" como piada.

## 3. "Confundindo o inimigo" (@brunozoinc), 33 s
- **Traço limpo vetorial**, contorno preto uniforme, paleta noturna azul com feixe de luz da lua pela janela.
- **Plano/contraplano** por cima do ombro: o rapaz orando × o diabinho anotando; cada fala é um corte.
- **Texto:** título amarelo fixo no topo ("CONFUNDINDO O INIMIGO") + fala centralizada em caixa alta branca, fonte de quadrinho com brilho escuro.
- **Personagem secundário com olhos enormes** (reação exagerada) e objeto de cena (papel e caneta) que vira piada.
- **Melhor coisa:** título fixo no topo + fala grande no centro; luz recortada (feixe) dando profundidade a um cenário simples.

## O que levamos para o Seu Missias (aplicado em `pipelines/animacao/land_rover/`)
| Técnica | De onde | Como ficou |
|---|---|---|
| Contorno grosso tremido ("line boil") | 1 | filtro SVG `feTurbulence` + `feDisplacementMap` com semente trocando a cada desenho |
| Animação em 2s (15 desenhos/s) | 1, 3 | render a 15 qps duplicado para 30 qps |
| Sobrancelhas que contam a piada | 1 | "Infelizmente" (triste) → "felizmente" (sorriso); piscadinha no "já deu para entender" |
| Plano/contraplano púlpito × plateia | 1, 3 | "você não está numa igreja…" mostrado da plateia |
| Boca sincronizada com a voz | 1 | envelope da voz por quadro (aberta/fechada) |
| Lamparina + vinheta + olhar para a câmera | 2 | João em Patmos no "Nenhum." |
| Feixe de luz / céu com luz de cima | 3 | Land Rover subindo para o céu antes do carimbo "NÃO" |
| Título fixo no topo + fala no centro | 3 | título da capa nos primeiros 4 s; legenda Inter + ênfase em Instrument Serif dourada (identidade Seu Missias) |
| Gag visual com objeto | 1, 3 | Palio 2005 tossindo fumaça e soltando o para-choque; balão de pensamento que estoura (POP) |

Cuidados: Jesus não aparece caricaturado (a cruz e a luz representam); cenas sérias (cruz, morte dos apóstolos, "você vai morrer")
saem do humor para silhueta, pôr do sol e holofote.
