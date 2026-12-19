# Roteiro gráfico: "Como mudar de vida depois dos 40 sem começar do zero" (Desenvolve Mais, 21/12/2026, 1,0x).
# Executado dentro de aula.py com SP=1.0, BASE=bruto.mp4, PRO=1, TAB=edit/tab_master.mp4.
# Cortes: pipelines/youtube_aula/dmais_2112/monta_cortes.py (hook de ~35 s com 4 trechos + corpo enxuto).
# Âncoras pelo texto + tempo aproximado na CÂMERA (cam_principal.mp4): S("palavra", 1234.5) → índice da fonte.
import unicodedata as _ud, re as _re
_CAM = json.load(open(f"{E}/transcripts/cam.json"))["words"]
def _n(s):
    s = _ud.normalize("NFD", s.lower()); return _re.sub(r"[^a-z0-9]", "", "".join(c for c in s if _ud.category(c) != "Mn"))
_last, _first = {}, {}
for _j, _w in enumerate(WS):
    _last[_w["i_src"]] = _j; _first.setdefault(_w["i_src"], _j)
def S(txt, tc):
    q = [_n(x) for x in txt.split()]; best = None
    for i in range(len(_CAM) - len(q) + 1):
        if [_n(_CAM[i + k]["text"]) for k in range(len(q))] == q:
            d = abs(_CAM[i]["start"] - tc)
            if best is None or d < best[0]: best = (d, i)
    if best is None or best[0] > 25: raise KeyError((txt, tc))
    return best[1]
def _M(d, i):
    for k in range(i, i + 40):
        if k in d: return d[k]
    raise KeyError(i)
def B(txt, tc): return _M(_last, S(txt, tc))           # índice no master (corpo)
def Hk(txt, tc): return _M(_first, S(txt, tc))         # índice no master (hook)
def tb(txt, tc, d=-0.08): return Wt(B(txt, tc)) + d
def eb(txt, tc, d=0.25):
    q = len(txt.split()); return We(B(txt, tc) + q - 1) + d
def th(txt, tc, d=-0.08): return Wt(Hk(txt, tc)) + d
def eh(txt, tc, d=0.25):
    q = len(txt.split()); return We(Hk(txt, tc) + q - 1) + d
INKc, GOLDc = PAL["ink"], PAL["cream"]
END_TXT = ("Você não começa", "do zero.")
CEL = f"{E}/cel_master.mp4"

_stmt0 = stmt
def stmt(t0, t1, lines, cap=6.5): _stmt0(t0, min(t1, t0 + cap), lines)   # card de frase: no máximo ~6 s
def dl(t0, txt, tc, hook=False): return max(0.0, (th(txt, tc, 0) if hook else tb(txt, tc, 0)) - t0)   # atraso até a palavra
def depth(t0, t1, lines, z=1.42, ox=0.3):
    """Texto atrás dele: ele de um lado (zoom ≥ 1,14), frase empilhada do outro. Só no gancho e em frases de efeito."""
    ev("cam", t0 - 0.35, t1 + 0.35, z=z, ox=ox); ev("depth", t0, t1, lines=lines)
def tela(t0, t1, label, title): ev("tela", t0, t1, label=label, title=title)

# ---------------------------------------------------------------- HOOK (montagem, tensão crescente, corte em suspense)
tela(0.0, eh("Eu estou começando.", 813, 0.35), "NA LOUSA", "Começar do zero?")
t0 = th("Se você tem mais", 942); d = dl(t0, "você não está começando", 949, True)
depth(t0, eh("começando do zero.", 951, 0.3),
      [(0.0, "", "+40  +50  +60", 0.235, 0.30, 80, INKc), (d, "", "VOCÊ NÃO ESTÁ", 0.235, 0.42, 92, INKc), (d + 0.3, "", "COMEÇANDO", 0.235, 0.54, 116, GOLDc), (d + 0.5, "", "DO ZERO", 0.235, 0.67, 116, GOLDc)])
t0 = th("mas se você não", 1147); d = dl(t0, "sonho de outra pessoa.", 1157, True)
depth(t0, eh("Mas eu", 1162, 0.05),
      [(0.0, "", "O SEU SONHO", 0.235, 0.36, 92, INKc), (d, "", "OU O SONHO DE", 0.235, 0.50, 92, INKc), (d + 0.25, "", "OUTRA PESSOA?", 0.235, 0.64, 92, GOLDc)])
# "…Mas eu—" corta seco: suspense

# ---------------------------------------------------------------- abertura (direto na pergunta, sem vinheta)
t = tb("Se você tivesse", 46, -0.1)
ev("kinetic", t + 0.3, t + 4.6, kicker="depois dos 40", title="SEM COMEÇAR DO ZERO", exit=t + 4.0, y=880, size=118)
stmt(tb("Aprender um trabalho", 63, -0.2), eb("da sua vida?", 70, 0.9), [("aprender um trabalho novo", "ink"), ("ou jogar fora 20 anos?", "gold")])
ev("lower", tb("Eu tenho 52", 82, 0.3), tb("Eu tenho 52", 82) + 5.5, name="Manoel Gonçalves", role="Desenvolve Mais · desenvolvimento de pessoas")

# diário de bordo (close do celular, sincronizado)
t0 = tb("Rapidinho dá uma", 158, -0.15); t1 = eb("uma situação.", 251, 0.2)
ev("broll", t0, t1, label="DIÁRIO DE BORDO · 23/08/2017", items=[dict(k="video", src=CEL, ss=t0)])

# ---------------------------------------------------------------- a ceia de Natal
CH = [("A pergunta da ceia", B("Sabe aquela hora", 314)), ("De onde eu estou partindo?", B("Bom, então acompanha", 718)),
      ("Uma página que vira pergunta", B("Lembra do que eu", 1060)), ("O que eu já tenho?", B("E se você nunca", 1256)),
      ("E se fosse você?", B("Eu chego pra uma", 1674)), ("Ensine em 3 passos", B("Vamos experimentar agora", 2064)),
      ("O que você leva daqui", B("Agora lembra da moça", 2350))]
for n, (title, i) in enumerate(CH, 1):
    t = Wt(i) - 0.25; ev("chapter", t, t + 2.2, n=n, title=title); CH_T.append((t, title))
t = CH_T[0][0] + 18.0; ev("subscribe", t, t + 5.2, small=True)

stmt(tb("Ele faz a pergunta", 341, -0.1), eb("do mesmo jeito?", 345, 1.0), [("“E aí, continua", "ink"), ("no mesmo lugar?”", "gold")])
stmt(tb("Você continua no", 466, -0.1), eb("estagnado no mesmo lugar.", 488, 0.6), [("a pergunta vai", "ink"), ("junto no carro", "gold")])
c = tb("E não é por", 501, -0.2)
P(c, eb("não posso fazer isso.", 554, 0.4), "Como largar tudo agora?", "o que pesa", [
    chip(tb("prestação do carro", 508), "prestação do carro"), chip(tb("prestação da casa", 510), "prestação da casa"),
    chip(tb("escola das crianças", 512), "escola das crianças"), chip(tb("salário", 536), "o salário de anos")])
depth(tb("testar o outro lado", 618), eb("pedir demissão.", 627, 0.4),
      [(0.0, "", "TESTE ANTES", 0.235, 0.42, 112, INKc), (0.6, "", "de pedir demissão", 0.235, 0.56, 70, GOLDc)])

# ---------------------------------------------------------------- LOUSA 01
tela(tb("Bom, então acompanha", 718, -0.1), eb("gravar vídeos.", 828, 0.3), "LOUSA 01 / 03", "De onde eu estou partindo?")
t0 = tb("Se você tem mais de 40,", 942); d = dl(t0, "você não está começando", 949)
depth(t0, eb("começando do zero.", 951, 0.4),
      [(0.0, "", "+40  +50  +60", 0.235, 0.36, 92, INKc), (d, "", "NÃO É", 0.235, 0.50, 120, GOLDc), (d + 0.2, "", "DO ZERO", 0.235, 0.64, 120, GOLDc)])
tela(tb("Veja só o", 961, -0.1), eb("fazer isso.", 1054, 0.3), "LOUSA 01 / 03", "A seta sai de hoje")

# ---------------------------------------------------------------- a página do diário vira pergunta
P(tb("Você já tem certeza", 1104, -0.2), eb("largar tudo isso daqui?", 1122, 0.4), "Antes de largar tudo", "pergunte", [
    row(tb("Você já tem certeza", 1104), "round_pushpin", "Você tem certeza do que quer?"),
    row(tb("experiência e tem", 1110), "books", "Tem experiência para passar?"),
    row(tb("Você é bom", 1114), "check_mark", "Você é bom nisso?")])
t0 = tb("Eu fui chamado", 1160); d = dl(t0, "Mas eu não fui.", 1162)   # resposta do corte em suspense do gancho
depth(t0, eb("Mas eu não fui.", 1162, 1.2),
      [(0.0, "", "FUI CHAMADO", 0.235, 0.36, 92, INKc), (d, "", "MAS EU", 0.235, 0.50, 110, INKc), (d + 0.35, "", "NÃO FUI.", 0.235, 0.64, 130, GOLDc)])
stmt(tb("Eu peguei uma", 1180, -0.2), eb("decisão sua.", 1194, 0.8), [("uma decisão minha", "ink"), ("virou uma pergunta para você", "gold")])
ev("subscribe", tb("se inscreve aqui", 1229, -0.3), tb("se inscreve aqui", 1229) + 6.0, small=False)

# ---------------------------------------------------------------- quem te procura?
P(tb("Pega seu celular.", 1280, -0.2), eb("você sabe responder.", 1298, 0.5), "Quem te procurou?", "abre o seu celular", [
    row(tb("Pega seu celular.", 1280), "mobile", "Abre o celular"),
    bubble(tb("Ô fulano", 1287), "“Tô te procurando porque você é bom nisso.”"),
    bubble(tb("Eu tenho uma", 1295), "“Eu tenho uma pergunta e você sabe responder.”")])
stmt(tb("Não procurou outra", 1372, -0.1), eb("procurou você.", 1374, 1.2), [("não procurou outra pessoa", "ink"), ("procurou você", "gold")])

# ---------------------------------------------------------------- LOUSA 02
tela(tb("Dá uma olhada aqui comigo", 1404, -0.1), eb("virar a prática.", 1609, 0.3), "LOUSA 02 / 03", "O que eu já tenho?")
ev("pop", tb("deixa o seu like", 1651, -0.2), tb("deixa o seu like", 1651) + 3.2, icon="thumbs_up", label="deixa o seu like")

# ---------------------------------------------------------------- a moça do caixa
stmt(tb("eu só trabalho", 1689, -0.1), tb("mas aí você pergunta", 1747, -0.3), [("“eu SÓ trabalho", "ink"), ("no caixa”", "gold")])
P(tb("mas aí você pergunta", 1747, -0.2), eb("onde está o problema.", 1801, 0.3), "Dentro do “só”", "o que ela já faz", [
    row(tb("quem é que ensina", 1749), "teacher", "Quem ensina os novos?", "“Sou eu.”"),
    row(tb("E quando o caixa", 1778), "magnifier", "Quem acha o erro do caixa?", "“Também sou eu.”")])
depth(tb("Eu sei treinar", 1827), tb("e eu sei investigar", 1831, -0.1),
      [(0.0, "ela sabe", "ENSINAR", 0.235, 0.50, 150, GOLDc)])
depth(tb("e eu sei investigar", 1831, -0.05), eb("resolver os problemas.", 1837, 0.6),
      [(0.0, "ela sabe", "ENCONTRAR", 0.235, 0.46, 124, GOLDc), (0.15, "", "ERROS", 0.235, 0.60, 124, GOLDc)])
P(tb("Ela pode preparar", 1899, -0.2), eb("um ótimo pop, né?", 1966, 0.4), "Faça um teste", "antes de pagar um curso", [
    num(tb("guia curto", 1900), 1, "memo", "Um guia curto pro colega novo"),
    num(tb("combinar isso", 1906), 2, "busts_in_silhouette", "Combina com o gerente"),
    num(tb("E fazer esse teste", 1919), 3, "check_mark", "Usa no próximo treinamento"),
    num(tb("pegar o feedback", 1929), 4, "speech_balloon", "O colega conseguiu sozinho?")])
stmt(tb("Ela gostou de", 1978, -0.1), eb("gostou de fazer.", 1988, 0.6), [("e ela,", "ink"), ("gostou de ensinar?", "gold")])
stmt(tb("Lembrou de alguém que vive", 2037, -0.1), tb("Compartilha com esse", 2049, 0.5),
     [("compartilha com quem vive dizendo", "ink"), ("“eu só sei fazer isso”", "gold")])

# ---------------------------------------------------------------- LOUSA 03 (exercício)
stmt(tb("Pega papel e caneta", 2072, -0.1), eb("um, dois e três.", 2076, 0.9), [("pega papel e caneta", "ink"), ("escreve 1, 2 e 3", "gold")])
tela(tb("Então, como que eu ensino", 2121, -0.1), eb("por escrito para alguém?", 2261, 0.6), "LOUSA 03 / 03", "Ensine em 3 passos")

# ---------------------------------------------------------------- o que você leva daqui
stmt(tb("Quando ela começa", 2353, -0.1), eb("treinamento ali.", 2363, 0.7), [("pôs no papel para outra pessoa?", "ink"), ("já é um treinamento", "gold")])
stmt(tb("E quando a pessoa", 2433, -0.1), eb("melhorar aquela parte.", 2446, 0.7), [("onde a pessoa travar", "ink"), ("é ali que você melhora", "gold")])
ev("comment", tb("Me conta aqui", 2481, 0.2), eb("muito importante para mim.", 2500, 0.8), text="Eu poderia ensinar alguém a…")
t0 = tb("com zero inscritos.", 2516, -0.3); d = dl(t0, "toda essa bagagem", 2521)
depth(t0, eb("bagagem que eu já tenho.", 2524, 0.6),
      [(0.0, "", "ZERO INSCRITOS", 0.235, 0.38, 92, INKc), (d, "", "TODA A", 0.235, 0.52, 110, GOLDc), (d + 0.2, "", "BAGAGEM", 0.235, 0.66, 110, GOLDc)])
t = tb("Eu sou o Manuel", 2615, -0.2)
ev("kinetic", t, t + 4.4, kicker="Manoel Gonçalves", title="DESENVOLVE MAIS", exit=t + 3.9, y=880, size=104)
