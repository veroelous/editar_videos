"""Gera edit/cortes.json da edição D+ 21/12 (versão enxuta) a partir de trechos marcados por texto.
Cada trecho: (primeiras palavras, últimas palavras, tempo aproximado na câmera em s). Resolve para índices de palavras."""
import json, re, sys, unicodedata
P = "/home/user/editar_videos/brutos/dmais_2112"
WS = json.load(open(f"{P}/edit/transcripts/cam.json"))["words"]
def n(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn"); return re.sub(r"[^a-z0-9]", "", s)
N = [n(w["text"]) for w in WS]
def find(snip, t, after=None, last=False):
    q = [n(x) for x in snip.split()]; best = None
    for i in range(len(WS) - len(q)):
        if N[i:i + len(q)] == q and (after is None or i >= after):
            d = abs(WS[i]["start"] - t)
            if best is None or d < best[0]: best = (d, i)
    if best is None or best[0] > 150: sys.exit(f"não achei: {snip!r} perto de {t}")
    return best[1] + (len(q) - 1 if last else 0)
def first_after(snip, i0):
    q = [n(x) for x in snip.split()]
    for i in range(i0, min(len(WS) - len(q) + 1, i0 + 900)):
        if N[i:i + len(q)] == q: return i + len(q) - 1
    sys.exit(f"não achei o fim: {snip!r} depois de {WS[i0]['start']}")
def R(a, b, t):
    i = find(a, t); j = first_after(b, i); return [i, j]

HOOK = [
    R("Zero inscritos, zero bagagem", "compartilhar? Não,", 790),
    R("Eu não estou começando do zero. Eu estou começando.", "Eu estou começando.", 810),
    R("se você tem mais de 40,", "começando do zero.", 945),
    R("mas se você não está construindo", "Mas eu", 1150),          # corta antes de "não fui": suspense
]
BODY = [
    R("Se você tivesse que mudar", "sua vida?", 50),
    R("Eu tenho 52 anos", "minha bagagem.", 90),
    R("Eu vou abrir aqui uma página", "te mostrar", 110),
    R("Vou te mostrar como que", "sua história,", 125),
    R("Rapidinho dá uma olhada", "olhada aqui ó.", 158),
    R("Como você pode ver aqui", "de 2017.", 165),
    R("Dá mais uma olhada aqui para baixo", "o meu projeto,", 205),
    R("não seja mais vantajoso", "uma situação.", 226),
    R("Sabe aquela hora na ceia", "E aí ele te pergunta.", 315),
    R("Ele faz a pergunta assim", "do mesmo jeito?", 340),
    R("Bom, e aí pode ser que", "muda de assunto.", 410),
    R("Só que aí acaba a ceia", "no carro, né?", 450),
    R("Você continua no mesmo lugar?", "continuo no mesmo lugar.", 467),
    R("Na verdade, o que você está falando", "estagnado no mesmo lugar.", 482),
    R("E não é por mal também", "das crianças.", 505),
    R("Mas enfim, como que você vai", "fazer isso.", 540),
    R("E eu já passei por isso", "em risco.", 580),
    R("Mas olha o tamanho", "pedir demissão.", 600),
    R("Deixa eu te mostrar, é onde", "comigo aqui.", 645),
    # LOUSA 01
    R("Bom, então acompanha comigo", "estou partindo?", 720),
    R("Eu vou sair da empresa", "em 2017.", 740),
    R("Aqui foi onde eu comecei", "meus queridos.", 770),
    R("Você começa a entender", "já está preparado.", 832),
    R("Quando você está pensando em começar algo", "começando do zero.", 940),
    R("Veja só o que eu estou", "a seta.", 980),
    R("Está saindo daqui, da minha", "daqui de trás.", 1000),
    R("Então, se você tem histórias", "fazer isso.", 1048),
    R("Lembra do que eu te mostrei", "outra coisa,", 1100),
    R("mas se você não está construindo", "não fui.", 1147),
    R("Você percebeu o que acabou de acontecer", "decisão sua.", 1180),
    R("E se você quer mudar de vida", "desenvolver mais.", 1230),
    R("E se você nunca escreveu um diário", "dica para você.", 1258),
    R("Pega seu celular. E procura", "você sabe responder.", 1290),
    R("Achou? Beleza", "faz isso bem.", 1325),
    R("Porém, como você faz isso tão bem", "com tanta facilidade,", 1346),
    R("Você pode achar que é algo", "procurou você.", 1358),
    R("Então agora eu vou te chamar de novo", "comigo na tela.", 1400),
    # LOUSA 02
    R("Então, na minha realidade", "com consultoria.", 1446),
    R("Vou até fazer de outra cor", "estou explicando.", 1530),
    R("Eu estou falando uma situação minha", "virar a prática.", 1588),
    R("E se você já lembrou", "Dá uma olhada.", 1650),
    # caixa
    R("Eu chego pra uma mulher", "no caixa.", 1680),
    R("mas aí você pergunta assim", "onde está o problema.", 1770),
    R("Opa! Então peraí.", "Então peraí.", 1803),
    R("Olha só o que ficou escondido", "resolver os problemas.", 1825),
    R("Digamos que ela ficou animada", "para um empregador?", 1860),
    R("Não, meu Deus, não posso", "não posso, não posso.", 1878),
    R("Ela pode preparar um guia curto", "acima dela.", 1905),
    R("E fazer esse teste", "sendo treinada ali.", 1925),
    R("Perguntas que ela tem que fazer", "ótimo pop, né?", 1960),
    R("Ela conseguiu, parabéns!", "função interessante.", 1980),
    R("Lembrou de alguém que vive dizendo", "essa pessoa te ensinou.", 2045),
    # LOUSA 03
    R("Vamos experimentar agora", "pelo meio do caminho", 2080),
    R("Então, como que eu ensino em três passos?", "por setor ali para você.", 2140),
    R("Eu digo separar por setor", "setor de bebidas.", 2210),
    R("Agora é a sua vez. Escolhe", "por escrito para alguém?", 2240),
    R("Agora lembra da moça do caixa?", "começando um treinamento ali.", 2355),
    R("E esse exercício simples", "a mesma coisa.", 2390),
    R("Agora, se você gostou de montar", "melhorar aquela parte.", 2430),
    R("Me conta aqui nos comentários", "alguém a?", 2482),
    R("Isso daí vai ser muito importante", "importante para mim.", 2498),
    R("Se eu começar amanhã um canal", "decidir ir.", 2520),
    R("E se olhando pra trás", "ia ser diferente.", 2565),
    R("No próximo vídeo, a gente vai conversar", "desistir de mudar.", 2600),
    R("Eu sou o Manuel Gonçalves", "Desenvolve Mais.", 2616),
    R("Obrigado por dividir", "próximo vídeo", 2627),
]
src = dict(src="dl/cam_principal.mp4", tr="cam")
fontes = [dict(src, keep=[k], hook=True) for k in HOOK] + [dict(src, keep=BODY)]
json.dump({"gap": 0.5, "crf": 16, "fontes": fontes}, open(f"{P}/edit/cortes.json", "w"), ensure_ascii=False)
tot = sum(WS[b]["end"] - WS[a]["start"] for a, b in HOOK + BODY)
for a, b in HOOK + BODY: print(f"{WS[a]['start']:8.2f} {WS[b]['end']:8.2f}  {' '.join(w['text'] for w in WS[a:a+5])} … {' '.join(w['text'] for w in WS[max(a,b-3):b+1])}")
print(f"soma bruta dos trechos: {tot/60:.1f} min")
