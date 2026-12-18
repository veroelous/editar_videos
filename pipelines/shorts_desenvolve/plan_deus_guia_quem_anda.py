# Plano dos Shorts "Deus NÃO vai fazer a sua parte" (Desenvolve Mais). Rodar em brutos/dmais_1206 depois do corta.py.
# Índices = palavras da transcrição da FONTE (edit/transcripts/fonte.json), mapeados para o master (corpo).
import json
WS = json.load(open("edit/transcripts/bruto.json"))["words"]; M = {}
for j, w in enumerate(WS): M[(w["src"], w["i_src"])] = j
def S(i, fw=True):
    for k in (range(i, i + 60) if fw else range(i, i - 60, -1)):
        if ("fonte", k) in M: return M[("fonte", k)]
def sp(*rr): return [[S(a), S(b, False)] for a, b in rr]
def card(i, dur, l1, l2): return {"at": S(i), "dur": dur, "linhas": [[l1, "small"], [l2, "gold"]]}
VT = "Deus NÃO vai fazer a sua parte"
plan = {
 "s1": dict(slug="sem_ligar_o_carro", kicker="direção pra Deus sem", hero="LIGAR O CARRO", tag="movimento",
            spans=sp((306, 317), (252, 305), (318, 345)), cards=[card(288, 4, "o carro só vira", "se estiver em movimento")]),
 "s2": dict(slug="o_certo_pelo_duvidoso", kicker="trocar o certo", hero="PELO DUVIDOSO", tag="decisão",
            spans=sp((670, 806)), cards=[card(704, 4, "e se der errado?", "e se der certo?")]),
 "s3": dict(slug="tres_horas_pra_chegar", kicker="se eu esperasse", hero="CLAREZA TOTAL", tag="primeiro passo",
            spans=sp((862, 948)), cards=[card(944, 3.5, "eu ia estar lá", "até hoje")]),
 "s4": dict(slug="grave_o_primeiro_video", kicker="grave o", hero="1º VÍDEO", tag="começar",
            spans=sp((950, 1074)), cards=[card(1056, 4.5, "sem a estrutura certa?", "vamos com o que tem")]),
 "s5": dict(slug="pedro_esperando_o_mar", kicker="Pedro esperando o", hero="MAR PERFEITO", tag="fé em movimento",
            spans=sp((1135, 1268)), cards=[card(1262, 3.5, "quando você se move", "as coisas acontecem")]),
 "s6": dict(slug="milagre_e_comecar", kicker="milagre é", hero="COMEÇAR", tag="milagre",
            spans=sp((1337, 1470)), cards=[card(1358, 4, "milagre não é o fim", "milagre é a jornada")]),
 "s7": dict(slug="deus_guia_quem_anda", kicker="Deus guia", hero="QUEM ANDA", tag="fé",
            spans=sp((1478, 1567)), cards=[card(1533, 5, "a fé não é pedir mais sinal", "é andar no sinal que já recebeu")]),
}
for v in plan.values(): v["video_titulo"] = VT; v["fixes"] = {"Manuel": "Manoel", "Esther": "Ester"}
json.dump(plan, open("edit/shorts_plan.json", "w"), ensure_ascii=False, indent=1); print({k: v["spans"] for k, v in plan.items()})
