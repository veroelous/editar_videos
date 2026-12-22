"""textos.py <pasta_capas> <saida.html>: gera o arquivo de textos (.md, nesta pasta) e a página com botões copiar/baixar."""
import base64, html, json, os, sys
FONE, WA = "(12) 99133-7474", "https://wa.me/5512991337474?text="
FONTE = '🎤 Trecho da palestra "A linha da vida", gravada no início de 2018.'
V = [  # ordem de postagem: arquivo, nome, dia, título, texto, pergunta, palavra, palavra na url, hashtags
 ("01_termometro_ou_termostato", "Termômetro ou termostato", "28/12 (segunda), depois das 19h", "Você é termômetro ou termostato? 🌡️ #mindset #shorts",
  "Lá fora está pegando fogo. Mas aqui dentro está 18 graus. 🌡️ O termômetro só informa a temperatura. O termostato controla o ambiente onde ele está, independente do que acontece lá fora.",
  "E você, é termômetro ou termostato? Responde com uma palavra 👇", "TERMOSTATO", "TERMOSTATO", "#mindset #inteligenciaemocional #desenvolvimentopessoal #desenvolvemais"),
 ("02_a_desculpa_nao_lava_a_louca", "A desculpa não lava a louça", "29/12 (terça)", "A desculpa não lava a louça 🍽️ #desenvolvimentopessoal #shorts",
  "Quando a gente quer, dá um jeito. Quando não quer, dá desculpa. 🍽️ A desculpa não desamassa o carro, não lava a louça e não aumenta o salário.",
  "Qual desculpa você mais usa? Conta aqui 👇", "DESCULPA", "DESCULPA", "#desenvolvimentopessoal #mindset #autorresponsabilidade #desenvolvemais"),
 ("03_carro_de_599_por_mes", "O carro de R$ 599", "30/12 (quarta)", '"É só R$ 599 por mês" 🚗💸 #financaspessoais #shorts',
  'Ganha R$ 1.500, gasta R$ 1.900… e ainda quer comprar o carro "porque é só R$ 599 por mês". 🚗💸 Isso tem nome: viver em negação.',
  "Marca aqui aquele amigo que precisa ver isso 👇", "NEGAÇÃO", "NEGA%C3%87%C3%83O", "#financaspessoais #dividas #mindset #desenvolvemais"),
 ("04_nao_siga_a_boiada", "Não siga a boiada", "31/12 (quinta)", "Pague suas contas e morra? 🐂 #mindset #shorts",
  "Acompanhar a boiada é fácil: qualquer faculdade, qualquer emprego, pague suas contas e… pronto. Sair da boiada exige esforço. Mas é pra lá que eu quero ir. 🐂",
  "E você, está indo com a boiada ou contra ela? 👇", "BOIADA", "BOIADA", "#mindset #proposito #legado #desenvolvemais"),
 ("05_qual_e_a_sua_mentira", "Qual é a sua mentira", "01/01 (sexta)", "Qual é a mentira que você vem contando? 🤥 #autorresponsabilidade #shorts",
  "Qual é a mentira que você vem contando para justificar a vida que você tem? 🤥 O lado bom: se fui eu que deixei a minha vida assim, só depende de mim para ela melhorar.",
  "Escreve aqui embaixo, sem medo 👇", "MENTIRA", "MENTIRA", "#autorresponsabilidade #mindset #mudancadevida #desenvolvemais"),
 ("06_pessimista_da_fila_da_padaria", "O pessimista da fila da padaria", "02/01 (sábado)", "Todo mundo tem esse pessimista na fila 😩 #humor #shorts",
  'Você só quer pagar o pão… e a pessoa da frente já começa: "vai chover, vai cair galho, seu carro já deve estar amassado". 😩 É difícil se manter ali em cima. Mas não é impossível.',
  "Marca aqui quem é o pessimista da sua fila 👇", "ACIMA", "ACIMA", "#mindset #positividade #desenvolvimentopessoal #desenvolvemais"),
 ("07_triplicar_sem_trocar_de_emprego", "Triplicar sem trocar de emprego", "03/01 (domingo)", "Dá pra triplicar sem trocar de emprego? 📈 #mindset #shorts",
  "Mesmo emprego, mesmo chefe, mesmo lugar. 📈 A cada 20 ligações, 1 venda. E se eu cortar o que rouba o meu tempo e fizer 60? Pela mesma conta, são 3 vendas. O que muda primeiro é aqui dentro.",
  'Qual é o seu "ladrão de tempo" hoje? 👇', "MINDSET", "MINDSET", "#mindset #produtividade #vendas #desenvolvemais"),
 ("08_se_voce_parar_cai", "Se você parar, cai", "04/01 (segunda)", "Se você parar, cai 🍽️ #mindset #shorts",
  "A escolha ruim é automática: se você não escolhe a boa, a ruim já vem. 🍽️ É como girar pratos: no dia em que você para de cuidar do estudo, da família e da saúde… cai.",
  "Qual prato você deixou parar de girar? 👇", "PRATOS", "PRATOS", "#mindset #disciplina #equilibrio #desenvolvemais"),
]
yt = lambda v: f"{v[4]}\n\n{v[5]}\n\n{FONTE}\n▶ Vídeo completo no @CanalDesenvolveMais\n💬 Me chama no WhatsApp {FONE} e escreve {v[6]}:\n{WA}{v[7]}\n\n{v[8]}"
ig = lambda v: f"{v[4]}\n\n{v[5]}\n\n{FONTE}\n▶ Palestra completa no YouTube, no canal Desenvolve Mais\n💬 Me chama no WhatsApp {FONE} e escreve {v[6]}\n\n{v[8]}"
md = """# Textos para publicar: 8 curtos de "A linha da vida"

- Um por dia, de 28/12/2026 a 04/01/2027, na ordem abaixo.
- O primeiro sai **depois das 19h de 28/12**, quando o vídeo completo entra no ar.
- No YouTube, marque em cada Short o "Vídeo relacionado": *Como mudar de vida: pare de ser termômetro e vire termostato*.
- A capa é o primeiro quadro do vídeo. No Instagram, você também pode subir a imagem da capa.

"""
for v in V:
    md += f"---\n\n## {v[0][:2]}. {v[1]}\n\n**Dia:** {v[2]}  \n**Vídeo:** `{v[0]}.mp4`  \n**Capa:** `{v[0]}_capa.jpg`\n\n### YouTube Shorts\n\n**Título**\n\n```\n{v[3]}\n```\n\n**Descrição**\n\n```\n{yt(v)}\n```\n\n### Instagram (Reels)\n\n**Legenda**\n\n```\n{ig(v)}\n```\n\n"
    assert len(v[3]) <= 100
NOME = "Textos para publicar - Curtos A linha da vida.md"
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), NOME), "w").write(md)
e = html.escape
capa = lambda v: "data:image/jpeg;base64," + base64.b64encode(open(f"{sys.argv[1]}/{v[0]}_mini.jpg", "rb").read()).decode()
bloco = lambda r, t, i: f'<div class="b"><div class="h"><h3>{r}</h3><button data-c="{i}">Copiar</button></div><pre id="{i}">{e(t)}</pre></div>'
faixa = "".join(f'<a href="#v{v[0][:2]}"><img src="{capa(v)}" alt="Capa: {e(v[1])}"><span>{v[2].split(" ")[0]}</span></a>' for v in V)
secs = "".join(f'<section id="v{v[0][:2]}"><div class="lado"><img src="{capa(v)}" alt=""></div><div><h2>{e(v[1])}</h2><p>{v[2]}<br><code>{v[0]}.mp4</code></p>'
  + bloco("Título do YouTube", v[3], "t" + v[0][:2]) + bloco("Descrição do YouTube", yt(v), "y" + v[0][:2]) + bloco("Legenda do Instagram", ig(v), "i" + v[0][:2]) + "</div></section>" for v in V)
open(sys.argv[2], "w").write(f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>Curtos A linha da vida</title>
<meta name="claude:search" content="Textos prontos para publicar oito vídeos curtos no YouTube Shorts e no Instagram: título, descrição, legenda e dia de cada um. A pessoa copia cada texto com um botão ou baixa o arquivo .md. Mostra as capas numa faixa azul, em ordem de postagem.">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap"><style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#0b1124);--ink:light-dark(#0e1426,#eef2ff);--box:light-dark(#eef2ff,#172144)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}}
header{{background:#2459e0;color:#fff;padding:36px 0 28px}}header>div,main{{max-width:1080px;margin:auto;padding:0 20px}}
h1{{font-size:clamp(32px,6vw,50px);line-height:1.05;font-weight:800;margin:0 0 12px;text-wrap:balance}}header p{{max-width:62ch;margin:0 0 20px}}
button{{font:600 16px Inter,system-ui,sans-serif;min-height:44px;padding:0 18px;border:0;border-radius:10px;background:#ffd34d;color:#0e1426;cursor:pointer}}button:focus-visible,a:focus-visible{{outline:3px solid #ffd34d;outline-offset:3px}}
.fx{{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:10px;margin-top:26px}}.fx a{{color:#fff;text-decoration:none;text-align:center;font-weight:600;font-size:14px}}img{{width:100%;border-radius:10px;display:block}}
section{{display:grid;grid-template-columns:220px minmax(0,1fr);gap:32px;padding:44px 0;border-bottom:2px solid var(--box)}}h2{{font-size:30px;line-height:1.1;margin:0 0 8px}}h3{{font-size:16px;margin:0}}code{{overflow-wrap:anywhere;font-size:14px}}
.h{{display:flex;justify-content:space-between;align-items:center;gap:12px;margin:18px 0 8px}}pre{{margin:0;padding:16px;border-radius:12px;background:var(--box);white-space:pre-wrap;overflow-wrap:anywhere;font:inherit}}
@media(max-width:700px){{.fx{{grid-template-columns:repeat(4,minmax(0,1fr))}}section{{grid-template-columns:minmax(0,1fr);gap:18px}}.lado{{max-width:150px}}}}
</style></head><body><header><div><h1>Oito curtos, um por dia</h1><p>De 28/12 a 04/01, nesta ordem. O primeiro sai depois das 19h, quando a palestra completa entra no ar. No YouTube, marque a palestra como "Vídeo relacionado" em cada Short.</p><button id="md" hidden>Baixar todos os textos (.md)</button> <button data-c="todo">Copiar tudo</button><pre id="todo" hidden></pre><div class="fx">{faixa}</div></div></header><main>{secs}</main><script>{{
const M={json.dumps(md, ensure_ascii=False).replace("<", chr(92) + "u003c")},N={json.dumps(NOME)};document.getElementById('todo').textContent=M;
const diz=(b,s)=>{{const o=b.dataset.o||(b.dataset.o=b.textContent);b.textContent=s;setTimeout(()=>b.textContent=o,1800)}};
document.addEventListener('click',async ev=>{{const b=ev.target.closest('[data-c]');if(!b)return;const p=document.getElementById(b.dataset.c);try{{await navigator.clipboard.writeText(p.textContent);diz(b,'Copiado')}}catch(x){{getSelection().selectAllChildren(p);diz(b,'Selecionado')}}}});
const b=document.getElementById('md');window.claude?.use?.('downloads').then(d=>{{if(!d)return;b.hidden=false;b.onclick=async()=>{{try{{await d.save({{filename:N,data:M}});diz(b,'Baixado')}}catch(x){{diz(b,'Não baixou, tente de novo')}}}}}});
}}</script></body></html>""")
