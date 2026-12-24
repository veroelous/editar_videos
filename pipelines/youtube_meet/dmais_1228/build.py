"""D+ 28/12/2026 — "3 comportamentos que impedem você de mudar de vida" (vídeo autônomo tirado de "A linha da vida").
Guia do Manoel: Dmais_2026-12-28_Guia_Claude.md (mapa de 14 trechos, tempos da legenda do longo).
- Os trechos vêm da gravação ORIGINAL (não do MP4 do longo), com as mesmas limpezas do longo: sai sem a trilha,
  sem os efeitos sonoros e sem os gráficos do vídeo-mãe. Fala na mesma velocidade do longo (1,15x).
- Sem música e sem efeitos sonoros novos (pedido do guia). Sob os cards finais: o som ambiente da própria sala.
- Gráficos originais em código (estilo16.py): f_linha (linha da vida com 3 espaços), f_barras (orçamento, exemplo
  hipotético), f_termo (termômetro), f_perguntas (cartela de ação).
Uso: python3 build.py → plano.json (depois longo_meet.py plano.json prep/events/frames/render/audio/srt/pack)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from segs import seg_words, runs, G

base = json.load(open(f"{HERE}/../dmais_1222/plano.json"))
SW = seg_words()
# g13: tira a repetição "E a primeira característica de quem vive acima... Assumem a responsabilidade." (fica a 1ª forma)
g13 = SW["g13"]; k0 = next(j for j, w in enumerate(g13) if w["text"] == "E"); k1 = next(j for j, w in enumerate(g13) if j > k0 and w["text"] == "Tem")
SW["g13"] = g13[:k0] + g13[k1:]

spans = []
for k, *_ in G:
    for a, b in runs(SW[k]): spans.append([1, a, b, k, "stage"])
    if k == "g11": spans.append(["card", 2.5, "pausa"])          # respiro para pensar na pergunta
spans += [["card", 8.5, "acao"], ["card", 12.0, "fim"]]           # cartela de ação + tela final (≈20 s para os elementos do YouTube)

ev = []
E = lambda **kw: ev.append(kw)
LIN = lambda: None
D1, D2, D3 = "DESCULPAS", "NEGAÇÃO", "DESVALORIZAR O PRÓPRIO POTENCIAL"
# 01 · cold open
E(k="c_title", t0="f:justificar@g01-0.2", t1="B:g01+0.3", lines=["*justificar*"], size=150)
# 02 · a linha da vida + 1º comportamento
E(k="f_linha", t0="f:Imagina@g02-0.2", t1="f:Imagina@g02+14", items=[])
E(k="c_title", t0="f:identificar@g02-0.3", t1="f:Primeira@g02-0.2", kicker="ao longo do vídeo", lines=["Onde *você* está?"], size=96)
E(k="f_linha", t0="f:desculpas.@g02-2.6", t1="B:g02+0.3", items=[["f:desculpas.@g02", D1]])
# 03 · a culpa é dos outros
E(k="c_list", t0="b:g03-0.1", t1="f:muita@g03-0.4", title="a culpa é de quem?", numbered=False,
  items=[["f:empresa@g03", "da empresa"], ["f:escola@g03", "da escola"], ["f:oportunidade.@g03", "da vida"]])
E(k="f_word", t0="f:Quando@g03-0.2", t1="B:g03+0.3", lines=["Quando quer, dá um jeito.", "*Quando não quer, dá desculpa.*"], size=100)
# 04 · a desculpa não muda nada
E(k="c_title", t0="f:desamassar@g04-1.2", t1="f:desamassar@g04+3.2", kicker="desculpa", lines=["Não desamassa", "*o carro.*"], size=96)
E(k="f_word", t0="f:lavar@g04-1.4", t1="f:lavar@g04+3.6", lines=["A desculpa", "*não lava a louça.*"], size=150)
E(k="c_title", t0="f:relógio.@g04-1.2", t1="f:relógio.@g04+3.0", kicker="chegou atrasado", lines=["Não volta", "*o relógio.*"], size=96)
E(k="c_title", t0="f:salário@g04-2.2", t1="f:Característica@g04-0.3", kicker="não bateu a meta", lines=["Não aumenta", "*o salário.*"], size=96)
# 05 · 2º comportamento
E(k="f_linha", t0="f:Característica@g04-0.2", t1="f:negação.@g05+3.6", items=[["f:Característica@g04-0.2", D1], ["f:negação.@g05", D2]])
E(k="c_versus", t0="f:mente@g05-0.3", t1="B:g05+0.3", left=["realidade", "o que|está acontecendo", "f:nega@g05"], right=["o que eu digo", "um mundo|que não existe", "f:inventa@g05"])
# 06 · negação em casa e no orçamento
E(k="c_versus", t0="f:casa,@g06-1.8", t1="f:casa,@g06+3.2", left=["o que eu digo", "“está tudo|bem em casa”", "f:casa,@g06-1.6"], right=["realidade", "não|está", "f:mas@g06"])
E(k="f_barras", t0="f:ganha@g06-0.4", t1="f:R$599@g06+4.5", t_renda="f:ganha@g06", t_desp="f:Gasta@g06", t_parc="f:R$599@g06", t_def="f:R$599@g06+99")
E(k="f_barras", t0="f:Nessas@g06-0.3", t1="f:Ninguém@g06-0.2", t_renda="f:Nessas@g06-0.3", t_desp="f:Nessas@g06", t_parc="f:599,00@g06-0.6", t_def="f:599,00@g06+0.2",
  nota="e ainda sem gasolina, seguro e pneu")
E(k="f_word", t0="f:Ninguém@g06-0.1", t1="B:g06+0.3", lines=["O carro é bom.", "*O orçamento, não.*"], size=120)
# 07 · 3º comportamento
E(k="f_linha", t0="b:g07-0.1", t1="B:g07+1.6", items=[["b:g07-0.1", D1], ["b:g07-0.1", D2], ["f:inferiorizam@g07", D3]])
# 08 · comparação
E(k="c_title", t0="f:fulano@g08-0.4", t1="f:pronto.@g08-0.3", kicker="“se ele não conseguiu…”", lines=["…que dirá", "*eu?*"], size=110)
E(k="c_title", t0="f:complexo@g08-0.6", t1="B:g08+0.2", lines=["Complexo", "*de inferioridade.*"], size=100)
# 09 · o termômetro
E(k="c_title", t0="f:serve@g09-0.3", t1="f:serve@g09+3.4", kicker="o termômetro", lines=["Mede a", "*temperatura.*"], size=100)
E(k="f_termo", t0="f:Vale@g09-0.4", t1="f:Esses@g09-0.1", vals=[["f:Vale@g09-0.4", 26, ""], ["f:39@g09", 39, ""], ["f:47@g09", 47, ""]])
E(k="f_termo", t0="f:informa:@g09-0.3", t1="f:15@g09+2.0",
  vals=[["f:informa:@g09-0.3", 30, ""], ["f:37@g09", 37, ""], ["f:27@g09", 27, ""], ["f:29,@g09", 29, ""], ["f:15@g09", 15, ""]])
E(k="f_termo", t0="f:calor.@g09-0.5", t1="B:g09+0.4", payoff="B:g09-2.2", payoff_sub="ele só informa.",
  vals=[["f:calor.@g09-0.5", 30, ""], ["f:calor.@g09", 38, "“está calor”"], ["f:ruim.@g09", 33, "“está ruim”"], ["f:crise,@g09", 45, "“estamos em crise”"], ["f:dores,@g09", 41, "“estou com dores”"]])
# 10 · e se for eu?
E(k="c_list", t0="f:Estou@g10-0.3", t1="B:g10+0.5", title="e se for eu?", items=[["f:desculpa.@g10", "desculpas"], ["f:negação.@g10", "negação"], ["f:inferiorizando,@g10", "desvalorizar meu potencial"]], size=42)
# 11 · autodiagnóstico
E(k="c_title", t0="f:justificando.@g11-1.6", t1="B:pausa+0.1", kicker="pense nisso", lines=["O que eu venho", "*justificando?*"], size=96)
# 12 · como sair daqui
E(k="f_linha", t0="f:posso@g12-1.0", t1="f:termostato.@g12-0.6", items=[["f:posso@g12-1.0", D1], ["f:posso@g12-1.0", D2], ["f:posso@g12-1.0", D3]], up="f:posso@g12+0.6", up_text="Como sair daqui?")
E(k="c_title", t0="f:termostato.@g12-0.4", t1="f:termostato.@g12+3.2", kicker="termostato", lines=["Regula a", "*temperatura.*"], size=100)
E(k="c_flow", t0="f:assume@g12-0.3", t1="B:g12+0.1", title="acima da linha", steps=[["f:assume@g12", "assume responsabilidades"], ["f:presta@g12", "presta contas"]])
# 13 · assumir a responsabilidade
E(k="c_title", t0="b:g13-0.1", t1="b:g13+4.4", kicker="acima da linha · 1", lines=["O que está", "*ao meu alcance?*"], size=96)
E(k="c_flow", t0="f:Tem@g13-0.2", t1="f:já@g13-0.4", title="assumir a responsabilidade", steps=[["f:Tem@g13", "desculpas"], ["f:assumo@g13", "próximo passo"]])
# 14 · prestar contas
E(k="c_title", t0="f:Prestam@g14-0.5", t1="f:Prestam@g14+3.6", kicker="acima da linha · 2", lines=["Prestar", "*contas.*"], size=120)
E(k="c_flow", t0="f:assumir@g14-0.3", t1="f:Achar@g14-0.3", title="o próximo passo", steps=[["f:assumir@g14", "decisão pessoal"], ["f:passo@g14", "conversa com alguém de confiança"]])
E(k="c_list", t0="f:Achar@g14-0.2", t1="f:sociedade@g14-1.6", title="alguém", numbered=False,
  items=[["f:idônea,@g14", "idôneo"], ["f:responsável,@g14", "responsável"], ["f:séria@g14", "sério"], ["f:exemplos@g14", "com bons exemplos"]])
E(k="f_word", t0="f:louca,@g14-0.3", t1="B:g14+0.3", lines=["Uma vida sem puxada de orelha", "*pode dar muito errado.*"], size=96)
# cartela de ação + final
E(k="f_perguntas", t0="b:acao", t1="B:acao", kicker="para aplicar hoje",
  items=[["b:acao+0.3", "Qual dos três comportamentos você mais reconhece em si?"], ["b:acao+2.6", "Que pequena ação está ao seu alcance hoje?"], ["b:acao+4.9", "Com quem você pode dividir esse compromisso?"]])
E(k="endcard", t0="b:fim", t1="B:fim", kicker="a linha da vida", lines=["Quer entender a", "Linha da Vida", "*completa?*"], sub="Assista à palestra de 24/12 no canal Desenvolve Mais.")

plan = {k: v for k, v in base.items() if k not in ("spans", "events")}
plan.update(id="dmais1228", tag="Desenvolve Mais · 3 comportamentos", cold_title="Qual é a mentira que você vem contando?",
            light_leak=False, pull_open=1.0, music={"off": True}, sfx=False, roomtone=[1018.69, 1020.97], roomtone_db=6,
            max_dur={"c_": 12.0, "c_flow": 18.0, "c_list": 20.0, "c_versus": 14.0, "c_counter": 15.0, "c_statement": 14.0, "f_word": 6.0,
                     "f_linha": 20.0, "f_termo": 40.0, "f_barras": 30.0, "f_perguntas": 9.0, "f_story": 8.0},
            spans=spans, events=ev)
json.dump(plan, open(f"{HERE}/plano.json", "w"), ensure_ascii=False, indent=1)
print(len(spans), "trechos", len(ev), "eventos")
