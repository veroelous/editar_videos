# Roteiro gráfico: "Deus NÃO vai fazer a sua parte" (Desenvolve Mais, gravado no carro, 1 parte).
# Executado dentro de aula.py. Cortes: roteiros/deus_guia_quem_anda_cortes.json (cold open + corpo).
# S(i) = palavra i da transcrição da fonte, no corpo (o cold open são as primeiras palavras do master).
_map = {}
for _j, _w in enumerate(WS): _map[(_w["src"], _w["i_src"])] = _j
def S(i):
    for k in range(i, i + 60):
        if ("fonte", k) in _map: return _map[("fonte", k)]
    raise KeyError(i)
def a(txt, i, j=None, d=-0.05): return at(txt, S(i), S(j) if j else S(i) + 30, d)
END_TXT = ("Deus guia", "quem anda.")

# cold open → título cinético → promessa
B0 = Wt(S(205))
ev("kinetic", B0 - 0.2, B0 + 4.2, kicker="Deus guia", title="QUEM ANDA", exit=B0 + 3.6, y=880, size=120)
ev("lower", B0 + 9.4, B0 + 14.5, name="Manoel Gonçalves", role="Desenvolve Mais · desenvolvimento de pessoas")

CH = [("O carro parado não vira", find("carro", S(250), S(262))), ("Transição e medo", find("transição", S(355), S(370))),
      ("Trocar o certo pelo duvidoso", find("Teve", S(500), S(515))), ("Clareza total não existe", find("cômodo", S(855), S(866))),
      ("Grave o primeiro vídeo", find("Pedro", S(944), S(958))), ("Pedro e Abraão", S(1116)),
      ("Milagre é começar", find("Sabe", S(1335), S(1345))), ("Deus guia quem anda", find("Qual", S(1480), S(1490)))]
for n, (title, i) in enumerate(CH, 1):
    t = Wt(i) - 0.15; ev("chapter", t, t + 2.1, n=n, title=title); CH_T.append((t, title))

# 1 · o carro parado não vira
stmt(a("guia", 213, 222, -0.3), a("guia", 213, 222) + 5.5, [("Deus só guia", "ink"), ("quem está em movimento", "gold")])
pop(a("volante", 262, 270), a("lugar", 280, 290) + 1.5, "automobile", "carro parado não vira")
stmt(Wt(S(306)) - 0.2, We(S(317)) + 1.2, [("pedindo direção pra Deus", "ink"), ("sem nem ter ligado o carro", "gold")])
ev("comment", We(S(331)) + 0.5, We(S(331)) + 9.5, text="Qual foi a última coisa que Deus mandou você fazer?")
ev("subscribe", a("transição", 380, 400), a("transição", 380, 400) + 5.5, small=True)

# 2 · transição e medo
c = a("medo", 436, 448, -0.2)
P(c, a("primeiro", 480, 490) + 1.0, "O medo", "eu sei, ele é dose", [
    row(a("aprisiona", 450, 458), "locked", "Te aprisiona"),
    row(a("sufoca", 455, 462), "fearful_face", "Te sufoca"),
    row(a("paralisa", 460, 467), "stop_sign", "Te paralisa"),
    row(a("mapa", 470, 480), "world_map", "E a gente quer o mapa completo", "pra só então dar o primeiro passo")])

# 3 · trocar o certo pelo duvidoso
stmt(a("largar", 576, 592, -0.3), a("largar", 576, 592) + 4.5, [("você tem que largar uma coisa", "ink"), ("para pegar outra", "gold")])
stmt(a("certo", 676, 684, -0.3), a("errado", 696, 706) - 0.4, [("o certo era pouquinho", "ink"), ("o duvidoso podia ser melhor", "gold")])
stmt(a("errado", 696, 706, -0.2), We(S(711)) + 1.0, [("e se der errado?", "ink"), ("e se der certo?", "gold")])
c = a("Dei", 748, 754, -0.2)
P(c, We(S(806)) + 1.0, "Dei o passo", "e larguei o pouquinho", [
    bubble(a("melhor", 762, 768), "Já está melhor? Já."),
    bubble(a("jeito", 776, 782), "Do jeito que eu quero? Ainda não."),
    bubble(a("ficar", 796, 802), "E se não ficar? Já está melhor do que antes.")])
stmt(a("merrequinha", 836, 846, -0.4), a("merrequinha", 836, 846) + 4.0, [("o certo", "ink"), ("é a merrequinha de hoje", "gold")])

# 4 · clareza total não existe
stmt(a("clareza", 864, 872, 0.6), a("clareza", 864, 872) + 4.6, [("não dá pra ter", "ink"), ("clareza total", "gold")])
c = a("ônibus", 912, 922, -0.6)
P(c, a("lugar", 935, 945) + 2.0, "3 horas pra chegar", "auxiliar administrativo em São Paulo", [
    row(a("ônibus", 912, 922), "bus", "Um ônibus…"), row(a("outro", 918, 926), "bus", "…depois outro ônibus"),
    row(a("trem", 926, 932), "metro", "Trem, metrô…"), row(a("jangada", 930, 940), "water_wave", "…cipó e jangada")])

# 5 · grave o primeiro vídeo
stmt(a("Pedro", 944, 958, 2.3), a("Pedro", 944, 958) + 7.0, [("Mateus 14", "small"), ("Pedro só andou nas águas", "ink"), ("depois de pisar fora do barco", "gold")])
pop(a("primeiro", 970, 980), a("primeiro", 970, 980) + 3.2, "video_camera", "a minha trava: gravar o primeiro vídeo")
stmt(a("estrutura", 1056, 1070, -0.3), a("estrutura", 1056, 1070) + 4.5, [("sem a estrutura certa?", "ink"), ("vamos com o que tem", "gold")])

# 6 · Pedro e Abraão
pop(a("Pedro", 1134, 1144), a("mar", 1144, 1152) + 2.5, "water_wave", "esperando o mar perfeito")
stmt(a("Abraão", 1184, 1188, -0.2), a("mostrar", 1210, 1220) + 2.0, [("Gênesis 12:1", "small"), ("“para a terra que eu te mostrarei”", "gold")])
stmt(a("aventura", 1248, 1262, -0.4), a("aventura", 1248, 1262) + 4.0, [("a vida com Deus", "ink"), ("é a maior aventura", "gold")])
stmt(a("move", 1262, 1270, -0.4), a("move", 1262, 1270) + 3.8, [("quando você se move", "ink"), ("as coisas acontecem", "gold")])

# 7 · milagre é começar
stmt(a("jornada", 1358, 1366, -0.6), a("começar", 1366, 1376) + 1.5, [("milagre não é o fim", "ink"), ("milagre é a jornada", "gold")])
c = a("magro", 1390, 1396, -0.6)
P(c, a("aula", 1436, 1442) + 1.5, "Milagre é começar", "milagre não é o objetivo", [
    num(a("magro", 1390, 1396), 1, "person_walking", "Não é ficar magro", "é sair de casa e caminhar"),
    num(a("Bíblia", 1408, 1414), 2, "open_book", "Não é ler a Bíblia toda", "é ler a primeira página"),
    num(a("faculdade", 1424, 1430), 3, "graduation_cap", "Não é terminar a faculdade", "é se matricular e ir à primeira aula")])
stmt(a("cinco", 1448, 1456, -0.3), a("terminado", 1456, 1466) + 2.0, [("esperando há cinco anos", "ink"), ("pra começar a faculdade", "gold")])

# 8 · Deus guia quem anda
ev("kinetic", Wt(S(1509)) - 0.3, We(S(1519)) + 1.2, kicker="Deus guia", title="QUEM ANDA", exit=We(S(1519)) + 0.6, y=880, size=120)
stmt(a("fé", 1532, 1538, -0.3), We(S(1550)) + 1.0, [("a fé não é pedir mais sinal", "ink"), ("é andar no sinal que você já recebeu", "gold")])
t = a("sinal", 1560, 1566) + 0.8
stmt(t, t + 5.0, [("me chama no WhatsApp e escreve", "small"), ("PASSO", "gold")])
ev("subscribe", BASE_DUR - 5.0, BASE_DUR + 1.0, small=False)
