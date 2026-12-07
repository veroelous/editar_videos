# Roteiro gráfico: "3 hábitos que mudaram minha vida depois dos 40" (Desenvolve Mais, praça, 2 partes, 1,0x).
# Executado dentro de aula.py com SP=1.0, BASE=bruto.mp4, PRO=1. Cortes: roteiros/tres_habitos_40_cortes.json.
# S1(i)/S2(i) = palavra i da transcrição do bruto 1 / bruto 2 (índice da fonte) → índice no master.
_map = {(_w["src"], _w["i_src"]): _j for _j, _w in enumerate(WS)}
def _S(src, i):
    for k in range(i, i + 60):
        if (src, k) in _map: return _map[(src, k)]
    raise KeyError((src, i))
def S1(i): return _S("seg1", i)
def S2(i): return _S("seg2", i)
def a1(txt, i, d=-0.05): return at(txt, S1(i), S1(i) + 30, d)
def a2(txt, i, d=-0.05): return at(txt, S2(i), S2(i) + 30, d)
END_TXT = ("Continue", "evoluindo.")
DL = f"{D}/dl"; BR = f"{E}/broll"
INKc, GOLDc = PAL["ink"], PAL["cream"]

def depth(t0, t1, lines, z=1.42, ox=0.3):
    """Texto atrás dele: ele à direita (zoom ≥ 1,14), frase empilhada à esquerda."""
    ev("cam", t0 - 0.35, t1 + 0.35, z=z, ox=ox); ev("depth", t0, t1, lines=lines)

# ---------------------------------------------------------------- gancho (sem vinheta)
depth(0.0, We(S1(26)) + 0.35, [(0.0, "", "VOCÊ NÃO ESTÁ", 0.235, 0.33, 92, INKc), (0.2, "", "VELHO", 0.235, 0.48, 180, GOLDc), (0.35, "", "DEMAIS", 0.235, 0.65, 180, GOLDc)])
depth(Wt(S1(27)) - 0.1, We(S1(43)) + 0.5, [(0.0, "", "velho demais pra", 0.235, 0.34, 88, INKc), (0.15, "", "continuar", 0.235, 0.47, 88, INKc), (0.4, "", "ADIANDO", 0.235, 0.63, 165, GOLDc)])
t = a1("depois", 120, -0.2)
ev("kinetic", t, t + 4.3, kicker="3 hábitos", title="DEPOIS DOS 40", exit=t + 3.7, y=880, size=130)
ev("lower", a1("Eu", 133, 0.3), a1("Eu", 133) + 5.5, name="Manoel Gonçalves", role="Desenvolve Mais · desenvolvimento de pessoas")
ev("subscribe", a1("olha", 188, 0.2), a1("olha", 188) + 5.2, small=True)

# ---------------------------------------------------------------- capítulos em tela inteira
CH = [("Registrar a própria vida", S1(213)), ("Aprender, aplicar e compartilhar", S2(246)), ("Cuidar do corpo mesmo sem vontade", S2(953))]
for n, (title, i) in enumerate(CH, 1):
    t = Wt(i) - 0.25; ev("chapter", t, t + 2.2, n=n, title=title); CH_T.append((t, title))

# ---------------------------------------------------------------- 1 · registrar a própria vida
stmt(a1("Eu", 268, -0.1), a1("Eu", 268) + 3.2, [("eu não lembro", "ink"), ("mas está registrado", "gold")])
t0 = a1("olha", 419, -0.2); tv = a1("E", 478, -0.1)
ev("broll", t0, We(S1(495)) + 0.4, label="10 DIÁRIOS DE BORDO · DESDE 2017", items=[
    dict(k="photo", src=f"{DL}/diarios/184013.jpg", card=True, dur=tv - t0),
    dict(k="video", src=f"{DL}/diarios/184030.mp4", ss=17.5, card=True)])
ev("comment", a1("A", 549, 0.3), a1("A", 549) + 10.5, text="Qual hábito você criou depois de adulto que fez diferença?")
stmt(Wt(S2(0)) - 0.1, Wt(S2(0)) + 4.6, [("sua própria história", "ink"), ("também ensina", "gold")])
c = a2("E", 108, -0.2)
P(c, We(S2(141)) + 1.6, "Diário de bordo", "3 perguntas no fim do dia", [
    num(a2("O", 123), 1, "memo", "O que aconteceu comigo hoje?"),
    num(a2("O", 128), 2, "light_bulb", "O que eu aprendi com isso?"),
    num(a2("e", 134), 3, "footprints", "O que posso fazer diferente amanhã?")])
t = a2("um", 186, 0.2)
stmt(t, t + 6.0, [("o vídeo completo no canal", "small"), ("Por que escrever um diário?", "ink"), ("O que aprendi em 10 anos de registros", "gold")])

# ---------------------------------------------------------------- 2 · aprender, aplicar e compartilhar
t = a2("Aprender", 263, -0.2); c = a2("Eu", 282, -0.2)
stmt(t, min(t + 3.8, c - 0.3), [("aprender  →  aplicar  →  compartilhar", "gold")])
P(c, We(S2(375)) + 0.8, "Depois dos 40", "a trajetória", [
    row(a2("Eu", 282), "briefcase", "Muitos anos em vendas"),
    row(a2("Foi", 294), "graduation_cap", "Faculdade de Marketing", "casado, duas filhas, emprego"),
    row(a2("E", 357), "brain", "Desenvolvimento humano", "autoconhecimento e comportamento")])
t0 = a2("E", 398, -0.15)
ev("broll", t0, We(S2(421)) + 0.5, label="FORMAÇÕES · 2018", items=[dict(k="certs", cards=[
    (0.15, f"{BR}/cert_life_coach.jpg", 6, 0.30, 0.47, 760),
    (a2("análise", 404) - t0, f"{BR}/cert_analista_comportamental.jpg", -4, 0.70, 0.45, 760),
    (a2("outras", 418) - t0, f"{BR}/cert_executive_coach.jpg", 3, 0.42, 0.62, 640),
    (a2("outras", 418) - t0 + 0.25, f"{BR}/cert_lider_coach.jpg", -7, 0.62, 0.66, 640)])])
c = a2("Cara", 450, -0.2)
P(c, We(S2(495)) + 0.8, "E não parei", "até hoje", [
    row(a2("Cara", 450), "office_building", "Saí do emprego"),
    row(a2("eu", 455), "rocket", "Comecei a empreender"),
    row(a2("E", 469), "books", "Continuo estudando")])
t = a2("obesidade", 536, -0.3)
ev("kinetic", t, t + 3.4, kicker="eu chamo de", title="OBESIDADE INTELECTUAL", exit=t + 2.9, y=880, size=104)
c = a2("A", 538, 0.0) + 2.0
P(c, We(S2(653)) + 0.8, "Obesidade intelectual", "a gente vai acumulando", [
    row(max(c, a2("lê", 540)), "open_book", "Livros"),
    row(max(c, a2("compra", 544)), "graduation_cap", "Cursos"),
    row(a2("assiste", 546), "video_camera", "Vídeos no YouTube"),
    row(a2("faz", 573), "busts_in_silhouette", "Treinamentos e podcasts"),
    row(a2("aulas", 589), "mobile_phone", "Aulas online"),
    chip(a2("quanto", 617), "e quanto disso vai para a prática?")])
depth(Wt(S2(663)) - 0.1, We(S2(680)) + 0.6, [(0.0, "", "SABER", 0.235, 0.33, 170, INKc), (0.2, "", "não é o mesmo", 0.235, 0.49, 92, INKc), (0.45, "", "QUE FAZER", 0.235, 0.63, 132, GOLDc)])
c = a2("Eu", 695, -0.2)
P(c, We(S2(717)) + 0.4, "O segundo hábito", "o que eu faço com o que aprendo", [
    num(a2("aprendo", 696), 1, "books", "Aprender"),
    num(a2("aplico", 698), 2, "hammer_and_wrench", "Aplicar", "na consultoria, com o Danilo"),
    num(a2("compartilho", 701), 3, "megaphone", "Compartilhar")])
ev("broll", a2("E", 745, -0.1), We(S2(761)) + 0.3, label="TREINAMENTOS E PALESTRAS", items=[
    dict(k="photo", src=f"{DL}/fotos/trein_20180915_1135.img", dur=3.3, z0=1.0, z1=1.08, dx=0.3),
    dict(k="photo", src=f"{DL}/fotos/trein_20180915_1222.img", dur=3.3, z0=1.08, z1=1.0),
    dict(k="photo", src=f"{DL}/fotos/trein_20181031.img", dur=3.3, z0=1.0, z1=1.08, dx=-0.3),
    dict(k="photo", src=f"{DL}/fotos/trein_20180916a.img", z0=1.0, z1=1.06)])
t = a2("O", 883, -0.2)
stmt(t, We(S2(893)) + 3.0, [("antes do próximo curso, pergunte:", "small"), ("o que eu aprendi", "ink"), ("e ainda não coloquei em prática?", "gold")])
t = a2("Talvez", 920, -0.2)
stmt(t, We(S2(943)) + 1.2, [("talvez não falte conhecimento", "ink"), ("falte aplicar o que você já tem", "gold")])

# ---------------------------------------------------------------- 3 · cuidar do corpo mesmo sem vontade
stmt(a2("Eu", 998, -0.1), a2("Eu", 998) + 4.4, [("eu não sou atleta", "ink"), ("mas me obrigo a cuidar do corpo", "gold")])
t0 = a2("ou", 1153, -0.1)
ev("broll", t0, We(S2(1172)) + 1.4, items=[
    dict(k="video", src=f"{DL}/academia.mp4", ss=9.0, card=True, dur=We(S2(1172)) + 1.4 - t0 - 1.8),
    dict(k="photo", src=f"{DL}/fotos/acad_1790909254002.img", card=True)])
t = a2("O", 1282, -0.2)
stmt(t, We(S2(1297)) + 1.2, [("não é maratona nem tanquinho", "small"), ("é ter condições físicas", "ink"), ("para viver a vida que eu quero", "gold")])
depth(a2("De", 1427, -0.1), We(S2(1448)) + 0.8, [(0.0, "", "CUIDAR DO CORPO", 0.235, 0.38, 86, INKc), (0.3, "", "é cuidar do", 0.235, 0.52, 92, INKc), (0.5, "", "FUTURO", 0.235, 0.66, 170, GOLDc)])
depth(a2("Existe", 1531, -0.1), We(S2(1534)) + 1.6, [(0.0, "", "EXISTE", 0.235, 0.38, 150, INKc), (0.3, "", "UMA VIDA SÓ", 0.235, 0.56, 118, GOLDc)])
stmt(a2("Não", 1611, -0.1), We(S2(1622)) + 1.0, [("não espere a vontade", "ink"), ("a vontade não vem", "gold")])
c = a2("Então", 1644, -0.2)
P(c, We(S2(1708)) + 1.2, "Os 3 hábitos", "depois dos 40", [
    num(a2("Registrar", 1670), 1, "memo", "Registrar a própria vida", "e aprender com a própria história"),
    num(a2("Continuar", 1678), 2, "books", "Aprender, aplicar e compartilhar"),
    num(a2("E", 1702), 3, "flexed_biceps", "Cuidar do corpo", "mesmo sem vontade")])
depth(a2("É", 1861, -0.1), We(S2(1866)) + 1.6, [(0.0, "", "NÃO DESISTIR DE", 0.235, 0.37, 84, INKc), (0.2, "", "CONTINUAR", 0.235, 0.5, 122, INKc), (0.4, "", "EVOLUINDO", 0.235, 0.65, 122, GOLDc)])
pop(a2("cinco", 1740), a2("cinco", 1740) + 4.5, "person_walking", "umas 5 voltas, com 70 e poucos anos")
stmt(a2("Eu", 1822, -0.1), a2("Eu", 1822) + 5.2, [("eu não faço tudo perfeito", "ink"), ("continuo errando e aprendendo", "gold")])
ev("comment", a2("Qual", 1919, 0.2), We(S2(1948)) + 0.8, text="Qual hábito você desenvolveu depois de adulto que fez diferença?")
ev("subscribe", a2("considera", 1958, 0.0), a2("considera", 1958) + 5.5, small=False)
