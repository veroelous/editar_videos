"""Plano do vídeo longo "Adoração além da música" (culto 19/01/2025, Seu Missias) — padrão pregação no palco.
Ficha editorial: FICHA_EDITORIAL.md (hook B, embalagem A, cortes técnicos + A/B/C sugeridos).
Uso: python3 build.py  → plano.json (nesta pasta)."""
import json, re, os
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = "/home/user/editar_videos/brutos/culto_1901"
W = json.load(open(f"{PROJ}/edit/transcripts/culto.json"))['words']
def n(s): return re.sub(r'[^\wà-ú]', '', s.lower())
NW = [n(w['text']) for w in W]
def find(ph, after=0, upto=len(W)):
    p = [n(x) for x in ph.split()]
    for i in range(after, upto):
        if NW[i:i + len(p)] == p: return i
    raise KeyError(ph)
def fend(ph, after=0): i = find(ph, after); return i + len(ph.split()) - 1
INI = find("Abra a Bíblia em Mateus capítulo 6.")                      # 29:22
FIM = fend("Com a nossa vida, nós te adoramos.", INI)                    # 81:16 (depois: louvor cantado)
OPT = set(os.environ.get("CORTES", "ABC"))                               # cortes de conteúdo aprovados

# ---------------------------------------------------------------- cortes
CUTS = [("Versículos 20 e 21, Mateus 6,", "Mateus 6, 2 e 21."),                       # pedido de versão ao Hugo
        ("Vamos lá, eu vou pegar esse negócio aqui, Hugo,", "colocou o versículo. Aí."),  # slide do versículo
        ("O Gui falou aqui da história dele.", "um pouquinho de cada coisa na história."),  # assunto interno
        ("Vocês me perdoem.", "faz um slide bonitinho."),                                  # desculpas pelos slides
        ("Aí para tentar ajudar de alguma forma,", "Depois dá uma olhada lá no grupo."),   # arquivo no WhatsApp
        ("Eu te passei aí no arquivo", "fica tranquilo."),                                 # idem
        ("Então, não é um arquivo no WhatsApp", "minha vida."),                            # idem (oração)
        ("Porque antes de estar escrito nesse arquivo,", "escrito na sua palavra."),       # idem (oração)
        ("E em verdade te adoramos", "em espírito Em verdade,")]                           # trecho cantado
OPTC = {"A": ("Teve um negócio aí nos últimos 10, 15 dias", "já que ficou mais difícil."),   # fiscalização do Pix (jan/2025)
        "B": ("Mas hoje aqui na comunidade.", "Mas é outra história."),                    # tamanho da igreja
        "C": ("Entrei aqui em uma situação que.", "fique disponível logo.")}                # escalas da igreja
CUTS += [OPTC[k] for k in sorted(OPT)]
cut = set()
for a, b in CUTS:
    i = find(a, INI); j = fend(b, i); assert j - i < 700, (a, b); cut |= set(range(i, j + 1))

# ---------------------------------------------------------------- hook B (montagem fiel de dois trechos)
h1 = find("Adoração é igual à música, o que é uma mentira,", INI); h2 = find("Você adora a Deus comprando e vendendo uma casa.", INI)
HOOK = [(h1, fend("o que é uma mentira,", h1)), (h2, fend("pano de chão aqui na igreja.", h2))]

CH = [("Tesouros *no céu*", "Abra a Bíblia em Mateus capítulo 6."),
      ("O tesouro *terreno*", "E lembrando aqui que eu gosto de que vocês participem,"),
      ("Onde estão *os seus olhos?*", "Mas se a gente ler tudo, juntando os assuntos,"),
      ("E os *boletos?*", "Mas, mano, como que a gente vive aqui"),
      ("O tesouro *escondido no campo*", "Vamos entender um pouco mais disso. Mateus 13."),
      ("O corretor *e o joalheiro*", "Agora, o rapaz que estava vendendo,"),
      ("Encontraram o tesouro *trabalhando*", "Quero que você vá um pouquinho mais fundo comigo."),
      ("Carregado *de Jesus*", "Aquele aspecto de que a gente tem que esperar o domingo"),
      ("Não precisa *largar tudo*", "Olha como é importante, o corretor de imóveis"),
      ("O meu *maior sonho*", "Eu tenho nessa Bíblia aqui uma frase"),
      ("Adoração *não é só música*", "Vamos ler João capítulo 4."),
      ("Todos *sacerdotes*", "E os levitas não são o grupo de louvor."),
      ("Quem você é *em todo lugar*", "Então entende que adoração."),
      ("Você adora a Deus *em tudo*", "Então, para ir completando,"),
      ("O difícil *é fazer*", "Então a gente tem falado aqui, domingo após domingo,")]
SUB = {"mt620": "Que diz assim, mas ajuntai", "caixao": "O que você não vai levar no caixão é terreno.",
       "bitcoin": "É um investimento que você vai fazer em Bitcoin", "mt622": "São os olhos. A lâmpada do corpo,",
       "olhos": "É onde estão os teus olhos?", "mesma": "Lembra? É a mesma pessoa.",
       "mt1344": "O reino dos céus é semelhante a um tesouro oculto", "mt1345": "Vamos continuar aqui, versículo 45.",
       "profissoes": "Joalheiro? Então a gente tem aqui", "trabalhando": "Que esses profissionais estavam trabalhando,",
       "carregado": "Eu não preciso me recarregar aqui.", "bencao": "Não, eu posso continuar sendo bênção",
       "atoa": "Você foi convertido lá,", "ironia": "Ficar lá agora cantando para o pai,",
       "sonho": "Esse espaço aqui está reservado", "integral": "Agora que esse Manuel que está aqui",
       "quervir": "O negócio é simples, Jesus olha", "jo423": "Mas vem a hora e já chegou",
       "engano": "Em algum momento da história do ser humano,", "levi": "Porque Deus lá atrás organizou doze tribos",
       "ap15": "E da parte de Jesus Cristo a fiel testemunha,", "1pe29": "Primeira carta de Pedro, capítulo 2, primeira",
       "errado": "Entenda que ser um sacerdote,", "churrasco": "Será que você me entende?",
       "pedro": "Porque chegaram para Pedro e falaram,", "carnaval": "Uma vez me chamaram para evangelizar",
       "necessidade": "Não deixa de ter a responsabilidade", "adora": "Você adora a Deus comprando e vendendo uma casa.",
       "respira": "Você entende? Se adoração for só música,", "tudo": "Aí veio Jesus e falou: Eu quero tudo,",
       "oracao": "Então, feche seus olhos e vamos orar,", "dificil": "A gente sabe que tem que tomar dois",
       "querer": "Por isso que não é por nós mesmos,", "obra": "Que a obra que o Senhor começou,"}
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

ev = [dict(k="intro", t0="b:intro", t1="B:intro", kicker="Manoel Gonçalves · pregação", title="Adoração *além da música*", sub="Mateus 6 · ajuntar tesouros no céu")]
for k, (t, _) in enumerate(CH, 1): ev.append(dict(k="chapter", t0=f"b:c{k}" + ("+0.6" if k == 1 else "+0.3"), t1=f"b:c{k}+3.4", n=k, title=t))
E = lambda **kw: ev.append(kw)
B = lambda b, **kw: E(t0=f"b:{b}-0.1", t1=f"B:{b}+0.2", **kw)
E(k="lower3", t0="b:c1+4.0", t1="b:c1+10", name="Manoel Gonçalves", role="pregação · culto de domingo", x=1430, y=860)
E(k="c_title", t0="B:c1-8", t1="B:c1-0.2", kicker="comenta aqui embaixo", lines=["Onde você adora a Deus", "*durante a semana?*"], size=76)
# versículos: Almeida Revista e Atualizada (ARA)
B("mt620", k="c_verse", ref="Mateus 6:20-21", text="Mas ajuntai para vós outros tesouros no céu, onde traça nem ferrugem corrói, e onde ladrões não escavam, nem roubam; porque, onde está o teu tesouro, aí estará também o teu coração.")
B("caixao", k="f_word", lines=["O que você não leva no caixão", "*é tesouro terreno.*"], size=96)
B("bitcoin", k="c_title", kicker="e o tesouro do céu?", lines=["Como é que se investe", "*no céu?*"])
B("mt622", k="c_verse", ref="Mateus 6:22-23", text="São os olhos a lâmpada do corpo. Se os teus olhos forem bons, todo o teu corpo será luminoso; se, porém, os teus olhos forem maus, todo o teu corpo estará em trevas. Portanto, caso a luz que em ti há sejam trevas, que grandes trevas serão!")
B("olhos", k="f_word", lines=["Onde estão", "*os seus olhos?*"], size=130)
E(k="c_title", t0="b:c4+3.6", t1="B:c4+0.2", kicker="e os boletos?", lines=["O IPVA venceu.", "*O IPTU chegou.*"])
B("mesma", k="f_word", lines=["Quem vai para o céu e quem paga boleto", "*é a mesma pessoa.*"], size=80)
B("mt1344", k="c_verse", ref="Mateus 13:44", text="O reino dos céus é semelhante a um tesouro oculto no campo, o qual certo homem, tendo-o achado, escondeu. E, transbordante de alegria, vai, vende tudo o que tem e compra aquele campo.")
B("mt1345", k="c_verse", ref="Mateus 13:45-46", text="O reino dos céus é também semelhante a um que negocia e procura boas pérolas; e, tendo achado uma pérola de grande valor, vende tudo o que possui e a compra.")
B("profissoes", k="c_list", title="duas profissões", numbered=True, items=[["b:profissoes", "o corretor de imóveis"], ["f:joalheiro@profissoes", "*o joalheiro*"]])
B("trabalhando", k="f_word", lines=["Eles acharam o tesouro", "*trabalhando.*"], size=120)
B("carregado", k="c_title", kicker="recarregar no domingo?", lines=["Eu não venho me recarregar.", "*Eu já venho carregado.*"], size=76)
B("bencao", k="f_word", lines=["Eu posso continuar sendo bênção", "*comprando e vendendo casa.*"], size=90)
B("atoa", k="f_word", lines=["Não é à toa que Deus", "*te deixou onde você está.*"], size=100)
B("ironia", k="c_title", kicker="ironia", lines=["“Ser Uber não é adorar…", "*adorar é tocar.”*"])
B("sonho", k="c_title", kicker="anotado na minha Bíblia", lines=["“Meu maior sonho:", "*me dedicar integralmente ao ministério.”*"], size=70)
B("integral", k="f_word", lines=["Eu já estou", "*no ministério integral.*"], size=120)
B("quervir", k="f_word", lines=["Jesus olha nos seus olhos", "*e pergunta: quer vir?*"], size=100)
B("jo423", k="c_verse", ref="João 4:23-24", text="Mas vem a hora e já chegou, em que os verdadeiros adoradores adorarão o Pai em espírito e em verdade; porque são estes que o Pai procura para seus adoradores. Deus é espírito; e importa que os seus adoradores o adorem em espírito e em verdade.")
B("engano", k="c_statement", lines=[["Adoração não é só música.", "f:Adoração@engano"], ["*Levita não é só o grupo de louvor.*", "f:levit@engano"]])
B("levi", k="c_title", kicker="as doze tribos", lines=["Levi cuidava do tabernáculo.", "*As outras onze trabalhavam.*"], size=76)
B("ap15", k="c_verse", ref="Apocalipse 1:5-6", text="Àquele que nos ama, e, pelo seu sangue, nos libertou dos nossos pecados, e nos constituiu reino, sacerdotes para o seu Deus e Pai, a ele a glória e o domínio pelos séculos dos séculos. Amém.")
B("1pe29", k="c_verse", ref="1 Pedro 2:9-10", text="Vós, porém, sois raça eleita, sacerdócio real, nação santa, povo de propriedade exclusiva de Deus, a fim de proclamardes as virtudes daquele que vos chamou das trevas para a sua maravilhosa luz; vós, sim, que, antes, não éreis povo, mas, agora, sois povo de Deus.")
B("errado", k="f_word", lines=["Se ali você não pode ser quem você é,", "*o errado não é você.*"], size=86)
B("churrasco", k="c_title", kicker="o teste do churrasco", lines=["Se você não pode ser quem é ali,", "*não deveria estar ali.*"], size=76)
B("pedro", k="f_verse", ref="Atos 10:15", text="Ao que Deus purificou não consideres comum.", size=100)
B("carnaval", k="c_title", kicker="evangelizar no carnaval?", lines=["Eu não fui.", "*Eu estava fraco.*"])
B("necessidade", k="f_word", lines=["A necessidade não deixa de existir", "*porque você não está bem.*"], size=86)
B("adora", k="c_list", title="você adora a Deus…", numbered=False, items=[["b:adora", "comprando e vendendo uma casa"], ["f:joia@adora", "negociando uma joia"], ["f:pano@adora", "passando um pano de chão"], ["f:crianças@adora", "ajudando com as crianças"], ["f:dízimo@adora", "*dando o seu dízimo e a sua oferta*"]])
B("respira", k="f_verse", ref="Salmo 150:6", text="Todo ser que respira louve ao Senhor.", size=110)
E(k="f_verse", t0="f:Pix@respira-0.3", t1="f:Pix@respira+6", ref="1 Coríntios 10:31", text="Portanto, quer comais, quer bebais ou façais outra coisa qualquer, fazei tudo para a glória de Deus.", size=80)
B("tudo", k="f_word", lines=["“Eu quero tudo.", "*Eu quero a sua vida.”*"], size=120)
B("dificil", k="c_statement", lines=[["A gente sabe o que tem que fazer.", "b:dificil"], ["*O difícil é fazer.*", "f:difícil@dificil"]])
B("querer", k="f_verse", ref="Filipenses 2:13", text="Porque Deus é quem efetua em vós tanto o querer como o realizar, segundo a sua boa vontade.", size=86)
B("obra", k="c_verse", ref="Filipenses 1:6", text="Estou plenamente certo de que aquele que começou boa obra em vós há de completá-la até ao Dia de Cristo Jesus.")
E(k="c_title", t0="f:além@obra-0.2", t1="B:obra+0.2", kicker="oração", lines=["Além da música:", "*com a nossa vida.*"])
E(k="endcard", t0="b:fim", t1="B:fim", kicker="pregação", lines=["Adoração", "*além da música.*"], sub="Comenta: onde você adora a Deus durante a semana? E inscreva-se no canal.")
plan = dict(id="culto1901", proj=PROJ, src=f"{PROJ}/dl/culto.mp4",
            audio_only=False, segs={"1": 0.0}, layout="stage", max_dur={"c_": 13.0, "c_flow": 26.0, "c_list": 22.0, "c_versus": 16.0, "c_verse": 16.0, "f_": 6.5, "f_verse": 9.0},
            fps=600 / 23, speed=1.15, gap=999.0, fade_in=1.0, fade_out=2.5, part_crf=21, tfile={"1": "culto.json"}, tag="Pregação · adoração além da música", cold_title="Abertura",
            fix={"Manuel,": "Manoel,", "Manuel?": "Manoel?", "Manuel.": "Manoel.", "Manuel": "Manoel", "levites.": "levitas.", "levit": "levitas",
                 "virtud": "virtudes", "eres": "éreis", "gló": "glória", "filme": "firme", "panguando,": "boiando,", "evangelizá": "evangelizar", "cumprida.": "comprida.",
                 "divinho,": "divino,", "habitaraii": "habitarei", "piso,": "Pix,", "postes.": "impostos.", "Jar?": "jarra?", "Pacero.": "prazer."},
            punch=[], spans=spans, events=ev, music={"off": True})
json.dump(plan, open(f"{HERE}/plano.json", 'w'), ensure_ascii=False, indent=1)
print(len(spans), 'trechos', len(ev), 'eventos', len(cut), 'palavras cortadas', 'cortes de conteúdo:', "".join(sorted(OPT)))
