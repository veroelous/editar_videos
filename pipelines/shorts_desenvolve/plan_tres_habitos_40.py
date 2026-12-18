# Plano dos Shorts "3 hábitos que mudaram minha vida depois dos 40" (Desenvolve Mais, 07/12/2026).
# Rodar em brutos/dmais_1207 depois do corta.py. Índices = palavras das FONTES (seg1/seg2), mapeados para o master.
import json
WS = json.load(open("edit/transcripts/bruto.json"))["words"]; M = {}
for j, w in enumerate(WS): M[(w["src"], w["i_src"])] = j
def S(src, i, fw=True):
    for k in (range(i, i + 60) if fw else range(i, i - 60, -1)):
        if (src, k) in M: return M[(src, k)]
def sp(*rr): return [[S(s, a), S(s, b, False)] for s, a, b in rr]
def card(s, i, dur, l1, l2): return {"at": S(s, i), "dur": dur, "linhas": [[l1, "small"], [l2, "gold"]]}
def badge(s, i, n): return {"at": S(s, i), "n": n}
A, B = "seg1", "seg2"
VT = "3 hábitos que mudaram minha vida depois dos 40"
plan = {
 "s1": dict(slug="nunca_e_tarde_depois_dos_40", kicker="você não está", hero="VELHO DEMAIS", tag="depois dos 40",
            spans=sp((A, 17, 81), (A, 108, 126), (B, 1644, 1715)),
            badges=[badge(B, 1670, 1), badge(B, 1678, 2), badge(B, 1702, 3)], fortes=["velho", "adiando", "40", "registrar", "corpo"]),
 "s2": dict(slug="obesidade_intelectual", kicker="obesidade", hero="INTELECTUAL", tag="saber × fazer",
            spans=sp((B, 533, 554), (B, 600, 610), (B, 616, 632), (B, 663, 680)),
            cards=[card(B, 674, 4.2, "saber muito não é", "evoluir muito")], fortes=["obesidade", "intelectual", "acumulando", "prática", "saber", "fazer"]),
 "s3": dict(slug="antes_do_proximo_curso", kicker="antes do", hero="PRÓXIMO CURSO", tag="aplicar",
            spans=sp((B, 861, 943)),
            cards=[card(B, 883, 3.6, "o que eu aprendi", "e ainda não pratiquei?"), card(B, 931, 4.0, "não é mais conhecimento", "é aplicar o que já sabe")],
            fortes=["desafio", "curso", "livro", "prática", "conhecimento", "aplicar"]),
 "s4": dict(slug="sem_vontade_de_treinar", kicker="vontade de treinar?", hero="NUNCA", tag="cuidar do corpo",
            spans=sp((B, 1005, 1027), (B, 1244, 1297), (B, 1611, 1643)),
            cards=[card(B, 1611, 4.2, "não espere a vontade", "a vontade não vem")], fortes=["nunca", "obrigo", "maratona", "tanquinho", "vontade"]),
 "s5": dict(slug="o_corpo_que_vai_te_levar", kicker="o corpo que vai", hero="TE LEVAR", tag="uma vida só",
            spans=sp((B, 1427, 1519), (B, 1531, 1537)),
            cards=[card(B, 1531, 3.0, "existe uma vida só", "tá tudo conectado")], fortes=["adianta", "corpo", "esquece", "tudo", "vida"]),
 "s6": dict(slug="tiozinho_de_80_anos", kicker="ele tem quase", hero="80 ANOS", tag="evoluir sempre",
            spans=sp((B, 1719, 1729), (B, 1746, 1761), (B, 1762, 1778), (B, 1841, 1892)),
            cards=[card(B, 1888, 3.2, "não é chegar no pódio", "é sempre continuar evoluindo")], fortes=["tiozinho", "voltas", "80", "inspiração", "pódio", "evoluindo"]),
 "s7": dict(slug="o_que_te_preocupava_ha_5_anos", kicker="o que te preocupava", hero="HÁ 5 ANOS?", tag="diário de bordo",
            spans=sp((A, 213, 295), (A, 419, 477), (A, 486, 521), (B, 0, 9)),
            cards=[card(B, 0, 3.6, "a sua própria história", "também ensina")], fortes=["lembro", "registrado", "diários", "problema", "história"]),
}
for v in plan.values():
    v["video_titulo"] = VT
    v["fixes"] = {"Manuel": "Manoel", "Esther": "Ester", "pódium": "pódio", "berando": "beirando"}
json.dump(plan, open("edit/shorts_plan.json", "w"), ensure_ascii=False, indent=1)
print({k: v["spans"] for k, v in plan.items()})
