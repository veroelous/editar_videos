# Plano dos Shorts "Como mudar de vida depois dos 40 sem começar do zero" (Desenvolve Mais, 21/12/2026).
# Rodar em brutos/dmais_2112 depois do corta.py:  python3 plan_mudar_depois_40.py  → edit/shorts_plan.json
# Trechos por texto + tempo aproximado na câmera (cam_principal.mp4); usa a cópia do CORPO (não a do gancho).
import json, re, unicodedata as ud
WS = json.load(open("edit/transcripts/bruto.json"))["words"]; CAM = json.load(open("edit/transcripts/cam.json"))["words"]
HOOK_END = next(j for j, w in enumerate(WS) if w["start"] > 39.5)
LAST = {}
for j, w in enumerate(WS):
    if j >= HOOK_END: LAST[w["i_src"]] = j
def n(s): s = ud.normalize("NFD", s.lower()); return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if ud.category(c) != "Mn"))
def cam_idx(txt, tc):
    q = [n(x) for x in txt.split()]; best = None
    for i in range(len(CAM) - len(q) + 1):
        if [n(CAM[i + k]["text"]) for k in range(len(q))] == q:
            d = abs(CAM[i]["start"] - tc)
            if best is None or d < best[0]: best = (d, i)
    if best is None or best[0] > 25: raise KeyError((txt, tc))
    return best[1]
def I(txt, tc, last=False):
    """Índice no bruto da 1ª palavra do trecho (ou da última, com last=True)."""
    i = cam_idx(txt, tc) + (len(txt.split()) - 1 if last else 0)
    for k in (range(i, i + 30) if not last else range(i, i - 30, -1)):
        if k in LAST: return LAST[k]
    raise KeyError(txt)
def sp(*rr): return [[I(a, ta), I(b, tb, True)] for a, ta, b, tb in rr]
def card(txt, tc, dur, l1, l2): return {"at": I(txt, tc), "dur": dur, "linhas": [[l1, "small"], [l2, "gold"]]}
def badge(txt, tc, k): return {"at": I(txt, tc), "n": k}
def tela(a, ta, b, tb): return [I(a, ta), I(b, tb, True)]

VT = "Como mudar de vida depois dos 40 sem começar do zero"
plan = {
 "s1": dict(slug="voce_nao_comeca_do_zero", kicker="depois dos 40", hero="NÃO É DO ZERO", tag="sua bagagem",
            spans=sp(("Zero inscritos, zero", 789, "compartilhar? Não,", 800),
                     ("Eu não estou começando do zero.", 810, "Eu estou começando.", 814),
                     ("Só que eu estou", 816, "meus queridos.", 821),
                     ("Se você tem mais de 40,", 942, "começando do zero.", 951),
                     ("Então, se você tem histórias", 1047, "fazer isso.", 1054)),
            telas=[tela("Eu não estou começando do zero.", 810, "meus queridos.", 821)],
            cards=[card("Então, se você tem histórias", 1047, 4.4, "você não começa do zero", "começa com a sua bagagem")],
            fortes=["zero", "bagagem", "52", "40", "50", "60", "histórias", "experiência"]),
 "s2": dict(slug="o_sonho_de_outra_pessoa", kicker="o seu sonho ou", hero="O DE OUTRO?", tag="decisão",
            spans=sp(("mas se você não está construindo", 1147, "de outra pessoa.", 1158),
                     ("Você já tem certeza", 1104, "largar tudo isso daqui?", 1123),
                     ("E foi o que aconteceu", 1159, "Mas eu não fui.", 1163)),
            cards=[card("E foi o que aconteceu", 1159, 4.0, "fui chamado para o sonho de outro", "mas eu não fui")],
            fortes=["sonho", "outra", "pessoa", "certeza", "bom", "largar", "fui"]),
 "s3": dict(slug="eu_so_trabalho_no_caixa", kicker="“eu só trabalho", hero="NO CAIXA”", tag="o que você já sabe",
            spans=sp(("Eu chego pra uma", 1674, "mudar de área.", 1682),
                     ("Ela responde assim,", 1688, "no caixa.", 1692),
                     ("e quem é que ensina", 1749, "funcionários novos, né?", 1753),
                     ("Aí ela fala,", 1760, "que ensino.", 1762),
                     ("E quando o caixa", 1779, "final do dia?", 1783),
                     ("Quem é que eles", 1786, "eles chamam?", 1788),
                     ("Eles se chamam eu,", 1794, "está o problema.", 1801),
                     ("Olha só o que", 1817, "os problemas.", 1837)),
            cards=[card("Olha o que está", 1827, 5.2, "dentro do “só”:", "ensinar e encontrar erros")],
            fortes=["caixa", "só", "ensina", "ensino", "chamam", "problema", "treinar", "investigar", "erros"]),
 "s4": dict(slug="ensine_em_3_passos", kicker="ensine qualquer coisa", hero="EM 3 PASSOS", tag="quem ensina",
            spans=sp(("Imagina aí que", 2085, "pelo meio do caminho", 2095),
                     ("Então, como que eu ensino", 2121, "em três passos?", 2124),
                     ("Olha o armário da", 2147, "a geladeira, perfeito?", 2153),
                     ("Passo 2 aí é", 2165, "que falta.", 2168),
                     ("E em terceiro lugar.", 2172, "por setor.", 2178),
                     ("Agora é a sua vez.", 2226, "fez na vida?", 2236),
                     ("Mas para você, mesmo", 2245, "olhos fechados.", 2254)),
            telas=[tela("Então, como que eu ensino", 2121, "por setor.", 2178)],
            badges=[badge("Olha o armário da", 2147, 1), badge("Passo 2 aí é", 2165, 2), badge("E em terceiro lugar.", 2172, 3)],
            fortes=["passos", "geladeira", "anote", "falta", "setor", "vez", "ensinaria", "fechados"]),
 "s5": dict(slug="a_pergunta_da_ceia_de_natal", kicker="a pergunta da", hero="CEIA DE NATAL", tag="fim de ano",
            spans=sp(("Sabe aquela hora", 314, "te pergunta.", 322),
                     ("Ele faz a pergunta", 341, "do mesmo jeito?", 347),
                     ("Só que aí acaba", 446, "pra sua casa ali.", 452),
                     ("E aquela pergunta daquele", 453, "no carro, né?", 466),
                     ("Você continua no", 466, "no mesmo lugar.", 488)),
            cards=[card("Na verdade, o que", 471, 4.6, "continua no mesmo lugar?", "a pergunta vai junto no carro")],
            fortes=["ceia", "natal", "parente", "mesmo", "jeito", "carro", "lugar", "parado", "estagnado"]),
 "s6": dict(slug="quem_te_procura", kicker="quem te procura", hero="SABE QUE É BOM", tag="o que você já sabe",
            spans=sp(("Pega seu celular.", 1280, "você sabe responder.", 1298),
                     ("Porque só dela", 1330, "faz isso bem.", 1340),
                     ("Você pode achar que", 1359, "procurou você.", 1374)),
            cards=[card("Não procurou outra pessoa,", 1372, 3.2, "não procurou outra pessoa", "procurou você")],
            fortes=["celular", "procurando", "bom", "problema", "responder", "bem", "qualquer", "você"]),
}
for v in plan.values():
    v["video_titulo"] = VT
    v["fixes"] = {"Manuel": "Manoel"}
json.dump(plan, open("edit/shorts_plan.json", "w"), ensure_ascii=False, indent=1)
for k, v in plan.items():
    d = sum(WS[b]["end"] - WS[a]["start"] for a, b in v["spans"])
    print(k, v["slug"], f"~{d:.1f}s de fala", "|", " ".join(WS[i]["text"] for i in range(v["spans"][0][0], v["spans"][0][0] + 8)))
