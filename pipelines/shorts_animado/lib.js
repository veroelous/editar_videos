// Motor dos curtos animados (Desenvolve Mais). Cada curto define SCENES, COVER, FIX, EMPH e usa D (dados.json).
const W=1080,H=1920,FPS=30,TAIL=3.5;
const C={blue:'#2B6BFB',deep:'#0B1540',navy:'#0C0E18',yel:'#FFD34D',white:'#fff',ink:'#10142A',red:'#F0423C',green:'#22C76A',paper:'#F4F6FC',grey:'#8E97B4',sky:'#BFD4FF'};
const cl=x=>Math.min(1,Math.max(0,x)),pr=(t,a,d)=>cl((t-a)/d),eo=x=>1-(1-cl(x))**3,ei=x=>cl(x)**3,eio=x=>{x=cl(x);return x<.5?4*x**3:1-(-2*x+2)**3/2},
 back=x=>{x=cl(x)-1;return 1+2.7*x**3+1.7*x**2},mix=(a,b,k)=>a+(b-a)*k,rnd=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const wt=i=>D.words[i].a;
const g=(tr,s,o=1)=>o<=0?'':`<g transform="${tr}" opacity="${o}">${s}</g>`;
const at=(x,y,s,k=1,r=0,o=1)=>k<=.001?'':g(`translate(${x} ${y}) rotate(${r}) scale(${k})`,s,o);
const rect=(x,y,w,h,r,f,e='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" ${e}/>`;
const circ=(x,y,r,f,e='')=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" ${e}/>`;
const ell=(x,y,a,b,f,e='')=>`<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" fill="${f}" ${e}/>`;
const path=(d,f,e='')=>`<path d="${d}" fill="${f}" ${e}/>`;
const line=(x1,y1,x2,y2,c,w,e='')=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" stroke-width="${w}" stroke-linecap="round" ${e}/>`;
const SH='filter="url(#sh)"';
const cv=document.createElement('canvas').getContext('2d');
const FONT={black:['Inter Display',900],bold:['Inter Display',700],semi:['Inter Display',600],serif:['ISerif',400]};
const tw=(s,z,f='black')=>{cv.font=`${f=='serif'?'italic ':''}${FONT[f][1]} ${z}px "${FONT[f][0]}"`;return cv.measureText(s).width};
const fit=(s,z,m,f='black')=>Math.min(z,z*m/tw(s,z,f));
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
const txt=(s,x,y,z,c=C.white,f='black',a='middle',e='')=>`<text x="${x}" y="${y}" font-family="${FONT[f][0]}" font-weight="${FONT[f][1]}" ${f=='serif'?'font-style="italic"':'letter-spacing="'+(-z*.022)+'"'} font-size="${z}" fill="${c}" text-anchor="${a}" ${e}>${esc(s)}</text>`;
// texto que entra com mola
const pop=(t,t0,x,y,s,z,c,f='black',r=0,e='')=>{const k=pr(t,t0,.3);return k<=0?'':at(x,y,txt(s,0,0,z,c,f,'middle',e),back(k),r,cl(k*3))};
// frase que sobe por trás de uma máscara
let _id=0;
const rise=(t,t0,x,y,s,z,c,f='black')=>{z=fit(s,z,980,f);const k=eo(pr(t,t0,.38));if(k<=0)return '';const i='m'+(_id++);return `<clipPath id="${i}"><rect x="0" y="${y-z*1.02}" width="${W}" height="${z*1.36}"/></clipPath><g clip-path="url(#${i})">${txt(s,x,y+(1-k)*z*1.3,z,c,f)}</g>`};
// tarja (fundo cheio) com texto
const slab=(t,t0,x,y,s,z,bg,fg,r=-3)=>{z=fit(s,z,900);const k=pr(t,t0,.28);if(k<=0)return '';const w=tw(s,z)+z*.72,h=z*1.34;return at(x,y,rect(-w/2,-h/2,w,h,z*.2,bg,SH)+txt(s,0,z*.36,z,fg),back(k)*1,r,cl(k*4))};
const stamp=(t,t0,x,y,s,z,c,r=-9)=>{z=fit(s,z,860);const k=pr(t,t0,.2);if(k<=0)return '';const w=tw(s,z)+z*.8,h=z*1.5;return at(x,y,rect(-w/2,-h/2,w,h,z*.18,'#fff',`stroke="${c}" stroke-width="${z*.12}" ${SH}`)+txt(s,0,z*.36,z,c),mix(1.9,1,eo(k)),r,cl(k*3))};
const bubble=(t,t0,x,y,s,z,right,bg,fg)=>{const k=pr(t,t0,.28);if(k<=0)return '';const w=tw(s,z,'semi')+z*1.4,h=z*2;const x0=right?-w:0;return at(x,y,rect(x0,-h/2,w,h,z*.8,bg,SH)+path(right?`M-46 ${h/2-14} L-2 ${h/2+22} L-14 ${h/2-50}Z`:`M46 ${h/2-14} L2 ${h/2+22} L14 ${h/2-50}Z`,bg)+txt(s,x0+w/2,z*.35,z,fg,'semi'),back(k),0,cl(k*3))};
const star=(x,y,r,c,o=1,rot=0)=>`<path transform="translate(${x} ${y}) rotate(${rot})" opacity="${o}" d="M0 ${-r}Q${r*.14} ${-r*.14} ${r} 0Q${r*.14} ${r*.14} 0 ${r}Q${-r*.14} ${r*.14} ${-r} 0Q${-r*.14} ${-r*.14} 0 ${-r}Z" fill="${c}"/>`;
const burst=(t,t0,x,y,R,n=22,d=.9,cols=[C.yel,'#fff',C.sky],seed=1)=>{const k=pr(t,t0,d);if(k<=0||k>=1)return '';let s='';for(let i=0;i<n;i++){const a=rnd(i+seed)*6.283,q=R*(.35+.75*rnd(i*3+seed))*eo(k);s+=star(x+Math.cos(a)*q,y+Math.sin(a)*q+90*k*k,(12+26*rnd(i*7+seed))*(1-k*.7),cols[i%cols.length],1-k**2,k*120*rnd(i))}return s};
const rays=(cx,cy,c,o,n=16,rot=0)=>{let s='';for(let i=0;i<n;i++){const a=(i+rot)/n*6.283,b=a+3.1416/n;s+=`M${cx} ${cy}L${cx+2400*Math.cos(a)} ${cy+2400*Math.sin(a)}L${cx+2400*Math.cos(b)} ${cy+2400*Math.sin(b)}Z`}return path(s,c,`opacity="${o}"`)};
// fundos
const bg=(k,t=0)=>({
 deep:rect(0,0,W,H,0,'url(#gdeep)')+Array.from({length:34},(_,i)=>circ((i*263)%W,((i*419-t*(18+i%5*9))%H+H)%H,2+i%3,'#4763C8','opacity=".55"')).join(''),
 blue:rect(0,0,W,H,0,'url(#gblue)')+rays(W/2,900,'#fff',.05,16,t*.12), yel:rect(0,0,W,H,0,'url(#gyel)')+rays(W/2,1000,'#fff',.16,16,t*.12), paper:rect(0,0,W,H,0,'url(#gpap)')}[k]);
// varinha "DESCULPA": ponta em (0,0), cabo para baixo/direita
const wand=(x,y,rot,k=1,t=0,label='DESCULPA')=>at(x,y,circ(0,0,70+8*Math.sin(t*9),'url(#glow)')+g('rotate(0)',path('M-15 0L15 0L30 560Q0 584 -30 560Z','url(#gw)',SH)+path('M-15 0L15 0L18.4 66L-18.4 66Z','#fff')+rect(-34,500,68,84,20,C.yel)+`<g transform="translate(0 282) rotate(${((rot%360+360)%360)>180?90:-90})">${txt(label,0,15,43,C.yel)}</g>`)+star(0,0,46+8*Math.sin(t*11),'#fff',1,t*70),k,rot);
// ele num quadro com a imagem original (nunca recortar a silhueta)
const him=(t,t0,y=400)=>{const i=Math.min(Math.max(...D.ele.filter(f=>f<=Math.round(t*FPS)),D.ele[0]),D.ele.at(-1)),w=960,h=817,c='m'+(_id++),k=eo(pr(t,t0,.35)),z=1+.035*pr(t,t0,5);NEED.add(i);
 return g(`translate(${W/2} ${y+h/2+60*(1-k)}) scale(${.94+.06*k})`,rect(-w/2+16,-h/2+18,w,h,46,C.yel)+rect(-w/2-8,-h/2-8,w+16,h+16,52,'#fff',SH)+`<clipPath id="${c}"><rect x="${-w/2}" y="${-h/2}" width="${w}" height="${h}" rx="44"/></clipPath><g clip-path="url(#${c})"><image href="${IMG[i]||''}" x="${-w/2*z}" y="${-h/2*z}" width="${w*z}" height="${h*z}" preserveAspectRatio="xMidYMid slice"/></g>`)};
let NEED=new Set(),IMG={};
// legendas
const norm=s=>s.toLowerCase().replace(/[.,!?;:"]/g,'');
let CAPS=[];
function buildCaps(){let cur=[];const push=()=>{if(cur.length)CAPS.push(cur);cur=[]};
 D.words.forEach((w,i)=>{const s=FIX[i]!==undefined?FIX[i]:w.w;if(s===''||w.w==='')return;if(cur.length&&(w.a-cur.at(-1).b>.35||tw([...cur.map(q=>q.s),s].join(' '),70,'bold')>800))push();cur.push({s,a:w.a,b:w.b,i});if(/[.!?]$/.test(s)||(/,$/.test(s)&&cur.length>1))push()});push()}
function caption(t){const n=CAPS.findIndex((c,i)=>t>=c[0].a-.03&&t<(CAPS[i+1]?Math.min(CAPS[i+1][0].a-.03,c.at(-1).b+.7):c.at(-1).b+.3));if(n<0||t>=D.dur)return '';
 const c=CAPS[n],z=70,sp=tw(' ',z,'bold')*1.05,ws=c.map(q=>tw(q.s,z,'bold')),tot=ws.reduce((a,b)=>a+b,0)+sp*(c.length-1),k=eo(pr(t,c[0].a-.03,.14));let x=-tot/2,s=rect(-tot/2-38,-68,tot+76,104,30,C.navy,'opacity=".93"');
 c.forEach((q,i)=>{const on=t>=q.a-.04,em=EMPH.includes(norm(q.s));s+=txt(q.s,x,7,z,em?C.yel:'#fff','bold','start',`opacity="${on?1:.5}"`);x+=ws[i]+sp});return at(W/2,CAPY,s,.92+.08*k,0,k)}
let CAPY=1550;let CFG={};
// encerramento padrão do canal
function endcard(t){const o=D.dur,cl_=t>=o+1.9,k=pr(t,o+.55,.35);return bg('blue',t)+rise(t,o+.02,W/2,560,'Assista o vídeo',92,'#fff')+rise(t,o+.16,W/2,745,'COMPLETO',172,C.yel)+rise(t,o+.3,W/2,870,'no canal',118,'#fff','serif')
 +(k>0?at(W/2,1085,rect(-330,-78,660,156,78,cl_?'#0B1540':C.red,SH)+(cl_?txt('Inscrito ✓',0,25,72,'#fff','bold'):path('M-262 -34L-206 0L-262 34Z','#fff')+txt('Inscreva-se',34,25,72,'#fff','bold')),back(k)*(1-.09*Math.sin(Math.PI*pr(t,o+1.82,.22)))):'')
 +rise(t,o+.75,W/2,1290,'@CanalDesenvolveMais',62,'#fff','bold')+(t<o+2.5&&t>o+1.1?at(mix(1000,760,eio(pr(t,o+1.1,.6))),mix(1500,1130,eio(pr(t,o+1.1,.6))),path('M0 0L0 92L24 70L42 108L62 99L44 62L76 60Z','#fff',`stroke="${C.ink}" stroke-width="6" stroke-linejoin="round" ${SH}`),1.15):'')}
const DEFS=`<defs><filter id="sh" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="12" stdDeviation="14" flood-color="#050818" flood-opacity=".32"/></filter>
<filter id="out" x="-5%" y="-5%" width="110%" height="110%"><feMorphology in="SourceAlpha" operator="dilate" radius="6" result="d"/><feFlood flood-color="#fff"/><feComposite in2="d" operator="in" result="o"/><feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<radialGradient id="gdeep" cy=".45" r=".75"><stop offset="0" stop-color="#1C2F7E"/><stop offset="1" stop-color="#090D22"/></radialGradient><radialGradient id="gblue" cy=".45" r=".8"><stop offset="0" stop-color="#4A84FF"/><stop offset="1" stop-color="#1745C4"/></radialGradient>
<radialGradient id="gyel" cy=".5" r=".8"><stop offset="0" stop-color="#FFE48A"/><stop offset="1" stop-color="#FBBF2B"/></radialGradient><linearGradient id="gpap" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#DDE6FB"/></linearGradient>
<linearGradient id="gw"><stop offset="0" stop-color="#3A2B66"/><stop offset=".5" stop-color="#221842"/><stop offset="1" stop-color="#120C28"/></linearGradient><radialGradient id="glow"><stop offset="0" stop-color="#FFF3B8"/><stop offset=".45" stop-color="#FFD34D" stop-opacity=".55"/><stop offset="1" stop-color="#FFD34D" stop-opacity="0"/></radialGradient>
<linearGradient id="gmet" x2="0" y2="1"><stop offset="0" stop-color="#F3F6FF"/><stop offset="1" stop-color="#AEBBDD"/></linearGradient><linearGradient id="gcar" x2="0" y2="1"><stop offset="0" stop-color="#5A90FF"/><stop offset="1" stop-color="#1B4FD6"/></linearGradient></defs>`;
function frame(t){_id=0;NEED=new Set();const S=[...SCENES,{a:D.dur,b:1e9,d:endcard}];let n=S.findIndex((s,i)=>t>=s.a&&t<(S[i+1]?S[i+1].a:1e9));if(n<0)n=0;let s=S[n].d(t);const k=pr(t,S[n].a,.26);
 if(n>0&&k<1&&S[n].cut!==0){const x=mix(-460,W+60,eio(k)),c='wp';s=S[n-1].d(S[n].a-.001)+`<clipPath id="${c}"><path d="M-900 0L${x+400} 0L${x} ${H}L-900 ${H}Z"/></clipPath><g clip-path="url(#${c})">${s}</g>`+line(x+400,-20,x,H+20,C.yel,26)}
 if(t*FPS<11.5){_id=0;s=COVER()}else{s+=caption(t)+rect(0,0,W*t/(D.dur+TAIL),10,0,C.yel)}
 return s}
async function draw(t){let s=frame(t),miss=[...NEED].filter(i=>!IMG[i]);if(miss.length){for(const i of miss)IMG[i]=await window.getImg(i);s=frame(t)}const el=document.getElementById('s');el.innerHTML=DEFS+s;await Promise.all([...el.querySelectorAll('image')].map(q=>{const im=new Image();im.src=q.getAttribute('href');return im.decode().catch(()=>0)}));const ks=Object.keys(IMG);if(ks.length>8)delete IMG[ks[0]]}
