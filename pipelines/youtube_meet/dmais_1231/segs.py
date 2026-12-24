# Trechos do guia "D+ 31/12 — Como assumir o controle da sua vida" (tempos da legenda do longo, 1,15x)
# → palavras da gravação original já limpas no longo. Cada trecho: frase de início, frase de fim e trechos a tirar.
import json, re
D = json.load(open("/home/user/editar_videos/brutos/dmais_1222/edit/work_dmais1222/dump.json"))
WL = D["words"]
def t(s): m, r = s.split(":"); return int(m) * 60 + float(r)
def n(s): return re.sub(r"[^\wà-ú$]", "", s.lower())
G = [("g01", "17:22.840", "17:34.051", "Você está lá no seu ambiente", "e aqui dentro está 18 graus.", []),
     ("g02", "17:40.339", "17:42.756", "Lá fora está pegando fogo.", "Lá fora está pegando fogo.", []),
     ("g03", "17:50.360", "18:05.881", "Mas aqui dentro, aqui dentro", "aqui dentro eu tô na paz.", []),
     ("g04", "16:56.763", "17:26.649", "Eu queria que vocês se imaginassem.", "bonitinho, de um ar-condicionado.", []),
     ("g05", "18:06.385", "19:20.362", "As famílias estão se quebrando,", "O termostato está lá controlando.", ["ele regula a temperatura que ele.", "dentro desse carro", "Aonde você estiver é você que é o."]),
     ("g06", "20:21.555", "20:40.092", "Então aqui é assim.", "não fede nem cheira.", []),
     ("g07", "20:42.034", "21:21.206", "Tem outro termo rodando", "que está aqui na sua cabeça.", []),
     ("g08", "21:21.362", "22:43.592", "E esse modelo mental, vamos pegar", "E o aqui fora mudou também.", []),
     ("g09", "22:43.700", "24:03.492", "Eu quero aproveitar aqui para falar", "Mas não é impossível.", []),
     ("g10", "24:37.200", "25:16.726", "esse navio, esse navio é o mundo.", "Ah, isso não é para mim.", []),
     ("g11", "25:45.666", "26:22.772", "Por que tem gente que prefere", "para não perder o capítulo da novela.", []),
     ("g12", "26:58.914", "27:09.959", "Eu não entendo isso.", "o mais rápido possível.", []),
     ("g13", "28:17.986", "29:41.804", "Então, a nossa vida é feita de escolhas.", "O que vai acontecer? Cai.", []),
     ("g14", "30:13.000", "30:26.959", "para não acompanhar a boiada,", "É pra lá que eu quero ir.", []),
     ("g15", "30:49.548", "31:47.778", "Eu sou um cara que eu penso", "Passar para outras pessoas também.", []),
     ("g16", "33:09.500", "33:32.340", "quando mexe com o seu modelo mental.", "faz as coisas junto com as outras pessoas.", [])]
def _find(ph, ws, near, last=False):
    p = [n(x) for x in ph.split()]; NW = [n(w["text"]) for w in ws]
    hits = [i for i in range(len(ws) - len(p) + 1) if NW[i:i + len(p)] == p]
    assert hits, ph
    return min(hits, key=lambda i: abs(ws[i]["start"] - near))
def seg_words():
    out = {}
    for k, a, b, sp, ep, rm in G:
        A, B = t(a) * 1.15, t(b) * 1.15
        ws = [w for w in WL if A - 12 <= w["start"] <= B + 12]
        i = _find(sp, ws, A); j = _find(ep, ws, B) + len(ep.split()) - 1
        sel = ws[i:j + 1]
        for r in rm:
            q = _find(r, sel, sel[0]["start"]); del sel[q:q + len(r.split())]
        out[k] = sel
    return out
def runs(ws):
    r = []; a = p = None
    for w in ws:
        if a is None: a = p = w["i"]
        elif w["i"] == p + 1: p = w["i"]
        else: r.append((a, p)); a = p = w["i"]
    r.append((a, p)); return r
if __name__ == "__main__":
    S = json.load(open("/home/user/editar_videos/brutos/dmais_1222/edit/transcripts/fonte_words.json"))["words"]
    tot = 0
    for k, ws in seg_words().items():
        d = sum(S[b]["end"] - S[a]["start"] for a, b in runs(ws)) / 1.15; tot += d
        print(f"== {k} {d:5.1f}s  {' '.join(w['text'] for w in ws)}")
    print("total fala ~", round(tot / 60, 2), "min")
