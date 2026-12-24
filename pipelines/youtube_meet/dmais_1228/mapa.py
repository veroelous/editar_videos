# Gera MAPA_DE_CORTES.md (rodar de pipelines/youtube_meet com o python do render).
import sys, json; sys.path.insert(0, "."); sys.argv = ["x", "dmais_1228/plano.json", "none"]
src = open("longo_meet.py").read().split("# ------------------------------------------------------------------ PREP")[0]
exec(compile(src, "lm", "exec"))
sys.path.insert(0, "dmais_1228"); from segs import G
S = json.load(open("/home/user/editar_videos/brutos/dmais_1222/edit/transcripts/fonte_words.json"))["words"]
def mmss(v): return f"{int(v // 60)}:{v % 60:06.3f}"
rows = []
for k, a, b, _ in G:
    ws = [w for w in WORDS if w["blk"] == k]; tx = " ".join(w["text"] for w in ws).split()
    rows.append(f"| {k[1:]} | {a} → {b} | {mmss(S[ws[0]['i']]['start'])} → {mmss(S[ws[-1]['i']]['end'])} | {mmss(BLK[k][0] / 1.15)} → {mmss(BLK[k][1] / 1.15)} | «{' '.join(tx[:6])} … {' '.join(tx[-5:])}» |")
md = f"""# Mapa de cortes — D+ 28/12 "3 comportamentos que impedem você de mudar de vida"

Projeto editável: `build.py` → `plano.json` → `longo_meet.py` (prep, render, audio, srt, pack). Tempos em minutos:segundos.
- **Legenda do longo:** tempos do guia, na legenda do vídeo-mãe (1,15x).
- **Gravação original:** tempos no arquivo bruto do Drive (`A LINHA DA VIDA.mp4`), velocidade normal.
- **Vídeo novo:** onde o trecho ficou no MP4 final (1,15x, igual ao longo).

Os trechos vêm da gravação original, com as mesmas limpezas do longo (ecos da plateia, deslizes): por isso alguns têm pequenos cortes internos. Todos começam e terminam em frase completa.

| # | Legenda do longo | Gravação original | Vídeo novo | Início … fim da fala |
|---|---|---|---|---|
""" + "\n".join(rows) + f"""

**Alterações em relação ao guia:**
- **11:** depois de "…como se você estivesse se justificando" entram 2,5 s de respiro com a cartela "O que eu venho justificando?", sobre o som ambiente da sala.
- **13:** saiu a repetição "E a primeira característica de quem vive acima da linha da vida é eles… Assumem a responsabilidade" (a mesma frase dita duas vezes). O trecho termina em "…sobre a minha vida."
- **12:** a menção ao termostato ficou e é explicada na tela ("termostato: regula a temperatura"), como o guia permite.
- **Fim:** cartela de ação de 8,5 s e tela final de 12 s ("Quer entender a Linha da Vida completa? Assista à palestra de 24/12"), sobre o som ambiente da própria sala, sem música.

Duração final: {int(TOTAL / 1.15 // 60)}:{TOTAL / 1.15 % 60:04.1f}.
"""
open("dmais_1228/MAPA_DE_CORTES.md", "w").write(md); print("ok", round(TOTAL / 1.15, 1))
