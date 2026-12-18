"""Gera os reel.json (reel_palco2.py) dos curtos da Aliança de Fé, semana 4 (Seu Missias).
Antes: longo_meet.py alianca4/plano.json dump. Depois de 5:52 a câmera é a miniatura do Meet: srcfx amplia a miniatura
para 1920x1080 e framed põe o rosto num cartão (tela cheia ficaria borrada). Todos terminam com "Comenta PALAVRA" e
"Assista o estudo completo no canal" + Inscreva-se (regra de 14/12/2026)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
P = f"{HERE}/plano.json"
O = "/home/user/editar_videos/brutos/alianca4/entrega/curtos"
TILE = [[352.0, 99999.0, "delogo=x=1448:y=644:w=170:h=27,crop=480:266:1440:406,scale=1920:1064:flags=lanczos,pad=1920:1080:0:8"]]
BASE = dict(plan=P, kicker="Manoel Gonçalves · Aliança de Fé", music_db=-12, channel="Seu Missias")
MEET = dict(srcfx=TILE, framed=True, layout="mid", card_w=900, card_y=545, caption_y=1550, title_y=230)   # vídeo no meio, título fixo em cima, legenda embaixo (pedido de 14/12/2026)
R = [
 dict(slug="01_para_quem_deus_esta_falando", cover_src=805.5, **MEET, blks=["volta7", "inalc", "is557", "impio", "filho"],
      **{"from": "Para quem Deus está falando isso?", "to": "É isso que ele tem para nós."},
      skip=[["Olha o 7, tá? Isaías 55, o 7.", "Isaías 55, o 7."], ["Deixa esse caminho. Por quê?", "esse caminho? Por quê?"]],
      title_stack=[["Para quem Deus", "s"], ["está falando", "i"], ["isso?", "b"]], title_until="falando isso?",
      stacks=[{"lines": [["para quem", "s", "Para quem é filho,"], ["é filho,", "i", "é filho,"], ["presta atenção.", "b", "presta atenção."]], "hold": 1.2}],
      flash=[["Está falando com um homem ímpio,", "white"]],
      emph=["ímpio,", "mau.", "filho,", "inalcançável.", "converteu,", "Jesus.", "Alto"],
      cta=["Você já tinha lido Isaías 55 assim?", "Comenta *FILHO*."]),
 dict(slug="02_coitadinho_nao", cover_src=593.0, **MEET, blks=["coitado", "quero", "virada"],
      **{"from": "Não é um caminho assim,", "to": "uma virada de chave para completar."},
      title_stack=[["Coitadinho,", "s"], ["humilde,", "i"], ["miserável?", "b"]], title_until="humilde, miserável.",
      stacks=[{"lines": [["a graça", "s", "mas a graça de Jesus"], ["de Jesus", "i", "de Jesus me alcançou,"], ["me alcançou.", "b", "me alcançou,"]], "hold": 1.2}],
      flash=[["Eu sou sim,", "white"]],
      emph=["coitadinho,", "graça", "luz.", "escuridão,", "melhores,", "chave"],
      cta=["Você ainda se vê como coitadinho?", "Comenta *GRAÇA*."]),
 dict(slug="03_so_quando_precisa", **MEET, blks=["muitos", "segredo", "carona"],
      **{"from": "Muitos buscam a Deus apenas quando", "to": "Mas se manter firme."},
      skip=[["Na verdade, eu estava dando carona, né?", "dando carona, né?"]],
      title_stack=[["Você só", "s"], ["busca a Deus", "i"], ["quando precisa?", "b"]], title_until="enfrentam problemas.",
      stacks=[{"lines": [["viver", "s", "é viver continuamente"], ["na presença", "i", "na presença do"], ["de Deus.", "b", "abençoador Deus."]], "hold": 1.2}],
      emph=["necessidade", "problemas.", "presença", "bênçãos", "firme."],
      cta=["Você busca a Deus ou só as bênçãos?", "Comenta *PRESENÇA*."]),
 dict(slug="04_lanca_a_ansiedade", cover_src=575.75, **MEET, blks=["1pe57", "ansiedade"],
      **{"from": "Lancem sobre ele todas as suas ansiedades,", "to": "não desanime."},
      title_stack=[["Lança sobre Ele", "s"], ["toda a sua", "i"], ["ansiedade.", "b"]], title_until="cuida de vocês.",
      stacks=[{"lines": [["porque Ele", "s", "porque ele cuida de você,"], ["cuida", "i", "cuida de você,"], ["de você.", "b", "de você,"]], "hold": 1.0}],
      emph=["ansiedades,", "ansiedade,", "cuida", "desanime."],
      cta=["Qual ansiedade você entrega hoje?", "Comenta *ENTREGO*."]),
 dict(slug="05_algo_melhor_do_que_voce_quer", cover_src=805.0, **MEET, blks=["filosofia", "is558", "melhor"],
      **{"from": "não é uma ideia,", "to": "Não sou eu."},
      title_stack=[["Deus quer", "s"], ["algo melhor", "i"], ["do que você pede.", "b"]], title_until="é Bíblia, tá?",
      stacks=[{"lines": [["algo", "s", "algo melhor ainda"], ["melhor", "i", "melhor ainda"], ["do que você quer.", "b", "o que você quer."]], "hold": 1.2}],
      flash=[["Saiba que Deus quer", "white"]],
      emph=["filosofia,", "Bíblia,", "altos", "melhor"],
      cta=["O que você está pedindo a Deus?", "Comenta *MELHOR*."]),
 dict(slug="06_ore_a_palavra", cover_src=592.5, **MEET, blks=["mt633", "jo155", "ore"],
      **{"from": "Inclusive, é o que está tatuado aqui.", "to": "Então, ore a palavra, tá?"},
      title_stack=[["O versículo", "s"], ["tatuado", "i"], ["no meu braço.", "b"]], title_until="No meu braço, tá?",
      stacks=[{"lines": [["ore", "s", "Então, ore a palavra,"], ["a palavra.", "i", "a palavra,"]], "hold": 1.4}],
      flash=[["Na sua oração,", "white"]],
      emph=["reino", "justiça.", "videira", "ramos.", "fruto,", "fruto."],
      cta=["Qual versículo você usa para orar?", "Comenta *PALAVRA*."]),
 dict(slug="07_ele_nao_forca_a_porta", cover_src=805.75, **MEET, blks=["forca", "ap320", "jr2913", "palavra"],
      **{"from": "Ele não nos forçará,", "to": "quando me buscarem de todo coração."},
      skip=[["E, para encerrar, Jeremias.", "Vinte e nove, treze,"]],
      title_stack=[["Ele não", "s"], ["força", "i"], ["a porta.", "b"]], title_until="nos guiar.",
      stacks=[{"lines": [["estou", "s", "Eis que estou"], ["à porta", "i", "à porta e bato."], ["e bato.", "b", "e bato."]], "hold": 1.2}],
      emph=["forçará,", "portas.", "porta", "coração.", "palavra"],
      cta=["Você já abriu a porta para Ele?", "Comenta *PORTA*."]),
]
os.makedirs(f"{HERE}/reels", exist_ok=True); os.makedirs(O, exist_ok=True)
for k, r in enumerate(R, 1):
    d = dict(BASE, **r); d["out"] = f"{O}/{d.pop('slug')}.mp4"
    json.dump(d, open(f"{HERE}/reels/{k:02d}.json", "w"), ensure_ascii=False, indent=1)
print(len(R), "reels")
