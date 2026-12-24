# Trechos do guia "D+ 28/12 — 3 comportamentos" (tempos da legenda do longo, 1,15x) → palavras da fonte já limpas no longo.
import json
D = json.load(open("/home/user/editar_videos/brutos/dmais_1222/edit/work_dmais1222/dump.json"))
WL = D["words"]
def t(s): m, r = s.split(":"); return int(m) * 60 + float(r)
def n(s): return s.lower().strip(".,?!:;“”\"«»")
G = [("g01", "14:43.076", "14:48.833", "tem?"), ("g02", "00:41.376", "01:37.685", "ela."), ("g03", "01:59.242", "02:49.950", "desculpas."),
     ("g04", "03:10.524", "04:09.173", "desculpas."), ("g05", "04:09.538", "04:33.213", "existe."), ("g06", "05:44.757", "07:12.947", "orçamento."),
     ("g07", "07:14.634", "07:23.400", "competências."), ("g08", "07:35.010", "08:07.560", "queridão."), ("g09", "08:11.202", "09:31.853", "faz."),
     ("g10", "10:21.719", "10:42.592", "cresci."), ("g11", "14:49.337", "15:08.822", "justificando."), ("g12", "32:07.076", "32:38.520", "contas."),
     ("g13", "10:51.729", "11:23.249", "vida."), ("g14", "13:13.844", "14:34.928", "errado.")]
def seg_words():
    out = {}
    for k, a, b, endw in G:
        A, B = t(a) * 1.15, t(b) * 1.15
        ws = [w for w in WL if w["start"] >= A - 0.15 and w["start"] <= B + 2.5 * 1.15]
        ends = [j for j, w in enumerate(ws) if w["text"].lower() == endw.lower() and w["start"] <= B + 2.5 * 1.15 and w["end"] >= B - 4]
        assert ends, (k, endw)
        out[k] = ws[: ends[-1] + 1]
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
        print(f"== {k} {d:5.1f}s runs={runs(ws)}"); print("  ", " ".join(w["text"] for w in ws))
    print("total fala ~", round(tot / 60, 2), "min")
