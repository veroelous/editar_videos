"""2 vídeos autônomos (~10 min) tirados da pregação "Adoração além da música" (culto 19/01/2025, Seu Missias),
no mesmo formato dos derivados de "A linha da vida": trechos da gravação ORIGINAL (sem os gráficos do longo),
fala em 1,15x, sem música e sem efeitos sonoros novos (som ambiente da igreja sob os cards), identidade Seu Missias
(grafite + Instrument Serif dourado), versículos ARA na tela, cartela de reflexão + tela final de 20 s.
  V1 "Você não precisa largar tudo para servir a Deus" — o tesouro está no trabalho (Mt 6 e Mt 13).
  V2 "Adoração não é só música" — em espírito e em verdade, todos sacerdotes, adorar em tudo (Jo 4, Ap 1, 1Pe 2).
Uso: python3 build.py → plano_v1.json, plano_v2.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from segs import V1, V2, resolve

base = json.load(open(f"{HERE}/../plano.json"))
VERSO = {e["ref"]: e["text"] for e in base["events"] if e["k"] in ("c_verse", "f_verse")}

def plan(vid, V, ev, tag, endk, endl, perg):
    spans = [[1, i, j, blk, "stage"] for blk, i, j in resolve(V)] + [["card", 8.5, "acao"], ["card", 12.0, "fim"]]
    ev = ev + [dict(k="f_perguntas", t0="b:acao", t1="B:acao", kicker="para pensar", items=[["b:acao+0.3", perg[0]], ["b:acao+2.3", perg[1]], ["b:acao+4.3", perg[2]]]),
               dict(k="endcard", t0="b:fim", t1="B:fim", kicker=endk, lines=endl, sub="Assista à pregação completa “Adoração além da música” no canal Seu Missias.")]
    p = {k: v for k, v in base.items() if k not in ("spans", "events")}
    p.update(id=f"culto1901{vid}", tag=tag, cold_title="Abertura", music={"off": True}, sfx=False, light_leak=False,
             roomtone=[2508.55, 2510.96], roomtone_db=10, punch=PUNCH[vid],
             max_dur={"c_": 13.0, "c_flow": 22.0, "c_list": 22.0, "c_versus": 16.0, "c_verse": 16.0, "c_statement": 14.0,
                      "f_word": 6.5, "f_verse": 9.0, "f_perguntas": 9.0, "f_split": 14.0, "f_rota": 16.0, "f_tribos": 18.0, "f_chips": 24.0}, spans=spans, events=ev)
    json.dump(p, open(f"{HERE}/plano_{vid}.json", "w"), ensure_ascii=False, indent=1)
    print(vid, len(spans), "trechos", len(ev), "eventos")

PUNCH = {"v1": ["IPVA", "caixão.", "trabalhando", "mosteiro.", "irônico,", "integral,", "vir?"],
         "v2": ["mentira.", "sacerdotes.", "churrasco.", "fraco.", "tudo.", "fazer.", "adoramos."]}
def V(ref, blk, t0=None, t1=None): return dict(k="c_verse", t0=t0 or f"b:{blk}", t1=t1 or f"B:{blk}+0.3", ref=ref, text=VERSO[ref])
def FV(ref, t0, t1): return dict(k="f_verse", t0=t0, t1=t1, ref=ref, text=VERSO[ref])

e1 = [dict(k="c_title", t0="f:IPVA@h1-0.3", t1="B:h1+0.2", kicker="Mateus 6", lines=["E os", "*boletos?*"], size=130),
      V("Mateus 6:20-21", "a1"),
      dict(k="f_split", t0="f:terreno@a2-0.3", t1="B:a2+0.6", pal="missias", bar=False, lk="tesouro terreno", lv="FICA|AQUI", rk="tesouro no céu", rv="VAI|COM VOCÊ", vsize=120),
      dict(k="c_title", t0="f:caixão.@a3-1.6", t1="B:a3+0.3", kicker="tesouro terreno", lines=["O que você não leva", "*no caixão.*"], size=92),
      dict(k="c_title", t0="f:investe@a4-0.3", t1="f:investe@a4+4.6", kicker="a pergunta", lines=["Como se investe", "*no céu?*"], size=104),
      V("Mateus 6:22-23", "a5"),
      dict(k="f_word", t0="b:a6-0.1", t1="b:a6+4.4", lines=["Onde estão", "*os seus olhos?*"], size=130),
      dict(k="c_list", t0="f:mesma@a7-0.3", t1="f:motivação@a7-0.8", title="é a mesma pessoa", numbered=False,
           items=[["f:pai,@a7", "o pai"], ["f:marido,@a7", "o marido"], ["f:profissional.@a7", "o profissional"], ["f:ministro@a7", "o ministro na igreja"]]),
      dict(k="c_title", t0="f:motivação@a7-0.6", t1="B:a7+0.3", kicker="a pergunta", lines=["Onde está a motivação", "*do seu coração?*"], size=84),
      V("Mateus 13:44", "b2"),
      dict(k="c_title", t0="f:corretor?@b4-0.4", t1="b:b5+0.2", kicker="versículo 44", lines=["Profissão:", "*corretor.*"], size=110),
      V("Mateus 13:45-46", "b5", t0="b:b5+0.4", t1="f:Quem@b5-0.3"),
      dict(k="c_versus", t0="f:Joalheiro?@b5-0.8", t1="B:b5+0.3", left=["versículo 44", "o|corretor", "f:corretor@b5"], right=["versículos 45 e 46", "o|joalheiro", "f:Joalheiro?@b5"]),
      dict(k="f_word", t0="f:trabalhando@b6-0.6", t1="f:trabalhando@b6+4.0", lines=["Eles estavam", "*trabalhando.*"], size=130),
      dict(k="f_word", t0="f:exercendo@b6-1.2", t1="f:exercendo@b6+4.4", lines=["Encontraram o tesouro", "*exercendo a profissão.*"], size=100),
      dict(k="c_title", t0="b:c1-0.1", t1="b:c1+4.4", lines=["O tesouro está", "*no seu dia a dia.*"], size=96),
      dict(k="c_title", t0="f:entregar@c1-0.6", t1="f:entregar@c1+4.4", kicker="o corretor", lines=["Vende a casa", "*e entrega Jesus.*"], size=100),
      dict(k="c_title", t0="b:c2-0.1", t1="b:c2+4.4", kicker="não é à toa", lines=["Deus te deixou", "*onde você está.*"], size=96),
      dict(k="f_rota", t0="f:pessoas@c2-0.4", t1="f:sementinha@c2+5.4", t_car="f:pessoas@c2+0.6", t_seed="f:sementinha@c2", dur=9, kicker="do ponto A ao ponto B"),
      dict(k="c_title", t0="f:sonho@d1-0.6", t1="f:sonho@d1+5.0", kicker="anotado na Bíblia", lines=["“Meu maior sonho:", "*o ministério integral.*”"], size=84),
      dict(k="f_word", t0="f:vendo@d1-0.4", t1="f:vendo@d1+4.8", lines=["Eu já estou", "*no ministério integral.*"], size=110),
      dict(k="f_word", t0="f:vir?@d2-0.4", t1="f:vir?@d2+3.4", lines=["Quer", "*vir?*"], size=170),
      dict(k="c_versus", t0="f:preocupação@a6-1.0", t1="B:a6+0.3", left=["olhos maus", "na preocupação|material", "f:preocupação@a6"], right=["olhos bons", "em juntar|tesouros no céu", "f:bom,@a6"]),
      dict(k="c_title", t0="f:começou@b6-0.3", t1="f:começou@b6+4.2", kicker="lembra?", lines=["Juntar tesouros", "*no céu.*"], size=104),
      dict(k="c_title", t0="f:culto.@b6-0.6", t1="f:culto.@b6+4.2", kicker="a parábola não diz", lines=["“Estavam", "*no culto.*”"], size=120),
      dict(k="c_list", t0="f:parar@c1-0.6", t1="f:entregar@c1-0.8", title="o que ele não fez", numbered=False, strike="f:posso@c1",
           items=[["f:parar@c1", "parar tudo"], ["f:teologia,@c1", "fazer teologia"], ["f:país,@c1", "ir para outro país"]], size=44),
      dict(k="c_title", t0="f:arca@c1-0.4", t1="B:c1+0.3", lines=["A arca já está", "*cheia de bicho.*"], size=104),
      dict(k="f_word", t0="f:adorar.@c2-1.8", t1="f:adorar.@c2+2.4", lines=["“Ser Uber", "*não é adorar”?*"], size=130),
      dict(k="c_title", t0="f:sério@c2-0.3", t1="B:c2+0.3", kicker="ironia", lines=["É sério que você", "*pensa assim?*"], size=96),
      dict(k="c_versus", t0="f:escrita@d1-0.3", t1="f:vendo@d1-0.6", left=["o Manoel de antes", "largar tudo|pelo ministério", "f:escrita@d1"], right=["o Manoel de agora", "já estou no|ministério", "f:agora@d1"]),
      dict(k="c_title", t0="f:arcanjo@d1-0.3", t1="f:arcanjo@d1+5.0", kicker="não precisa", lines=["Nenhum arcanjo", "*vai descer na sua sala.*"], size=84),
      dict(k="c_title", t0="b:d3-0.1", t1="B:d3+0.4", lines=["Eu já encontrei", "*esse tesouro.*"], size=104)]
plan("v1", V1, e1, "Seu Missias · o tesouro no caminho", "seu missias", ["O tesouro", "*está no caminho.*"],
     ["Onde estão os seus olhos?", "Onde Deus te colocou hoje?", "Como levar Jesus para o seu trabalho esta semana?"])

e2 = [dict(k="f_word", t0="b:h1-0.1", t1="B:h1+0.2", lines=["Adoração é igual a música?", "*É mentira.*"], size=110),
      dict(k="c_list", t0="b:h2-0.1", t1="B:h2+0.4", title="você adora a Deus", numbered=False,
           items=[["f:comprando@h2", "comprando e vendendo uma casa"], ["f:negociando@h2", "negociando uma joia"], ["f:passando@h2", "passando um pano de chão"]], size=42),
      V("João 4:23-24", "a2"),
      dict(k="c_title", t0="f:começou@b1-0.3", t1="f:começou@b1+4.4", kicker="em algum momento da história", lines=["Quem começou", "*essa conversa?*"], size=100),
      dict(k="c_title", t0="f:levitas@b2-0.5", t1="b:b4-0.2", lines=["Os levitas são", "*o grupo de louvor?*"], size=96),
      dict(k="c_list", t0="f:erradas.@b4-1.0", t1="f:erradas.@b4+9", title="as duas coisas estão erradas", strike="f:erradas.@b4+5.5",
           items=[["f:Adoração@b4", "adoração = música"], ["f:levit@b4", "levitas = grupo de louvor"]], size=44),
      dict(k="f_tribos", t0="f:doze@c1-0.3", t1="B:c1+0.3", t_levi="f:Levi,@c1"),
      dict(k="c_title", t0="f:milhões@c2-0.4", t1="f:milhões@c2+4.4", kicker="uma igreja de", lines=["2 milhões", "*de pessoas.*"], size=120),
      dict(k="f_word", t0="b:c3-0.1", t1="B:c3+0.5", lines=["Veio o", "*Novo Testamento.*"], size=130),
      dict(k="f_tribos", t0="f:sacerdotes.@c4-2.2", t1="f:sacerdotes.@c4+5.0", t_levi="f:sacerdotes.@c4-2.2", t_todos="f:sacerdotes.@c4-0.2", cap_levi="antes: só uma tribo"),
      V("Apocalipse 1:5-6", "c4", t0="b:c4+3.6"),
      V("1 Pedro 2:9-10", "c5", t0="b:c5+3.6"),
      dict(k="c_title", t0="b:d1-0.1", t1="b:d1+4.6", kicker="ser sacerdote", lines=["Envolve todas", "*as áreas da sua vida.*"], size=88),
      dict(k="f_word", t0="f:puder@d1-0.6", t1="f:puder@d1+5.4", lines=["Se não pode ser quem você é ali,", "*não deveria estar ali.*"], size=92),
      dict(k="c_title", t0="b:d2-0.2", t1="B:d2+1.6", lines=["Seja quem", "*você é.*"], size=130),
      dict(k="c_title", t0="b:d3+1.4", t1="b:d3+5.6", lines=["Lugares, pessoas,", "*situações.*"], size=104),
      dict(k="c_title", t0="f:fraco.@d3-0.6", t1="f:fraco.@d3+4.0", kicker="uma vez me chamaram", lines=["Eu estava", "*fraco.*"], size=130),
      dict(k="f_word", t0="f:Pai@e1-0.3", t1="B:e1+0.3", lines=["O Pai procura", "*por adoradores.*"], size=120),
      dict(k="f_chips", t0="b:e2-0.1", t1="f:respira@e2-1.8", center="ADORAÇÃO",
           items=[["f:comprando@e2", "vender uma casa"], ["f:negociando@e2", "negociar uma joia"], ["f:passando@e2", "passar pano no chão"],
                  ["f:churrasco,@e2", "fazer um churrasco"], ["f:família@e2", "almoçar com a família"], ["f:mecânico,@e2", "levar o carro ao mecânico"]]),
      FV("Salmo 150:6", "f:respira@e2-1.6", "f:respira@e2+5.0"),
      FV("1 Coríntios 10:31", "f:honra@e2-1.4", "f:honra@e2+6.0"),
      dict(k="c_title", t0="f:panela@e2-0.4", t1="f:panela@e2+4.4", lines=["Até uma panela de arroz", "*para a glória de Deus.*"], size=84),
      dict(k="f_word", t0="f:certo@e2-1.8", t1="f:certo@e2+2.2", lines=["Eu quero", "*tudo.*"], size=170),
      dict(k="c_list", t0="f:sabe@f1-0.3", t1="f:açúcar.@f1+0.8", title="a gente sabe que tem que…", numbered=False,
           items=[["f:água@f1", "beber água"], ["f:exercício.@f1", "fazer exercício"], ["f:açúcar.@f1", "cortar o açúcar"]], size=44),
      dict(k="f_word", t0="f:açúcar.@f1+0.9", t1="f:açúcar.@f1+4.9", lines=["O difícil", "*é fazer.*"], size=150),
      FV("Filipenses 2:13", "f:querer@f1-1.8", "f:querer@f1+5.4"),
      dict(k="c_title", t0="b:f2-0.1", t1="B:f2+0.8", lines=["Com a nossa vida,", "*nós te adoramos.*"], size=100)]
plan("v2", V2, e2, "Seu Missias · adoração não é só música", "seu missias", ["Adoração", "*é a vida inteira.*"],
     ["Onde você adora a Deus durante a semana?", "Em que lugar você não consegue ser quem você é?", "O que você sabe que precisa fazer e ainda não faz?"])
