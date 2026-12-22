# Trechos dos curtos animados de "A linha da vida" (D+ 22/12), em tempos do vídeo BRUTO.
# Gera CURTOS_ANIMADOS_palavras.json (fala exata, palavra a palavra). Rodar da raiz do repositório.
import json, os
W = json.load(open("brutos/dmais_1222/edit/transcripts/fonte_words.json"))["words"]
FIX = {"Manuel": "Manoel", "Matadoro.": "matadouro.", "remote": "remoto", "apagar": "pagar"}
def n(s): return s.lower().strip(".,?!:;“”\"")
def idx(t, tok):
    c = [i for i, w in enumerate(W) if n(w["text"]) == n(tok) and abs(w["start"] - t) < 8]
    assert c, (t, tok); return min(c, key=lambda i: abs(W[i]["start"] - t))
# cada trecho: (tempo aprox., 1ª palavra, tempo aprox., última palavra)
C = {
 "c1": [(271.0, "Quando", 274.0, "jeito."), (277.0, "E", 279.0, "desculpas."), (284.5, "depois", 296.0, "varinha."), (299.0, "É", 348.0, "vendedor,"), (353.0, "Vai", 366.0, "aumentar.")],
 "c2": [(2921.0, "Acompanhar", 2937.0, "Pronto."), (2857.5, "A", 2911.0, "ir."), (2938.5, "Não", 2941.0, "nenhum."), (2956.0, "Eu", 2965.5, "faltar.")],
 "c3": [(1641.3, "Lá", 1660.0, "graus."), (832.0, "termômetro", 858.5, "informa."), (1714.9, "O", 1715.8, "termostato,"), (1720.56, "ele", 1729.4, "ambiente."), (1691.3, "Lá", 1711.0, "abençoando,")],
 "c4": [(522.9, "a", 572.0, "mês."), (574.8, "Pessoas", 599.0, "bom.")],
 "c5": [(2213.0, "Por", 2273.0, "impossível.")],
 "c6": [(1393.0, "Qual", 1401.5, "tem?"), (1189.3, "Ao", 1240.0, "também.")],
 "c7": [(2079.0, "Não", 2087.5, "estava."), (2004.2, "a", 2080.0, "dentro."), (2088.0, "E", 2091.0, "também.")],
 "c8": [(2768.2, "A", 2774.0, "ruim."), (2775.0, "Imagina", 2834.5, "Cai.")],
}
out = {}
for k, segs in C.items():
    tr = []
    for a, ta, b, tb in segs:
        i, j = idx(a, ta), idx(b, tb); assert j >= i, (k, a, b)
        ws = [{"w": FIX.get(w["text"], w["text"]), "ini": round(w["start"], 2), "fim": round(w["end"], 2)} for w in W[i:j + 1]]
        tr.append({"ini": ws[0]["ini"], "fim": ws[-1]["fim"], "fala": " ".join(x["w"] for x in ws), "palavras": ws})
    dur = sum(t["fim"] - t["ini"] for t in tr)
    out[k] = {"trechos": tr, "duracao_bruta_s": round(dur, 1), "duracao_1_15x_s": round(dur / 1.15, 1)}
    print(k, [(t["ini"], t["fim"]) for t in tr], out[k]["duracao_bruta_s"], out[k]["duracao_1_15x_s"])
json.dump(out, open(os.path.join(os.path.dirname(__file__), "CURTOS_ANIMADOS_palavras.json"), "w"), ensure_ascii=False, indent=1)
