"""Plano do vídeo longo "O Milionário de Nazaré" (culto 20/10/2024, Seu Missias) — padrão pregação no palco.
Ficha editorial aprovada: FICHA_EDITORIAL.md (hook B, embalagem B, cortes técnicos + A/B/C).
Uso: python3 build.py  → plano.json (nesta pasta)."""
import json, re, os
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = "/home/user/editar_videos/brutos/culto_2010"
W = json.load(open(f"{PROJ}/edit/transcripts/culto.json"))['words']
def n(s): return re.sub(r'[^\wà-ú]', '', s.lower())
NW = [n(w['text']) for w in W]
INI, FIM = 3360, 11822         # "A gente veio falar sobre finanças" até "…No nome de Jesus. Amém."
def find(ph, after=INI):
    p = [n(x) for x in ph.split()]
    for i in range(after, FIM + 1):
        if NW[i:i + len(p)] == p: return i
    raise KeyError(ph)
def fend(ph, after=INI): i = find(ph, after); return i + len(ph.split()) - 1


# ---------------------------------------------------------------- cortes (aprovados em 04/12/2026)
CUTS = [("Por isso que eu vim mais bonito hoje,", "agora vamos falar sério."),                   # estola / blazer
        ("Aliás, eu quero aproveitar aqui e fazer", "coisas erradas que você faz. Aleluia."),      # agradecimento ao pastor Cláudio
        ("Alguém aí lê para mim", "Segura aí."),                                                   # pedido de leitura
        ("Os irmãos me permitam tirar", "agora vai diminuir."),                                   # tirar a estola
        ("A gente teve aí agora, vai ter", "É todo mundo que vai? Não é,"),                         # C: eleição
        ("Que diabo é esses reis magos,", "esquisito ou não, esotérico ou não,"),                    # A: reis magos
        ("Esse costume a gente perder", "não tinha esse problema de pandemia,"),                   # pandemia / almoço
        ("Do mesmo jeito que se a gente não falar de política,", "Um peixe só não vai dar, não."), # B: política / caixa de som
        ("O Gui falou disso semana passada,", "não ter sido ou não tratado,"),                     # vizinho, cachorro, gato
        ("Tá bom. Então, se é para voltar,", "a gente vai voltar.")]                               # slide
cut = set()
for a, b in CUTS:
    i = find(a); j = fend(b, i); cut |= set(range(i, j + 1))

# ---------------------------------------------------------------- hook C (montagem fiel de dois trechos)
h1 = find("Assim como quando a gente olha para alguém"); h2 = find("O que te leva a crer que esse José")
HOOK = [(h1, fend("e pobreza é outra.", h1)), (h2, fend("que não tinha onde cair morto.", h2))]

CH = [("O Milionário *de Nazaré*", "A gente veio falar sobre finanças"),
      ("Humilde *não é pobre*", "Um Jesus humilde, e aí a gente tem"),
      ("A herança *de Davi*", "Você já viu alguém falando assim, ó,"),
      ("O ouro *do Egito*", "Dentro desse assunto ainda de finanças,"),
      ("Ofertas *de coração*", "Está no 12? Vai no 35, então."),
      ("Nada mais *satisfaz?*", "Por exemplo, a gente canta."),
      ("A viagem *a Belém*", "Esse é o contexto no qual Jesus nasceu."),
      ("Por que *a manjedoura?*", "O que aconteceu durante essa"),
      ("O enxoval *de Jesus*", "Quem que chegou lá depois que Jesus"),
      ("Jesus, *o construtor*", "Vamos pular para Jesus que cresceu já."),
      ("Um ministério *com tesoureiro*", "Bom, passou a fase de profissional,"),
      ("Milagres *que custam caro*", "Vamos falar dos milagres aqui agora."),
      ("A moeda *na boca do peixe*", "Aí vem Mateus 17."),
      ("Jesus se importa *com a sua vergonha*", "Jesus se preocupa com a vergonha que você vai passar,"),
      ("A pesca *milagrosa*", "E o último assunto é a pesca milagrosa."),
      ("A personificação *da abundância*", "Conclusão. Desde o nascimento,")]
SUB = {"jesushumilde": "Eu aprendi a respeito de um Jesus humilde.", "humildade": "Não é que ele é humilde, porque humildade é uma coisa,",
       "aprendi2": "A família humilde, por quê?", "davi": "Será que acabou o dinheiro lá do rei Davi?", "mt1": "livro da genealogia de Jesus Cristo,",
       "mt116": "Jacó gerou a José, marido de quem?", "carpinteiro": "O que te leva a crer que esse José",
       "ex1235": "O que é que está acontecendo aí no que o Caio", "ex3521": "Então, toda a congregação dos filhos de Israel saiu",
       "dispostos": "Foi obrigado. Foi na marra,", "ex365": "pode parar de trazer, não cabe mais.", "tabernaculo": "o tabernáculo não ia ser feito só com boa vontade.",
       "bets": "entra naqueles betes da vida", "satisfaz": "Eu sentei ali e comecei a questionar Jesus.", "calma": "Calma, Manuel, calma.",
       "belem": "Quanto tempo que é de Nazaré para Belém?", "quempode": "Só quem que foi? Quem podia ir,", "lc27": "Foram parar no estábulo,",
       "detalhe": "Você pode ter o dinheiro que for,", "mt211": "levaram o quê? Incenso, mirra e ouro.", "enxoval": "Olha o enxoval que está chegando para Jesus.",
       "pobreza": "Por que a gente enfatiza a pobreza na nossa cultura brasileira?", "mc63": "O que José era profissionalmente? Carpinteiro.",
       "empreendedor": "Um carpinteiro que também me leva a crer", "pedreiro": "Fui pedir orçamento para o pedreiro,",
       "tesoureiro": "Esquece que era o Judas. Tinha um tesoureiro.", "jo210": "Está falando da transformação da água.",
       "vinho": "dos tachos de água, que tinha água para caramba,", "constrangedor": "As coisas acabam no meio. Isso é constrangedor.",
       "jo6": "Outro milagre lá em João 6.", "macfish": "Para 10 mil pessoas, nós estamos falando", "malhafina": "Ele caiu na malha fina.",
       "mt1727": "Vai lá, Pedro. Pesca lá um peixe.", "mt2221": "Vamos dar para Deus o que é de Deus,", "naofalar": "Se a gente não falar de dinheiro,",
       "mt419": "Caminhando junto ao mar da Galiléia, viu dois irmãos,", "lc55": "Respondeu-lhe Simão, mestre, havendo trabalhado",
       "pedroempresario": "A gente está falando aqui de um Pedro empresário.", "fachada": "Mas eu não sei o que tem por trás dessa fachada aí.",
       "lc58": "Vendo isso, Simão Pedro prostrou-se", "dinheiroproblema": "Vocês estão vendo que dinheiro não é problema para mim.",
       "frente": "tem muita coisa na frente, tem o Império Romano,", "processo": "É por isso que a igreja existe, irmão.",
       "escolher": "Por que a gente tem que escolher entre", "jo832": "Porque a gente vai conhecer a verdade.", "jo1633": "No mundo vocês vão ter aflições,",
       "oracao": "Vamos fechar os olhos e vamos orar."}
marks = sorted([(find(p), f"c{k+1}") for k, (_, p) in enumerate(CH)] + [(find(p), k) for k, p in SUB.items()])
blk = {}; cur = "c1"; mi = 0
for i in range(INI, FIM + 1):
    while mi < len(marks) and marks[mi][0] <= i: cur = marks[mi][1]; mi += 1
    blk[i] = cur
spans = [[1, a, b, "hook", "stage"] for a, b in HOOK] + [["card", 4.2, "intro"]]
i = INI
while i <= FIM:
    if i in cut: i += 1; continue
    j = i
    while j + 1 <= FIM and j + 1 not in cut and blk[j + 1] == blk[i]: j += 1
    spans.append([1, i, j, blk[i], "stage"]); i = j + 1
spans.append(["card", 18.0, "fim"])

ev = [dict(k="intro", t0="b:intro", t1="B:intro", kicker="Manoel Gonçalves · pregação", title="O Milionário *de Nazaré*", sub="Jesus e o dinheiro na Bíblia")]
for k, (t, _) in enumerate(CH, 1): ev.append(dict(k="chapter", t0=f"b:c{k}" + ("+0.6" if k == 1 else "+0.3"), t1=f"b:c{k}+3.4", n=k, title=t))
E = lambda **kw: ev.append(kw)
B = lambda b, **kw: E(t0=f"b:{b}-0.1", t1=f"B:{b}+0.2", **kw)
E(k="lower3", t0="b:c1+4.0", t1="b:c1+10", name="Manoel Gonçalves", role="pregação · culto de domingo", x=1430, y=860)
E(k="c_title", t0="B:c1-8", t1="B:c1-0.2", kicker="comenta aqui embaixo", lines=["Na sua igreja, falar de dinheiro", "*era tabu?*"], size=76)
# versículos: Almeida Revista e Atualizada (ARA)
B("jesushumilde", k="c_title", kicker="o que eu aprendi", lines=["Um Jesus humilde.", "*Ou um Jesus pobre?*"])
B("humildade", k="f_word", lines=["Humildade é uma coisa.", "*Pobreza é outra.*"], size=120)
B("aprendi2", k="c_list", title="“origem humilde”", numbered=False, items=[["f:carpinteiro@aprendi2", "o pai era carpinteiro"], ["f:manjedoura@aprendi2", "nasceu numa manjedoura"], ["f:coitadinho@aprendi2", "*“coitadinho”*"]])
B("davi", k="c_title", kicker="e os tataranetos do rei Davi?", lines=["Será que acabou", "*o dinheiro de Salomão?*"])
B("mt1", k="c_verse", ref="Mateus 1:1", text="Livro da genealogia de Jesus Cristo, filho de Davi, filho de Abraão.")
B("mt116", k="c_verse", ref="Mateus 1:16", text="E Jacó gerou a José, marido de Maria, da qual nasceu Jesus, que se chama o Cristo.")
B("carpinteiro", k="c_versus", left=["pobre carpinteiro?", "a Bíblia|não diz", "b:carpinteiro"], right=["empresário da madeira?", "a Bíblia|também não diz", "f:empresário@carpinteiro"])
B("ex1235", k="c_verse", ref="Êxodo 12:35-36", text="Fizeram, pois, os filhos de Israel conforme a palavra de Moisés e pediram aos egípcios objetos de prata, e objetos de ouro, e roupas. E o Senhor fez que o seu povo encontrasse favor da parte dos egípcios, de maneira que estes lhes davam o que pediam.")
B("ex3521", k="c_verse", ref="Êxodo 35:21", text="Veio todo homem cujo coração o moveu e cujo espírito o impeliu e trouxe a oferta ao Senhor para a obra da tenda da congregação, e para todo o seu serviço, e para as vestes sagradas.")
B("dispostos", k="c_title", kicker="Êxodo 35:22", lines=["Ninguém foi obrigado:", "*dispostos de coração.*"])
B("ex365", k="c_verse", ref="Êxodo 36:5", text="O povo traz muito mais do que é necessário para o serviço da obra que o Senhor ordenou se fizesse.")
B("tabernaculo", k="f_word", lines=["O tabernáculo não foi feito", "*só com boa vontade.*"], size=100)
B("bets", k="c_title", kicker="cuidado com as bets", lines=["Dinheiro fácil", "*vicia.*"])
B("satisfaz", k="c_title", kicker="“nada mais satisfaz minha alma”", lines=["Será que", "*é só Jesus mesmo?*"])
B("calma", k="f_word", lines=["“Calma, Manoel.", "*Eu sei que você está num processo.”*"], size=86)
B("belem", k="c_title", kicker="de Nazaré a Belém", lines=["Mais de 100 km", "*com a esposa grávida.*"])
B("quempode", k="f_word", lines=["Só viajou", "*quem podia pagar.*"], size=130)
B("lc27", k="c_verse", ref="Lucas 2:7", text="E ela deu à luz o seu filho primogênito, enfaixou-o e o deitou numa manjedoura, porque não havia lugar para eles na hospedaria.")
B("detalhe", k="f_word", lines=["Todos os hotéis lotados.", "*Deus cuidou de cada detalhe.*"], size=96)
B("mt211", k="c_verse", ref="Mateus 2:11", text="Entrando na casa, viram o menino com Maria, sua mãe. Prostrando-se, o adoraram; e, abrindo os seus tesouros, entregaram-lhe suas ofertas: ouro, incenso e mirra.")
B("enxoval", k="c_list", title="o enxoval de Jesus", numbered=False, items=[["f:ouro@enxoval", "ouro"], ["f:incenso@enxoval", "incenso"], ["f:mirra@enxoval", "*mirra*"]])
B("pobreza", k="f_word", lines=["Por que a gente", "*enfatiza a pobreza?*"], size=120)
B("mc63", k="c_verse", ref="Marcos 6:3", text="Não é este o carpinteiro, filho de Maria?")
B("empreendedor", k="c_title", kicker="José", lines=["Não um carpinteiro empregado:", "*um empreendedor.*"], size=76)
B("pedreiro", k="f_word", lines=["“Achei que o pedreiro era pobre…", "*o pobre era eu.”*"], size=96)
B("tesoureiro", k="c_title", kicker="os discípulos", lines=["Um ministério “pobrezinho”…", "*com tesoureiro?*"])
B("jo210", k="c_verse", ref="João 2:10", text="Todos costumam pôr primeiro o bom vinho e, quando já beberam fartamente, servem o inferior; tu, porém, guardaste o bom vinho até agora.")
B("vinho", k="c_title", kicker="João 2", lines=["As talhas cheias", "*do melhor vinho.*"])
B("constrangedor", k="f_word", lines=["Jesus evitou", "*a vergonha da família.*"], size=120)
B("jo6", k="c_title", kicker="João 6:1-14", lines=["5 mil homens alimentados", "*com cinco pães e dois peixes.*"], size=76)
B("macfish", k="c_statement", lines=[["10 mil pessoas × R$ 10", "b:macfish"], ["*= R$ 100 mil numa refeição.*", "f:reais@macfish"]])
B("malhafina", k="f_word", lines=["Jesus", "*caiu na malha fina.*"], size=130)
B("mt1727", k="c_verse", ref="Mateus 17:27", text="Vai ao mar, lança o anzol, e o primeiro peixe que fisgar, tira-o; e, abrindo-lhe a boca, acharás um estáter. Toma-o e entrega-lhes por mim e por ti.")
B("mt2221", k="f_verse", ref="Mateus 22:21", text="Dai, pois, a César o que é de César e a Deus o que é de Deus.", size=90)
B("naofalar", k="f_word", lines=["Se a igreja não falar de dinheiro,", "*alguém vai falar com você.*"], size=86)
E(k="c_title", t0="b:c14-0.1", t1="B:c14+0.2", kicker="Jesus se importa", lines=["com a vergonha", "*que você passa.*"])
B("mt419", k="c_verse", ref="Mateus 4:19", text="E disse-lhes: Vinde após mim, e eu vos farei pescadores de homens.")
B("lc55", k="f_verse", ref="Lucas 5:5", text="Mestre, havendo trabalhado toda a noite, nada apanhamos, mas sob a tua palavra lançarei as redes.", size=80)
B("pedroempresario", k="c_title", kicker="Lucas 5", lines=["Pedro, o empresário", "*e os impostos a pagar.*"])
B("fachada", k="c_list", title="por trás da fachada", numbered=False, items=[["f:saúde@fachada", "saúde ou enfermidade?"], ["f:dinheiro@fachada", "dinheiro ou dívida?"], ["f:família@fachada", "a família está bem?"], ["f:Espírito@fachada", "*quem vê além é o Espírito Santo*"]])
B("lc58", k="c_verse", ref="Lucas 5:8", text="Vendo isto, Simão Pedro prostrou-se aos pés de Jesus, dizendo: Senhor, retira-te de mim, porque sou pecador.")
B("dinheiroproblema", k="f_word", lines=["“Dinheiro não é problema para mim.", "*Agora vem comigo.”*"], size=86)
B("frente", k="c_list", title="o que está na frente", numbered=False, items=[["f:conta@frente", "conta para pagar"], ["f:doente@frente", "filho doente"], ["f:comida@frente", "comida em casa"], ["f:falindo@frente", "*a empresa falindo*"]])
B("processo", k="c_statement", lines=[["É por isso que a igreja existe:", "b:processo"], ["*para você entrar num processo.*", "f:processo@processo"]])
E(k="f_word", t0="f:personificação@c16-0.2", t1="f:personificação@c16+6", lines=["Jesus é", "*a personificação da abundância.*"], size=100)
B("escolher", k="c_title", kicker="a pergunta", lines=["Coisas ou pessoas?", "*Por que não os dois?*"])
B("jo832", k="f_verse", ref="João 8:32", text="E conhecereis a verdade, e a verdade vos libertará.", size=100)
B("jo1633", k="f_verse", ref="João 16:33", text="No mundo, passais por aflições; mas tende bom ânimo; eu venci o mundo.", size=90)
E(k="c_title", t0="f:limitações@oracao-0.2", t1="B:oracao+0.2", kicker="oração", lines=["As limitações", "*somos nós que criamos.*"])
E(k="endcard", t0="b:fim", t1="B:fim", kicker="pregação", lines=["O Milionário", "*de Nazaré.*"], sub="Comenta: na sua igreja, falar de dinheiro era tabu? E inscreva-se no canal.")
plan = dict(id="culto2010", proj=PROJ, src=f"{PROJ}/dl/culto.mp4",
            audio_only=False, segs={"1": 0.0}, layout="stage", max_dur={"c_": 13.0, "c_flow": 26.0, "c_list": 22.0, "c_versus": 16.0, "c_verse": 16.0, "f_": 6.5, "f_verse": 9.0},
            fps=600 / 23, speed=1.15, gap=999.0, fade_in=1.0, fade_out=2.5, part_crf=21, tfile={"1": "culto.json"}, tag="Pregação · Jesus e o dinheiro", cold_title="Abertura",
            fix={"Manuel,": "Manoel,", "Manuel?": "Manoel?", "Manuel.": "Manoel.", "Manuel": "Manoel", "Manu,": "Manoel,", "betes": "bets", "senso.": "censo.", "senso": "censo",
                 "Galiléia,": "Galileia,", "tesourei.": "tesoureiro.", "Macfish,": "McFish,", "Macfish": "McFish", "Vivale,": "Vivale,", "Pérez": "Perez", "arômatos": "aromas",
                 "esterna": "Esther", "Vinte": "Vinde", "Transmitu": "Transmitiu", "construitor.": "construtor."},
            punch=[], spans=spans, events=ev, music={"off": True})
json.dump(plan, open(f"{HERE}/plano.json", 'w'), ensure_ascii=False, indent=1)
print(len(spans), 'trechos', len(ev), 'eventos', len(cut), 'palavras cortadas')
