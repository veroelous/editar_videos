# Roteiro gráfico do vídeo "Você trabalha pra caramba e não vê resultado?" (Desenvolve Mais)
# Executado dentro de aula.py (usa Wt, We, at, find, ev, P, row, num, chip, bubble, stmt, pop, CH_T).
# gancho + identificação
ev("kinetic", 0.05, Wt(12) + 0.3, kicker="você trabalha pra caramba e", title="NÃO VÊ RESULTADO?", exit=Wt(12) - 0.3, y=880, size=110)
ev("lower", Wt(12) + 0.5, Wt(12) + 6.0, name="Manoel Gonçalves", role="Desenvolve Mais · desenvolvimento de pessoas")
ev("subscribe", Wt(250), Wt(250) + 5.5, small=True)
CH = [("Minha trajetória", find("comecei", 285, 296) - 1), ("Ocupado, resultado ou crescimento?", 515), ("O cara que resolve tudo", 732),
      ("Técnico ou líder?", 946), ("A história das laranjas", 1060), ("Proatividade × sobrecarga", 1700),
      ("O que eu faria no seu lugar", 2064), ("Além da técnica", 2521), ("Exercício prático", 2887)]
CH_T = []
for n, (title, i) in enumerate(CH, 1):
    t = Wt(i) - 0.15; ev("chapter", t, t + 2.1, n=n, title=title); CH_T.append((t, title))
CH_T.append((Wt(3300), "Crescer pra onde?"))
def P(t0, t1, title, kicker="", items=()): ev("panel", t0, t1, title=title, kicker=kicker, items=list(items))
def row(t, icon, text, sub=""): return dict(t=t, k="row", icon=icon, text=text, sub=sub)
def num(t, n, icon, text, sub=""): return dict(t=t, k="num", n=n, icon=icon, text=text, sub=sub)
def chip(t, text): return dict(t=t, k="chip", text=text)
def bubble(t, text): return dict(t=t, k="bubble", text=text)
def stmt(t0, t1, lines): ev("statement", t0, t1, lines=lines)
def pop(t0, t1, icon, label): ev("pop", t0, t1, icon=icon, label=label)

pop(at("caramba", 82, 90), at("fulano", 91, 105) + 2.2, "weary_face", "por que pra mim não dá?")
stmt(at("carteira", 146, 165, -0.6), Wt(172) - 0.2, [("“trabalha bastante que um dia", "small"), ("o reconhecimento vai chegar”", "gold")])
stmt(at("será", 188, 204), at("será", 188, 204) + 4.6, [("será que só se esforçar", "ink"), ("é o suficiente?", "gold")])
t = at("competente", 205, 219, -0.3)
P(t, Wt(242) - 0.1, "Por que isso acontece?", "eu vejo muita gente", [
    row(t + 0.2, "hammer_and_wrench", "Competente…", "mas simplesmente não cresce"),
    row(at("qualificada", 227, 241), "rocket", "Não é a mais qualificada…", "mas essa pessoa evolui")])
c = Wt(CH[0][1]) + 2.0
P(c, at("porque", 433, 440, -0.2), "Minha trajetória", "de vendas ao desenvolvimento humano", [
    row(at("2012", 296, 302), "briefcase", "2012 · Seguros", "vendas"),
    row(at("2015", 303, 315), "package", "2015 · Logística", "São Bernardo do Campo"),
    row(at("josé", 316, 340), "round_pushpin", "São José dos Campos", "mudança, sem emprego, para recomeçar"),
    row(at("telecomunicações", 372, 385), "telephone_receiver", "Telecomunicações", "último emprego CLT"),
    row(at("empreender", 386, 397), "rocket", "Empreendedor", "vendendo notebooks"),
    row(at("hoje", 411, 432), "seedling", "Hoje", "consultoria e desenvolvimento de pessoas")])
c = Wt(515) + 2.0
P(c, Wt(561) - 0.1, "Não são a mesma coisa", "três situações", [
    num(c, 1, "hourglass_done", "Estar ocupado"),
    num(at("resultado", 521, 535), 2, "chart_increasing", "Entregar resultado"),
    num(at("crescimento", 530, 560), 3, "seedling", "Resultado que faz você crescer")])
P(at("quando", 593, 600), at("apagando", 634, 642, -0.3), "O que esse dia construiu?", "no fim do dia", [
    row(at("competência", 600, 633), "brain", "Uma competência nova?"),
    row(at("responsabilidade", 600, 633), "briefcase", "Uma responsabilidade nova?"),
    row(at("capacidade", 600, 633), "flexed_biceps", "Mais capacidade profissional?"),
    row(at("oportunidade", 600, 633), "handshake", "Uma nova oportunidade?")])
pop(at("apagando", 634, 642), at("apagando", 634, 642) + 3.5, "fire", "apagando incêndio")
stmt(at("ocupado", 701, 731), at("ocupado", 701, 731) + 5.5, [("estar ocupado", "ink"), ("≠ estar avançando", "gold")])
c = Wt(732) + 2.0
P(c, Wt(789), "O cara que todo mundo procura", "chama ele!", [
    row(at("equipamento", 732, 753), "gear", "O equipamento parou?", "chama ele!"),
    row(at("cliente", 754, 788), "telephone_receiver", "O cliente reclamou?", "chama ele!"),
    row(at("alguém", 754, 788), "puzzle_piece", "Ninguém consegue resolver?", "chama ele!"),
    row(at("importante", 770, 788), "crown", "Fica cada vez mais importante…")])
pop(Wt(815), Wt(815) + 4.0, "locked", "preso na própria função")
t = at("diferença", 895, 905)
P(t, We(935) + 2.5, "Tem uma diferença", "grava isso", [
    row(t + 0.3, "cross_mark", "Importante porque resolve tudo pessoalmente"),
    row(at("reconhecido", 923, 935), "check_mark_button", "Reconhecido porque cria resultados", "que continuam mesmo sem você")])
c = Wt(946) + 2.0
P(c, Wt(1031), "Competências diferentes", "técnico × líder", [
    row(c, "hammer_and_wrench", "Técnico", "resolve o problema muito bem"),
    row(at("liderar", 951, 989), "busts_in_silhouette", "Líder", "orienta pessoas · organiza processos · desenvolve a equipe"),
    chip(at("comunicação", 1013, 1030), "comunicação"), chip(at("relacionamento", 1013, 1030), "relacionamento"),
    chip(at("liderança", 1013, 1030), "liderança"), chip(at("tomada", 1013, 1030), "tomada de decisão"),
    chip(at("conflitos", 1013, 1030), "conflitos")])
stmt(at("contexto", 1049, 1052), Wt(1060) - 0.3, [("entender o contexto,", "ink"), ("o comportamento e a função", "gold")])
pop(at("laranja", 1147, 1156), at("laranja", 1147, 1156) + 4.5, "tangerine", "o vendedor de laranjas")
t = at("chefe", 1217, 1231)
P(t, Wt(1390) + 1.0, "Fulano", "o funcionário indignado", [
    row(t, "tangerine", "1ª ida: o preço da dúzia"),
    row(at("desconto", 1269, 1290), "tangerine", "2ª ida: tem desconto?"),
    row(at("descontinho", 1309, 1367), "tangerine", "3ª ida: e se for mais?"),
    row(at("pesquisador", 1378, 1389), "tired_face", "virou pesquisador de preço de laranja")])
t = at("ciclano", 1462, 1474)
P(t, Wt(1507) + 2.0, "Ciclano", "o que foi promovido · uma ida só", [
    row(t + 0.2, "money_bag", "O preço"),
    row(at("desconto", 1475, 1506), "chart_increasing", "Desconto em compras maiores"),
    row(at("quantidade", 1480, 1506), "package", "Negociação de uma quantidade maior"),
    row(at("laranjas", 1490, 1506), "tangerine", "Amostras para avaliar a qualidade")])
t = at("primeiro", 1563, 1580, -0.3)
P(t, Wt(1647) - 0.1, "A provocação da história", "fulano × ciclano", [
    row(t + 0.2, "check_mark_button", "O primeiro cumpriu a tarefa", "não deixou de cumprir"),
    row(at("segundo", 1581, 1590), "magnifying_glass_tilted_left", "O segundo enxergou além da tarefa", "o que poderia ser necessário"),
    row(at("merecia", 1613, 1646), "warning", "Nem um é ruim, nem o outro já merece promoção")])
stmt(at("profissional", 1659, 1679), Wt(1680) - 0.1, [("um executa a tarefa", "ink"), ("o outro entende o problema", "gold")])
pop(Wt(1680), Wt(1680) + 4.5, "key", "cabeça de dono")
P(Wt(1787), Wt(1864) - 0.1, "Quando a iniciativa vira abuso", "cuidado", [
    row(Wt(1787), "man_office_worker", "O trabalho dele"),
    row(at("colega", 1794, 1811), "busts_in_silhouette", "+ o do colega"),
    row(at("supervisor", 1794, 1811), "office_building", "+ o do supervisor"),
    row(at("dono", 1800, 1811), "crown", "+ o do dono"),
    row(at("reconhecer", 1825, 1863), "warning", "E na hora de reconhecer…", "a história é outra")])
stmt(at("confunda", 1864, 1920), at("confunda", 1864, 1920) + 5.0, [("proatividade", "gold"), ("≠ trabalhar sem limites", "ink")])
t = at("maneira", 1895, 1920, -1.2)
P(t, at("vale", 1950, 1964), "A iniciativa que eu defendo", "três perguntas", [
    num(t + 0.6, 1, "light_bulb", "Existe uma maneira melhor?"),
    num(at("compreendo", 1921, 1964), 2, "magnifying_glass_tilted_left", "Entendo o problema", "ou só cumpro ordem?"),
    num(at("solução", 1921, 1964), 3, "check_mark_button", "Levo uma solução", "não só mais um problema")])
stmt(at("autonomia", 1965, 2009), at("autonomia", 1965, 2009) + 5.0, [("cobrar iniciativa", "ink"), ("sem dar autonomia?", "gold")])
t = at("primeiro", 2086, 2201)
P(t, Wt(2234) - 0.1, "O que eu faria no seu lugar", "passo 1", [
    num(t, 1, "bullseye", "Descobrir o que a empresa espera", "para o próximo nível"),
    row(at("vendedor", 2150, 2201), "chart_increasing", "Vendedor que bate meta ≠ gerente", "são outras competências")])
P(Wt(2234), Wt(2314) + 2.5, "A conversa com o gestor", "passo 2", [
    bubble(at("crescer", 2263, 2279), "Eu quero crescer aqui."),
    bubble(Wt(2280), "O que vocês acham que eu já faço bem?"),
    bubble(at("desenvolver", 2291, 2313), "O que eu preciso desenvolver?"),
    bubble(at("chance", 2291, 2313), "Tenho chance de verdade de avançar?")])
stmt(at("continua", 2395, 2415), Wt(2437) - 0.2, [("“continua trabalhando, um dia chega”", "small"), ("chega quando? com quais critérios?", "gold")])
t = at("ponto", 2437, 2469, -0.4)
P(t, Wt(2470) + 3.0, "Do ponto A ao ponto B", "planejamento", [dict(t=t + 0.3, k="diagram")])
P(Wt(2521) + 2.0, Wt(2670), "Competente… mas", "além da técnica", [
    row(at("explicar", 2530, 2537), "speech_balloon", "Manja muito, mas não sabe explicar"),
    row(at("defensiva", 2578, 2621), "face_with_steam_from_nose", "Não aceita ser corrigido", "fica na defensiva"),
    row(at("delegar", 2578, 2621), "person_juggling", "Não delega", "acha que só ele faz direito")])
stmt(at("coração", 2689, 2709), at("coração", 2689, 2709) + 5.0, [("coração e cérebro", "gold"), ("não só conhecimento técnico", "ink")])
stmt(at("perfil", 2710, 2769), at("perfil", 2710, 2769) + 4.0, [("não existe", "small"), ("um perfil perfeito", "gold")])
pop(at("análise", 2773, 2781), at("análise", 2773, 2781) + 4.5, "clipboard", "análise comportamental")
EX1 = num(0, 1, "bullseye", "Onde eu quero chegar?", "seja específico")
EX2 = num(0, 2, "chart_increasing", "O que faço hoje que contribui?", "cumpro tarefa ou entendo problemas?")
EX3 = num(0, 3, "puzzle_piece", "O que está faltando?", "técnica · comunicação · organização · liderança")
t = at("papel", 2900, 2909)
q1 = at("onde", 2915, 2959)
P(t, Wt(3142), "Pega papel e caneta", "exercício prático · 3 perguntas", [dict(EX1, t=q1)] + [
    chip(at(w, 2960, 3003), lab) for w, lab in [("ganhar", "ganhar mais"), ("lideranças", "liderança"), ("própria", "conta própria"),
                                                ("empresa", "mudar de empresa"), ("profissão", "mudar de profissão"), ("família", "tempo para a família")]]
  + [dict(EX2, t=at("contribui", 3013, 3027)), dict(EX3, t=at("faltando", 3095, 3098))])
t = Wt(3142)
P(t, at("olha", 3260, 3299), "Agora, o mais importante", "exercício prático", [
    row(at("ação", 3148, 3156), "sparkles", "Escolha UMA ação", "que você consiga começar"),
    chip(at("conversa", 3204, 3230), "marcar a conversa com o gestor"), chip(at("treinamento", 3204, 3240), "um treinamento específico"),
    chip(at("registrar", 3204, 3260), "registrar seus resultados"), chip(at("orientação", 3204, 3270), "procurar orientação")])
ev("kinetic", Wt(3300) - 0.4, Wt(3303) + 3.0, kicker="talvez a pergunta seja", title="CRESCER PRA ONDE?", exit=Wt(3303) + 2.4, y=880, size=120)
pop(at("orientação", 3438, 3448), at("orientação", 3438, 3448) + 4.0, "handshake", "orientação individual")
stmt(at("contato", 3449, 3471), at("contato", 3449, 3471) + 4.5, [("quer conversar?", "small"), ("meu contato está na descrição", "gold")])
ev("subscribe", Wt(3484) - 0.3, We(3505) + 1.5, small=False)
ev("comment", Wt(3506), Wt(3582), text="Você conhece alguém que trabalha demais e não sai do lugar?")
ev("kinetic", Wt(3613) - 0.3, BASE_DUR + 0.5, kicker="porque isso é a sua vida", title="EXISTE UMA VIDA SÓ", exit=None, y=880, size=120)
