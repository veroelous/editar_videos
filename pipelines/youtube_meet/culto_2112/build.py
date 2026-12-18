"""Plano do vídeo longo "A videira e o fruto" (culto 21/12/2025, Seu Missias) — padrão pregação no palco.
Ficha editorial aprovada: FICHA_EDITORIAL.md (hook B, embalagem B, cortes técnicos + A/B/C).
Uso: python3 build.py  → plano.json (nesta pasta)."""
import json, re, os
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = "/home/user/editar_videos/brutos/culto_2112"
W = json.load(open(f"{PROJ}/edit/transcripts/culto.json"))['words']
def n(s): return re.sub(r'[^\wà-ú]', '', s.lower())
NW = [n(w['text']) for w in W]
INI, FIM = 1195, 9299          # "Habitar na presença." até "…Em nome de Jesus. Amém."
def find(ph, after=INI):
    p = [n(x) for x in ph.split()]
    for i in range(after, FIM + 1):
        if NW[i:i + len(p)] == p: return i
    raise KeyError(ph)
def fend(ph, after=INI): i = find(ph, after); return i + len(ph.split()) - 1

# ---------------------------------------------------------------- cortes (aprovados em 02/12/2026)
CUTS = [("Não, não é que ele", "letrinhas tão pequenas."),                                   # slide
        ("Se vocês puderem terminar com", "controlar a discoteca aí, eu agradeço."),          # luz piscando
        ("Agora ficou jóia.", "o que é o fruto."),                                            # ajuste da luz
        ("É um próximo slide aí.", "Parabéns."),                                              # slide
        ("Depois você pega pra mim", "Eu vou precisar, tá? Beleza."),                         # Bíblia na mochila
        ("Pode voltar para o slide original", "que a gente estava."),                         # slide
        ("Quatro, cinco, seis,", "Trinta e cinco e vígulas sete."),                           # A: contagem longa
        ("Agora inventaram uns pedágios", "E o pedaço também."),                              # B: pedágio
        ("Pilar número 5. O fruto que", "Que bom que vocês estão assim."),                    # pilar 5 antes do 4
        ("Eu quero ver você exalando", "Então a sua luta. Não é contra ninguém que está lá."),# C: eleição
        ("Ore pelo Brasil e cuide", "Porque eu não dependo deles."),                          # C
        ("Olha que camisa que você", "Não sei.")]                                             # C
cut = set()
for a, b in CUTS:
    i = find(a); j = fend(b, i); cut |= set(range(i, j + 1))

# ---------------------------------------------------------------- hook (cold open, montagem fiel de dois trechos vizinhos)
HOOK = [(find("A esposa vai vir pra"), fend("Eu não vou pra essa igreja.", find("A esposa vai vir pra"))),
        (find("Mas você já tá perfeito,"), fend("meu galho fica meio pendurado, sabe?", find("Mas você já tá perfeito,")))]

CH = [("Habitar *na presença*", "Habitar na presença."),
      ("Cortar *ou podar?*", "Mas, enfim, a gente estava falando"),
      ("O que é *permanecer?*", "O que é permanecer? Vamos entender"),
      ("Não é esforço, *é união*", "A presença não é um clima."),
      ("Os cinco pilares *da videira*", "Arquitetura da permanência"),
      ("A palavra *é a seiva*", "Vamos ver o pilar número 1,"),
      ("Quem define *o fruto?*", "Quem é que determina o que"),
      ("A oração *é respiração*", "Pode ir para o próximo, o pilar 2,"),
      ("A poda: *cortar ou levantar?*", "Vamos falar do pilar da poda."),
      ("Obediência, *a linguagem do amor*", "O pilar número 4,"),
      ("Cristo visto *através de você*", "Agora 5. O pilar 5"),
      ("Sem mim *nada podeis fazer*", "A verdade suprema."),
      ("Volte *e permaneça*", "A sua jornada, ela começa")]
SUB = {"jo15": "Eu sou a videira verdadeira, e o meu pai", "jo154": "Permanecei em mim, e eu permaneceria em vós.",
       "jo155": "Eu sou a videira. Vós os ramos.", "cortarpodar": "E o que Jesus fala sobre o galho",
       "frutoigreja": "Eu dar fruto é eu trazer outra pessoa", "pergunta": "Como posso viver diariamente na presença de Deus?",
       "naoapenas": "Não apenas visitá-lo em momentos", "permaneca": "E aí a palavra de Jesus aqui para você nessa manhã",
       "jr2913": "Buscar me eis e me achareis.", "esforco": "Isso exige esforço? Não.", "merito": "porque a gente vive numa cultura muito forte",
       "arrepio": "A presença de Deus não é um arrepio.", "segredo": "O segredo não é fazer mais,", "sustenta": "Não é você quem sustenta",
       "jo1516": "Não foste vós que me escolhiste,", "atrair": "Com marketing? Com estratégia? Com amizade?",
       "pilares": "Com cinco pilares. É palavra.", "cta": "Não adianta você inverter a ordem", "ordem": "Você quer dar fruto, mas não obedece.",
       "seiva": "A palavra é a seiva da videira.", "wifi": "A seiva vem do Wi-Fi?", "videira2": "Jesus é a videira. Jesus é a videira.",
       "seivapalavra": "Seiva é palavra.", "500": "Porém, ela faz essas 500 orações", "gl522": "pontos: amor, alegria, paz,",
       "nove": "Nove caracteries, não são nove frutos.", "marido": "Imagina o marido e esposa.", "naovou": "Você está indo pra essa igreja,",
       "perfeito": "Mas você já tá perfeito,", "informacao": "A escritura não é informação, ela é transformação.",
       "respiracao": "A oração é a respiração da alma", "teste": "Vamos fazer um teste aqui.",
       "semorar": "Isso quer dizer que vocês aguentam ficar sem orar mais tempo.", "ts517": "Oar sem cessar.",
       "ramoseco": "O ramo seco precisa forçar a hora.", "arnatural": "A oração é um ar natural da alma",
       "louca": "Você está lavando aquela louça ali,", "pededeus": "Pede pra Deus, filho.",
       "podatoque": "A poda é um toque íntimo do jardineiro.", "jo156": "será o quê? Lançado fora.",
       "tresramos": "a gente tem dois tipos de ramo aqui.", "levanta": "Todo ramo que estando em mim não der fruto, ele levanta.",
       "agricultor": "Quando ela pega uma videira que tem um galho", "podadoi": "A poda dói. Dói, mas é cuidado.",
       "emprego": "Beleza, entrar no emprego é fácil.", "pertinho": "feliz quando você está sendo podado,",
       "obediencia": "A obediência é a linguagem do amor.", "jo1510": "A obediência não é um peso", "esther": "Eu não obedeço a Esther.",
       "transborda": "não permanece onde ela é acumulada,", "cristovisto": "Fruto é Cristo sendo visto através do cristão.",
       "nervoso": "Todo mundo fica nervoso e você não fica.", "ef612": "a sua luta é contra os principados,",
       "casa": "Nossa luta é para manter a sua casa em ordem.", "passarinho": "Eu vejo os passarinhos aí na praça",
       "jo155b": "Sem mim nada podeis fazer.", "dependencia": "A vida cristã não é sobre força,",
       "terapia": "E aí depois essa galera toda vem na terapia", "sl375": "Entrega o teu caminho ao Senhor,",
       "habitacao": "Vai ser uma habitação.", "ruminar": "Lembra uma última vez que eu estive aqui",
       "emocionar": "A palavra não foi enviada para te emocionar.", "chamado": "Se Cristo te chamou hoje para voltar",
       "oracao": "Senhor Jesus, Tu és a videira verdadeira,"}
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

ev = [dict(k="intro", t0="b:intro", t1="B:intro", kicker="Manoel Gonçalves · pregação", title="A videira *e o fruto*", sub="João 15")]
for k, (t, _) in enumerate(CH, 1): ev.append(dict(k="chapter", t0=f"b:c{k}" + ("+0.6" if k == 1 else "+0.3"), t1=f"b:c{k}+3.4", n=k, title=t))
E = lambda **kw: ev.append(kw)
B = lambda b, **kw: E(t0=f"b:{b}-0.1", t1=f"B:{b}+0.2", **kw)
E(k="lower3", t0="b:c1+4.0", t1="b:c1+10", name="Manoel Gonçalves", role="pregação · culto de domingo", x=1430, y=860)
# versículos: Almeida Revista e Atualizada (ARA)
B("jo15", k="c_verse", ref="João 15:1-2", text="Eu sou a videira verdadeira, e meu Pai é o agricultor. Todo ramo que, estando em mim, não der fruto, ele o corta; e todo o que dá fruto limpa, para que produza mais fruto ainda.")
B("jo154", k="c_verse", ref="João 15:4", text="Permanecei em mim, e eu permanecerei em vós. Como não pode o ramo produzir fruto de si mesmo, se não permanecer na videira, assim, nem vós o podeis dar, se não permanecerdes em mim.")
B("jo155", k="f_verse", ref="João 15:5", text="Eu sou a videira, vós, os ramos. Quem permanece em mim, e eu, nele, esse dá muito fruto; porque sem mim nada podeis fazer.", size=72)
B("cortarpodar", k="c_versus", left=["o galho sem fruto", "ele|corta", "b:cortarpodar"], right=["o galho com fruto", "ele|poda", "f:poda@cortarpodar"])
B("frutoigreja", k="c_title", kicker="o que muitos ensinam", lines=["Dar fruto é", "*trazer gente para a igreja?*"], size=80)
B("pergunta", k="f_word", kicker="a pergunta que define a fé", lines=["Como viver todos os dias", "*na presença de Deus?*"], size=100)
B("naoapenas", k="c_list", title="não apenas…", numbered=False, items=[["f:visitá@naoapenas", "visitá-lo na necessidade"], ["f:buscá@naoapenas", "buscá-lo na aflição"], ["f:lembrá@naoapenas", "lembrar dele aos domingos"], ["f:habitar@naoapenas", "*mas habitar nele*"]])
E(k="c_list", t0="f:casada@c3-0.2", t1="f:permaneço@c3+0.5", title="permanecer…", numbered=False, items=[["f:casada@c3", "casado"], ["f:emprego@c3", "no emprego"], ["f:exercício@c3", "*fazendo exercício…*"]])
B("permaneca", k="f_word", lines=["Permaneça", "*em mim.*"], size=150)
B("jr2913", k="c_verse", ref="Jeremias 29:13", text="Buscar-me-eis e me achareis quando me buscardes de todo o vosso coração.")
B("esforco", k="c_versus", left=["buscar", "exige|esforço", "b:esforco"], right=["permanecer", "exige|união", "f:união@esforco"])
B("merito", k="c_list", title="o paradigma do esforço", numbered=False, items=[["f:salário@merito", "trabalhei → mereço salário"], ["f:nota@merito", "fiz a prova → mereço nota"], ["f:bonzinho@merito", "*fui bonzinho → mereço bênção*"]])
B("arrepio", k="f_word", kicker="não é um arrepio, nem uma atmosfera", lines=["A presença de Deus", "*é uma pessoa: Jesus.*"], size=110)
B("segredo", k="c_statement", lines=[["O segredo não é fazer mais.", "b:segredo"], ["*É permanecer.*", "f:permanecer@segredo"]])
B("sustenta", k="f_word", lines=["Não é você quem sustenta a presença.", "*É a presença que sustenta você.*"], size=84)
B("jo1516", k="c_verse", ref="João 15:16", text="Não fostes vós que me escolhestes a mim; pelo contrário, eu vos escolhi a vós outros e vos designei para que vades e deis fruto, e o vosso fruto permaneça.")
B("atrair", k="c_list", title="atrair pessoas com…", numbered=False, items=[["f:marketing@atrair", "marketing?"], ["f:estratégia@atrair", "estratégia?"], ["f:amizade@atrair", "amizade?"], ["f:esforço@atrair", "*o meu esforço?*"]])
B("pilares", k="c_list", title="os pilares da vida na videira", numbered=True, items=[["f:palavra@pilares", "palavra"], ["f:oração@pilares", "oração"], ["f:poda@pilares", "poda"], ["f:obediência@pilares", "obediência"], ["f:fruto@pilares", "*o fruto vem depois*"]])
B("cta", k="c_title", kicker="comenta aqui embaixo", lines=["Qual destes pilares", "*está mais fraco na sua vida?*"], size=80)
B("ordem", k="c_statement", lines=[["Quer dar fruto,", "b:ordem"], ["*mas não obedece, não ora, não deixa podar?*", "f:obedece@ordem"]])
B("seiva", k="f_word", lines=["A palavra", "*é a seiva da videira.*"], size=120)
B("wifi", k="c_title", kicker="o galho pega Wi-Fi?", lines=["A seiva vem da terra", "*e passa pelo caule até o galho.*"], size=76)
B("videira2", k="c_versus", left=["Jesus", "a|videira", "b:videira2"], right=["você", "o|galho", "f:galho@videira2"])
B("seivapalavra", k="f_word", lines=["Seiva", "*é palavra.*"], size=150)
B("500", k="c_title", kicker="500 orações depois…", lines=["O mesmo problema", "*de antes.*"])
B("gl522", k="f_verse", ref="Gálatas 5:22-23", text="Mas o fruto do Espírito é: amor, alegria, paz, longanimidade, benignidade, bondade, fidelidade, mansidão, domínio próprio.", size=72)
B("nove", k="c_statement", lines=[["Nove características.", "b:nove"], ["*Um só fruto.*", "f:frutos@nove"]])
B("marido", k="c_title", kicker="o marido que se converteu", lines=["Vai à igreja…", "*mas não muda.*"])
B("naovou", k="f_word", lines=["“Você vai à igreja e não muda?", "*Eu não vou.*”"], size=110)
B("perfeito", k="c_title", kicker="“já tá perfeito, Manoel?”", lines=["Não estou perfeito.", "*Às vezes o galho fica pendurado.*"], size=76)
B("informacao", k="c_statement", lines=[["A Escritura não é informação.", "b:informacao"], ["*É transformação.*", "f:transformação@informacao"]])
B("respiracao", k="f_word", lines=["A oração", "*é a respiração da alma.*"], size=120)
B("teste", k="c_title", kicker="o teste", lines=["Quanto tempo você fica", "*sem respirar?*"])
B("semorar", k="f_word", lines=["E quanto tempo", "*você fica sem orar?*"], size=120)
B("ts517", k="f_verse", ref="1 Tessalonicenses 5:17", text="Orai sem cessar.", size=130)
B("ramoseco", k="c_versus", left=["o ramo seco", "precisa|forçar a oração", "b:ramoseco"], right=["o ramo vivo", "ora|naturalmente", "f:vivo@ramoseco"])
B("arnatural", k="c_statement", lines=[["A oração é o ar natural", "b:arnatural"], ["*da alma que vive na presença de Deus.*", "f:presença@arnatural"]])
B("louca", k="c_title", kicker="na pia da cozinha", lines=["“Senhor, eu queria", "*uma lava-louças…*”"])
B("pededeus", k="f_word", lines=["Pede pra Deus,", "*filho.*"], size=150)
B("podatoque", k="f_word", lines=["A poda", "*é um toque íntimo do jardineiro.*"], size=100)
B("jo156", k="c_verse", ref="João 15:6", text="Se alguém não permanecer em mim, será lançado fora, à semelhança do ramo, e secará; e o apanham, lançam no fogo e o queimam.")
B("tresramos", k="c_list", title="três tipos de ramo", numbered=True, items=[["b:tresramos+1.5", "o que dá fruto"], ["f:conectado@tresramos", "conectado, mas sem fruto (v. 2)"], ["f:desconectou@tresramos", "*o que se desconectou (v. 6)*"]])
B("levanta", k="f_word", kicker="no original", lines=["Ele não corta.", "*Ele levanta.*"], size=140)
B("agricultor", k="c_flow", title="o agricultor e o galho caído", steps=[["b:agricultor", "o galho ainda está conectado"], ["f:apoiando@agricultor", "ele levanta e apoia o galho"], ["f:seiva@agricultor", "*para a seiva voltar a passar*"]])
B("emprego", k="c_statement", lines=[["Entrar no emprego é fácil.", "b:emprego"], ["*O problema é permanecer.*", "f:problema@emprego"]])
B("podadoi", k="f_word", lines=["A poda dói.", "*Mas é cuidado.*"], size=140)
B("pertinho", k="c_title", kicker="fique feliz na poda", lines=["Para podar,", "*Deus chega pertinho.*"])
B("obediencia", k="f_word", lines=["A obediência", "*é a linguagem do amor.*"], size=120)
B("jo1510", k="c_verse", ref="João 15:10", text="Se guardardes os meus mandamentos, permanecereis no meu amor; assim como também eu tenho guardado os mandamentos de meu Pai e no seu amor permaneço.")
B("esther", k="c_title", kicker="em casa também é assim", lines=["Não obedeço para ser amado.", "*Obedeço porque já sou amado.*"], size=72)
B("transborda", k="c_statement", lines=[["Deus não enche vasos para ficarem fechados.", "b:transborda"], ["*Enche para transbordarem.*", "f:transbordem@transborda"]])
B("cristovisto", k="f_word", lines=["Fruto é Cristo", "*sendo visto através de você.*"], size=110)
B("nervoso", k="c_title", kicker="“o que tem você?”", lines=["Todo mundo fica nervoso…", "*e você não.*"])
B("ef612", k="c_verse", ref="Efésios 6:12", text="Porque a nossa luta não é contra o sangue e a carne, e sim contra os principados e potestades, contra os dominadores deste mundo tenebroso, contra as forças espirituais do mal, nas regiões celestes.")
B("casa", k="c_list", title="a sua luta", numbered=False, items=[["f:casa@casa", "a casa em ordem"], ["f:filhos@casa", "os filhos unidos"], ["f:contas@casa", "as contas pagas"], ["f:saúde@casa", "a saúde em dia"], ["f:conexão@casa", "*a conexão com a videira*"]])
B("passarinho", k="c_verse", ref="Mateus 6:26", text="Observai as aves do céu: não semeiam, não colhem, nem ajuntam em celeiros; contudo, vosso Pai celeste as sustenta. Porventura, não valeis vós muito mais do que as aves?")
B("jo155b", k="f_verse", ref="João 15:5", text="Porque sem mim nada podeis fazer.", size=110)
B("dependencia", k="c_statement", lines=[["A vida cristã não é sobre força.", "b:dependencia"], ["*É sobre dependência.*", "f:dependência@dependencia"]])
B("terapia", k="c_list", title="“por que não deu certo?”", numbered=False, items=[["f:sofrendo@terapia", "por que eu tô sofrendo?"], ["f:crise@terapia", "por que eu tô em crise?"], ["f:pânico@terapia", "por que eu tô em pânico?"], ["f:desconectado@terapia", "*porque você está desconectado*"]])
B("sl375", k="c_verse", ref="Salmo 37:5", text="Entrega o teu caminho ao Senhor, confia nele, e o mais ele fará.")
B("habitacao", k="c_versus", left=["visitação", "Ele vem|e vai embora", "b:habitacao"], right=["habitação", "Ele mora|em você", "f:habitar@habitacao"])
B("ruminar", k="c_title", kicker="no PG", lines=["Ruminar a palavra:", "*um versículo de cada vez.*"], size=76)
B("emocionar", k="f_word", lines=["A palavra não veio para te emocionar.", "*Veio para te transformar.*"], size=86)
B("chamado", k="c_list", title="hoje", numbered=False, items=[["b:chamado", "te chamou? *volte e permaneça*"], ["f:confrontou@chamado", "te confrontou? *renda-se*"], ["f:expôs@chamado", "expôs algo? *entregue*"], ["f:tocou@chamado", "tocou na sua alma? *responda*"]])
E(k="c_title", t0="f:poda@oracao-0.2", t1="B:oracao+0.2", kicker="oração", lines=["Poda o que precisa ser podado.", "*Fortalece o que está fraco.*"], size=72)
E(k="endcard", t0="b:fim", t1="B:fim", kicker="pregação", lines=["A videira", "*e o fruto.*"], sub="Comenta: qual pilar está mais fraco na sua vida? E inscreva-se no canal.")
plan = dict(id="culto2112", proj=PROJ, src=f"{PROJ}/dl/culto_hd.mp4",
            audio_only=False, segs={"1": 0.0}, layout="stage", max_dur={"c_": 13.0, "c_flow": 26.0, "c_list": 22.0, "c_versus": 16.0, "c_verse": 16.0, "f_": 6.5, "f_verse": 9.0},
            fps=600 / 23, speed=1.15, gap=999.0, fade_in=1.0, fade_out=2.5, part_crf=21, tfile={"1": "culto.json"}, tag="Pregação · João 15", cold_title="Abertura",
            fix={"Manuel,": "Manoel,", "Manuel?": "Manoel?", "Manuel.": "Manoel.", "Manuel": "Manoel", "Manu,": "Manoel,", "Oar": "Orai", "presencia": "presença",
                 "pediris": "pedireis", "permaneceris": "permanecereis", "permaneceris.": "permanecereis.", "caracteries,": "características,", "jáis": "já estais",
                 "Fluto.": "Fruto.", "Galata": "Gálatas", "Gálátas": "Gálatas", "Tessalonicensse,": "Tessalonicenses,", "abstrado.": "abstrato.", "forseiva,": "for seiva,",
                 "imagen": "imagem", "Pudo": "Pulo", "Ving": "Vinte", "arrepi,": "arrepio,", "dep": "depende", "Esther.": "Esther."},
            punch=[], spans=spans, events=ev, music={"off": True})
json.dump(plan, open(f"{HERE}/plano.json", 'w'), ensure_ascii=False, indent=1)
print(len(spans), 'trechos', len(ev), 'eventos', len(cut), 'palavras cortadas')
