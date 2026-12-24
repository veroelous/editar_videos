"""D+ 31/12/2026 — "Como assumir o controle da sua vida" (vídeo autônomo tirado de "A linha da vida").
Guia do Manoel: GUIA_DO_MANOEL.md (16 trechos, tempos da legenda do longo).
- Trechos da gravação ORIGINAL com as limpezas do longo (sem trilha, efeitos ou gráficos do vídeo-mãe); fala em 1,15x.
- Sem música e sem efeitos sonoros novos; sob os cards finais, o som ambiente da sala.
- Navio (10–12): sem reconstruir a história. Contexto visual com os desenhos do navio e da cabine já feitos para o
  vídeo-mãe (pipelines/animacao/cruzeiro), com cartelas tiradas da própria fala; o trecho para antes de
  "de acordo com o exemplo aqui da história".
- Gráficos novos (estilo16.py): f_split (47°/18°), f_mede_regula (termômetro → termostato), f_pontos (20 → 60 contatos),
  f_pratos, f_fluxo; reaproveita f_perguntas e os blocos de coluna.
Uso: python3 build.py → plano.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from segs import seg_words, runs, G

base = json.load(open(f"{HERE}/../dmais_1222/plano.json"))
CZ = "/home/user/editar_videos/brutos/dmais_1222/edit/cruzeiro"
SW = seg_words()
spans = []
for k, *_ in G:
    for a, b in runs(SW[k]): spans.append([1, a, b, k, "stage"])
spans += [["card", 8.5, "acao"], ["card", 12.0, "fim"]]

ev = []
E = lambda **kw: ev.append(kw)
# 01–03 · gancho: 47° lá fora, 18° aqui dentro
E(k="f_split", t0="f:47@g01-0.3", t1="B:g02+0.2")
E(k="f_split", t0="b:g03-0.1", t1="f:Vamos@g03-0.1", focus="b:g03", t_text="b:g03+0.8", text="O QUE VOCÊ PODE REGULAR?")
# 04 · termômetro mede, termostato regula
E(k="f_mede_regula", t0="f:termômetro.@g04-0.4", t1="f:termostato.@g04+4.2", t_regula="f:termostato.@g04")
# 05 · circunstâncias × respostas
E(k="c_versus", t0="f:famílias@g05-0.2", t1="f:famílias@g05+11", left=["circunstâncias externas", "a família,|a crise,|a empresa", "f:famílias@g05"], right=["respostas possíveis", "o meu|ambiente interno", "f:minha@g05"])
E(k="c_title", t0="f:interno,@g05-1.6", t1="f:interno,@g05+3.4", kicker="o termostato", lines=["O seu", "*ambiente interno.*"], size=104)
E(k="c_list", t0="f:empresa@g05-0.3", t1="B:g05+0.3", title="onde você estiver", numbered=False,
  items=[["f:empresa@g05", "outra empresa"], ["f:bem.@g05", "tudo bem: 18°"], ["f:ruim.@g05", "tudo ruim: 18°"]])
# 06 · limite
E(k="c_title", t0="f:Não@g06-0.2", t1="f:Não@g06+4.6", kicker="limite", lines=["Aqui, *não.*"], size=130)
# 07 · modelo mental: pensamento → decisão → ação
E(k="c_title", t0="f:mindset?@g07-0.3", t1="f:mindset?@g07+4.2", kicker="mindset", lines=["Modelo", "*mental.*"], size=120)
E(k="c_flow", t0="f:configuro.@g07-1.4", t1="B:g07+0.4", title="o controle remoto", steps=[["f:configuro.@g07-1.2", "pensamento"], ["f:configurar@g07", "decisão"], ["f:temperatura@g07", "ação"]])
# 08 · 20 → 60 contatos
E(k="f_pontos", t0="f:20@g08-0.4", t1="f:Agora@g08-0.2", t20="f:20@g08", t60="f:20@g08+999", t3="f:20@g08+999", nota="Hipótese: mesma taxa de conversão (5%)")
E(k="f_pontos", t0="f:teoricamente@g08-0.3", t1="f:triplicar@g08-0.4", t20="f:teoricamente@g08-0.3", t60="f:teoricamente@g08+2.2", t3="f:três.@g08", nota="Hipótese: mesma taxa de conversão (5%)")
E(k="c_title", t0="f:emprego,@g08-1.6", t1="B:g08+0.3", lines=["Mudar ações", "*pode mudar resultados.*"], size=88)
# 09 · não é fácil, a fila da padaria
E(k="c_title", t0="f:fácil.@g09-0.3", t1="f:fácil.@g09+3.4", lines=["Não é", "*fácil.*"], size=130)
E(k="c_list", t0="f:fila@g09-0.3", t1="f:Pelo@g09+0.6", title="na fila da padaria", numbered=False,
  items=[["f:chover@g09", "“vai chover…”"], ["f:Árvore,@g09", "“cai árvore…”"], ["f:amassado@g09", "“seu carro já era…”"]])
E(k="c_title", t0="f:impossível.@g09-2.4", t1="B:g09+0.3", lines=["Mas não é", "*impossível.*"], size=110)
# 10–12 · a vida como um navio
E(k="f_story", t0="b:g10+0.1", t1="f:passageiros.@g10+0.6", img=f"{CZ}/c1.png", kicker="a vida como um navio", lines=["Esse navio", "*é o mundo.*"], size=72)
E(k="f_story", t0="f:Tem@g10-0.2", t1="f:Tem@g10+5.6", img=f"{CZ}/c3.png", kicker="enquanto isso", lines=["Tem gente", "*que fica na cabine.*"], size=66)
E(k="c_list", t0="f:Perder@g11-0.3", t1="B:g11+0.4", title="o que fica para depois", numbered=False,
  items=[["f:aniversário,@g11", "a festa de aniversário"], ["f:noivado,@g11", "o noivado"], ["f:amigos@g11", "os amigos e a família"]])
E(k="c_title", t0="f:chutar@g12-0.4", t1="B:g12+0.5", kicker="o cruzeiro que é a vida", lines=["Abrir a porta", "*da cabine.*"], size=100)
# 13 · escolhas e pratos
E(k="c_versus", t0="f:esforço.@g13-1.0", t1="f:automática.@g13+3.0", left=["escolher", "exige|esforço", "f:esforço.@g13"], right=["não escolher", "vem|sozinho", "f:automática.@g13"])
E(k="f_pratos", t0="f:malabarista@g13-0.4", t1="f:Gente,@g13+0.6", t_para="f:parar@g13", t_cai="f:cai@g13", t_txt="f:cai@g13+1.4")
E(k="f_pratos", t0="f:Parei.@g13-0.2", t1="B:g13+0.2", t_para="f:Parei.@g13-0.2", t_cai="f:Cai.@g13", t_txt="f:Cai.@g13+0.6", fall=1)
# 14 · virar e escolher outra direção
E(k="f_fluxo", t0="b:g14-0.1", t1="B:g14+0.3", t_vira="f:virar@g14")
# 15 · legado: só ele na tela
# 16 · modelo mental → ação → resultado
E(k="c_flow", t0="b:g16-0.1", t1="f:Quem@g16-0.2", title="o ciclo", steps=[["b:g16", "modelo mental"], ["f:ações.@g16", "ação"], ["f:resultados@g16", "resultado"]])
# cartela de ação + final
E(k="f_perguntas", t0="b:acao", t1="B:acao", kicker="para começar",
  items=[["b:acao+0.3", "O que não depende de mim?"], ["b:acao+2.3", "O que está ao meu alcance?"], ["b:acao+4.3", "Que ação vou iniciar nos próximos dias?"]])
E(k="endcard", t0="b:fim", t1="B:fim", kicker="a linha da vida", lines=["A mudança começa", "*na próxima escolha.*"], sub="Assista também: 3 comportamentos que impedem você de mudar de vida.")

plan = {k: v for k, v in base.items() if k not in ("spans", "events")}
fix = dict(plan.get("fix", {})); fix["apagar"] = "pagar"
plan.update(id="dmais1231", tag="Desenvolve Mais · assumir o controle", cold_title="47° lá fora, 18° aqui dentro",
            light_leak=False, pull_open=1.0, music={"off": True}, sfx=False, roomtone=[1018.69, 1020.97], roomtone_db=6, fix=fix,
            max_dur={"c_": 12.0, "c_flow": 18.0, "c_list": 20.0, "c_versus": 14.0, "c_statement": 14.0, "f_word": 6.0, "f_story": 8.0,
                     "f_split": 14.0, "f_mede_regula": 22.0, "f_pontos": 40.0, "f_pratos": 26.0, "f_fluxo": 16.0, "f_perguntas": 9.0},
            spans=spans, events=ev)
json.dump(plan, open(f"{HERE}/plano.json", "w"), ensure_ascii=False, indent=1)
print(len(spans), "trechos", len(ev), "eventos")
