"""Junta os textos dos lotes num documento só, na ordem de postagem, para programar tudo de uma vez.
Uso: python3 pipelines/animacao/pacote.py   → pipelines/animacao/pacote/Informações para publicar.md (e cópia em brutos/pacote_desenhos/)
Lê lote1..lote5/Informações para publicar.md; cada desenho entra pela data em PROGRAMACAO.md."""
import re, os, glob
A = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(A, "../../brutos/pacote_desenhos")
cal = re.findall(r"^\| (\w{3}) (\d\d/\d\d) \| (\d+) \| (.+?) \|", open(A + "/PROGRAMACAO.md").read(), re.M); assert len(cal) == 24
# nº da curadoria → nº fixo do arquivo (não muda quando o calendário muda)
NUM = {n: i for i, n in enumerate("10 34 36 8 9 6 5 11 17 26 2 15 7 14 4 16 3 21 24 13 12 1 25 22".split(), 1)}
tx = {}
for p in sorted(glob.glob(A + "/lote[1-5]/Informações para publicar.md")):
    s = open(p).read(); normal = dict(re.findall(r"^\| \w{3} (\d\d/\d\d), 12:00 \| `.+?` \| `(.+?)` \|", s, re.M))
    for bl in re.split(r"^## \d+\. ", s, flags=re.M)[1:]:
        dt = re.search(r"Postar: \*\*\w{3} (\d\d/\d\d)", bl).group(1); c = re.findall(r"```\n(.*?)\n```", bl, re.S); assert len(c) == 3
        L = c[2].split("\n"); L[-1] = " ".join(L[-1].split()[:4] + ["#animação"] if L[-1].count("#") > 5 else [L[-1]]); c[2] = "\n".join(L)  # Instagram: no máximo 5 hashtags
        tx[dt] = (bl.split("\n")[0], *c, normal[dt])
vid = {os.path.basename(f)[:2]: os.path.basename(f) for f in glob.glob(B + "/*.mp4")}
ano = lambda d: d + ("/2026" if d.endswith("/12") else "/2027")
R = [(i, ds, d) for ds, d, n, t in cal for i in [NUM[n]] if d in tx and f"{i:02d}" in vid]; full = len(R) == 24
o = f"""# Informações para publicar: desenhos animados do Seu Missias

{'São **24 desenhos** prontos' if full else f'Prontos até agora: **{len(R)} de 24 desenhos**'}, listados na **ordem de postagem**, sempre às **12:00** (horário de São Paulo). O número é o do arquivo; siga a ordem das **datas**, porque os números 04, 10, 18 e 20 ficam fora da sequência.

**Instagram Reels, Stories e TikTok já estão agendados na mLabs. Não poste de novo.** Falta só programar o **YouTube Shorts**.
{'' if full else chr(10) + 'Os números que faltam na lista são desenhos ainda em produção. Eles entram neste mesmo documento.' + chr(10)}
## 1. Calendário

| Nº | Data | Hora | Arquivo | Short normal que precisa sair antes |
|---|---|---|---|---|
"""
for i, ds, d in R: o += f"| {i:02d} | {ds} {ano(d)} | 12:00 | `{vid[f'{i:02d}']}` | `{tx[d][4]}` |\n"
o += """
**Regra:** o desenho sai pelo menos **3 dias depois** do Short normal do mesmo trecho. Se algum Short normal ainda não foi postado, programe ele para 3 dias antes (ou mais) da data do desenho.

## 2. Passo a passo

Faça um desenho por vez, na ordem da tabela. Abra o vídeo, vá até o mesmo número na parte 3 e copie as caixas do YouTube, sem mudar nada.

**YouTube Shorts (no computador)**
1. Entre em studio.youtube.com com a conta do **Seu Missias**.
2. Clique em **Criar → Enviar vídeos** e escolha o arquivo.
3. Cole o **título** e a **descrição**.
4. Marque **"Não, não é conteúdo para crianças"**.
5. Em **"Vídeo relacionado"**, escolha o vídeo completo daquela pregação, se já estiver no canal.
6. Avance até **Visibilidade → Programar**, coloque a data e **12:00** e confirme.

## 3. Textos de cada desenho

"""
for i, ds, d in R:
    t = tx[d]; o += f"### {i:02d} · {t[0]}\n\nArquivo: `{vid[f'{i:02d}']}` · Programar para: **{ds} {ano(d)}, 12:00**\n\n**YouTube: título**\n```\n{t[1]}\n```\n\n**YouTube: descrição**\n```\n{t[2]}\n```\n\n**Legenda do Instagram e TikTok (já agendada, só para consulta)**\n```\n{t[3]}\n```\n\n"
o += "## 4. Conferência final\n\n| Nº | Data | YouTube |\n|---|---|---|\n" + "".join(f"| {i:02d} | {ds} {d} | ☐ |\n" for i, ds, d in R) + "\nNos primeiros dias depois de cada post, responda quem comentar a palavra pedida no vídeo.\n"
os.makedirs(A + "/pacote", exist_ok=True)
for p in (A + "/pacote", B): open(p + "/Informações para publicar.md", "w").write(o)
print(len(R), "desenhos:", ", ".join(vid[f"{i:02d}"] for i, *_ in R))
