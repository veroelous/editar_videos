#!/usr/bin/env python3
"""Gera plano_v8.json (vídeo longo da Ester, "15 de nov") a partir das linhas do transcript (lines.json)."""
import json, sys, re
V = sys.argv[1]
W = json.load(open(f"{V}/t8.json"))["words"]; L = json.load(open(f"{V}/lines.json"))
def ls(n): return W[L[n-1][0]]["s"]
def le(n): return W[L[n-1][1]]["e"]
def wfind(n, txt, which="s"):
    a, b = L[n-1]
    for i in range(a, b+1):
        if re.sub(r"[^\wÀ-ÿ]", "", W[i]["w"]).lower() == txt.lower(): return W[i][which]
    raise SystemExit(f"palavra {txt} não achada na L{n}")
def R(a, b, **k): return dict(a=round(a,3), b=round(b,3), **k)

# ---- gancho (cold open): 3 frases da própria gravação, em tensão crescente
cold = [R(wfind(2,"Enquanto"), le(2)),
        R(ls(77), le(77)),
        R(ls(274), le(274))]
body_lines = [  # (primeira linha, última linha, título do capítulo | None)
    (3, 12, "Hoje eu falo de maternidade"),
    (13, 48, "Mandar as filhas para a escola"),
    (49, 69, "O medo dos olhares"),
    (70, 97, "Elas me apresentam ao mundo"),
    (98, 106, "Voltei para a sala de aula"),
    (109, 149, None),
    (151, 157, None),
    (158, 170, None),
    (144, None, None),  # placeholder removido abaixo
]
body_lines = [x for x in body_lines if x[1]]
rng, chap = [], []
def add(n0, n1, title=None, a=None, b=None, **k):
    r = R(a if a is not None else ls(n0), b if b is not None else le(n1), **k)
    rng.append(r)
    if title: chap.append(dict(t=r["a"], title=title))
add(3, 12, "Hoje eu falo de maternidade")
add(13, 48, "Mandar as filhas para a escola", a=wfind(13, "Eu"))
add(49, 69, "O medo dos olhares")
add(70, 97, "Elas me apresentam ao mundo")
add(98, 106, "Voltei para a sala de aula", a=wfind(98, "eu"))
add(109, 143)                                   # corta L107-108 (aparte sobre a gripe)
add(144, 149, "Outra escola, outros desafios")
add(151, 157)                                   # corta L150 (primeira tomada repetida)
add(158, 170, a=wfind(158, "é"))              # corta o "Farei novos desafios… Okay" (ASR/ruído); começa em "É uma escola muito grande"
add(171, 200, "Ninguém me olha diferente")
add(201, 236)  # placeholder: ajustado abaixo
rng.pop()
add(201, 202)
add(203, 236, "A trança da menininha")
add(237, 238, a=wfind(237, "Então"))            # corta "Tá difícil hoje, hein?"
add(239, 294, "A maternidade que cura")
add(295, 329, "Banho, ônibus e coragem")
add(330, 355, "Foi um processo longo")
add(356, 365, "João 10:10")
add(367, 406, "E você? Qual é o seu desafio?", a=wfind(367, "qual"))  # corta L366 (frase interrompida)
add(408, 408, a=wfind(408, "Beijo"), b=wfind(408, "próximo!", "e") if False else W[[i for i in range(L[407][0], L[407][1]+1) if W[i]["w"].startswith("próximo")][0]]["e"])
cfg = dict(
    max_gap_s=0.8, cap_marginv=50, accent_min_s=32,
    drop_words=["Yeah", "Yeah.", "Mm", "Mm.", "Uh", "Oh", "Oh.", "Okay", "Okay.", "See", "See.", "Ne", "Ne,", "Ne?", "And", "Eh", "Nah.", "Faí,", "Join", "hims", "The", "і"],
    fix_words={"Esther,": "Ester,", "Esther?": "Ester?", "Esther": "Ester", "Esther.": "Ester.", "Carpio": "carpo", "Carpio.": "carpo.", "Carpio,": "carpo,"},
    fix_t=[dict(t=round(W[[i for i in range(L[356][0], L[356][1]+1) if W[i]["w"]=="1,"][0]]["s"],2), w="10:10"), dict(t=round(W[[i for i in range(L[356][0], L[356][1]+1) if W[i]["w"]=="10."][0]]["s"],2), w="")],
    ranges=cold + [dict(card=True, dur=3.6, title="Enquanto eu me escondia, minhas filhas me apresentavam ao mundo", kicker="ESTER NUNES · SIMPLES ASSIM")] + rng,
    voice_eq=True,
    chapters=chap,
    behind=[dict(t=296.0, w="medo.", text="MEDO", dur=2.1, dir=1), dict(t=453.0, w="esconder.", text="ESCONDER", dur=2.2, dir=-1),
            dict(t=232.0, w="sonho.", text="SONHO", dur=2.0, dir=1), dict(t=1022.0, w="julgamento", text="JULGAMENTO", dur=2.4, dir=-1),
            dict(t=1137.0, w="normal.", text="NORMAL", dur=2.0, dir=1), dict(t=1454.0, w="cura.", text="CURA", dur=2.0, dir=-1),
            dict(t=1713.0, w="amar", text="AMAR", dur=2.0, dir=1), dict(t=2057.0, w="processo", text="PROCESSO", dur=2.2, dir=-1),
            dict(t=2175.0, w="Abundância,", text="ABUNDÂNCIA", dur=2.6, dir=1), dict(t=2292.0, w="liberta", text="LIBERTA", dur=2.0, dir=-1)],
    pops=[dict(t=2161.5, w="João", text="João 10:10", dur=2.6), dict(t=2308.3, w="comentário,", text="Deixe seu comentário", dur=3.0, style="cta"),
          dict(t=2398.3, w="inscreva", text="Inscreva-se no canal", dur=3.0, style="cta")],
    emph=["medo", "cura", "amo", "Deus", "filhas", "mãe", "esconder", "amar", "liberta", "abundância"], punch=[], nozoom=[],
)
json.dump(cfg, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
print(len(cold), "cold,", len(rng), "ranges,", len(chap), "capítulos")
for r in rng: print(f"{r['a']:8.1f} {r['b']:8.1f}  {r['b']-r['a']:6.1f}s")
print("soma bruta (antes de cortar pausas): %.0f s" % sum(r['b']-r['a'] for r in rng))
