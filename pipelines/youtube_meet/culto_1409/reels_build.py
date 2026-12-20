"""Gera os reel.json (reel_palco2.py) dos curtos do culto 14/09/2025 ("A vida virou um scroll infinito", Seu Missias).
Antes: longo_meet.py culto_1409/plano.json dump. Fonte 720p com o palco inteiro e o pregador pequeno: layout "mid"
(título fixo em cima, cartão no meio, legenda embaixo) com o cartão em plano médio que abre quando ele anda (card_wide), sem super-resolução.
Todos terminam com "Comenta PALAVRA" e "Assista a pregação completa no canal" + Inscreva-se (regra de 14/12/2026)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
P = f"{HERE}/plano.json"
O = "/home/user/editar_videos/brutos/missias_1220/entrega/curtos"
BASE = dict(plan=P, kicker="Manoel Gonçalves · pregação", music_db=-13, channel="Seu Missias", end_line="Assista a pregação", end_word="completa")
# 20/12/2026 (Manoel): o cartão fechado (card_src=190 + super-resolução) ficou borrado/"pintura". Agora plano médio
# (cintura para cima, ~310 px da fonte) que abre para o corpo inteiro (~470 px) quando ele anda; sem super-resolução.
MID = dict(layout="mid", card_w=900, card_y=560, caption_y=1560, title_y=235, src_h=720, card_wide=470,
           lev={"W": 1.0, "M": 1.5, "C": 1.5}, cycle="M", walk_px=140, grain=2.5)
R = [
 dict(slug="01_a_vida_virou_um_scroll_infinito", **MID, blks=["virou", "solo"],
      **{"from": "Você está num scroll infinito aí,", "to": "receber a semente."},
      title_stack=[["A vida virou", "s"], ["um scroll", "i"], ["infinito.", "b"]],
      emph=["infinito.", "dopamina,", "espinho.", "solo?", "semente.", "solo"],
      cta=["Quanto tempo você rola a tela por dia?", "Comenta *SCROLL*."]),
 dict(slug="02_jesus_nao_subiu_ao_ceu_de_land_rover", **MID, blks=["teologia", "heroi", "morrer"],
      **{"from": "E aí tem gente que gosta da prosperidade.", "to": "vida eterna com Jesus."},
      title_stack=[["Jesus não subiu", "s"], ["ao céu de", "i"], ["Land Rover.", "b"]],
      emph=["prosperidade.", "palavra.", "cruz.", "Rover.", "helicóptero.", "morrer.", "eterna"],
      cta=["O que te prometeram por seguir Jesus?", "Comenta *CRUZ*."]),
 dict(slug="03_deus_nao_esta_nem_ai_com_o_algoritmo", **MID, blks=["substitui", "rapido", "algoritmo", "hb138"],
      **{"from": "É um processo, assim como é um processo para o exercício,", "to": "vai continuar sendo."},
      title_stack=[["Deus não está", "s"], ["nem aí com", "i"], ["o algoritmo.", "b"]],
      emph=["processo", "rápidos.", "segundos,", "infinito.", "algoritmo.", "mesmo."],
      cta=["Você pula o vídeo se demorar 3 segundos?", "Comenta *PACIÊNCIA*."]),
 dict(slug="04_comecou_com_20_reais", **MID, blks=["tigrinho", "empresa", "gerente", "blindado"],
      **{"from": "Joguinho do Tigrinho.", "to": "com meditação da palavra, dia e noite."},
      skip=[["Abre um parênteses aqui para.", "do jeito que ela vive hoje te roubando do evangelho."],
            ["eu atendo", "Um outro caso:"],
            ["E o salto que ele vai pegar", "já viu um caso assim também."],
            ["Alcoolismo começa assim.", "Prostituição começa assim."]],   # ≤ 90 s
      title_stack=[["Começou com", "s"], ["20 reais.", "i"], ["Virou 300 mil.", "b"]],
      emph=["Tigrinho.", "dinheiro,", "jogo.", "reais.", "assim.", "cuidado,", "blindado,"],
      cta=["Você conhece alguém preso nas bets?", "Comenta *LIVRE*."]),
 dict(slug="05_academia_so_no_domingo", **MID, blks=["c6", "academia"],
      **{"from": "tem uma galera aqui que gosta de academia,", "to": "E vai embora."},
      title_stack=[["Academia", "s"], ["só no", "i"], ["domingo?", "b"]],
      emph=["academia,", "leão,", "Nunca,", "domingo,", "embora."],
      cta=["Quantos dias você abre a Bíblia na semana?", "Comenta *BÍBLIA*."]),
 dict(slug="06_jesus_nao_faz_mal_a_ninguem", **MID, blks=["jo414", "agua", "naofaz", "coca"],
      **{"from": "Eu fui pesquisar se tinha", "to": "Era o certo."},
      title_stack=[["Jesus", "s"], ["não faz mal", "i"], ["a ninguém.", "b"]],
      emph=["água.", "água", "ninguém.", "ninguém,", "vida?", "mal."],
      cta=["Quem precisa beber dessa água hoje?", "Comenta *ÁGUA*."]),
 dict(slug="07_voce_lembra_da_pregacao_de_domingo", **MID, blks=["lembra", "logica"],
      **{"from": "Se alguém. Você está aí no", "to": "vai acontecer o quê?"},
      title_stack=[["Você lembra", "s"], ["da pregação", "i"], ["de domingo?", "b"]],
      emph=["domingo?", "ruminando,", "lógica,", "sucedido.", "quê?"],
      cta=["O que você lembra do último culto?", "Comenta *RUMINAR*."], fixw=[["hoje eu tenho", "eu comi"]]),
]
os.makedirs(O, exist_ok=True); os.makedirs(f"{HERE}/reels", exist_ok=True)
# capa = quadro-chave da live (a cada 5 s; muito mais nítido que os quadros do meio, a 440 kbps), de frente, olhos abertos,
# boca fechada; escolhidos a olho em edit/capas_key.jpg (03 com o celular na mão, 06 com a garrafa de água: combinam com o tema)
COVER = {"01": 1745, "02": 605, "03": 2760, "04": 3135, "05": 1290, "06": 2340, "07": 1100}
for r in R:
    d = dict(BASE, **r); d["cover_src"] = COVER[r["slug"][:2]]; d["out"] = f"{O}/{r['slug']}.mp4"
    json.dump(d, open(f"{HERE}/reels/{r['slug']}.json", "w"), ensure_ascii=False, indent=1)
print(len(R), "reels")
