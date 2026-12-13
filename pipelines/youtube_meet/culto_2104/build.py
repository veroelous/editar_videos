"""Plano do vídeo longo "O Erro Oculto Que Deixa Suas Orações Sem Resposta" (culto 21/04/2024, Seu Missias) — palco.
Hook no padrão Zé Bruno (montagem ~65 s, termina em suspense) → título → pregação. Ficha: FICHA_EDITORIAL.md.
A transmissão tem versículo NTLH gravado embaixo: stage_ymax esconde essa faixa. Uso: python3 build.py → plano.json."""
import json, re, os
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = "/home/user/editar_videos/brutos/culto_2104"
W = json.load(open(f"{PROJ}/edit/transcripts/culto.json"))['words']
def n(s): return re.sub(r'[^\wà-ú]', '', s.lower())
NW = [n(w['text']) for w in W]
def find(ph, after=0, upto=len(W)):
    p = [n(x) for x in ph.split()]
    for i in range(after, upto):
        if NW[i:i + len(p)] == p: return i
    raise KeyError(ph)
def fend(ph, after=0): i = find(ph, after); return i + len(ph.split()) - 1
START = find("Alô, desisti.")
INI = find("Como que a gente conhece", START)                            # ~39:00 (pula o gato e o ajuste do som)
FIM = fend("já quero ser o primeiro aqui a me arrepender.", INI)          # ~1:47:40 (depois: oração da Esther)

# ---------------------------------------------------------------- cortes (conversas com a equipe, texto errado)
CUTS = [("o desculpa aí, Lília.", "close aqui agora."),
        ("Perdão, desculpa aí, cara.", "Não vou mais mexer, prometo."),
        ("Enquanto isso, Lilian, ajuda a gente aí,", "mudar aí a tradução."),
        ("Não faça como essa pessoa aqui", "Não, não vou não,"),
        ("Obrigado aqui pela água.", "Obrigado aqui pela água."),
        ("calma, Hugo, não vou mexer.", "calma, Hugo, não vou mexer."),
        ("Hoje o computador vai ferver ali.", "Hoje o computador vai ferver ali."),
        ("nunca mais vem ensaiar Ulisses.", "nunca mais vem ensaiar Ulisses."),
        ("Pode segurar aí, deixa eu ver aqui.", "Pode segurar aí, deixa eu ver aqui."),
        ("Três. Mas eu quero que.", "Três. Mas eu quero que."),
        ("Mas quero que entendam. Que Cristo", "mês que vem, tá?"),            # leu o trecho errado e procurou o certo
        ("Presta atenção, YouTube não vai falar,", "vai dar tempo."),
        ("Então Está chegando mensagem aqui", "Não está?"),
        ("porque uma coisa, Chicão,", "Pode me chamar lá que eu vou."),        # piada com restaurante local
        ("Volta o 23 para eu ler direito,", "que eu me confundi.")]
cut = set()
for a, b in CUTS:
    i = find(a, INI); j = fend(b, i); assert j - i < 400, (a, b); cut |= set(range(i, j + 1))

# ---------------------------------------------------------------- hook A (tensão crescente → suspense)
HK = [("Quanto tempo você ora por determinada coisa", "Por quanto tempo você ora?"),
      ("Até você cansar ou até você ter a resposta?", "muita coisa na sua vida."),
      ("É um negócio que o mundo fala,", "e fala que é versículo,"),
      ("Mas muitos de nós temos uma tendência", "só com o louvor."),
      ("quem pede, recebe.", "Então você não está nem pedindo."),
      ("A gente tem falado que a gente se sente meio que patinando.", "não sai do lugar."),
      ("A nossa família parece que não muda,", "financeiros parecem que não mudam."),
      ("Eu quero que venham tempos de força espiritual.", "Mas ele só vai fazer isso.")]
HOOK = []
for a, b in HK: i = find(a, START); HOOK.append((i, fend(b, i)))

CH = [("Passar tempo *com Deus*", "Como que a gente conhece"),
      ("O *tripé*", "Vamos pegar o tripé"),
      ("Orar *em secreto*", "Como orar? Mateus 6."),
      ("Orar *sem desanimar*", "Vamos ver agora Lucas. Lucas 18."),
      ("O amigo *à meia-noite*", "Vamos um outro, você falar assim,"),
      ("Quem pede *recebe*", "Vamos ler aqui. Por isso eu digo,"),
      ("Por que *pedimos mal*", "Vamos no onze. No versículo onze."),
      ("O reino *não para*", "O reino de Deus não para, isso que eu queria"),
      ("Conhecer *a palavra*", "Vamos lá. Volta para a palavra."),
      ("A ceia *que eu aprendi*", "Primeira Coríntios. Capítulo 11."),
      ("O corpo *somos nós*", "Vai para 1 Coríntios 12, por favor."),
      ("Cada parte *no seu lugar*", "E aí, quinze. Se o pé,"),
      ("As partes *mais fracas*", "Capite. Versículo 21."),
      ("Primeiro passo: *arrependimento*", "Primeiro passo, então, para a gente poder resolver isso,"),
      ("Parar *de patinar*", "Quero compartilhar uma coisa bem pessoal."),
      ("O tripé *é princípio*", "Então entenda que é um tripé.")]
SUB = {"cta": "Passar um tempo com a família,",
       "fariseu": "Fariseu. Então só lê,", "parte": "Como é que é uma coisa que todo mundo fala",
       "sesc": "Vai para o SESI,", "mt65": "Quando vocês orarem, não sejam como os hipócritas,",
       "mt67": "7, o 7 e o 8 nas suas orações", "segredo": "Só que ele vai te recompensar pelo que você faz em segredo,",
       "graca": "A nossa sorte é que.", "lc181": "18, 1 Jesus contou a seguinte parábola,",
       "lc187": "E o Senhor continuou, preste atenção", "reza": "Sabe uma igreja que ensina assim,",
       "examine": "Examine o que o Cláudio fala", "lc115": "Lucas 11, versículo 5, então Jesus disse aos discípulos:",
       "lc118": "Imagine que o amigo responda", "cansar": "Quanto tempo você ora por determinada coisa",
       "louvor": "Existe um tripé. Orar não é a única forma.", "lc1110": "Lucas 11. Agora o versículo 10.",
       "pedindo": "Tinha que ser o fundo de tela", "caderno": "Eu uso esse caderno aqui.",
       "lc1111": "Vocês mesmo sendo maus.", "pedemal": "Por que a gente pede e não recebe resposta? Porque",
       "tg4": "Vocês querem muitas coisas, mas como não podem",
       "urbanova": "Então você está pedindo a casinha", "orcerta": "Amém? Você tem que saber as orações certas.",
       "saul": "Porque um cara teve a maior oportunidade", "manoel": "e a gente está aqui hoje, e não vai parar,",
       "os46": "O meu povo não quer saber de mim, e por isso",
       "conhece": "Pode orar, pode fazer comunhão, mas tem que conhecer Deus.",
       "1co1123": "Seia, porque eu recebi do Senhor", "1co111": "Siga o meu exemplo como eu sigo",
       "1co1117": "Nas instruções que agora eu vou dar a vocês, eu não posso",
       "ensinado": "Eu fui ensinado assim quando a gente vai tomar ceia.",
       "novela": "Eu era um animal, era uma festa ceia.", "errado": "Lá onde eu aprendi,",
       "1co1127": "1 Coríntios 11, por favor, no versículo 27.", "boca": "Eu vou estar em pecado se eu comer",
       "1co1212": "Cristo é como um corpo.", "igual": "Esse versículo me fala o seguinte,",
       "1co1218": "18. Assim Deus colocou cada parte", "deixa": "Mão é mão, orelha é orelha,",
       "engolir": "O 20. De fato, existem muitas partes.", "1co1221": "O olho diz para a mão,",
       "crianca": "Faz uma igreja sem criança.", "honra": "Não é você que honra.",
       "1co1226": "Se uma parte do corpo sofre,", "1co1227": "Pois bem, vocês são o corpo de Cristo, e cada um",
       "somos": "Não é o, o pão representa,", "naodigno": "Você não está pecando contra o pão.",
       "at319": "Versículo dezenove e versículo vinte portanto", "v19": "Mas aí você quer que aconteça o 20?",
       "verruga": "Isso aqui está feio, está chato,", "lc531": "Os que têm saúde não precisam de médico,",
       "tira": "Deus tira Saúl, Deus tira Davi,", "globo": "Quando alguém está doente, lá na manchete",
       "principio": "Oração, comunhão e estudo. Oração, comunhão", "fim1": "Para que o reino cresça"}
marks = sorted([(find(p, INI), f"c{k+1}") for k, (_, p) in enumerate(CH)] + [(find(p, INI), k) for k, p in SUB.items()])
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

ev = [dict(k="intro", t0="b:intro", t1="B:intro", kicker="Manoel Gonçalves · pregação", title="O erro oculto *das orações sem resposta*", sub="Mateus 6 · Lucas 11 · 1 Coríntios 12")]
for k, (t, _) in enumerate(CH, 1): ev.append(dict(k="chapter", t0=f"b:c{k}" + ("+0.6" if k == 1 else "+0.3"), t1=f"b:c{k}+3.4", n=k, title=t))
E = lambda **kw: ev.append(kw)
B = lambda b, **kw: E(t0=f"b:{b}-0.1", t1=f"B:{b}+0.2", **kw)
E(k="lower3", t0="b:c1+4.0", t1="b:c1+10", name="Manoel Gonçalves", role="pregação · culto de domingo", x=1430, y=860)
B("cta", k="c_title", kicker="comenta aqui embaixo", lines=["Por quanto tempo você ora", "*antes de desistir?*"], size=76)
# versículos: Almeida Revista e Atualizada (ARA)
B("fariseu", k="c_list", title="o tripé", numbered=True, items=[["b:fariseu", "oração"], ["b:fariseu+1.5", "comunhão"], ["b:fariseu+3", "*estudo da palavra*"]])
B("parte", k="c_title", kicker="não é versículo", lines=["“Faz a tua parte", "*que eu te ajudarei.”*"], size=80)
B("sesc", k="f_word", lines=["Comunhão sem Bíblia e sem oração", "*é um clube.*"], size=96)
B("mt65", k="c_verse", ref="Mateus 6:5-6", text="E, quando orardes, não sereis como os hipócritas; porque gostam de orar em pé nas sinagogas e nos cantos das praças, para serem vistos dos homens. Tu, porém, quando orares, entra no teu quarto e, fechada a porta, orarás a teu Pai, que está em secreto; e teu Pai, que vê em secreto, te recompensará.")
B("mt67", k="c_verse", ref="Mateus 6:7-8", text="E, orando, não useis de vãs repetições, como os gentios; porque presumem que pelo seu muito falar serão ouvidos. Não vos assemelheis, pois, a eles; porque Deus, o vosso Pai, sabe o de que tendes necessidade, antes que lho peçais.")
B("segredo", k="f_word", lines=["A recompensa vem", "*do que você faz em segredo.*"], size=96)
B("graca", k="f_word", lines=["A nossa sorte", "*é a graça.*"], size=120)
B("lc181", k="c_verse", ref="Lucas 18:1", text="Disse-lhes Jesus uma parábola sobre o dever de orar sempre e nunca esmorecer.")
B("lc187", k="c_verse", ref="Lucas 18:7-8", text="Não fará Deus justiça aos seus escolhidos, que a ele clamam dia e noite, embora pareça demorado em defendê-los? Digo-vos que, depressa, lhes fará justiça. Contudo, quando vier o Filho do Homem, achará, porventura, fé na terra?")
B("reza", k="c_statement", lines=[["Repetir para pagar um erro", "b:reza"], ["*não é perseverar.*", "b:reza+5"]])
B("examine", k="f_word", lines=["Não acredite só porque eu falei.", "*Examine.*"], size=110)
B("lc115", k="c_verse", ref="Lucas 11:5-6", text="Disse-lhes ainda Jesus: Qual dentre vós, tendo um amigo, e este for procurá-lo à meia-noite e lhe disser: Amigo, empresta-me três pães, pois um meu amigo, chegando de viagem, procurou-me, e eu nada tenho que lhe oferecer.")
B("lc118", k="c_verse", ref="Lucas 11:8", text="Digo-vos que, se não se levantar para dar-lhos por ser seu amigo, todavia, o fará por causa da importunação e lhe dará tudo o de que tiver necessidade.")
B("cansar", k="f_word", lines=["Até você cansar", "*ou até ter a resposta?*"], size=110)
B("louvor", k="c_title", kicker="ênfase demais", lines=["“Vou abrir o céu", "*só com louvor.”*"], size=86)
B("lc1110", k="c_verse", ref="Lucas 11:9-10", text="Por isso, vos digo: pedi, e dar-se-vos-á; buscai e achareis; batei, e abrir-se-vos-á. Pois todo o que pede recebe; o que busca encontra; e, a quem bate, abrir-se-lhe-á.")
B("pedindo", k="f_word", lines=["Não está recebendo?", "*Então nem está pedindo.*"], size=110)
B("caderno", k="c_title", kicker="um caderno desde 2017", lines=["Para não largar uma oração", "*no meio do caminho.*"], size=76)
B("lc1111", k="c_verse", ref="Lucas 11:11-13", text="Qual dentre vós é o pai que, se o filho lhe pedir pão, lhe dará uma pedra? Ou, se pedir um peixe, lhe dará em lugar de peixe uma cobra? Ou, se lhe pedir um ovo, lhe dará um escorpião? Ora, se vós, que sois maus, sabeis dar boas dádivas aos vossos filhos, quanto mais o Pai celestial dará o Espírito Santo àqueles que lho pedirem?")
B("pedemal", k="f_word", lines=["Por que não vem resposta?", "*A gente pede mal.*"], size=110)
B("tg4", k="c_verse", ref="Tiago 4:2-3", text="Cobiçais e nada tendes; matais, e invejais, e nada podeis obter; viveis a lutar e a fazer guerras. Nada tendes, porque não pedis; pedis e não recebeis, porque pedis mal, para esbanjardes em vossos prazeres.")
B("urbanova", k="c_title", kicker="deus não deu?", lines=["Talvez Ele tenha", "*outro propósito.*"], size=86)
B("orcerta", k="f_word", lines=["Até para orar", "*você precisa conhecer a Deus.*"], size=96)
B("saul", k="c_list", title="o reino não parou", numbered=False, items=[["b:saul", "Saul se desviou"], ["f:Davi@saul", "Davi teve problemas"], ["f:Salomão@saul", "Salomão também"], ["b:manoel", "*e não vai parar*"]])
B("manoel", k="f_word", lines=["Com o Manoel ou sem o Manoel,", "*o reino não vai parar.*"], size=96)
B("os46", k="f_verse", ref="Oseias 4:6", text="O meu povo está sendo destruído, porque lhe falta o conhecimento.", size=100)
B("conhece", k="f_word", lines=["Pode orar, pode ter comunhão,", "*mas tem que conhecer a Deus.*"], size=90)
B("1co1123", k="c_verse", ref="1 Coríntios 11:23-24", text="Porque eu recebi do Senhor o que também vos entreguei: que o Senhor Jesus, na noite em que foi traído, tomou o pão; e, tendo dado graças, o partiu e disse: Isto é o meu corpo, que é dado por vós; fazei isto em memória de mim.")
B("1co111", k="c_verse", ref="1 Coríntios 11:1", text="Sede meus imitadores, como também eu sou de Cristo.")
B("1co1117", k="c_verse", ref="1 Coríntios 11:17-18", text="Nisto, porém, que vos prescrevo, não vos louvo, porquanto vos ajuntais não para melhor, e sim para pior. Porque, antes de tudo, estou informado haver divisões entre vós quando vos reunis na igreja; e eu, em parte, o creio.")
B("ensinado", k="c_title", kicker="como eu fui ensinado", lines=["Tem pecado?", "*Não tome a ceia.*"], size=90)
B("novela", k="f_word", lines=["A ceia virou", "*novela mexicana.*"], size=120)
B("1co1127", k="c_verse", ref="1 Coríntios 11:27", text="Por isso, aquele que comer o pão ou beber o cálice do Senhor, indignamente, será réu do corpo e do sangue do Senhor.")
B("boca", k="c_title", kicker="a carga", lines=["Quem sou eu para pôr", "*o corpo do Senhor na boca?*"], size=76)
B("1co1212", k="c_verse", ref="1 Coríntios 12:12-13", text="Porque, assim como o corpo é um e tem muitos membros, e todos os membros, sendo muitos, constituem um só corpo, assim também com respeito a Cristo. Pois, em um só Espírito, todos nós fomos batizados em um corpo, quer judeus, quer gregos, quer escravos, quer livres. E a todos nós foi dado beber de um só Espírito.")
B("igual", k="f_word", lines=["Não é todo mundo igual.", "*E não precisa ser.*"], size=110)
B("1co1218", k="c_verse", ref="1 Coríntios 12:18", text="Mas Deus dispôs os membros, colocando cada um deles no corpo, como lhe aprouve.")
B("deixa", k="f_word", lines=["Deixa Deus ser Deus", "*na vida da pessoa.*"], size=120)
B("engolir", k="c_statement", lines=[["Muitas partes.", "b:engolir"], ["*Um só corpo.*", "f:Um@engolir"]])
B("1co1221", k="c_verse", ref="1 Coríntios 12:21-22", text="Não podem os olhos dizer à mão: Não precisamos de ti; nem ainda a cabeça, aos pés: Não preciso de vós. Pelo contrário, os membros do corpo que parecem ser mais fracos são necessários.")
B("crianca", k="f_word", lines=["Uma igreja sem criança", "*dura quanto tempo?*"], size=110)
B("honra", k="f_word", lines=["Não é você quem decide", "*a honra de cada parte.*"], size=96)
B("1co1226", k="c_verse", ref="1 Coríntios 12:26-27", text="De maneira que, se um membro sofre, todos sofrem com ele; e, se um deles é honrado, com ele todos se regozijam. Ora, vós sois corpo de Cristo; e, individualmente, membros desse corpo.")
B("somos", k="c_statement", lines=[["O pão não é o corpo.", "b:somos"], ["*O corpo somos nós.*", "f:corpo,@somos"]])
B("naodigno", k="f_word", lines=["Não é sobre o pão.", "*É sobre o corpo.*"], size=120)
B("at319", k="c_verse", ref="Atos 3:19-20", text="Arrependei-vos, pois, e convertei-vos para serem cancelados os vossos pecados, a fim de que, da presença do Senhor, venham tempos de refrigério, e que envie ele o Cristo, que já vos foi designado, Jesus.")
B("v19", k="f_word", lines=["Você quer o versículo 20", "*sem passar pelo 19.*"], size=110)
B("verruga", k="f_word", lines=["Não é remover.", "*É tratar.*"], size=130)
B("lc531", k="c_verse", ref="Lucas 5:31-32", text="Respondeu-lhes Jesus: Os sãos não precisam de médico, e sim os doentes. Não vim chamar justos, e sim pecadores, ao arrependimento.")
B("tira", k="f_word", lines=["Vamos parar", "*de patinar.*"], size=130)
B("globo", k="c_statement", lines=[["Pisar em quem caiu", "b:globo"], ["*não é corpo.*", "f:Isso@globo"]])
B("principio", k="c_list", title="o tripé é princípio", numbered=True, items=[["b:principio", "oração"], ["f:Comunhão.@principio", "comunhão"], ["f:Estudo@principio", "*estudo da palavra*"]])
E(k="endcard", t0="b:fim", t1="B:fim", kicker="pregação", lines=["Suas orações", "*têm resposta?*"], sub="Comenta: por quanto tempo você ora antes de desistir? E inscreva-se no canal.")
plan = dict(id="culto2104", proj=PROJ, src=f"{PROJ}/dl/culto.mp4",
            audio_only=False, segs={"1": 0.0}, layout="stage", max_dur={"c_": 13.0, "c_flow": 26.0, "c_list": 22.0, "c_versus": 16.0, "c_verse": 16.0, "f_": 6.5, "f_verse": 9.0},
            fps=600 / 23, speed=1.15, gap=999.0, fade_in=1.0, fade_out=2.5, part_crf=21, tfile={"1": "culto.json"}, tag="Pregação · orações sem resposta",
            cold_title="Por que suas orações não têm resposta?",
            stage_ymax=0.745, hook_maxword=0.7, hook_gap=0.45, stage_zooms=[1.36, 1.46, 1.36, 1.54],
            voice_eq=open(os.path.join(HERE, "voice_eq.txt")).read().strip(),
            fix={"Manuel,": "Manoel,", "Manuel?": "Manoel?", "Manuel.": "Manoel.", "Manuel": "Manoel", "Seia,": "Ceia,", "Esté,": "Esther,",
                 "feste,": "fast,", "urma": "Urbanova", "lã": "Land", "rover.": "Rover.", "Atus": "Atos", "Oséias": "Oseias",
                 "cumpridas,": "compridas,", "vans": "vãs", "masticar": "mastigar", "capite.": "capte.", "Capite.": "Capte.", "dezeove.": "dezenove.",
                 "virrugas.": "verrugas.", "Saúl,": "Saul,", "Saúl?": "Saul?", "peger,": "PG,", "empeg,": "PG,", "certares": "certos lugares",
                 "detorno": "dono", "Sea": "Ceia", "sea": "ceia", "ness": "nessas"},
            punch=[], spans=spans, events=ev, music={"off": True})
json.dump(plan, open(f"{HERE}/plano.json", 'w'), ensure_ascii=False, indent=1)
print(len(spans), 'trechos', len(ev), 'eventos', len(cut), 'palavras cortadas')
