# Trechos dos 2 vídeos derivados de "Adoração além da música" (culto 19/01/2025), tempos da gravação ORIGINAL.
# Cada trecho: (blk, ~início mm:ss, frase de início, ~fim mm:ss, frase de fim). Índices em culto.json.
import json, re
W = json.load(open("/home/user/editar_videos/brutos/culto_1901/edit/transcripts/culto.json"))["words"]
def n(s): return re.sub(r"[^\wà-ú]", "", s.lower())
NW = [n(w["text"]) for w in W]
def t(s): m, r = s.split(":"); return int(m) * 60 + float(r)
def find(ph, near):
    p = [n(x) for x in ph.split()]
    hits = [i for i in range(len(W) - len(p) + 1) if NW[i:i + len(p)] == p and abs(W[i]["start"] - near) < 45]
    assert hits, (ph, near)
    return min(hits, key=lambda i: abs(W[i]["start"] - near))
V1 = [("h1", "36:41", "Mas, Manu, como que a gente vive", "37:07", "vir me mandar dinheiro?"),
      ("a1", "29:47", "Que diz assim, mas ajuntai", "30:20", "também o teu coração."),
      ("a2", "30:26", "Para juntar tesouro no céu,", "30:44", "fácil de identificar."),
      ("a3", "31:20", "Não estou falando que é proibido ter,", "31:43", "no caixão é terreno."),
      ("a4", "31:58", "o que é o tesouro no céu?", "32:34", "Não sei. Você sabe?"),
      ("a5", "33:06", "Vamos ler o 22 e o 23", "33:40", "grandes trevas serão."),
      ("a6", "36:05", "Onde estão os teus olhos?", "36:41", "em juntar tesouros no céu."),
      ("a7", "37:07", "Não, é você mesmo que vai", "37:40", "Ou juntar tesouros no céu."),
      ("b1", "37:41", "Mateus 13. E é tremendo Jesus,", "38:08", "e ele vai revelando."),
      ("b2", "38:15", "O 44 que diz.", "38:50", "compra aquele campo."),
      ("b3", "40:31", "Muito provavelmente essas pessoas", "40:43", "para esse tipo de gente."),
      ("b4", "41:00", "Ah, e quem trabalha no imobiliário", "41:10", "O corretor?"),
      ("b5", "41:21", "versículo 45.", "42:20", "e vender por outro."),
      ("b6", "43:12", "olha que interessante.", "44:47", "É isso que está falando."),
      ("c1", "47:47", "O tesouro você vai encontrar", "49:01", "já está cheia de bicho."),
      ("c2", "50:41", "Você foi convertido lá", "51:37", "eu estou irônico, né?"),
      ("d1", "52:13", "Eu tenho nessa Bíblia aqui", "53:37", "Já estou servindo."),
      ("d2", "53:44", "O negócio é simples.", "54:01", "Vem para o meu jeito."),
      ("d3", "55:43", "eu já estou, já olhei para Jesus", "55:52", "já encontrei esse tesouro.")]
V2 = [("h1", "58:13", "Adoração é igual a música,", "58:21", "o que é uma mentira."),
      ("h2", "70:43", "Você adora a Deus comprando", "70:55", "um pano de chão aqui na igreja."),
      ("a1", "56:04", "Vamos ler João capítulo 4.", "56:12", "versículo 23 e 24."),
      ("a2", "56:31", "Mas vem a hora", "57:06", "uma vida de adoração."),
      ("b1", "57:41", "Em algum momento da história,", "58:21", "o que é uma mentira."),
      ("b2", "58:22", "E a mesma coisa,", "58:33", "são quem na igreja?"),
      ("b3", "58:41", "Os músicos na igreja são os levitas.", "58:46", "Os músicos na igreja são os levitas."),
      ("b4", "58:48", "Porque as duas coisas estão erradas.", "59:36", "não são o grupo de louvor."),
      ("c1", "59:37", "Por quê? Porque Deus lá atrás", "60:22", "no tabernáculo."),
      ("c2", "60:46", "A gente está falando de uma organização", "61:33", "essa tribo."),
      ("c3", "61:33", "O Velho Testamento, ele acabou", "61:40", "e veio o novo."),
      ("c4", "61:53", "Apocalipse 1, versículos 5 e 6.", "62:58", "Amém."),
      ("c5", "63:01", "Primeira carta de Pedro, capítulo 2,", "64:03", "agora alcançastes misericórdia."),
      ("d1", "64:04", "Entenda que ser um sacerdote,", "65:20", "nesse churrasco."),
      ("d2", "65:45", "Você tem que ser quem você é.", "65:47", "Você tem que ser quem você é."),
      ("d3", "66:53", "Agora você entende que tem lugares,", "67:53", "não vai dar certo eu ir lá."),
      ("e1", "70:25", "entenda em nome de Jesus, de uma vez por todas.", "70:42", "O Pai procura por adoradores."),
      ("e2", "70:43", "Você adora a Deus comprando", "73:06", "vai ser melhor."),
      ("f1", "78:27", "O difícil é colocar em prática.", "79:22", "Obrigado, meu Pai, por isso."),
      ("f2", "81:10", "além da música,", "81:16", "Com a nossa vida nós te adoramos.")]
def resolve(V):
    out = []
    for blk, a, sp, b, ep in V:
        i = find(sp, t(a)); j = find(ep, t(b)) + len(ep.split()) - 1
        assert j >= i, (blk, sp, ep)
        out.append((blk, i, j))
    return out
if __name__ == "__main__":
    for name, V in (("V1", V1), ("V2", V2)):
        tot = 0
        for blk, i, j in resolve(V):
            d = W[j]["end"] - W[i]["start"]; tot += d
            print(f"{name} {blk} {W[i]['start']:7.1f}-{W[j]['end']:7.1f} {d:5.1f}s | {' '.join(w['text'] for w in W[i:j+1])[:150]}")
        print(name, "fala ~", round(tot / 1.15 / 60, 2), "min em 1,15x\n")
