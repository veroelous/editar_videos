# Plano dos Shorts de "O preço oculto de empreender que ninguém te conta" (Desenvolve Mais, 17/12/2026).
# Rodar em brutos/dmais_1217 depois do corta.py. Índices = palavras da FONTE (fonte_words), mapeados para o master.
# As palavras do hook aparecem 2× no master (hook + corpo): o mapa fica com a ÚLTIMA ocorrência (corpo).
import json
WS = json.load(open("edit/transcripts/bruto.json"))["words"]; M = {}
for j, w in enumerate(WS): M[(w["src"], w["i_src"])] = j
A = "fonte_words"
def S(i, fw=True):
    for k in (range(i, i + 60) if fw else range(i, i - 60, -1)):
        if (A, k) in M: return M[(A, k)]
def sp(*rr): return [[S(a), S(b, False)] for a, b in rr]
def card(i, dur, l1, l2): return {"at": S(i), "dur": dur, "linhas": [[l1, "small"], [l2, "gold"]]}
def badge(i, n): return {"at": S(i), "n": n}
VT = "O preço oculto de empreender que ninguém te conta"
plan = {
 "s1": dict(slug="voce_nao_e_uma_maquina", kicker="você não é uma", hero="MÁQUINA", tag="você é uma pessoa",
            spans=sp((1372, 1381), (1329, 1371), (1382, 1406), (1408, 1421)),
            cards=[card(1392, 4.4, "uma pessoa precisa de", "pausa, família e Deus")],
            fortes=["máquina", "pessoa", "pressionando", "pausa", "família", "Deus", "estrutura"]),
 "s2": dict(slug="mais_preso_que_empregado", kicker="mais preso que", hero="EMPREGADO", tag="liberdade?",
            spans=sp((1154, 1256)),
            cards=[card(1247, 4.0, "você não é fraco", "está carregando peso demais")],
            fortes=["liberdade", "preso", "empregado", "fraco", "peso"]),
 "s3": dict(slug="isso_nao_e_dedicacao", kicker="isso não é", hero="DEDICAÇÃO", tag="vida saudável",
            spans=sp((1946, 1961), (1913, 1933), (1962, 1986), (1993, 2011)),
            cards=[card(1993, 4.4, "sua empresa existe", "por causa da sua família")],
            fortes=["esgotado", "esgotamento", "bagunça", "fase", "presente", "família", "primeiro"]),
 "s4": dict(slug="caixa_sem_descanso", kicker="não adianta ter caixa", hero="SEM PAZ", tag="crescer por dentro",
            spans=sp((495, 518), (403, 476), (483, 489), (519, 529)),
            badges=[badge(403, 1), badge(431, 2), badge(463, 3)],
            fortes=["caixa", "descanso", "presença", "frio", "planilha", "família", "paz", "desmoronando"]),
 "s5": dict(slug="o_que_a_planilha_nao_mostra", kicker="o que a planilha", hero="NÃO MOSTRA", tag="gestão e direção",
            spans=sp((604, 609), (619, 734)),
            cards=[card(722, 4.6, "a empresa precisa de gestão", "a pessoa precisa de direção")],
            fortes=["planilha", "peso", "medo", "saldo", "cura", "esgotada", "direção"]),
 "s6": dict(slug="nao_idolatre_sua_empresa", kicker="não idolatre a sua", hero="EMPRESA", tag="o centro tem dono",
            spans=sp((977, 1037), (1046, 1064)),
            cards=[card(1046, 4.0, "crescer sem paz", "vira prisão")],
            fortes=["Deus", "idolatre", "centro", "Jesus", "paz", "prisão"]),
 "s7": dict(slug="4_perguntas_para_todo_dono", kicker="todo dono precisa responder", hero="4 PERGUNTAS", tag="empresa saudável",
            spans=sp((1653, 1667), (1767, 1858)),
            badges=[badge(1767, 1), badge(1777, 2), badge(1796, 3), badge(1810, 4)],
            fortes=["pessoa", "processo", "desgasta", "sozinha", "pressão", "sobra", "saudável", "destruir"]),
}
for v in plan.values():
    v["video_titulo"] = VT
    v["fixes"] = {"IRP": "ERP"}
json.dump(plan, open("edit/shorts_plan.json", "w"), ensure_ascii=False, indent=1)
for k, v in plan.items():
    d = sum(WS[b]["end"] - WS[a]["start"] for a, b in v["spans"])
    print(k, v["spans"], f"{d:.1f}s", " | ", " ".join(WS[v["spans"][0][0] + n]["text"] for n in range(10)))
