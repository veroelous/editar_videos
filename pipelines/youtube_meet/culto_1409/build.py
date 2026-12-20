"""Plano do vídeo longo "A vida virou um scroll infinito" (culto de domingo 14/09/2025, Seu Missias) — palco.
Fonte: live 720p (câmera fixa larga, 440 kbps) com áudio saturado e abafado → src_vf limpa/ampliada, voice_pre tira a clipagem,
grão de filme por cima. Hook no padrão Zé Bruno (montagem, termina em suspense) → título → pregação. Ficha: FICHA_EDITORIAL.md.
Uso: python3 build.py → plano.json."""
import json, re, os
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = "/home/user/editar_videos/brutos/missias_1220"
TR = f"{PROJ}/edit/transcripts"
W = json.load(open(f"{TR}/fonte_words.json"))["words"]
IDX = {6637: "arar"}   # "o Espírito Santo arar o nosso coração" (o ASR ouviu "orar"; confere com o sentido do arado)
for i, t in IDX.items(): W[i] = dict(W[i], text=t)
json.dump({"words": W}, open(f"{TR}/fonte_fix.json", "w"), ensure_ascii=False)

def n(s): return re.sub(r"[^\wà-ú]", "", s.lower())
NW = [n(w["text"]) for w in W]
def find(ph, after=0, upto=len(W)):
    p = [n(x) for x in ph.split()]
    for i in range(after, upto):
        if NW[i:i + len(p)] == p: return i
    raise KeyError(ph)
def fend(ph, after=0): i = find(ph, after); return i + len(ph.split()) - 1

INI = find("Abrir a sua Bíblia ou abrir o seu aplicativo")                     # 5:14 (antes: avisos, a Missão Sal e o cavalo)
FIM = fend("Você quer que isso aconteça com você, sim ou não?", INI)           # 57:58 (depois: oração e avisos)

# ---------------------------------------------------------------- cortes (leitura e respostas da plateia, celular falando, referências ao começo cortado)
CUTS = [("Quem achar, eu gostaria que lesse,", "que está neto de noite."),          # irmão lê Josué 1:8 (inaudível) → versículo na tela
        ("Eu vou pedir para o pessoal desse lado", "É sim, mas eu quero."),           # respostas da plateia, inaudíveis
        ("Desculpa, não entendi.", "As condições do solo, mas Zé,"),
        ("Pê? Quem vocês falaram?", "Mini terremoto, gostou?"),
        ("A adoração obtenida se refere", "Acho que vocês não ouviram."),               # o aplicativo do celular falou sozinho
        ("Estar ontem lá com aquela turma", "Precisando de mais de Jesus, precisando de mais de Jesus."),   # Missão Sal (o começo foi cortado)
        ("Tem até uma música que fala disso daí,", "eu não vou lembrar agora.")]
cut = set()
for a, b in CUTS:
    i = find(a, INI); j = fend(b, i); assert j - i < 120, (a, b, j - i); cut |= set(range(i, j + 1))

# ---------------------------------------------------------------- hook (provocação → espelho → denúncia → verdade dura → suspense)
HK = [("Você está num scroll infinito aí,", "A vida virou um scroll infinito."),
      ("alguém daqui da igreja se encontra com você.", "Porque não está ruinando, gente."),
      ("Porque casamentos estão sendo destruídos", "dentro da igreja."),
      ("E estamos perdendo nossos filhos", "estamos perdendo para a balada,"),
      ("Eu quero rir agora.", "Deus não está nem aí com o algoritmo."),
      ("Quem medita na lei, na palavra,", "Logo, quem não medita na lei dia e noite vai acontecer o quê?")]
HOOK = []
for a, b in HK: i = find(a, INI); HOOK.append((i, fend(b, i)))

CH = [("Meditar *dia e noite*", "Abrir a sua Bíblia ou abrir o seu aplicativo"),
      ("Bem-sucedido *para quê?*", "De acordo com o que está escrito."),
      ("Sussurrar *e ruminar*", "No hebraico, a palavra usada aí"),
      ("O semeador *e o solo*", "Uma outra coisa que acontece. E aí a gente não vai ler"),
      ("Arar *a terra*", "Para semente e fundo, o que geralmente o lavrador faz?"),
      ("Só domingo *não basta*", "Além do domingo, além do domingo,"),
      ("A vida virou *um scroll infinito*", "Isso é para quem está ocupado trabalhando."),
      ("Ser *intencional*", "Agora, que base que eu tenho para falar que"),
      ("Jesus *não faz mal a ninguém*", "Como que isso é uma mentira?"),
      ("Encher-se *da palavra*", "Pelo contrário do que falam por aí, que meditar"),
      ("A pressa *por resultados*", "O que a sociedade está nos condicionando a fazer?"),
      ("Quando vierem *os maus dias*", "Tudo bem, eu não estou falando aqui que você não é salvo."),
      ("Dinheiro *rápido*", "Outro problema dos resultados rápidos"),
      ("Livres *do algoritmo*", "Você é livre. Você não precisa ser escravo de algoritmo."),
      ("O Espírito Santo *é o arado*", "O Espírito Santo é o arado, sabe?")]
SUB = {"sl1": "Livro de Salmo. Capítulo um, versículo um,", "js18": "também um outro texto falando sobre isso em Josué,",
       "cta": "Agora, se você puder, eu gostaria que você me falasse",
       "coach": "Agora, ser bem-sucedido na linguagem de coach,", "teologia": "E aí tem gente que gosta da prosperidade.",
       "heroi": "E na palavra, o herói da palavra foi morto na cruz.", "morrer": "Então a promessa para seguir Jesus é que você vai morrer.",
       "hagah": "No hebraico, a palavra usada aí", "rumina": "Agora. Como que é o processo da ruminação?",
       "segunda": "Hoje você está lendo isso daqui. Aí amanhã o que você faz?", "ruminar": "O que você vai ruminar?",
       "mt13": "Segura aqui o Meditar, Salmo 1, Josué 1,", "terra": "a terra é terra.",
       "semente": "O que é a semente em nome de Jesus Cristo,", "fundo": "Essa é a pergunta. Ela está indo fundo aí?",
       "lembra": "Se alguém. Você está aí no oxo,", "logica": "2 mais 2 é 4 aqui.",
       "vida": "Aí você vai falar, mas eu tenho dinheiro", "academia": "Me expliquem aí, vocês que gostam.",
       "info": "Eu quero usar um termo aqui que eu não sei se vocês já ouviram falar.", "dopamina": "E a cada visualização que eu faço de",
       "inimigo": "Você percebe que nós estamos.", "scroll": "do scroll. Esse ato de você fazer isso aqui",
       "netflix": "De vez em quando eu sento na frente do Netflix", "presenca": "E eu vou assistir na sequência,",
       "js18b": "Enquanto que Josué está falando para mim:", "tiktok": "Não é o Netflix ou o TikTok",
       "virou": "É você mesmo que está vendo que você está num scroll infinito.", "solo": "Agora deixa eu te falar. Não é só vir aqui.",
       "intencional": "Você precisa criar espaço para a palavra de Deus,", "agenda": "Para a palavra de Deus, nós temos que ser intencionais.",
       "perdendo": "povo de Deus, não paramos para ruminar a palavra de Deus.", "vencedor": "Logo, quem não medita, o que acontece?",
       "ressuscitou": "Mas e o que aconteceu depois dele ser crucificado?",
       "veio": "E aí me veio aquele texto.", "jo414": "Quando Jesus estava lá com a samaritana no poço,",
       "agua": "Isso aqui, ó. Fazer isso aqui não mata ninguém.", "naofaz": "Quem que é a água da vida?",
       "coca": "Agora, tem gente que não pode tomar Coca-Cola.",
       "expor": "Mas a gente vive hoje", "arado": "Tem que arar. E pra arar a terra,", "sl13": "A gente leu até o 3, é isso?",
       "encher": "Pelo contrário do que falam por aí, que meditar", "atividade": "Ajuda no bazar.",
       "substitui": "Pessoas cheias de atividade na igreja.", "rapido": "O que a sociedade está nos condicionando a fazer?",
       "algoritmo": "não funciona desse jeito.", "hb138": "Não está nem aí. Ele é o mesmo.",
       "cantar": "A palavra de Deus não entra em você cantando música,",
       "maus": "Tudo bem, eu não estou falando aqui que você não é salvo.", "pandemia": "Quem está assim meio bambeando",
       "tigrinho": "Joguinho do Tigrinho.", "empresa": "duas empresas especificamente", "gerente": "Um outro caso: o gerente da empresa,",
       "blindado": "Você tem que estar blindado, protegido,", "livres": "Você é livre. Você não precisa ser escravo de algoritmo.",
       "proposito": "Cria de propósito um espaço na sua agenda.", "pg": "Estamos para iniciar um PG,",
       "arado2": "O Espírito Santo é o arado, sabe?", "problema": "O problema não está na semente. Pra terminar.",
       "hb412": "A palavra continua viva e poderosa,"}
CHI = {find(p, INI - 1) for _, p in CH}   # sub-bloco que começa na mesma palavra do capítulo: empurra 1 palavra (senão o capítulo fica vazio)
marks = sorted([(find(p, INI - 1), f"c{k+1}") for k, (_, p) in enumerate(CH)] + [(find(p, INI) + (find(p, INI) in CHI), k) for k, p in SUB.items()])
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

# ---------------------------------------------------------------- roteiro gráfico (versículos em ARA)
ev = [dict(k="intro", t0="b:intro", t1="B:intro", kicker="Manoel Gonçalves · pregação", title="A vida virou *um scroll infinito*", sub="Salmo 1 · Josué 1:8 · Mateus 13")]
for k, (t, _) in enumerate(CH, 1): ev.append(dict(k="chapter", t0=f"b:c{k}" + ("+0.6" if k == 1 else "+0.3"), t1=f"b:c{k}+3.4", n=k, title=t))
E = lambda **kw: ev.append(kw)
B = lambda b, **kw: E(t0=f"b:{b}-0.1", t1=f"B:{b}+0.2", **kw)
E(k="lower3", t0="b:c1+4.0", t1="b:c1+10", name="Manoel Gonçalves", role="pregação · culto de domingo", x=1430, y=860)
B("sl1", k="c_verse", ref="Salmo 1:1-2", text="Bem-aventurado o homem que não anda no conselho dos ímpios, não se detém no caminho dos pecadores, nem se assenta na roda dos escarnecedores. Antes, o seu prazer está na lei do Senhor, e na sua lei medita de dia e de noite.")
B("js18", k="c_verse", ref="Josué 1:8", text="Não cesses de falar deste Livro da Lei; antes, medita nele dia e noite, para que tenhas cuidado de fazer segundo tudo quanto nele está escrito; então, farás prosperar o teu caminho e serás bem-sucedido.")
B("cta", k="c_title", kicker="comenta aqui embaixo", lines=["Quanto tempo por dia", "*você medita na palavra?*"], size=80)
B("coach", k="c_versus", left=["na linguagem de coach", "bem-sucedido|= dinheiro", "b:coach"], right=["na Bíblia", "prosperar|a vida inteira", "f:Prosperar.@coach"])
B("teologia", k="c_title", kicker="aqui não", lines=["Teologia", "*da prosperidade.*"], size=96)
B("heroi", k="f_word", lines=["O herói da palavra", "*foi morto na cruz.*"], size=120)
B("morrer", k="c_statement", lines=[["Certeza 1: você vai morrer.", "b:morrer"], ["Certeza 2: vida eterna com Jesus.", "f:outra@morrer"], ["*E o que acontece no meio?*", "f:Agora@morrer"]], size=60)
B("hagah", k="c_title", kicker="no hebraico: hagah", lines=["Meditar é", "*sussurrar a palavra.*"], size=92)
B("rumina", k="c_flow", title="ruminar", steps=[["b:rumina", "come a graminha"], ["f:engole.@rumina", "engole"], ["f:volta@rumina", "volta para a boca"], ["f:mastiga@rumina", "mastiga de novo"], ["f:Tira@rumina", "tira mais nutriente"]])
B("segunda", k="c_title", kicker="segunda-feira", lines=["Só você, Deus", "*e a Bíblia.*"], size=96)
B("ruminar", k="f_word", lines=["Depois do culto,", "*o que você vai ruminar?*"], size=110)
B("mt13", k="c_verse", ref="Mateus 13:3-5", text="Eis que o semeador saiu a semear. E, ao semear, uma parte caiu à beira do caminho, e, vindo as aves, a comeram. Outra parte caiu em solo rochoso, onde a terra era pouca, e logo nasceu, visto não ser profunda a terra.")
B("terra", k="f_word", lines=["A terra era boa.", "*Faltou a semente ir fundo.*"], size=110)
B("semente", k="c_statement", lines=[["A semente: *a palavra.*", "b:semente"], ["O solo: *você.*", "f:Quem@semente"]], size=76)
B("fundo", k="f_word", lines=["Ela está indo", "*fundo aí?*"], size=140)
B("lembra", k="c_title", kicker="quinta-feira, no mercado", lines=["“O que a gente falou", "*mesmo domingo?”*"], size=84)
B("logica", k="c_statement", lines=[["Quem medita dia e noite", "b:logica+1.5"], ["→ será bem-sucedido.", "f:Vai@logica"], ["*Quem não medita…?*", "f:Logo,@logica"]], size=68)
B("vida", k="c_list", title="está bem-sucedido?", numbered=False, items=[["f:emocional?@vida", "a vida emocional"], ["f:conjugal@vida", "o casamento"], ["f:saúde?@vida", "a saúde"], ["f:mente?@vida", "a mente, o sono"], ["f:família?@vida", "a família, os filhos"]])
B("academia", k="f_word", lines=["Academia só no domingo?", "*Nunca vai crescer.*"], size=110)
B("info", k="c_title", kicker="infoxicação", lines=["Intoxicar-se", "*de informação.*"], size=100)
B("dopamina", k="c_counter", rows=[["f:Quinze@dopamina", "15", "minutos"], ["f:1@dopamina", "1", "hora"], ["f:Três@dopamina", "3", "horas"], ["f:Quatro@dopamina", "4h", "da manhã"]])
B("inimigo", k="f_word", lines=["Um inimigo em comum", "*tem roubado você de Deus.*"], size=100)
B("scroll", k="c_title", kicker="o scroll infinito", lines=["Ele não acaba.", "*É de propósito.*"], size=96)
B("presenca", k="c_title", kicker="netflix", lines=["“Você ainda", "*está aí?”*"], size=110)
B("js18b", k="f_verse", ref="Josué 1:8", text="Antes, medita nele dia e noite… então, farás prosperar o teu caminho.", size=84)
B("tiktok", k="f_word", lines=["Não é o TikTok", "*que vai prosperar o seu caminho.*"], size=96)
B("virou", k="f_word", lines=["A vida virou", "*um scroll infinito.*"], size=140)
B("solo", k="f_word", lines=["Não é só vir aqui.", "*É preparar o solo.*"], size=120)
B("intencional", k="c_title", kicker="criar espaço", lines=["Para a palavra,", "*seja intencional.*"], size=96)
B("agenda", k="c_list", title="como ruminar", numbered=True, items=[["f:cinco@agenda", "5 minutos na agenda"], ["f:Volte@agenda", "volte ao mesmo texto"], ["f:esgotar.@agenda", "até esgotar"]])
B("perdendo", k="c_list", title="o que estamos perdendo", numbered=False, items=[["f:casamentos@perdendo", "casamentos"], ["f:psicológicos.@perdendo", "a saúde da mente"], ["f:filhos@perdendo", "filhos e filhas"], ["f:depressão@perdendo", "pessoas para a depressão"]])
B("vencedor", k="f_word", lines=["Mesmo com algo ruim,", "*você sai vencedor.*"], size=120)
B("ressuscitou", k="f_word", lines=["Crucificado.", "*E ressuscitou.*"], size=150)
B("veio", k="c_title", kicker="ruminar é isso", lines=["O texto veio", "*porque antes eu comi ele.*"], size=84)
B("jo414", k="c_verse", ref="João 4:14", text="Aquele, porém, que beber da água que eu lhe der nunca mais terá sede; pelo contrário, a água que eu lhe der será nele uma fonte a jorrar para a vida eterna.")
B("naofaz", k="f_word", lines=["Jesus é água.", "*Não faz mal a ninguém.*"], size=120)
B("coca", k="c_versus", left=["pode fazer mal", "refrigerante|bebida", "b:coca"], right=["não faz mal", "água|viva", "f:água@coca"])
B("expor", k="c_versus", left=["no culto", "a palavra|exposta", "b:expor"], right=["na semana", "a palavra|ruminada", "f:meditar@expor"])
B("arado", k="c_title", kicker="o arado é o esforço", lines=["Cinco minutinhos", "*por dia.*"], size=110)
B("sl13", k="f_verse", ref="Salmo 1:3", text="Ele é como árvore plantada junto a corrente de águas, que, no devido tempo, dá o seu fruto, e cuja folhagem não murcha; e tudo quanto ele faz será bem-sucedido.", size=64)
B("encher", k="f_word", lines=["Meditar não é se esvaziar.", "*É se encher da palavra.*"], size=104)
B("substitui", k="c_statement", lines=[["Atividade na igreja é bom,", "b:substitui"], ["*mas não substitui*", "f:substitui@substitui"], ["*meditar na palavra.*", "f:meditar@substitui"]], size=68)
B("rapido", k="c_title", kicker="três segundos", lines=["Se demorar,", "*eu pulo pro próximo.*"], size=92)
B("algoritmo", k="f_word", lines=["Deus não está nem aí", "*com o algoritmo.*"], size=130)
B("hb138", k="f_verse", ref="Hebreus 13:8", text="Jesus Cristo, ontem e hoje, é o mesmo e o será para sempre.", size=96)
B("cantar", k="f_word", lines=["Cantar", "*não é meditar.*"], size=150)
B("maus", k="c_title", kicker="quando vierem os maus dias", lines=["Fica de pé quem está", "*enraizado na palavra.*"], size=80)
B("tigrinho", k="c_title", kicker="dinheiro rápido", lines=["O tigrinho", "*e as bets.*"], size=100)
B("empresa", k="c_counter", rows=[["f:250@empresa", "R$ 250 mil", "saíram da empresa"]])
B("gerente", k="c_versus", left=["começou com", "R$ 20|“só isso”", "f:20@gerente"], right=["virou", "R$ 300 mil|de dívida", "f:300@gerente"])
B("blindado", k="f_word", lines=["Blindado", "*pela palavra, dia e noite.*"], size=110)
B("livres", k="f_word", lines=["Você não precisa ser", "*escravo do algoritmo.*"], size=116)
B("proposito", k="c_title", kicker="nesta semana", lines=["Crie de propósito", "*um espaço na agenda.*"], size=86)
B("arado2", k="f_word", lines=["O Espírito Santo", "*é o arado.*"], size=140)
B("problema", k="c_statement", lines=[["O problema", "b:problema"], ["não está na semente.", "b:problema+0.8"], ["*A terra sou eu.*", "f:terra.@problema"]], size=76)
B("hb412", k="f_verse", ref="Hebreus 4:12", text="Porque a palavra de Deus é viva, e eficaz, e mais cortante do que qualquer espada de dois gumes.", size=84)
E(k="endcard", t0="b:fim", t1="B:fim", kicker="pregação", lines=["Você está ruminando", "*ou só rolando a tela?*"], sub="Comenta: quanto tempo por dia você dá para a palavra? E inscreva-se no canal.")

plan = dict(id="culto1409", proj=PROJ, src=f"{PROJ}/src/culto.mp4",
            audio_only=False, segs={"1": 0.0}, layout="stage",
            max_dur={"c_": 13.0, "c_flow": 22.0, "c_list": 22.0, "c_versus": 16.0, "c_verse": 18.0, "c_counter": 16.0, "f_": 6.5, "f_verse": 10.0},
            fps=600 / 23, speed=1.15, gap=999.0, fade_in=1.0, fade_out=2.5, part_crf=21, tfile={"1": "fonte_fix.json"}, tag="Pregação · meditar na palavra",
            cold_title="Quem não medita na palavra…?",
            src_w=1920, src_h=1080, stage_ymax=0.93, hook_maxword=0.7, hook_gap=0.45, stage_zooms=[1.55, 1.75, 1.55, 1.95], track_mode="det", track_band=[0.19, 0.72], cover_crop=[38, 110],
            # recursos novos (opcionais no longo_meet): fonte limpa e ampliada, grão, vazamento de luz nos capítulos, pull back na abertura
            src_vf="hqdn3d=2:1.5:6:6,scale=1920:1080:flags=lanczos,cas=0.55,eq=contrast=1.06:saturation=1.08:gamma=0.98",
            grain=0, light_leak=True, pull_open=1.35,
            voice_pre="adeclip=window=55:overlap=75:arorder=8:threshold=10",
            voice_eq=open(os.path.join(HERE, "..", "culto_2104", "voice_eq.txt")).read().strip(),
            fix={"Manuel,": "Manoel,", "ruinando,": "ruminando,", "Pátimos": "Patmos", "paliho": "Palio", "Enchada.": "Enxada.",
                 "Aar": "Arar", "Ssurre": "Sussurre", "ragar?": "hagah?", "sonâmbolo.": "sonâmbulo.", "Ardouta": "Outra", "cinos.": "cinco.",
                 "incomum?": "em comum?", "matéria.": "matada.", "salvo": "Salmo", "oxo,": "Oxxo,", "dinheirin": "dinheirinho",
                 "topem": "entopem", "Vol": "Volta"},
            punch=[], spans=spans, events=ev, music={"off": True})
json.dump(plan, open(f"{HERE}/plano.json", "w"), ensure_ascii=False, indent=1)
print(len(spans), "trechos", len(ev), "eventos", len(cut), "palavras cortadas", "INI", INI, W[INI]["start"], "FIM", FIM, W[FIM]["end"])
