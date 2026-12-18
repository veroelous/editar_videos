# Roteiro gráfico: "O diabo mora na bagunça" (Desenvolve Mais, gravado no carro em 04/12/2026, 1 parte).
# Executado dentro de aula.py. Cortes: roteiros/o_diabo_mora_na_bagunca_cortes.json (cold open + corpo).
# Âncoras pelos índices da transcrição da fonte (S(i) = palavra i da fonte no corpo; o cold open são as palavras 0–29).
_map = {}
for _j, _w in enumerate(WS): _map[(_w["src"], _w["i_src"])] = _j      # o corpo vem depois do gancho: vence
def S(i):
    for k in range(i, i + 60):
        if ("fonte", k) in _map: return _map[("fonte", k)]
    raise KeyError(i)
def a(txt, i, j=None, d=-0.05): return at(txt, S(i), S(j) if j else S(i) + 30, d)
END_TXT = ("O diabo mora", "na bagunça.")

# cold open (palavras 0–29) → título cinético → promessa
ev("kinetic", 0.05, We(29) + 0.5, kicker="o diabo mora", title="NA BAGUNÇA", exit=We(29) - 0.1, y=880, size=120)
B0 = Wt(S(5))
stmt(B0 + 0.3, B0 + 5.0, [("o que você empurra pra depois", "ink"), ("cobra juros", "gold")])
ev("lower", B0 + 5.4, B0 + 10.5, name="Manoel Gonçalves", role="Desenvolve Mais · desenvolvimento de pessoas")
pop(a("volante", 16, 18), a("volante", 16, 18) + 3.0, "automobile", "4 a 5 horas por dia no volante")
ev("subscribe", a("aproveitar", 105, 120), a("aproveitar", 105, 120) + 5.5, small=True)

CH = [("O feito é melhor que o perfeito", S(217)), ("Casa de ferreiro, espeto de pau", S(541)),
      ("A vida não pode ser bagunçada", S(675)), ("Parede rachada, iPhone novo", S(1066)),
      ("O diabo mora na bagunça", S(1162)), ("Deus mora na organização", S(1210)),
      ("Comece pelas gavetas", S(1330)), ("Quarto da bagunça × quarto de oração", S(1422))]
for n, (title, i) in enumerate(CH, 1):
    t = Wt(i) - 0.15; ev("chapter", t, t + 2.1, n=n, title=title); CH_T.append((t, title))

# 1 · o feito é melhor que o perfeito
stmt(a("perfeito", 244, 252, -0.3), We(S(271)) + 1.0, [("o perfeito que fica no papel", "ink"), ("não sai da gaveta", "gold")])
ev("comment", We(S(271)) + 1.1, Wt(S(305)) - 0.2, text="Qual é o “quarto da bagunça” da sua vida hoje?")
c = Wt(S(305)) - 0.1
P(c, Wt(S(399)) - 0.1, "“Um dia eu…”", "a gaveta cheia de planos", [
    row(a("matriculo", 305, 320), "books", "Um dia eu me matriculo"),
    row(a("faculdade", 320, 330), "graduation_cap", "Um dia eu faço a faculdade"),
    row(a("concurso", 320, 332), "memo", "Um dia eu faço o concurso"),
    row(a("negócio", 330, 340), "rocket", "Um dia eu monto o meu negócio"),
    row(a("relacionamento", 345, 356), "speech_balloon", "Um dia eu falo com essa pessoa"),
    row(a("casa", 368, 380), "house", "Um dia eu ponho a casa em ordem")])
stmt(Wt(S(399)) - 0.2, We(S(408)) + 0.8, [("o feito", "ink"), ("é melhor que o perfeito", "gold")])
pop(a("20", 428, 434), a("51", 428, 436) + 2.2, "hourglass_done", "“esses dias eu tinha 20. Tô com 51”")
stmt(a("fracasso", 468, 478, -0.2), We(S(494)) + 1.0, [("o fracasso só acontece", "ink"), ("quando a pessoa desiste", "gold")])

# 2 · casa de ferreiro
P(Wt(S(573)) - 0.1, Wt(S(637)) + 2.0, "O projeto que vai ficando", "caso clássico", [
    chip(a("urgências", 585, 590), "urgências"), chip(a("emergências", 588, 591), "emergências"), chip(a("prioridades", 589, 592), "prioridades"),
    row(a("ficando", 595, 602), "hourglass_done", "E o nosso vai ficando…", "enquanto o do fulano dá certo")])
stmt(a("casa", 652, 656, -0.2), Wt(S(675)) - 0.6, [("casa de ferreiro", "ink"), ("não pode ter espeto de pau", "gold")])

# 3 · a vida não pode ser bagunçada
c = a("vida", 700, 708, -0.2)
P(c, a("carro", 726, 742) + 3.2, "Não pode ser bagunçada", "a casa é reflexo da vida", [
    row(c + 0.2, "glowing_star", "A vida"), row(a("casa", 708, 715), "house", "A casa"), row(a("carro", 726, 742), "automobile", "O carro")])
pop(a("motor", 760, 774), a("motor", 760, 774) + 3.5, "wrench", "motor fundiu: gasto fora de hora")
pop(a("água", 885, 900), a("infiltração", 900, 915) + 2.5, "droplet", "infiltração no quarto")
stmt(a("mania", 986, 995, -0.2), a("mania", 986, 995) + 4.5, [("a gente tem a mania", "ink"), ("de empurrar", "gold")])

# 4 · parede rachada × iPhone novo (re-gancho)
c = a("trocar", 1083, 1095, -0.2)
P(c, Wt(S(1146)) - 0.1, "Não é estranho?", "as prioridades trocadas", [
    row(a("iPhone", 1085, 1100), "mobile_phone", "iPhone 17 de 8 mil reais…", "com a parede rachada em casa"),
    row(a("Disney", 1105, 1115), "airplane", "Disney em 24 prestações…", "com o pneu zoado e o documento atrasado")])
stmt(Wt(S(1141)) - 0.2, Wt(S(1162)) - 0.5, [("“ah, porque a família merece”", "small"), ("e a parede rachada?", "gold")])

# 5–6 · o diabo mora na bagunça / Deus mora na organização
stmt(a("Deus", 1217, 1224, -0.2), We(S(1232)) + 1.0, [("Deus mora", "ink"), ("na organização", "gold")])
stmt(a("pobre", 1250, 1252, -0.2), We(S(1254)) + 2.0, [("“é pobre,", "ink"), ("mas é limpinho”", "gold")])
stmt(a("caos", 1300, 1312, -0.4), Wt(S(1330)) - 0.5, [("Gênesis 1", "small"), ("Deus pegou o caos e pôs em ordem", "gold")])

# 7 · por onde começar
c = Wt(S(1330)) + 2.3
P(c, Wt(S(1422)) - 0.1, "Por onde começar", "procura aí na sua casa", [
    num(a("guarda-roupa", 1346, 1352), 1, "t_shirt", "Guarda-roupa", "roupa zoada → reciclagem"),
    num(a("bazar", 1386, 1396), 2, "recycling_symbol", "Roupa boa que você não usa", "→ bazar da igreja"),
    num(a("gavetas", 1400, 1406), 3, "card_file_box", "Gavetas", "criado-mudo, cozinha…"),
    num(a("quarto", 1420, 1424), 4, "broom", "O quarto da bagunça")])

# 8 · quarto da bagunça × quarto de oração
pop(a("filme", 1470, 1486), Wt(S(1502)) + 0.4, "folded_hands", "filme “Quarto de Guerra” (2015)")
stmt(a("quarto", 1518, 1522, -0.3), We(S(1531)) + 1.5, [("um quarto da bagunça", "ink"), ("e nenhum quarto de oração?", "gold")])
stmt(a("oração", 1554, 1560, -0.2), We(S(1562)) + 1.8, [("mais oração,", "ink"), ("a bagunça vai sumir", "gold")])
ev("kinetic", Wt(S(1627)) - 0.3, We(S(1643)) + 0.6, kicker="não dá, eu tenho que", title="ARRUMAR A MINHA VIDA", exit=We(S(1643)), y=880, size=105)

# fechamento: CTA principal (WhatsApp) + comentários
stmt(We(S(1643)) + 0.7, We(S(1643)) + 6.2, [("me chama no WhatsApp e escreve", "small"), ("BAGUNÇA", "gold")])
ev("comment", Wt(S(1655)), Wt(S(1690)), text="Qual é o “quarto da bagunça” da sua vida hoje?")
ev("subscribe", Wt(S(1690)), We(S(1725)) + 1.0, small=False)
