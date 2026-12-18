> **Consolidado no `DOCUMENTO_MESTRE_EDITORIAL_Dmais_V2.md` (01/12/2026), que prevalece em caso de conflito.**

# Roteiro e gancho — vídeos de DHO (Desenvolve Mais)

**Por que isso importa:** o canal precisa de ~1.000 h/ano para manter a monetização, e hoje ~779 h/ano vêm dos vídeos de música.
A meta para tirar a música é ter **5 vídeos de DHO com 10+ h a cada 28 dias** (relatório de 01/12/2026).
Os dois que já chegaram lá — **"Pare de se culpar"** (11,1 h) e **"Por que você sabe o que fazer, mas não faz?"** (10,2 h) —
têm o mesmo DNA: falam com **"você"**, nomeiam um **conflito interno** que a pessoa sente e prometem resolver um **paradoxo**.
Todo roteiro novo parte disso.

Dados de retenção (YouTube): 20% saem nos primeiros 10 s e 55% no primeiro minuto. Se a retenção aos 30 s passa de 70%, o vídeo é empurrado.
**O vídeo é decidido nos primeiros 30 segundos.**

---

## 1. O gancho (0:00–0:30) — obrigatório em todo vídeo

| Tempo | O que acontece | Exemplo ("Existe uma vida só") |
|---|---|---|
| 0–5 s | **Frase que dói ou surpreende**, olhando para a câmera. Nada de "olá, pessoal", nada de apresentação. | "Uma pessoa pode ter uma carreira muito bem-sucedida… e estar insatisfeitíssima com a própria vida." |
| 5–15 s | **Promessa:** o que a pessoa vai levar deste vídeo. | "Hoje eu vou te mostrar por que isso acontece — e um exercício de 5 minutos para descobrir onde a sua vida está vazando." |
| 15–30 s | **O que está em jogo + laço aberto** (algo que só se resolve no fim). | "E no final eu vou te contar o que eu diria para o Manoel de 20 anos, se pudesse voltar." |

**Fórmulas que funcionam no nosso nicho (escolha uma por vídeo):**
1. **Paradoxo:** "Você sabe exatamente o que precisa fazer. E mesmo assim não faz." 
2. **Espelho (descreve a dor dele):** "Você trabalha o dia inteiro, chega em casa exausto… e sente que não construiu nada."
3. **Contraste chocante:** "Carreira de sucesso. Vida vazia."
4. **Pergunta direta que ele não consegue ignorar:** "Se alguém olhasse a sua agenda da próxima semana, ia achar que a sua família é prioridade?"
5. **Confissão:** "Eu levei 52 anos para entender uma coisa que eu queria ter aprendido aos 20."
6. **Inimigo comum / crença errada:** "Te disseram que é só trabalhar bastante que um dia o reconhecimento chega. Isso é mentira."
7. **História em andamento:** "O funcionário foi três vezes à feira perguntar o preço da laranja… e ficou indignado quando o outro foi promovido."
8. **Número + promessa:** "3 perguntas que valem mais do que mil conselhos."

**Regra de ouro:** gancho, **título** e **thumb** contam a mesma história com palavras diferentes (a thumb não repete o título; o gancho cumpre a promessa dos dois nos primeiros 5 s).

---

## 2. Estrutura do vídeo (10–14 min)

1. **Gancho** (0:00–0:30) — acima.
2. **Identificação** (0:30–1:30): uma situação concreta em que ele se reconhece ("Pensa comigo…"). Termine com a frase-tese do vídeo.
3. **CTA leve nº 1** (~1:30): "Se você já se sentiu assim, comenta EU aqui embaixo." (não pede inscrição ainda)
4. **3 blocos** de ~2–3 min. Cada bloco:
   - abre com uma **pergunta** (vira capítulo);
   - traz **uma história ou exemplo** (pessoa, cliente, a sua própria vida);
   - fecha com **uma frase-chave** curta, fácil de virar Short ("A vida não acontece em departamentos").
   - Entre os blocos, um **re-gancho**: "E aqui vem a parte que quase ninguém percebe…" / "Mas isso ainda não é o pior."
5. **Exercício prático** (papel e caneta) — é o que faz o vídeo ser salvo e compartilhado.
6. **CTA nº 2** (depois do exercício): inscrição + WhatsApp com palavra-chave.
7. **Fechamento com recompensa** (o laço aberto do gancho se resolve aqui) e frase final forte. Sem "é isso, pessoal".

---

## 3. Folha de gravação (preencher antes de ligar a câmera)

```
TEMA (uma dor, em "você"): ______________________________________
TÍTULO: _________________________________________  THUMB (2–4 palavras): ______________
GANCHO 0–5 s (frase exata, decorada): ____________________________________________
PROMESSA 5–15 s: _________________________________________________________________
LAÇO ABERTO (o que só aparece no fim): ___________________________________________
FRASE-TESE: ______________________________________________________________________
BLOCO 1 — pergunta: ______________  história: ______________  frase-chave: ______________
BLOCO 2 — pergunta: ______________  história: ______________  frase-chave: ______________
BLOCO 3 — pergunta: ______________  história: ______________  frase-chave: ______________
EXERCÍCIO: _______________________________________________________________________
PALAVRA DO WHATSAPP: __________   PERGUNTA PARA OS COMENTÁRIOS: ___________________
FECHAMENTO (resolve o laço + frase final): _______________________________________
```

**Na gravação:** fale o gancho **por último** se precisar (grave 2–3 versões e diga "editor, essa é a do gancho, pronto").
Use "editor, pausa" … "play" para ler o próximo bloco; o silêncio de leitura sai na edição.

---

## 4. O que a edição faz (sempre)

- **Cold open:** os primeiros 5–15 s do vídeo são a frase mais forte da gravação, mesmo que ela tenha sido dita no meio
  (em `cortes.json`, uma entrada `"hook": true` antes do vídeo normal — ver `pipelines/youtube_aula/corta.py`).
  Depois do cold open, título cinético + a promessa. Nunca começa com apresentação ("eu tenho X anos", "hoje eu quero falar…").
- Sem pausas de leitura (silêncios > 0,6 s saem) e sem "olá, pessoal".
- Interrupção visual a cada ~30 s (zoom, painel, frase-chave, ícone), capítulos com perguntas.
- CTA de comentário cedo (~1–2 min) e não só no fim — só 16% das pessoas chegam aos últimos 10% do vídeo.
- **Shorts:** os 3 primeiros segundos têm que funcionar sozinhos (frase de impacto + título cinético já na capa).

---

## 5. Banco de temas com gancho (para o público que hoje vem pela música)

Quem chega pelo louvor é cristão e busca paz, sentido e família: os temas de DHO que conversam com isso têm mais chance de reter essa audiência.

| Título | Gancho (0–5 s) |
|---|---|
| Por que você ora, mas a sua vida não muda? | "Você ora todo dia pela mesma coisa… e faz todo dia a mesma coisa." |
| Você está ocupado ou está vivendo? | "A sua agenda está cheia. E a sua vida está vazia." |
| O cansaço que o descanso não resolve | "Você dormiu oito horas e acordou cansado. O problema não é sono." |
| Por que você sabe o que fazer, mas não faz? (parte 2) | "Você não precisa de mais informação. Você precisa de outra coisa." |
| Pare de viver para agradar os outros | "Você diz sim para todo mundo… e não para você mesmo." |
| A comparação que está roubando a sua paz | "Você está comparando os seus bastidores com o palco dos outros." |
| Recomeçar depois dos 40: o que ninguém te conta | "Recomeçar depois dos 40 dá medo. E é justamente por isso que você precisa ouvir isso." |
| Família ou trabalho: por que você sempre perde um dos dois | "Você trabalha pela família. E a família sente a sua falta." |
