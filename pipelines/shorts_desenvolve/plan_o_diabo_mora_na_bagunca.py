# Plano dos Shorts "O diabo mora na bagunça" (Desenvolve Mais). Rodar em brutos/dmais_1204 depois do corta.py.
# Índices = palavras da transcrição da FONTE (edit/transcripts/fonte.json); mapeados para o master (corpo, não o cold open).
import json
WS = json.load(open("edit/transcripts/bruto.json"))["words"]; M = {}
for j, w in enumerate(WS): M[(w["src"], w["i_src"])] = j
def S(i, fw=True):
    for k in (range(i, i + 60) if fw else range(i, i - 60, -1)):
        if ("fonte", k) in M: return M[("fonte", k)]
def sp(*rr): return [[S(a), S(b, False)] for a, b in rr]
def card(i, dur, l1, l2): return {"at": S(i), "dur": dur, "linhas": [[l1, "small"], [l2, "gold"]]}
VT = "O diabo mora na bagunça"
plan = {
 "s1": dict(slug="iphone_com_a_parede_rachada", kicker="iPhone de 8 mil com a", hero="PAREDE RACHADA", tag="prioridades",
            spans=sp((1083, 1170)), cards=[card(1162, 3.2, "eu sei que você merece", "mas o diabo mora na bagunça")]),
 "s2": dict(slug="o_diabo_mora_na_bagunca", kicker="o diabo mora", hero="NA BAGUNÇA", tag="organização",
            spans=sp((1162, 1170), (1188, 1208), (1217, 1244), (1282, 1329)), cards=[card(1217, 4, "Deus mora", "na organização")]),
 "s3": dict(slug="quarto_da_bagunca", kicker="você tem um", hero="QUARTO DA BAGUNÇA?", tag="oração",
            spans=sp((1422, 1489), (1502, 1533), (1627, 1643)), cards=[card(1518, 4.5, "quarto da bagunça", "e nenhum quarto de oração?")]),
 "s4": dict(slug="o_feito_e_melhor_que_o_perfeito", kicker="o feito é melhor que", hero="O PERFEITO", tag="fazer",
            spans=sp((217, 271), (305, 339), (385, 408)), cards=[card(244, 5, "o perfeito no papel", "não sai da gaveta")]),
 "s5": dict(slug="esses_dias_eu_tinha_20", kicker="esses dias eu tinha 20.", hero="TÔ COM 51", tag="fracasso",
            spans=sp((421, 514)), cards=[card(468, 5, "o fracasso só acontece", "quando a pessoa desiste")]),
 "s6": dict(slug="casa_de_ferreiro", kicker="casa de ferreiro,", hero="ESPETO DE PAU", tag="procrastinação",
            spans=sp((541, 601), (637, 674)), cards=[card(652, 4, "casa de ferreiro", "não pode ter espeto de pau")]),
}
for v in plan.values(): v["video_titulo"] = VT; v["fixes"] = {"Manuel": "Manoel"}
json.dump(plan, open("edit/shorts_plan.json", "w"), ensure_ascii=False, indent=1); print({k: v["spans"] for k, v in plan.items()})
