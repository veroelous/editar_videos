"""Plano do vídeo longo "A linha da vida" (palestra de 2018, Desenvolve Mais) — layout palco, identidade D+ (theme="dmais").
Fonte: 854x480 a 410 kbps, câmera com operador (ele já vem em plano médio/aberto) → src_vf limpa e amplia; sem close.
Hook H1 (padrão Zé Bruno, termina em suspense) → título → palestra. Versão enxuta. Ficha: FICHA_EDITORIAL.md.
Cortes: teste de filmagem, interação com a plateia, deslizes, referências a 2018, as 3 músicas (direitos autorais: a voz
dele por cima também sai), o vídeo do cruzeiro (de terceiros → recontado em 4 cards desenhados) e o anúncio de coaching.
Uso: python3 build.py → plano.json."""
import json, re, os
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = "/home/user/editar_videos/brutos/dmais_1222"
TR = f"{PROJ}/edit/transcripts"
W = json.load(open(f"{TR}/fonte_words.json"))["words"]
json.dump({"words": W}, open(f"{TR}/fonte_fix.json", "w"), ensure_ascii=False)
CZ = f"{PROJ}/edit/cruzeiro"   # desenhos (pipelines/animacao/cruzeiro/cenas.js)

def n(s): return re.sub(r"[^\wà-ú]", "", s.lower())
NW = [n(w["text"]) for w in W]
def at(t): return next(i for i, w in enumerate(W) if w["start"] >= t)
def find(ph, after=0, upto=len(W)):
    p = [n(x) for x in ph.split()]
    for i in range(after, upto):
        if NW[i:i + len(p)] == p: return i
    raise KeyError(ph)
def fend(ph, after=0): i = find(ph, after); return i + len(ph.split()) - 1

INI = find("A linha da vida. Queria que você imaginasse")                        # 1:14 (antes: teste de filmagem, "tchauzinho")
FIM = fend("aqui, eu não ia conseguir.", at(3690))                               # 61:40 (depois: a mesa do lanche, despedida)

# ---------------------------------------------------------------- cortes (início, fim, ~segundo na fonte, máx. de palavras)
CUTS = [("And até de pensar in pessoas,", "a gente tem várias pessoas aqui", 120, 60),
        ("Eu vou pedir para você interagir de", "Uhum. Exatamente. Pessoas que vivem dando desculpas.", 168, 40),
        ("Vamos falar também? Vivem em negação.", "Vivem em negação.", 375, 12),
        ("Imagina que tem uma linha que divide o mundo,", "Tem que imaginar que essa linha é imaginária.", 89, 50),
        ("Onde que tem mais termostato?", "para quem mora em São José, 47 graus. Não é isso?", 1580, 90),
        ("Um outro exemplo disso é você conectar sua cabeça,", "Então, uma coisa independe da outra.", 2094, 260),
        ("Agora já foi mesmo janeiro,", "Não sei. Tem gente que está.", 482, 40),
        ("O que mais? Ajuda aí.", "Um churrasquinho, né?", 433, 12),
        ("Aí queima o filme dos vendedores.", "no mesmo balaio ali, todo mundo junto.", 629, 200),
        ("Deixa eu ficar aqui para não ficar na frente de ninguém.", "Deixa eu ficar aqui para não ficar na frente de ninguém.", 740, 15),
        ("O pessoal estava passando foto no WhatsApp", "mais ou menos assim São José dos Campos. 47 graus, quando está no inverno.", 780, 80),
        ("Ele mede a tempestade.", "Ele mede a tempestade.", 815, 6),
        ("Não sei se você lembra de algum professor assim.", "Não sei se você lembra de algum professor assim.", 895, 12),
        ("Ser casado com alguém assim não deve ser fácil,", "Já ganhei um pontinho hoje.", 945, 30),
        ("Então, beleza, a gente falou.", "Inferiorizam suas competências.", 976, 30),
        ("Assumem a responsabilidade.", "Assumem a responsabilidade.", 993, 6),
        ("Não sei se você já ouviu isso.", "mas se não ouviu, vai ouvir agora.", 1010, 20),
        ("Quem nasce numa família estruturada.", "E vai dando desculpa.", 1073, 320),
        ("Sim ou não está entendendo", "você, querido.", 1240, 30),
        ("Então fala para mim, prestam contas,", "Então fala para mim, prestam contas,", 1294, 10),
        ("Precisa ou não precisa, gente?", "Precisa ou não precisa, gente?", 1360, 8),
        ("Independente do ambiente. Porque dentro de um carro", "Mas dentro desse carro. É independente do lugar onde ele está.", 1725, 240),
        ("Não sei quem eu gosto dos negócios de internet.", "Não sei quem eu gosto dos negócios de internet.", 1850, 14),
        ("Bom, continuando aqui.", "Bom, continuando aqui.", 1939, 6),
        ("Estão entendendo? Sim? Beleza?", "Estão entendendo? Sim? Beleza?", 1975, 8),
        ("Eu vou desligar as luzes aqui agora.", "Ô dó! Gente, eu quando vejo esse vídeo,", 2272, 520),   # vídeo de terceiros → cards
        ("Tem uma imagem aqui. Essa imagem,", "Estão vendo legalzinho a imagem aí?", 2654, 30),
        ("fala pra mim, duas escolhas. Você sempre vai falar pra mim,", "Isso, duas escolhas.", 2728, 80),
        ("Vocês estão entendendo? Sim? Estamos entendendo? Beleza, então é isso aí.", "Vocês estão entendendo? Sim? Estamos entendendo? Beleza, então é isso aí.", 2833, 14),
        ("Se eu voltar aqui. Porque", "Se eu voltar aqui. Porque", 2848, 6),
        ("Deixa eu botar aqui aí. A boiada já tá indo aqui já. A boiada tá indo aqui.", "Deixa eu botar aqui aí. A boiada já tá indo aqui já. A boiada tá indo aqui.", 2855, 20),
        ("Estão entendendo sim ou não? Sumiu tudo ali, ajuda aí, Manu.", "Estão entendendo sim ou não? Sumiu tudo ali, ajuda aí, Manu.", 2910, 14),
        ("deixa eu passar aqui o vídeo que já foi,", "Mas também fala dos filmes. Eu gosto muito de filme. E no filme eu presto atenção. Eu gosto principalmente de filmes de herói da Marvel, da DC. E aí nos filmes eu presto atenção nos efeitos especiais, no cenário, nas paisagens. É tudo muito legal. Eu acho tudo muito legal.", 3083, 120),
        ("Mas eu tenho que pôr uma música específica,", "me incentiva. É muito forte.", 3153, 1500),          # as 3 músicas (Content ID) + plateia em pé
        ("Mas às vezes você não consegue fazer isso sozinho,", "Agradecer a ajuda.", 3633, 170)]    # anúncio de coaching/mastermind
cut = set()
for a, b, t, mx in CUTS:
    i = find(a, at(t - 15)); j = fend(b, i); assert j - i < mx and abs(W[i]["start"] - t) < 40, (a, b, j - i, W[i]["start"]); cut |= set(range(i, j + 1))
    if os.environ.get("SHOWCUTS"): print(f"corte {W[i]['start']:7.1f} → {W[j]['end']:7.1f}  ({W[j]['end'] - W[i]['start']:5.1f} s)  …{' '.join(w['text'] for w in W[j - 4:j + 1])}")

# ---------------------------------------------------------------- hook H1 (pergunta → espelho → frase de efeito → denúncia → suspense)
HK = [("Qual é a mentira que você vem contando", "essa vida que você tem?", 1395),
      ("Quando a gente quer, a gente dá um jeito.", "Quando a gente quer, a gente dá um jeito.", 271),
      ("E quando a gente não quer, a gente dá desculpas.", "E quando a gente não quer, a gente dá desculpas.", 278),
      ("A desculpa não vai lavar a louça.", "A desculpa não vai lavar a louça.", 329),
      ("Lá fora está pegando fogo.", "Lá fora está pegando fogo.", 1641),
      ("Mas aqui dentro, aqui dentro está 18 graus.", "Mas aqui dentro, aqui dentro está 18 graus.", 1655),
      ("Acompanhar a boiada é fácil.", "e pague suas contas e morra.", 2921),
      ("Eu penso o que vão falar de mim.", "Quando eu estiver no meu velório.", 2956),
      ("O lado bom é que, se eu sou o responsável", "por ter deixado a minha vida assim,", 1231)]   # corta antes de "só depende de mim"
HOOK = []
for a, b, t in HK: i = find(a, at(t - 10)); HOOK.append((i, fend(b, i)))

# ---------------------------------------------------------------- capítulos (o 7 é um card antes da história do cruzeiro)
CH = [("Quem vive *abaixo da linha*", "Primeira característica de quem vive abaixo da linha da vida são", 162),
      ("O *termômetro*", "Agora imagina. Uma coisa que parece que dá", 728),
      ("Quem vive *acima da linha*", "Vamos falar agora de quem vive acima aqui,", 953),
      ("Prestar *contas*", "Tem uma segunda característica de quem vive acima", 1280),
      ("O *termostato*", "Vamos continuar aqui. Eu queria que vocês se imaginassem.", 1548),
      ("*Mindset*: o modelo mental", "Tem um outro termo. A gente falou de autorresponsabilidade.", 1945),
      ("A história *do cruzeiro*", None, 0),
      ("Duas *escolhas*", "Tem uma pessoa aqui e tem dois caminhos.", 2662),
      ("Não siga *a boiada*", "a boiada, o que é a boiada?", 2850),
      ("Como sair *daqui*", "Agora como, Manuel, que você sai", 3038)]
SUB = {"linha": ("Imagina que existe uma linha no mundo.", 80), "cta1": ("e você vai identificar onde você está aí,", 149),
       "desculpas": ("pessoas que vivem dando desculpas.", 166), "culpa": ("Eu estou com a vida do jeito que eu estou,", 198),
       "jeito": ("Quando a gente quer, a gente dá um jeito.", 271), "louca": ("A desculpa não vai lavar a louça.", 329),
       "meta": ("Tá bom, sua desculpa não vai resolver nada,", 357),
       "negacao": ("Que vivem em negação.", 375), "mente": ("É uma pessoa que mente para si mesmo.", 388),
       "carro": ("pode ser outras situações, por exemplo,", 520), "orcamento": ("Ninguém está falando que o carro é ruim,", 592),
       "inferior": ("elas inferiorizam suas competências.", 612), "complexo": ("É o tal do complexo de inferioridade.", 722),
       "termo": ("o termômetro mede como que está o ambiente.", 830), "informa": ("É isso que o termômetro faz. Ele informa.", 858),
       "lider": ("Imagine-se sendo liderado e liderada por alguém assim.", 862),
       "resp": ("E a primeira característica de quem vive acima da linha da vida é eles", 990),
       "auto": ("Eu assumo a responsabilidade. Eu não preciso que você me responsabilize.", 1021),
       "rico": ("Primeiro paradigma é assim:", 1055), "ladobom": ("Só depende de mim para essa minha vida melhorar também.", 1236),
       "facil": ("O fácil. É ficar abaixo da linha da vida.", 1266),
       "contas": ("pessoas que prestam contas, por que eu preciso prestar conta?", 1297), "idonea": ("Achar uma pessoa idônea,", 1325),
       "sentar": ("Tem alguém com quem você possa sentar e falar:", 1447), "marreta": ("Se eu tiver que meter uma marreta no computador,", 1544),
       "orelha": ("A gente precisa de puxadas de orelha de vez em quando", 1358),
       "mentira": ("Qual é a mentira que você vem contando para justificar", 1395),
       "termostato": ("Aquilo ali é um controle remoto de um ar-condicionado.", 1562),
       "graus": ("Ou um ar condicionado.", 1619), "fogo": ("18 graus aqui dentro. Lá fora está pegando fogo.", 1640),
       "familia": ("Vamos aplicar isso. Lá fora", 1660), "regula": ("O termostato, ele regula a temperatura", 1712),
       "interno": ("que esse ambiente dentro desse carro tem que ser o seu ambiente", 1810),
       "batman": ("E na outra sala de aula o professor é o Batman.", 1885),
       "mindset": ("O que é mindset? Tradução aí", 1953), "acoes": ("reconfigurar esse meu modelo mental, eu posso alterar", 2018),
       "ligacoes": ("vocês estão entendendo eu posso alterar o meu modelo mental por que só 20", 2030),
       "dentro": ("Não tive que mudar de emprego,", 2062),
       "trabalho": ("É muito mais fácil viver aqui embaixo.", 2196), "novela": ("Prefere perder isso para ficar dentro da cabine,", 2567),
       "padaria": ("Não deixe esse cara me influenciar, não.", 2266),
       "mundo": ("E de acordo com o exemplo aqui da história, está tudo incluso.", 2500),
       "24h": ("Todo dia tem 24 horas para todo mundo,", 2517), "porta": ("Eu quero chutar essa porta dessa cabine", 2627),
       "escolhas": ("A boa exige um esforço.", 2756), "pratos": ("O prato cai e quebra.", 2797),
       "boiada": ("Acompanhar a boiada é fácil.", 2921), "velorio": ("Eu penso o que vão falar de mim.", 2956),
       "legado": ("o que eu quero viver de bom na minha vida, eu quero.", 3010),
       "boi": ("Mas você também não precisa ser mais um boi", 3030),
       "musica": ("Uma das formas é a seguinte,", 3080), "ciclo": ("Você reconfigura aqui alguma coisa", 3620),
       "junto": ("Quem quer chegar logo e rápido,", 3687)}
ANC = {k: find(p, at(t - 20)) for k, (p, t) in SUB.items()}
CHI = {}
for k, (_, p, t) in enumerate(CH):
    if p: CHI[f"c{k+1}"] = find(p, at(t - 20))
marks = sorted([(i, c) for c, i in CHI.items()] + [(i + (i in CHI.values()), k) for k, i in ANC.items()])
blk = {}; cur = "pre"; mi = 0
for i in range(INI, FIM + 1):
    while mi < len(marks) and marks[mi][0] <= i: cur = marks[mi][1]; mi += 1
    blk[i] = cur
CRZ = fend("Ô dó! Gente, eu quando vejo esse vídeo,", at(2440)) + 1   # a fala volta em "eu começo a lembrar de mim"
spans = [[1, a, b, "hook", "stage"] for a, b in HOOK] + [["card", 4.6, "intro"]]
i = INI
while i <= FIM:
    if i in cut: i += 1; continue
    if i == CRZ:   # capítulo 7 + história recontada em cards desenhados (sem o áudio do vídeo de terceiros)
        spans += [["card", 3.4, "c7"], ["card", 6.2, "cz1"], ["card", 6.8, "cz2"], ["card", 6.4, "cz3"], ["card", 6.8, "cz4"], ["card", 5.0, "cz5"]]
    j = i
    while j + 1 <= FIM and j + 1 not in cut and blk[j + 1] == blk[i] and j + 1 != CRZ: j += 1
    spans.append([1, i, j, blk[i], "stage"]); i = j + 1
spans.append(["card", 23.5, "fim"])

# ---------------------------------------------------------------- roteiro gráfico
ev = [dict(k="intro", t0="b:intro", t1="B:intro", kicker="Manoel Gonçalves · Desenvolve Mais", title="A linha *da vida*", sub="Termômetro ou termostato: de que lado você vive?")]
for k, (t, p, _) in enumerate(CH, 1):
    ev.append(dict(k="chapter", t0=f"b:c{k}" + ("+0.0" if not p else "+0.3"), t1=(f"B:c{k}" if not p else f"b:c{k}+3.4"), n=k, title=t))
E = lambda **kw: ev.append(kw)
B = lambda b, **kw: E(t0=f"b:{b}-0.1", t1=f"B:{b}+0.2", **kw)
E(k="lower3", t0="b:pre+3.0", t1="b:pre+9", name="Manoel Gonçalves", role="Desenvolve Mais · palestra", x=1430, y=860)
B("linha", k="c_versus", left=["abaixo da linha", "quem vive|embaixo", "f:abaixo@linha"], right=["acima da linha", "quem vive|em cima", "f:acima@linha"])
B("cta1", k="c_title", kicker="comenta aqui embaixo", lines=["Qual é a mentira que", "*você vem contando?*"], size=80)
B("desculpas", k="c_title", kicker="abaixo da linha · 1", lines=["Vivem dando", "*desculpas.*"], size=110)
B("culpa", k="c_list", title="a culpa é de quem?", numbered=False, items=[["f:família@culpa", "da família"], ["f:casamento@culpa", "do casamento"], ["f:empresa@culpa", "da empresa"], ["f:escola@culpa", "da escola"], ["f:vida@culpa", "da vida"]])
B("jeito", k="f_word", lines=["Quando quer, dá um jeito.", "*Quando não quer, dá desculpa.*"], size=104)
B("louca", k="f_word", lines=["A desculpa", "*não lava a louça.*"], size=150)
B("meta", k="c_title", kicker="não bateu a meta", lines=["A desculpa não", "*aumenta o seu salário.*"], size=84)
B("negacao", k="c_title", kicker="abaixo da linha · 2", lines=["Vivem em", "*negação.*"], size=120)
B("mente", k="f_word", lines=["Mente", "*para si mesmo.*"], size=150)
B("carro", k="c_counter", rows=[["f:ganha@carro", "R$ 1.500", "ganha por mês"], ["f:Gasta@carro", "R$ 1.900", "gasta por mês"], ["f:599@carro", "+ R$ 599", "“só” a parcela do carro"]])
B("orcamento", k="f_word", lines=["O carro é bom.", "*O seu orçamento, não.*"], size=120)
B("inferior", k="c_title", kicker="abaixo da linha · 3", lines=["Inferiorizam suas", "*competências.*"], size=96)
B("complexo", k="c_title", kicker="“se ele não conseguiu…”", lines=["Complexo", "*de inferioridade.*"], size=100)
B("termo", k="c_flow", title="o termômetro", steps=[["b:termo", "mede o ambiente"], ["f:calor.@termo", "“está calor”"], ["f:ruim.@termo", "“está ruim”"], ["f:crise,@termo", "“estamos em crise”"]])
B("informa", k="f_word", lines=["O termômetro", "*só informa.*"], size=140)
B("lider", k="c_list", title="liderado por quem vive abaixo", numbered=False, items=[["f:professor@lider", "o professor chato"], ["f:Chefe@lider", "o chefe que segura"], ["f:âncora,@lider", "âncora, muro"], ["f:líderes@lider", "e se for você?"]])
B("resp", k="c_title", kicker="acima da linha · 1", lines=["Assumem a", "*responsabilidade.*"], size=100)
B("auto", k="c_statement", lines=[["Se a minha vida está ruim,", "f:Se@auto"], ["*eu deixei ficar ruim.*", "f:deixei@auto"], ["Se está boa,", "f:boa@auto+2.5"], ["*eu trabalhei para isso.*", "f:trabalhei@auto"]], size=64)
B("rico", k="c_versus", left=["nasceu rico", "pode|morrer pobre", "f:rico.@rico"], right=["nasceu pobre", "pode|terminar rico", "f:pobre@rico"])
B("ladobom", k="f_word", lines=["Só depende de mim", "*a minha vida melhorar.*"], size=110)
B("facil", k="c_title", kicker="não é fácil", lines=["Fácil é ficar", "*abaixo da linha.*"], size=96)
B("contas", k="c_title", kicker="acima da linha · 2", lines=["Prestam", "*contas.*"], size=130)
B("idonea", k="c_list", title="prestar contas para alguém", numbered=False, items=[["f:idônea@idonea", "idôneo"], ["f:responsável@idonea", "responsável"], ["f:séria@idonea", "sério"], ["f:exemplos@idonea", "com bons exemplos"]])
B("sentar", k="c_title", kicker="prestar contas", lines=["Tem alguém com quem", "*você possa sentar e conversar?*"], size=78)
B("marreta", k="c_title", kicker="se for preciso", lines=["A gente mete uma marreta", "*no computador.*"], size=84)
B("orelha", k="f_word", lines=["Todo mundo precisa de", "*uma puxada de orelha.*"], size=104)
B("mentira", k="c_title", kicker="comenta aqui embaixo", lines=["Qual é a mentira que", "*você vem contando?*"], size=80)
B("termostato", k="c_versus", left=["termômetro", "mede|e informa", "b:termostato"], right=["termostato", "regula|a temperatura", "f:termostato.@termostato"])
B("graus", k="c_counter", rows=[["f:47@graus", "47°", "lá fora"], ["f:18@graus", "18°", "aqui dentro"]])
B("fogo", k="f_word", lines=["Lá fora está pegando fogo.", "*Aqui dentro, 18 graus.*"], size=104)
B("familia", k="c_statement", lines=[["Lá fora: crise.", "b:familia"], ["Famílias quebrando.", "f:famílias@familia"], ["*Aqui dentro: 18 graus.*", "f:dentro,@familia"]], size=70)
B("regula", k="f_word", lines=["O termostato controla", "*o ambiente onde ele está.*"], size=100)
B("interno", k="c_title", kicker="onde você estiver", lines=["O termostato", "*é você.*"], size=120)
B("batman", k="c_title", kicker="o professor Batman", lines=["Não precisa gritar.", "*Ele controla o ambiente.*"], size=84)
B("mindset", k="c_title", kicker="mindset", lines=["Modelo", "*mental.*"], size=140)
B("acoes", k="c_flow", title="reconfigurar", steps=[["b:acoes", "modelo mental"], ["f:ações@acoes", "ações"], ["f:resultados@acoes", "resultados"]])
B("ligacoes", k="c_counter", rows=[["f:20@ligacoes", "20", "ligações = 1 venda"], ["f:60@ligacoes", "60", "ligações"], ["f:três.@ligacoes", "3×", "os ganhos"]])
B("dentro", k="f_word", lines=["Mesmo emprego, mesmo chefe.", "*Mudei aqui dentro.*"], size=104)
B("trabalho", k="c_title", kicker="não é fácil", lines=["Viver acima da linha", "*dá trabalho.*"], size=96)
B("novela", k="c_title", kicker="dentro da cabine", lines=["Perde a festa da família", "*para não perder a novela.*"], size=80)
B("padaria", k="c_title", kicker="na fila da padaria", lines=["Não deixe esse cara", "*te puxar para baixo.*"], size=84)
B("mundo", k="c_title", kicker="o navio é o mundo", lines=["Está tudo incluso.", "*Por que ficar na cabine?*"], size=84)
B("24h", k="c_counter", rows=[["f:24@24h", "24h", "por dia, para todo mundo"]])
B("porta", k="f_word", lines=["Eu quero chutar", "*a porta dessa cabine.*"], size=120)
B("escolhas", k="c_versus", left=["a escolha boa", "exige|esforço", "b:escolhas"], right=["a escolha ruim", "é|automática", "f:automática.@escolhas"])
B("pratos", k="f_word", lines=["Parou de girar,", "*o prato cai.*"], size=150)
B("boiada", k="c_list", title="acompanhar a boiada", numbered=False, items=[["f:Cresça,@boiada", "cresça"], ["f:faculdade,@boiada", "qualquer faculdade"], ["f:emprego,@boiada", "qualquer emprego"], ["f:aposentadoria@boiada", "qualquer aposentadoria"], ["f:morra.@boiada", "pague as contas e morra"]])
B("velorio", k="f_word", lines=["O que vão falar de mim", "*no meu velório?*"], size=110)
B("legado", k="c_title", kicker="deixar legado", lines=["O que eu vivo de bom,", "*eu quero passar adiante.*"], size=80)
B("boi", k="f_word", lines=["Você não precisa ser", "*mais um boi na boiada.*"], size=110)
B("musica", k="c_title", kicker="um caminho", lines=["Mexa no seu", "*termostato interno.*"], size=96)
B("ciclo", k="c_flow", title="o caminho", steps=[["b:ciclo", "modelo mental"], ["f:ações.@ciclo", "ações diferentes"], ["f:resultados@ciclo", "resultados diferentes"]])
B("junto", k="f_word", lines=["Quem quer chegar longe", "*vai junto.*"], size=130)
E(k="f_story", t0="b:cz1", t1="B:cz1", img=f"{CZ}/c1.png", kicker="uma história", lines=["Um homem juntou cada centavo", "para um *cruzeiro pelo Mediterrâneo.*"], size=60)
E(k="f_story", t0="b:cz2", t1="B:cz2", img=f"{CZ}/c2.png", kicker="para economizar", lines=["Levou latas de feijão", "e bolachas.", "*Comia isso todo dia, na cabine.*"], size=60)
E(k="f_story", t0="b:cz3", t1="B:cz3", img=f"{CZ}/c3.png", kicker="enquanto isso", lines=["Lá fora: shows, jantares,", "festa no convés.", "*Ele só olhava da porta.*"], size=60)
E(k="f_story", t0="b:cz4", t1="B:cz4", img=f"{CZ}/c4.png", kicker="no último dia", lines=["Descobriu que a comida,", "as festas, tudo…", "*já estava incluído na passagem.*"], size=60)
E(k="f_word", t0="b:cz5", t1="B:cz5", lines=["Ele viveu abaixo", "*dos seus privilégios.*"], size=120)
E(k="endcard", t0="b:fim", t1="B:fim", kicker="a linha da vida", lines=["Pare de ser", "termômetro.", "*Vire termostato.*"], sub="Comenta: qual é a mentira que você vem contando? E inscreva-se no canal.")

plan = dict(id="dmais1222", proj=PROJ, src=f"{PROJ}/fonte/fonte.mp4", theme="dmais",
            audio_only=False, segs={"1": 0.0}, layout="stage",
            max_dur={"c_": 12.0, "c_flow": 18.0, "c_list": 20.0, "c_versus": 14.0, "c_counter": 15.0, "c_statement": 14.0, "f_": 6.0, "f_story": 8.0},
            fps=600 / 23, speed=1.15, gap=999.0, fade_in=1.0, fade_out=2.5, part_crf=21, tfile={"1": "fonte_fix.json"}, tag="Desenvolve Mais · a linha da vida",
            cold_title="Qual é a mentira que você vem contando?",
            src_w=1920, src_h=1080, stage_ymax=1.0, hook_maxword=0.7, hook_gap=0.45, stage_zooms=[1.0, 1.14, 1.04, 1.22],
            src_vf="hqdn3d=2.5:2:6:6,scale=1920:1080:flags=lanczos,cas=0.6,eq=contrast=1.05:saturation=1.06:gamma=0.98",
            grain=0, light_leak=True, pull_open=1.25,
            voice_pre="highpass=f=80,afftdn=nf=-30:nr=8",
            fix={"Manuel,": "Manoel,", "Hanzinza,": "ranzinza,", "Ranzinza": "ranzinza", "remote": "remoto", "Matadoro.": "matadouro.",
                 "tempestade.": "", "tenguem": "tenha alguém", "J": "Jordão"},
            punch=[], spans=spans, events=ev, music={"cards_only": True, "prog": "Am F C G", "bpm": 72})
json.dump(plan, open(f"{HERE}/plano.json", "w"), ensure_ascii=False, indent=1)
print(len(spans), "trechos", len(ev), "eventos", len(cut), "palavras cortadas", "INI", INI, W[INI]["start"], "FIM", FIM, W[FIM]["end"])
