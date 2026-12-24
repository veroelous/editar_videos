# Gera MAPA_DE_CORTES.md (rodar de pipelines/youtube_meet com o python do render).
import sys, json; sys.path.insert(0, "."); sys.argv = ["x", "dmais_1231/plano.json", "none"]
src = open("longo_meet.py").read().split("# ------------------------------------------------------------------ PREP")[0]
exec(compile(src, "lm", "exec"))
sys.path.insert(0, "dmais_1231"); from segs import G
S = json.load(open("/home/user/editar_videos/brutos/dmais_1222/edit/transcripts/fonte_words.json"))["words"]
def mmss(v): return f"{int(v // 60)}:{v % 60:06.3f}"
rows = []
for k, a, b, *_ in G:
    ws = [w for w in WORDS if w["blk"] == k]; tx = " ".join(w["text"] for w in ws).split()
    rows.append(f"| {k[1:]} | {a} → {b} | {mmss(S[ws[0]['i']]['start'])} → {mmss(S[ws[-1]['i']]['end'])} | {mmss(BLK[k][0] / 1.15)} → {mmss(BLK[k][1] / 1.15)} | «{' '.join(tx[:6])} … {' '.join(tx[-5:])}» |")
md = f"""# Mapa de cortes — D+ 31/12 "Como assumir o controle da sua vida"

Projeto editável: `build.py` → `plano.json` → `longo_meet.py` (prep, render, audio, srt, pack). Tempos em minutos:segundos.
- **Legenda do longo:** tempos do guia, na legenda do vídeo-mãe (1,15x).
- **Gravação original:** tempos no arquivo bruto do Drive (`A LINHA DA VIDA.mp4`), velocidade normal.
- **Vídeo novo:** onde o trecho ficou no MP4 final (1,15x, igual ao longo).

Os trechos vêm da gravação original, com as mesmas limpezas do longo (ecos da plateia, deslizes): por isso alguns têm pequenos cortes internos. Todos começam e terminam em frase completa.

| # | Legenda do longo | Gravação original | Vídeo novo | Início … fim da fala |
|---|---|---|---|---|
""" + "\n".join(rows) + f"""

**Alterações em relação ao guia:**
- **04:** termina em "…um controle remoto bonitinho, de um ar-condicionado.", antes de "Você está lá no seu ambiente…", que repetiria o gancho.
- **05:** saíram "ele regula a temperatura que ele" (frase pela metade), "dentro desse carro" (o exemplo do carro não está neste vídeo) e "Aonde você estiver é você que é o" (frase pela metade).
- **07:** começa em "Tem outro termo rodando muito na internet…". Saiu "A gente falou de autorresponsabilidade", porque este vídeo não fala disso antes.
- **09:** começa em "Eu quero aproveitar aqui para falar", para a frase "que eu sou alguém que eu tenho trabalhado isso" não ficar sem início.
- **10:** o navio ficou. O contexto vem dos desenhos do navio e da cabine feitos para o vídeo-mãe, com cartelas tiradas da própria fala ("Esse navio é o mundo", "Tem gente que fica na cabine"). Nada da história foi reconstruído em áudio, e o trecho para antes de "de acordo com o exemplo aqui da história".
- **11:** termina em "…para não perder o capítulo da novela." Saiu a pergunta à plateia "Você conhece gente assim, sim ou não?".
- **13:** termina em "Parei. O que vai acontecer? Cai."
- **14:** começa em "para não acompanhar a boiada, exige um esforço", para dar contexto ao "virar" sem citar o matadouro.
- **16:** começa em "quando mexe com o seu modelo mental", que dá sujeito ao "Você reconfigura aqui alguma coisa".
- **Não usados:** os blocos opcionais do guia (32:43–33:08, sobre música, e 31:48–32:07), porque o navio se sustentou.
- **Fim:** miniatividade de 8,5 s e tela final de 12 s ("A mudança começa na próxima escolha."), sobre o som ambiente da sala, sem música.

Duração final: {int(TOTAL / 1.15 // 60)}:{TOTAL / 1.15 % 60:04.1f}.
"""
open("dmais_1231/MAPA_DE_CORTES.md", "w").write(md); print("ok", round(TOTAL / 1.15, 1))
