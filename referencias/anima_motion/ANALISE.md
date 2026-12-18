# Referência: "Animação genérica não dá… Então salva essas dicas" (18/12/2026)

Reel vertical 720×1280, 30 fps, 66,9 s. Criador que ensina a pedir animações ao Claude com **termos de motion design**. Identidade dele: fundo off-white, acento laranja #FF4D1A, cards escuros arredondados com brilho laranja. **Não copiamos a marca:** a implementação usa a paleta D+ (azul #2B6BFB + amarelo) e pode ser trocada para o grafite do Seu Missias.

Transcrição salva em `brutos/ref_animacao/words.json` (fora do git).

## 1. Roteiro (tempos do original)
| Tempo | Fala | O que aparece |
|---|---|---|
| 0,2–3,9 | "O segredo para sua animação não ficar genérica é pedir com esses termos de motion." | Gancho: título grande + legenda montando palavra a palavra |
| 3,9–8,6 | **Easing**: "sai devagar, acelera e freia antes de parar" | Bolinha com curva de velocidade |
| 8,6–12,6 | **Motion blur**: "o borrão que deixa a velocidade visível" | Objeto rápido com rastro |
| 12,6–16,7 | **Pull back**: "começa num detalhe e vai se afastando até mostrar o todo" | Zoom de saída |
| 16,7–21,3 | **Parallax**: "cada camada anda num ritmo" | Camadas em profundidade |
| 21,3–27,5 | "Pausa rapidinho… tem curso cobrando caro… de graça. Em troca, só me segue, combinado?" | Ícone de pausa, preço riscado (R$997 → R$0), círculo à mão em "de graça", card de seguir com cursor + pílula "combinado?" com avatar |
| 27,5–30,5 | "Voltando, as transições." | Título de seção "(05) transições" |
| 30,5–33 | **Match cut**: "a forma que fecha uma cena abre a próxima" | Círculo vira a letra O da cena seguinte |
| 33–37 | **Track matte**: "a palavra vira uma janela e outra cena passa por dentro" | Vídeo dentro das letras, que crescem até a tela cheia |
| 37–40 | **Wipe**: "uma cena entra varrendo a outra" | Varredura diagonal com borda colorida |
| 40–44 | **Glitch**: "a tela falha de propósito para avisar que mudou" | RGB separado, fatias deslocadas |
| 44–47 | **Mask reveal**: "a palavra sobe detrás de uma linha" | Palavra nasce de baixo de um fio |
| 47–49,4 | **Split text**: "cada palavra entra no ritmo da voz" | Palavras uma a uma |
| 49,4–53,6 | **Grain**: "tira aquele liso de computador" | Antes/depois com granulação |
| 53,6–55,5 | **Glow**: "puxa o olho pro que importa" | Brilho (bloom) no elemento principal |
| 55,5–57,7 | **Som**: "dá peso a cada movimento" | Ondas/ícone de som, whooshes audíveis |
| 57,7–61,9 | "Junta tudo no pedido…" | Card de prompt digitando + chips com os termos (recap) |
| 61,9–66,9 | "Salva pra copiar depois e comenta: qual desses você vai testar primeiro?" | Mockup de post do Instagram, ícone de salvar ficando colorido |

## 2. Recursos de edição do próprio reel (além dos 12 termos)
- **Título de seção:** número entre parênteses + kicker + fio fino + título grande com ponto colorido no fim. Sai borrando para cima (motion blur).
- **Legenda embaixo, alinhada à esquerda, montando palavra a palavra:** palavra nova entra desfocada e sobe; palavra-chave na cor de acento; ênfase em serifa itálica.
- **Quebra de retenção no meio** ("pausa rapidinho"): ícone de pausa + pedido de follow com card e pílula-adesivo. Fica no meio porque quem chegou até ali já está engajado.
- **Ancoragem de preço:** valor alto riscado caindo para R$0 com contador.
- **Círculo desenhado à mão** em volta da palavra que importa.
- **Recap como prompt:** card digitando o pedido + chips acendendo com cada termo.
- **CTA salvar:** mockup de post com o ícone de salvar mudando de estado (o pedido vira gesto visível).
- Ritmo: um termo a cada ~3,5–4 s, sempre fala → exemplo visual imediato. SFX em cada entrada (whoosh, pop, click, glitch).

## 3. O que foi implementado (`pipelines/efeitos/motion.py`)
Todas as funções têm cores padrão D+ e aceitam outras cores. Demo com os 18 itens: `pipelines/efeitos/demo_motion.py` → `brutos/motion_demo/demo_termos_de_motion_entrega.mp4` (67 s).

| Termo / recurso | Função |
|---|---|
| Easing | `ease(x, kind)` (linear/in/out/inout/expo/back/spring), `spring()` |
| Motion blur | `motion_blur(sprite, dx, dy)`, `move(...)` (borrão proporcional à velocidade) |
| Pull back | `pullback(img, t, t0, d, focus, z0)` |
| Parallax | `parallax(size, layers, t, speed)` |
| Match cut | `match_cut(a, b, box_a, box_b, t, t_cut, d, zoom)` |
| Track matte | `track_matte(bg, scene, text, t, t0, ...)`, `text_mask` |
| Wipe | `wipe(a, b, k, angle, soft, edge)` |
| Glitch | `glitch(img, k, seed)`, `glitch_cut(a, b, t, t_cut, d)` |
| Mask reveal | `mask_reveal(layer, text, t, t0, x, base_y, ...)` |
| Split text | `split_text(layer, words, t, ..., key_words, emph)` |
| Grain | `grain(img, t, amount)` |
| Glow | `glow(img, threshold, radius, strength)`, `glow_sprite(...)` |
| Som | `SFX`: whoosh, pop, click, hit, glitch, tick, riser, swipe + `mix()` |
| Título de seção | `section_title(layer, num, kicker, title, t, t0, t1, ...)` |
| Preço que cai | `price_drop(layer, old, new, t, t0, ...)` |
| Pausa rapidinho | `pause_break(...)` + `sticker_pill(...)` |
| Círculo à mão | `hand_circle(layer, box, t, t0, ...)` |
| Recap em prompt | `prompt_card(layer, box, prompt, chips, t, t0, ...)` |
| CTA salvar | `post_save(layer, box, handle, title, t, t0, save_at, ...)` |

## 4. Cuidados para não ficar brega
- **Glitch, wipe com borda colorida e preço riscado** são de espetáculo: no máximo 1 por vídeo, e nunca em pregação/estudo bíblico (Seu Missias).
- Grain sempre sutil (`amount` 4–6). Glow só no elemento principal, nunca na tela toda com threshold baixo.
- Match cut só funciona quando as duas formas ficam no mesmo lugar da tela; calcular `zoom = largura_B / largura_A`.
- Track matte precisa de letra grossa (Inter Black) e de uma cena de fundo com contraste.
- SFX baixos (−12 a −18 dB sob a voz); whoosh só em movimento grande.
