# Roteiro gráfico: "Você não é uma máquina" (Desenvolve Mais, reedição de "O que ninguém fala sobre fé e negócios", 1,0x).
# Executado dentro de aula.py com SP=1.0, BASE=bruto.mp4, PRO=1, BGDIM=0.55 (logo "Casa de oração" do fundo escurecido).
# Cortes: roteiros/voce_nao_e_maquina_cortes.json (hook de ~50 s com 6 trechos + corpo).
# B(i) = palavra i da transcrição da fonte, no CORPO (última ocorrência no master); Hk(i) = no HOOK (primeira ocorrência).
_last, _first = {}, {}
for _j, _w in enumerate(WS):
    _last[_w["i_src"]] = _j; _first.setdefault(_w["i_src"], _j)
def _S(d, i):
    for k in range(i, i + 60):
        if k in d: return d[k]
    raise KeyError(i)
def B(i): return _S(_last, i)
def Hk(i): return _S(_first, i)
def a(txt, i, d=-0.05): return at(txt, B(i), B(i) + 30, d)
def tB(i): return Wt(B(i))
def eB(i): return We(B(i))
INKc, GOLDc = PAL["ink"], PAL["cream"]
END_TXT = ("Existe uma", "vida só.")

def depth(t0, t1, lines, z=1.42, ox=0.3):
    """Texto atrás dele: ele à direita (zoom ≥ 1,14), frase empilhada à esquerda. Só no gancho e em frases de efeito."""
    ev("cam", t0 - 0.35, t1 + 0.35, z=z, ox=ox); ev("depth", t0, t1, lines=lines)

# ---------------------------------------------------------------- HOOK (montagem, tensão crescente, termina na pergunta)
depth(0.0, Wt(Hk(1382)) - 0.15, [(0.0, "", "VOCÊ VIROU", 0.235, 0.36, 104, INKc), (0.2, "", "UMA MÁQUINA", 0.235, 0.50, 116, GOLDc)])
depth(Wt(Hk(1382)) - 0.05, We(Hk(1391)) + 0.3, [(0.0, "", "VOCÊ NÃO É", 0.235, 0.35, 110, INKc), (0.25, "", "MÁQUINA", 0.235, 0.52, 150, GOLDc), (1.2, "", "você é uma pessoa", 0.235, 0.66, 64, INKc)])
stmt(Wt(Hk(1170)) - 0.2, We(Hk(1191)) + 0.3, [("sonhou com liberdade", "ink"), ("e vive mais preso do que empregado", "gold")])
stmt(Wt(Hk(503)) - 0.15, We(Hk(518)) + 0.4, [("não adianta ter faturamento", "ink"), ("e não ter presença", "gold")])
depth(Wt(Hk(1955)) - 0.1, We(Hk(1961)) + 0.4, [(0.0, "", "ISSO NÃO É", 0.235, 0.37, 100, INKc), (0.15, "", "DEDICAÇÃO", 0.235, 0.50, 116, INKc), (0.9, "", "É ESGOTAMENTO", 0.225, 0.65, 84, GOLDc)])
stmt(Wt(Hk(1993)) - 0.15, We(Hk(2011)) + 0.3, [("sua empresa existe", "ink"), ("por causa da sua família", "gold")])
# a pergunta fica sem texto: só ele, para o corte em suspense

# ---------------------------------------------------------------- abertura do conteúdo: título cinético
t = tB(202) - 0.4
ev("kinetic", t, t + 4.2, kicker="fé e negócios", title="O PREÇO OCULTO DE EMPREENDER", exit=t + 3.6, y=880, size=104)
c = a("Antes", 209, -0.2)
P(c, eB(256) + 0.8, "Antes do CNPJ", "tem um CPF", [
    row(a("estrutura", 212), "busts_in_silhouette", "Antes da estrutura", "tem uma pessoa"),
    row(a("vida", 216), "spiral_notepad", "Antes da planilha", "tem uma vida"),
    row(a("família", 222), "house", "Antes do fluxo de caixa", "tem uma família"),
    row(a("meta", 234), "bullseye", "Antes da meta de venda", "alguém tentando manter a sanidade"),
    chip(a("Cobrança", 249), "cobrança · boleto · decisão difícil · medo do futuro")])
ev("lower", tB(277) - 0.2, tB(277) + 5.2, name="Manoel Gonçalves", role="Desenvolve Mais · desenvolvimento de pessoas")
ev("comment", tB(284) + 0.3, eB(308) + 0.6, text="O que o trabalho tem tirado da sua vida?")
stmt(a("chega", 309, -0.2), eB(325) + 1.0, [("em casa,", "ink"), ("mas ainda no trabalho", "gold")])
ev("subscribe", tB(326) + 1.2, tB(326) + 6.4, small=True)

# ---------------------------------------------------------------- capítulos em tela inteira
CH = [("Controle sem fé", B(374)), ("O que a planilha não mostra", B(603)), ("O negócio não é Deus", B(976)),
      ("Preso no próprio negócio", B(1154)), ("Fé e gestão juntas", B(1422)), ("Que pessoa você está se tornando?", B(1636)),
      ("Uma vida saudável", B(1859))]
for n, (title, i) in enumerate(CH, 1):
    t = Wt(i) - 0.25; ev("chapter", t, t + 2.2, n=n, title=title); CH_T.append((t, title))

# ---------------------------------------------------------------- gestão: eu acredito em…
c = a("Acredito", 336, -0.2)
P(c, eB(368) + 0.4, "Eu acredito em gestão", "profundamente", [
    chip(a("processo", 336), "processo"), chip(a("fluxo", 336), "fluxo de caixa"), chip(a("controle", 336), "controle financeiro"),
    chip(a("clareza", 336), "clareza de função"), chip(a("pop", 336), "POP · procedimento operacional padronizado"),
    chip(a("reunião", 356), "reunião bem feita"), chip(a("meta", 356), "meta"), chip(a("disciplina", 356), "disciplina")])
stmt(tB(369) - 0.1, eB(373) + 0.9, [("empresa sem organização", "ink"), ("vira sofrimento", "gold")])

# ---------------------------------------------------------------- 1 · controle sem fé
stmt(a("Ele", 384, -0.1), eB(401) + 0.6, [("o controle sem fé", "ink"), ("pode estar destruindo uma pessoa por dentro", "gold")])
c = tB(402) - 0.2
P(c, eB(489) + 0.6, "Tem gente que…", "sabe tudo da empresa", [
    row(tB(402), "chart_increasing", "Sabe fazer planilha, dashboard, Power BI", "e ainda não aprendeu a se organizar"),
    row(tB(431), "busts_in_silhouette", "Sabe cobrar resultado da equipe", "e não consegue conversar com a família"),
    row(tB(463), "money_bag", "Sabe vender, fechar contrato, fazer crescer", "e perdeu a paz totalmente")])
stmt(tB(503) - 0.15, eB(510) + 0.8, [("não adianta ter faturamento", "ink"), ("e não ter presença", "gold")])
c = a("fé", 551, -0.3)
P(c, eB(602) + 0.6, "Uma não substitui a outra", "sem romantizar", [
    row(a("fé", 551), "folded_hands", "Fé não substitui controle financeiro"),
    row(a("Fé", 559), "calendar", "Fé não substitui planejamento"),
    row(a("paga", 567), "money_bag", "Fé não paga boleto"),
    row(a("A", 587), "warning", "Fé sem ação continua morta"),
    row(a("Mas", 595), "gear", "E a gestão também não substitui a fé")])

# ---------------------------------------------------------------- 2 · o que a planilha não mostra
c = a("A", 619, -0.2)
P(c, eB(721) + 0.6, "O que a planilha mostra", "e o que ela não mostra", [
    row(a("Vai", 625), "chart_increasing", "Mostra o quanto entrou e saiu", "não mostra o peso que você carregou"),
    row(a("O", 657), "calendar", "Mostra a previsão dos próximos meses", "não mostra o medo de não ver saldo"),
    row(a("O", 696), "gear", "O processo organiza a operação", "não cura a mente esgotada")])
depth(tB(722) - 0.1, eB(734) + 0.8, [(0.0, "", "GESTÃO", 0.235, 0.36, 150, INKc), (0.2, "", "para a empresa", 0.235, 0.49, 70, INKc),
                                    (a("mas", 722) - tB(722) + 0.1, "", "DIREÇÃO", 0.235, 0.62, 150, GOLDc), (a("mas", 722) - tB(722) + 0.3, "", "para a pessoa", 0.235, 0.75, 70, INKc)])
stmt(tB(751) - 0.1, eB(767) + 0.8, [("fé não é fugir da realidade", "ink"), ("é olhar para ela sem ser esmagado", "gold")])
stmt(tB(806) - 0.1, eB(834) + 0.6, [("fé não é desculpa para não fazer a sua parte", "small"), ("fé + responsabilidade", "gold")])
c = a("Eu", 930, -0.2)
P(c, eB(975) + 0.6, "Eu estou falando de", "caráter, direção, consciência", [
    row(a("vender", 930), "crown", "Não vender a sua alma", "para manter uma aparência de sucesso"),
    row(a("Eu", 946), "busts_in_silhouette", "Não tratar pessoas como peças"),
    row(a("Estou", 957), "red_heart", "Não sacrificar o casamento"),
    row(a("Não", 964), "house", "Nem os filhos, o sono, a saúde, a paz")])

# ---------------------------------------------------------------- 3 · o negócio não é Deus
depth(tB(993) - 0.1, eB(997) + 0.9, [(0.0, "", "NÃO IDOLATRE", 0.235, 0.40, 104, INKc), (0.25, "", "A SUA EMPRESA", 0.235, 0.54, 104, GOLDc)])
stmt(tB(1018) - 0.1, eB(1037) + 0.8, [("esse centro já tem um dono", "ink"), ("Jesus é o centro", "gold")])
stmt(a("Mas", 1046, -0.1), eB(1064) + 0.9, [("crescer sem paz, sem saúde, sem família, sem propósito", "small"), ("isso se torna uma prisão", "gold")])

# ---------------------------------------------------------------- 4 · preso no próprio negócio
c = a("preso", 1166, -0.3)
P(c, eB(1222) + 0.6, "Mais preso do que empregado", "sonhou com liberdade", [
    row(a("WhatsApp", 1166), "mobile_phone", "Preso no WhatsApp"),
    row(a("caixa", 1170), "money_bag", "Preso no caixa"),
    row(a("agenda", 1175), "calendar", "Preso na agenda de cliente"),
    row(a("aprovação", 1180), "thumbs_up", "Preso na aprovação dos outros"),
    row(a("Preso", 1192), "trophy", "Preso em provar que está vencendo"),
    row(a("rotina", 1205), "locked", "Preso numa rotina em que todos dependem de você")])
stmt(tB(1238) - 0.1, eB(1256) + 0.8, [("você não é fraco", "ink"), ("está carregando peso demais", "gold")])
c = tB(1257) - 0.2
P(c, eB(1328) + 0.6, "Talvez o problema", "com muito respeito", [
    row(tB(1257), "compass", "Não seja falta de fé…", "seja falta de ordem e de direção"),
    row(tB(1286), "person_juggling", "Não seja falta de capacidade…", "seja centralização exagerada"),
    row(tB(1298), "red_heart", "Não seja que Deus se afastou…", "você se afastou de si mesmo")])
c = a("clientes", 1343, -0.3)
P(c, eB(1371) + 0.3, "E vai pressionando", "o mercado exige", [
    chip(a("clientes", 1343), "clientes"), chip(a("concorrência", 1350), "concorrência"), chip(a("governo", 1350), "governo"),
    chip(a("impostos", 1350), "impostos"), chip(a("boletos", 1360), "boletos chegando"), chip(a("contas", 1360), "contas vencendo")])
t = a("Mas", 1382, -0.1)
depth(t, eB(1391) + 0.6, [(0.0, "", "VOCÊ NÃO É", 0.235, 0.35, 110, INKc), (0.3, "", "MÁQUINA", 0.235, 0.52, 150, GOLDc),
                          (a("você", 1388) - t, "", "você é uma pessoa", 0.235, 0.66, 64, INKc)])
c = a("E", 1392, -0.2)
P(c, eB(1421) + 0.4, "Uma pessoa precisa de", "você não é uma máquina", [
    chip(a("pausa", 1392), "pausa"), chip(a("verdade", 1392), "verdade"), chip(a("conversa", 1392), "conversa"), chip(a("atenção", 1392), "atenção"),
    chip(a("gente", 1408), "gente por perto"), chip(a("família", 1413), "família"), chip(a("Deus", 1416), "Deus"), chip(a("estrutura", 1419), "estrutura")])

# ---------------------------------------------------------------- 5 · fé e gestão juntas
c = a("A", 1446, -0.2)
P(c, eB(1485) + 0.8, "Fé × Gestão", "caminham juntas", [
    row(a("A", 1446), "folded_hands", "A fé lembra o motivo", "a gestão organiza o caminho"),
    row(a("A", 1457), "flexed_biceps", "A fé fortalece a pessoa", "a gestão fortalece a empresa"),
    row(a("A", 1467), "compass", "A fé dá a direção", "a gestão dá o método"),
    row(a("protege", 1474), "red_heart", "A fé protege o coração", "a gestão protege a operação")])
stmt(tB(1493) - 0.1, eB(1514) + 0.6, [("gestão sem fé vira dureza", "ink"), ("fé sem responsabilidade vira omissão", "gold")])
c = a("Vamos", 1531, -0.2)
P(c, eB(1594) + 0.6, "Vamos", "sem perder a alma no processo", [
    row(a("Vamos", 1531), "speech_balloon", "Cobrar, sem humilhar"),
    row(a("Vamos", 1542), "thinking_face", "Decidir, sem ficar insensível"),
    row(a("Vamos", 1548), "seedling", "Crescer, sem se perder"),
    row(a("Vamos", 1553), "money_bag", "Ganhar dinheiro, sem ele ser o senhor"),
    row(a("Vamos", 1565), "busts_in_silhouette", "Liderar, sem esquecer que pessoas não são planilhas"),
    row(a("Organizar", 1575), "house", "Organizar a empresa, sem perder a casa")])
c = a("vem", 1606, -0.3)
P(c, eB(1635) + 0.4, "Na prática", "urgência atrás de urgência", [
    chip(a("cliente", 1606), "cliente"), chip(a("boleto", 1606), "boleto"), chip(a("funcionário", 1606), "funcionário"),
    chip(a("imposto", 1606), "imposto"), chip(a("venda", 1612), "venda"), chip(a("margem", 1612), "margem"),
    chip(a("banco", 1614), "banco"), chip(a("gerente", 1618), "gerente"), chip(a("cobrança", 1618), "cobrança"),
    chip(a("reunião", 1622), "reunião"), chip(a("mensagem", 1622), "mensagem")])

# ---------------------------------------------------------------- 6 · que pessoa você está se tornando?
depth(tB(1653) - 0.1, eB(1667) + 0.9, [(0.0, "", "QUE TIPO", 0.235, 0.35, 120, INKc), (0.2, "", "DE PESSOA", 0.235, 0.49, 120, INKc),
                                      (a("tornando", 1653) - tB(1653), "", "VOCÊ ESTÁ", 0.235, 0.63, 92, GOLDc), (a("tornando", 1653) - tB(1653) + 0.15, "", "SE TORNANDO?", 0.235, 0.75, 92, GOLDc)])
stmt(tB(1692) - 0.1, eB(1700) + 0.8, [("consciência é o primeiro passo", "ink"), ("para a mudança", "gold")])
c = tB(1763) - 0.2
P(c, eB(1825) + 0.8, "4 perguntas", "não são fáceis, mas são necessárias", [
    bubble(a("minha", 1763), "Meu negócio tem processos ou só me desgasta?"),
    bubble(a("minha", 1777), "Minha equipe consegue trabalhar sem mim?"),
    bubble(a("Minha", 1796), "Minha liderança é presença ou só pressão?"),
    bubble(a("minha", 1810), "Minha casa recebe o melhor de mim ou só o que sobra?")])
stmt(a("Empresa", 1843, -0.1), eB(1858) + 0.9, [("empresa saudável não depende", "ink"), ("de uma pessoa se destruir", "gold")])

# ---------------------------------------------------------------- 7 · uma vida saudável
c = a("Parar", 1915, -0.3)
P(c, eB(1982) + 0.6, "Pare de chamar", "uma vida saudável", [
    row(a("Parar", 1915), "warning", "Bagunça de fase", "não é fase, isso é bagunça"),
    row(a("esgotamento", 1934), "tired_face", "Esgotamento de dedicação", "isso não é dedicação, é esgotamento"),
    row(a("ausência", 1962), "house", "Ausência de responsabilidade", "você também tem que ser presente")])
depth(tB(1993) - 0.1, eB(2011) + 0.8, [(0.0, "", "SUA EMPRESA", 0.225, 0.36, 92, INKc), (0.2, "", "EXISTE POR CAUSA", 0.225, 0.48, 66, INKc), (0.5, "", "DA SUA FAMÍLIA", 0.225, 0.60, 78, GOLDc)])
c = tB(2012) - 0.2
P(c, eB(2065) + 0.6, "Uma vida saudável", "na prática", [
    num(a("Uma", 2012), 1, "folded_hands", "Pede perdão"),
    num(a("Uma", 2017), 2, "busts_in_silhouette", "Para de centralizar", "treina alguém para fazer no seu lugar"),
    num(a("Crie", 2041), 3, "clipboard", "Cria processos"),
    num(a("Peça", 2043), 4, "handshake", "Pede ajuda", "e paga por ela, se precisar")])
pop(a("Cuida", 2066), a("Cuida", 2066) + 4.8, "flexed_biceps", "cuide da sua saúde")
stmt(tB(2120) - 0.1, eB(2139) + 0.8, [("volte a orar", "ink"), ("pedindo sabedoria", "gold")])
c = a("Fé", 2166, -0.2)
P(c, eB(2208) + 0.6, "Fé no negócio", "não é frase bonita na parede", [
    row(a("Fé", 2166), "light_bulb", "Agir com verdade quando ninguém está vendo"),
    row(a("Tratar", 2177), "red_heart", "Tratar a família com dignidade"),
    row(a("Tratar", 2188), "busts_in_silhouette", "Tratar as pessoas com respeito"),
    row(a("Pagar", 2195), "money_bag", "Pagar o que precisa ser pago"),
    row(a("Reconhecer", 2205), "check_mark_button", "Reconhecer o erro, não manipular")])
stmt(a("você", 2209, -0.1), eB(2219) + 0.6, [("você não precisa", "ink"), ("carregar tudo sozinho", "gold")])
ev("subscribe", eB(2219) + 0.75, eB(2219) + 6.2, small=False)
stmt(a("como", 2256, -0.1), eB(2276) + 0.6, [("como construir algo sólido", "ink"), ("sem deixar de ser quem Deus me chamou para ser?", "gold")])
t = tB(2319) - 0.2
ev("kinetic", t, BASE_DUR + 0.5, kicker="a empresa importa", title="A PESSOA POR TRÁS DELA IMPORTA MAIS", exit=None, y=880, size=74)

# nada de card/painel por cima de capítulo, título cinético ou outro card: o anterior termina antes
_cuts = sorted(e["t0"] for e in EV if e["kind"] in ("chapter", "kinetic", "statement", "panel", "subscribe"))
for e in EV:
    if e["kind"] in ("statement", "panel", "depth"):
        nxt = [c for c in _cuts if e["t0"] + 0.5 < c < e["t1"]]
        if nxt: e["t1"] = nxt[0] - 0.1
