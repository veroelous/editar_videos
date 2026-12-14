"""Plano do vídeo longo "O Versículo de Isaías 55 Que Quase Todo Mundo Lê Errado" (Aliança de Fé, semana 4, Seu Missias).
Gravação de Google Meet: câmera cheia até 5:47, depois apostila na tela e ele na miniatura (recorte fixo ampliado).
Hook A (padrão Zé Bruno, termina em suspense) → título → estudo. Ficha: FICHA_EDITORIAL.md. Uso: python3 build.py → plano.json."""
import json, re, os
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = "/home/user/editar_videos/brutos/alianca4"
TR = f"{PROJ}/edit/transcripts"
W = json.load(open(f"{TR}/fonte_words.json"))["words"]
# o ASR (trechos de 8 s) ainda escreveu algumas palavras em inglês: correções por índice, conferidas no áudio
IDX = {962: "e", 979: "pegue", 988: "em", 991: "em", 1954: "eu", 1955: "nunca", 1956: "vou ter", 1957: "acesso,", 1958: "sempre vai ser"}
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

INI = find("Salmo, capítulo 37, versículo 4 e 5,")                          # 2:57
FIM = fend("E a direção que ele tem para nos oferecer.", INI)               # 19:57 (depois: a fita, a oração da Esther, despedida)
SPLIT_T = 352.0                                                              # até aqui a câmera dele está em tela cheia

# ---------------------------------------------------------------- cortes (logística do Meet, repetições, conversas)
CUTS = [("viu, Ana? Está me ouvindo", "Confia nele e ele tudo fará."),         # Ana + 2ª leitura do Sl 37
        ("Vamos começar aqui o texto. Seja bem-vindo", "que está vendo pelo YouTube também."),
        ("Muitos buscam a Deus apenas quando estão em necessidades.", "Acho que é melhor."),
        ("Eu vou tentar fazer uma coisa legal aqui", "Mateus três, trinta e três."),   # compartilhar a tela, pedir leitor
        ("Provérbios. Capítulo três", "Provérbios. Capítulo três"),
        ("1 João. Primeira, João. Primeira João, não,", "1 João. Primeira, João. Primeira João, não,"),
        ("Vou ler de novo. Isaías 55, 8 e 9.", "Mais altos do que os pensamentos de vocês. Beleza?"),
        ("Quem chegou aqui. A Starzinha", "Só para te lembrar."),
        ("A recompensa da entrega completa. Dos irmãos", "Como falaram que está tranquilo, eu vou seguir."),
        ("Us tempos atrás Deixa eu só liberar", "Permitir, beleza. Entrou."),
        ("Sim, Júlio, está lá no YouTube,", "Tamo junto, meu irmão."),
        ("Para que os nossos caminhos, minha sobrinha", "está junto aqui hoje."),
        ("Vou ler de novo. Vocês me buscarão", "quando me buscarem de todo o coração.")]
cut = set()
for a, b in CUTS:
    i = find(a, INI); j = fend(b, i); assert j - i < 200, (a, b, j - i); cut |= set(range(i, j + 1))

# ---------------------------------------------------------------- hook A (denúncia → crença comum → pergunta → virada → suspense)
HOOK = [(598, 609),      # Muitos buscam a Deus apenas quando estão em necessidade ou enfrentam problemas.
        (find("Muitas vezes queremos estar no controle,"), fend("seus caminhos são mais elevados.")),
        (1937, 1963),    # …puxa vida, os caminhos de Deus sempre vão ser mais altos… inalcançável.
        (1931, 1936),    # Para quem Deus está falando isso?
        (2026, 2043),    # Está falando com um homem ímpio… Para com isso, muda de vida.
        (2083, 2091),    # Não está falando para quem é filho, presta atenção.
        (2105, 2130)]    # Se você já se converteu… o seu caminho tem toda a possibilidade de ser um—

CH = [("Entrega o *teu caminho*", "Salmo, capítulo 37, versículo 4 e 5,"),
      ("A presença *antes das bênçãos*", "Então, item número 1 aqui."),
      ("Entregar *e confiar*", "Item número 2, ali, ó,"),
      ("A vontade de Deus *é melhor*", "Vamos lá para o item número 3,"),
      ("Para quem Deus *está falando?*", "Para o item número 4 ali,"),
      ("Ele está *à porta*", "vamos ler o texto em Apocalipse 3,20.")]
SUB = {"cta": "Hoje a gente vai discutir.", "muitos": "Muitos buscam a Deus apenas quando estão em necessidade ou",
       "segredo": "No entanto, o verdadeiro segredo", "carona": "Hoje eu estava dando carona.",
       "mt633": "Inclusive, é o que está tatuado aqui.", "jo155": "João 15, 5, eu sou a videira verdadeira,",
       "ore": "Na sua oração, pegue textos aqui.", "sl37b": "O Salmo 37, 4 e 5 destaca",
       "pv3": "Provérbios, capítulo 3, versículos 5 e.", "1pe57": "primeira Pedro. Cinco sete",
       "ansiedade": "Então, não sei qual a ansiedade", "controle": "Muitas vezes queremos estar no controle,",
       "filosofia": "Importante os versículos, porque não é uma ideia,", "is558": "Tá na palavra, Isaías 55, 8.",
       "melhor": "Então, se você está querendo que alguma coisa boa aconteça,", "rm122": "Romanos 12, 2. E não vivam",
       "forca": "Ele não nos forçará,", "colega": "Um tempo atrás, conversando com um colega.",
       "volta7": "Só que eu quero voltar aqui um pouquinho.", "inalc": "A gente pode interpretar o seguinte,",
       "is557": "Olha o 7, tá? Isaías 55, o 7.", "impio": "Não está falando com quem?",
       "filho": "Não está falando. Para quem é filho,", "coitado": "Você está entendendo? Não é um caminho assim,",
       "quero": "Quando a gente lê, então, aqui agora,", "virada": "Não tem nada a ver com os caminhos do senhor.",
       "le4": "Ali eu vou ler de novo o 4,", "estatura": "Para que os nossos caminhos sejam caminhos altos,",
       "ap320": "Apocalipse três: vinte.", "jr2913": "E, para encerrar, Jeremias.", "palavra": "Palavra, gente.",
       "conclusao": "Então, partindo para a conclusão,"}
marks = sorted([(find(p, INI - 1), f"c{k+1}") for k, (_, p) in enumerate(CH)] + [(find(p, INI), k) for k, p in SUB.items()])
blk = {}; cur = "c1"; mi = 0
for i in range(INI, FIM + 1):
    while mi < len(marks) and marks[mi][0] <= i: cur = marks[mi][1]; mi += 1
    blk[i] = cur
mode = lambda i: "full" if W[i]["start"] < SPLIT_T else "tile"
spans = [[0, a, b, "hook", mode(a)] for a, b in HOOK] + [["card", 4.2, "intro"]]
i = INI
while i <= FIM:
    if i in cut: i += 1; continue
    j = i
    while j + 1 <= FIM and j + 1 not in cut and blk[j + 1] == blk[i] and mode(j + 1) == mode(i): j += 1
    spans.append([0, i, j, blk[i], mode(i)]); i = j + 1
spans.append(["card", 18.0, "fim"])

# ---------------------------------------------------------------- roteiro gráfico (versículos em ARA)
ev = [dict(k="intro", t0="b:intro", t1="B:intro", kicker="Aliança de Fé · semana 4", title="O versículo de Isaías 55 *que quase todo mundo lê errado*", sub="Salmo 37 · Isaías 55 · Apocalipse 3")]
for k, (t, _) in enumerate(CH, 1): ev.append(dict(k="chapter", t0=f"b:c{k}" + ("+0.6" if k == 1 else "+0.3"), t1=f"b:c{k}+3.4", n=k, title=t))
E = lambda **kw: ev.append(kw)
B = lambda b, **kw: E(t0=f"b:{b}-0.1", t1=f"B:{b}+0.2", **kw)
E(k="c_verse", t0="b:c1+3.6", t1="B:c1+0.2", ref="Salmo 37:4-5", text="Agrada-te do Senhor, e ele satisfará os desejos do teu coração. Entrega o teu caminho ao Senhor, confia nele, e o mais ele fará.")
E(k="lower3", t0="b:cta+0.3", t1="b:cta+6", name="Manoel Gonçalves", role="Aliança de Fé · semana 4", x=1430, y=860)
B("cta", k="c_title", kicker="comenta aqui embaixo", lines=["Qual área da sua vida", "*você ainda não entregou?*"], size=76)
B("muitos", k="f_word", lines=["Muitos buscam a Deus", "*só quando precisam.*"], size=120)
B("segredo", k="c_versus", left=["só na hora do aperto", "correr atrás|das bênçãos", "b:segredo"], right=["o verdadeiro segredo", "viver na|presença", "f:presença@segredo"])
B("carona", k="c_title", kicker="no carro, hoje cedo", lines=["Permanecer com Ele,", "*não só na hora que eu preciso.*"], size=76)
B("mt633", k="c_verse", ref="Mateus 6:33", text="Buscai, pois, em primeiro lugar, o seu reino e a sua justiça, e todas estas coisas vos serão acrescentadas.")
B("jo155", k="c_verse", ref="João 15:5", text="Eu sou a videira, vós, os ramos. Quem permanece em mim, e eu, nele, esse dá muito fruto; porque sem mim nada podeis fazer.")
B("ore", k="f_word", kicker="uma dica para a sua oração", lines=["Ore", "*a palavra.*"], size=150)
B("sl37b", k="c_title", kicker="Salmo 37:5", lines=["Entregar tudo", "*e confiar nele.*"], size=90)
B("pv3", k="c_verse", ref="Provérbios 3:5-6", text="Confia no Senhor de todo o teu coração e não te estribes no teu próprio entendimento. Reconhece-o em todos os teus caminhos, e ele endireitará as tuas veredas.")
B("1pe57", k="f_verse", ref="1 Pedro 5:7", text="Lançando sobre ele toda a vossa ansiedade, porque ele tem cuidado de vós.", size=100)
B("ansiedade", k="f_word", lines=["Lança sobre Ele essa ansiedade.", "*Não desanime.*"], size=110)
B("controle", k="c_versus", left=["o que a gente quer", "estar no|controle", "b:controle"], right=["a verdadeira entrega", "Deus é|soberano", "f:soberano@controle"])
B("filosofia", k="f_word", lines=["Não é filosofia.", "*É Bíblia.*"], size=140)
B("is558", k="c_verse", ref="Isaías 55:8-9", text="Porque os meus pensamentos não são os vossos pensamentos, nem os vossos caminhos, os meus caminhos, diz o Senhor, porque, assim como os céus são mais altos do que a terra, assim são os meus caminhos mais altos do que os vossos caminhos, e os meus pensamentos, mais altos do que os vossos pensamentos.", size=48)
B("melhor", k="f_word", lines=["Deus quer algo melhor", "*do que você está pedindo.*"], size=104)
B("rm122", k="c_verse", ref="Romanos 12:2", text="E não vos conformeis com este século, mas transformai-vos pela renovação da vossa mente, para que experimenteis qual seja a boa, agradável e perfeita vontade de Deus.")
B("forca", k="f_word", lines=["Ele não força a porta.", "*Ele espera você abrir.*"], size=110)
B("volta7", k="c_title", kicker="Isaías 55", lines=["Para quem Deus", "*está falando isso?*"], size=96)
B("inalc", k="c_statement", lines=[["“Os caminhos de Deus", "b:inalc"], ["sempre vão ser mais altos…", "f:sempre@inalc"], ["*é inalcançável.*”", "f:inalcançável@inalc-0.4"]])
B("is557", k="c_verse", ref="Isaías 55:7", text="Deixe o perverso o seu caminho, o iníquo, os seus pensamentos; converta-se ao Senhor, que se compadecerá dele, e volte-se para o nosso Deus, porque é rico em perdoar.")
B("impio", k="f_word", lines=["Ele está falando", "*com o ímpio.*"], size=140)
B("filho", k="c_statement", lines=[["Para quem é filho,", "b:filho"], ["lavado pelo sangue de Jesus,", "f:lavado@filho"], ["*o caminho pode ser alto*", "f:possibilidade@filho"], ["*junto com o de Deus.*", "f:junto@filho"]])
B("coitado", k="f_word", lines=["Coitadinho, não.", "*A graça me alcançou.*"], size=120)
B("virada", k="f_word", lines=["Uma virada", "*de chave.*"], size=150)
B("estatura", k="c_title", kicker="a recompensa da entrega", lines=["Não eu aqui e Ele lá.", "*Caminhos altos, juntos.*"], size=84)
B("ap320", k="c_verse", ref="Apocalipse 3:20", text="Eis que estou à porta e bato; se alguém ouvir a minha voz e abrir a porta, entrarei em sua casa e cearei com ele, e ele, comigo.")
B("jr2913", k="f_verse", ref="Jeremias 29:13", text="Buscar-me-eis e me achareis quando me buscardes de todo o vosso coração.", size=100)
B("palavra", k="f_word", lines=["O que muda a nossa vida", "*é a palavra de Deus.*"], size=110)
B("conclusao", k="c_list", title="a entrega total", numbered=False, items=[["b:conclusao", "abre caminho para uma vida plena"], ["f:priorizarmos@conclusao", "a presença antes das bênçãos"], ["f:favor@conclusao", "o favor e a direção dele"]])
E(k="endcard", t0="b:fim", t1="B:fim", kicker="Aliança de Fé · semana 4", lines=["Qual área da sua vida", "*você ainda não entregou?*"], sub="Comenta aqui embaixo e inscreva-se no canal.")

plan = dict(id="alianca4", proj=PROJ, src=f"{PROJ}/dl/fonte.mp4", segs={"0": 0.0}, tfile={"0": "fonte_fix.json"},
            crops={"full": [560, 0, 1080], "tile": [1568, 407, 263, "delogo=x=1448:y=644:w=170:h=27"]},
            max_dur={"c_": 13.0, "c_list": 20.0, "c_versus": 14.0, "c_verse": 18.0, "f_": 6.5, "f_verse": 9.0},
            fps=600 / 23, speed=1.15, gap=0.6, fade_in=1.0, fade_out=2.5, part_crf=21, tag="Aliança de Fé · Isaías 55",
            cold_title="Para quem Deus está falando?", hook_maxword=0.7, hook_gap=0.45, zoom_smooth=7, zoom_mult=0.93,
            voice_eq=open(os.path.join(HERE, "..", "culto_2104", "voice_eq.txt")).read().strip(),
            fix={"searei": "cearei"},
            punch=[], spans=spans, events=ev, music={"off": True})
json.dump(plan, open(f"{HERE}/plano.json", "w"), ensure_ascii=False, indent=1)
print(len(spans), "trechos", len(ev), "eventos", len(cut), "palavras cortadas")
