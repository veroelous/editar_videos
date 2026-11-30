# Roteiro gráfico: "Existe uma vida só" (Desenvolve Mais, gravado em 29/11/2026 em 2 partes, com cortes por instrução "editor").
# Executado dentro de aula.py. Âncoras pelos índices da transcrição de cada parte (S1 = parte 1, S2 = parte 2).
_map = {}
for _j, _w in enumerate(WS): _map[(_w["src"], _w["i_src"])] = _j
def _S(src, i):
    for k in range(i, i + 60):
        if (src, k) in _map: return _map[(src, k)]
    raise KeyError((src, i))
def S1(i): return _S("seg1", i)
def S2(i): return _S("seg2", i)
def a1(txt, i, j=None, d=-0.05): return at(txt, S1(i), S1(j) if j else S1(i) + 30, d)
def a2(txt, i, j=None, d=-0.05): return at(txt, S2(i), S2(j) if j else S2(i) + 30, d)
END_TXT = ("Existe uma", "vida só.")

# abertura
ev("lower", 0.4, 5.6, name="Manoel Gonçalves", role="Desenvolve Mais · desenvolvimento de pessoas")
t = a1("vida", 121, 134)
ev("kinetic", t - 0.6, Wt(S1(144)) - 0.2, kicker="a gente tem", title="UMA VIDA SÓ", exit=Wt(S1(144)) - 0.8, y=880, size=120)
ev("subscribe", Wt(S1(316)), Wt(S1(316)) + 5.5, small=True)

CH = [("Uma vida, várias áreas", S1(144)), ("Saber não é fazer", S1(341)), ("Linha da vida e diário de bordo", S1(786)),
      ("O problema por trás do problema", S1(963)), ("Perguntas melhores", S1(1321)), ("Exercício prático", S1(1467)),
      ("Para o Manoel de 20 anos", S2(2)), ("Existe uma vida só", S2(140))]
for n, (title, i) in enumerate(CH, 1):
    t = Wt(i) - 0.15; ev("chapter", t, t + 2.1, n=n, title=title); CH_T.append((t, title))

# 1 · várias vidas
c = Wt(S1(144)) + 2.3
P(c, a1("problema", 283, 296, -0.2), "Várias vidas?", "a impressão que dá", [
    row(Wt(S1(244)), "briefcase", "Uma vida para trabalhar"),
    row(Wt(S1(248)), "red_heart", "Outra para a família"),
    row(a1("saúde", 248, 260), "anatomical_heart", "Outra para a saúde"),
    row(a1("espiritualidade", 260, 266), "glowing_star", "Outra para a espiritualidade"),
    row(a1("sonhos", 265, 282), "rocket", "E outra para realizar sonhos")])
stmt(Wt(S1(309)) - 0.4, Wt(S1(316)) + 3.4, [("a vida não acontece", "ink"), ("em departamentos", "gold")])

# 2 · saber × fazer
c = Wt(S1(341)) + 2.3
P(c, Wt(S1(511)) - 0.1, "As contradições", "pensa comigo", [
    row(a1("trabalhar", 341, 360), "briefcase", "Trabalha muito pela família…", "e deixa de estar com ela"),
    row(a1("saúde", 388, 410), "anatomical_heart", "Precisa cuidar da saúde…", "mas não sobra tempo"),
    row(a1("agenda", 434, 470), "calendar", "Diz que é importante…", "mas não tem espaço na agenda"),
    row(a1("tranquilidade", 470, 480), "money_bag", "Quer tranquilidade financeira…", "e decide contra ela")])
stmt(Wt(S1(574)) - 0.3, Wt(S1(574)) + 6.0, [("saber o que é importante", "ink"), ("≠ viver como se fosse", "gold")])
t = a1("carreira", 724, 754)
stmt(t, t + 5.2, [("uma carreira bem-sucedida", "ink"), ("e insatisfeito com a própria vida", "gold")])

# 3 · ferramentas
c = Wt(S1(786)) + 2.3
P(c, Wt(S1(931)) + 1.0, "Duas ferramentas", "para enxergar a sua vida", [
    row(a1("linha", 786, 807), "round_pushpin", "Linha da vida", "acontecimentos importantes e rupturas"),
    row(a1("diário", 830, 857), "memo", "Diário de bordo", "pensamentos · decisões · comportamentos"),
    row(a1("constatar", 861, 931), "check_mark_button", "Você mesmo constata", "“falei que ia fazer… e não fiz”")])
stmt(Wt(S1(944)) - 0.3, Wt(S1(963)) - 0.3, [("a pergunta desconfortável", "small"), ("Eu estou vivendo a vida que eu quero viver?", "gold")])

# 4 · o problema por trás do problema
c = Wt(S1(963)) + 2.3
P(c, Wt(S1(1114)) - 0.1, "Falta de dinheiro?", "imagina uma pessoa", [
    row(a1("trabalhar", 986, 1006), "person_running", "Trabalha mais, busca oportunidades"),
    row(a1("compromissos", 995, 1006), "clipboard", "Assume mais compromissos"),
    row(Wt(S1(1055)), "stop_sign", "Dificuldade de estabelecer limites"),
    row(a1("dizer", 1064, 1070), "cross_mark", "Não consegue dizer não"),
    row(a1("compensar", 1070, 1082), "downcast_face_with_sweat", "Tenta compensar uma insatisfação"),
    row(a1("prioridade", 1101, 1113), "bullseye", "Perdeu a noção de prioridade")])
stmt(Wt(S1(1114)) - 0.2, We(S1(1136)) + 1.2, [("tenta resolver o problema", "ink"), ("arrumando mais problema", "gold")])
t = Wt(S1(1286)) - 0.2
stmt(t, t + 5.0, [("o problema que você está vendo", "ink"), ("pode não ser o real problema", "gold")])

# 5 · perguntas melhores
pop(a1("médico", 1351, 1385), a1("buraco", 1394, 1400, 1.5), "thinking_face", "“o que você está sentindo?”")
c = Wt(S1(1401)) - 0.2
P(c, Wt(S1(1441)) - 0.1, "Perguntas melhores", "não só “o que está errado?”", [
    bubble(Wt(S1(1412)), "O que esse comportamento está produzindo?"),
    bubble(Wt(S1(1418)), "O que eu estou deixando de enxergar?"),
    bubble(Wt(S1(1425)), "Que decisão eu estou adiando?"),
    bubble(a1("parte", 1425, 1440), "Que parte da minha vida está pagando o preço?")])
stmt(Wt(S1(1441)) - 0.2, Wt(S1(1467)) - 0.3, [("uma pergunta certa", "ink"), ("vale mais que uma lista de conselhos", "gold")])

# 6 · exercício (folha de papel, escrita à mão)
pop(Wt(S1(1467)) + 2.2, Wt(S1(1539)) - 0.4, "writing_hand", "pegue papel e caneta")
c = Wt(S1(1539)) - 0.2
nt = a1("nota", 1579, 1600) + 0.6
AREAS = [("Família e relacionamentos", a1("família", 1539, 1560), 7), ("Saúde", a1("saúde", 1539, 1561), 5),
         ("Trabalho e carreira", a1("trabalho", 1539, 1561), 8), ("Finanças", Wt(S1(1561)), 6),
         ("Espiritualidade", a1("espiritualidade", 1561, 1563), 7), ("Desenvolvimento pessoal", Wt(S1(1563)), 6),
         ("Qualidade de vida / lazer", a1("qualidade", 1563, 1579), 3)]
P(c, Wt(S1(1768)) - 0.1, "As áreas da minha vida", "exercício · nota de 0 a 10", [
    hand(t_, txt, note=n_, note_t=nt + 0.55 * j, circle_t=(a1("três", 1732, 1761) if j == 6 else None)) for j, (txt, t_, n_) in enumerate(AREAS)], paper=True)
P(Wt(S1(1768)), Wt(S1(1908)) - 0.1, "3 perguntas sobre essa área", "exercício · parte 2", [
    hand(Wt(S1(1796)), "1. O que eu faço (ou deixo de fazer)?"),
    hand(Wt(S1(1863)), "2. Que outras áreas são afetadas?"),
    hand(Wt(S1(1882)), "3. Que decisão pequena tomo esta semana?")], paper=True)
stmt(Wt(S1(1908)) - 0.2, Wt(S1(1950)) - 0.3, [("não tente resolver tudo de uma vez", "ink"), ("escolha uma área", "gold")])
c = Wt(S1(1950)) - 0.1
P(c, We(S1(1988)) + 1.2, "Desenvolvimento envolve", "uma decisão pequena e consistente", [
    chip(a1("consciência", 1950, 1975), "consciência"), chip(a1("decisão", 1958, 1975), "decisão"),
    chip(a1("prática", 1958, 1975), "prática"), chip(a1("continuidade", 1958, 1975), "continuidade"),
    row(a1("revolucionar", 1975, 1988), "seedling", "Pode revolucionar sua vida", "e afetar positivamente as outras áreas")])

# 7 · para o Manoel de 20 anos
c = Wt(S2(32)) - 0.2
P(c, Wt(S2(97)) - 0.1, "O que eu diria", "para o Manoel de 20 anos", [
    bubble(a2("saúde", 36, 62), "Não deixe a saúde para depois."),
    bubble(Wt(S2(62)), "Não deixe os relacionamentos para depois."),
    bubble(Wt(S2(68)), "Não deixe seus valores para depois."),
    bubble(Wt(S2(75)), "Não deixe de olhar para si mesmo.")])
stmt(Wt(S2(116)) - 0.2, Wt(S2(140)) - 0.3, [("construir algo e não cuidar", "ink"), ("de quem ia desfrutar dele", "gold")])

# 8 · existe uma vida só
t = Wt(S2(216))
ev("kinetic", t - 0.3, Wt(S2(252)) + 0.6, kicker="não existem várias vidas", title="EXISTE UMA VIDA SÓ", exit=Wt(S2(252)), y=880, size=120)
stmt(Wt(S2(289)) - 0.2, Wt(S2(301)) + 2.5, [("desenvolvimento pessoal não é só produzir mais", "small"), ("é viver melhor, com consciência", "gold")])
ev("comment", Wt(S2(393)), Wt(S2(418)) - 0.1, text="Em qual área da sua vida você precisa dar mais atenção?")
ev("subscribe", Wt(S2(418)) - 0.2, We(S2(444)) + 1.2, small=False)
ev("kinetic", Wt(S2(445)) - 0.3, BASE_DUR + 0.5, kicker="não precisamos ter todas as respostas", title="FAÇA PERGUNTAS MELHORES", exit=None, y=880, size=110)
