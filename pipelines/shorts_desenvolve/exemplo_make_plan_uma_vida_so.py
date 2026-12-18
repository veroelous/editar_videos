import json
WS=json.load(open("edit/transcripts/bruto.json"))["words"]; M={(w["src"],w["i_src"]):j for j,w in enumerate(WS)}
def S(src,i,fw=True):
    for k in (range(i,i+60) if fw else range(i,i-60,-1)):
        if (src,k) in M: return M[(src,k)]
SRC=json.load(open("edit/shorts_src.json")); SP={sid:[[S(s,a),S(s,b,False)] for s,a,b in sp] for sid,sp in SRC.items()}
VT="Existe uma vida só (e você vive como se tivesse várias)"
def card(src,i,dur,l1,l2): return {"at":S(src,i),"dur":dur,"linhas":[[l1,"small"],[l2,"gold"]]}
plan={
 "s1":dict(slug="voce_vive_varias_vidas",kicker="você vive como se tivesse",hero="VÁRIAS VIDAS",tag="uma vida só",cards=[card("seg1",309,5,"a vida não acontece","em departamentos")]),
 "s2":dict(slug="saber_nao_e_fazer",kicker="você sabe o que é",hero="IMPORTANTE",tag="saber × fazer",cards=[card("seg1",574,6,"saber o que é importante","≠ viver o que é importante")]),
 "s3":dict(slug="bem_sucedido_e_insatisfeito",kicker="carreira de sucesso e",hero="INSATISFEITO",tag="uma vida só",cards=[card("seg1",944,5,"eu estou vivendo","a vida que eu quero viver?")]),
 "s4":dict(slug="o_problema_nao_e_o_dinheiro",kicker="o seu problema é",hero="DINHEIRO?",tag="o problema real",cards=[card("seg1",1114,5.5,"tenta resolver o problema","arrumando mais problema")]),
 "s5":dict(slug="perguntas_melhores",kicker="pare de perguntar só",hero="O QUE TÁ ERRADO",tag="perguntas melhores",
          badges=[{"at":S("seg1",1412),"ate":S("seg1",1418),"n":1},{"at":S("seg1",1418),"ate":S("seg1",1425),"n":2},{"at":S("seg1",1425),"ate":S("seg1",1441),"n":3}],
          cards=[card("seg1",1441,5,"uma pergunta certa","vale mais que mil conselhos")]),
 "s6":dict(slug="para_o_manoel_de_20_anos",kicker="o que eu diria ao",hero="MANOEL DE 20",tag="conselho",cards=[card("seg2",75,5,"não deixe de olhar","para si mesmo")]),
 "s7":dict(slug="existe_uma_vida_so",kicker="não existem várias vidas",hero="UMA VIDA SÓ",tag="uma vida só",cards=[card("seg2",377,5,"existe uma vida só","viva por inteiro")]),
 "s8":dict(slug="uma_decisao_pequena",kicker="o poder de uma decisão",hero="PEQUENA",tag="exercício",cards=[card("seg1",1971,5,"uma decisão pequena e consistente","pode revolucionar sua vida")]),
}
for k,v in plan.items(): v["spans"]=SP[k]; v["video_titulo"]=VT
json.dump(plan,open("edit/shorts_plan.json","w"),ensure_ascii=False,indent=1)
open("edit/spans_args.txt","w").write("\n".join(f"{sid}=" + ",".join(f"{a}-{b}" for a,b in v) for sid,v in SP.items()))
# capas: tempo antigo do master → fonte → tempo novo
old=json.load(open("edit/segs_old.json")); new=json.load(open("edit/segs.json"))
def to_src(t,segs):
    o=0
    for s,a,b in segs:
        d=(b-a)/30
        if o<=t<o+d: return s,a/30+(t-o)
        o+=d
def to_master(src,ts,segs):
    o=0; best=None
    for s,a,b in segs:
        d=(b-a)/30
        if s==src and a/30<=ts<b/30: return o+ts-a/30
        if s==src and best is None and a/30>ts: best=o
        o+=d
    return best
C=json.load(open("edit/capas_escolhidas.json")); NC={}
for k,t in C.items():
    s,ts=to_src(t,old); NC[k]=round(to_master(s,ts,new),2)
json.dump(NC,open("edit/capas_escolhidas.json","w")); print("capas", NC)
