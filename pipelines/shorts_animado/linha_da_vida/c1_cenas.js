// Curto 1: "A desculpa não lava a louça"
CAPY=1550;
const FIX={19:'Depois',23:'muita',47:'faz.',48:'Parece',108:'Aí',109:'quem',172:'porque',173:'quem'};
const EMPH=['quer','jeito','desculpas','desculpa','apanhar','varinha','desamassar','louça','secar','fazer','relógio','meta','ganhar','salário','aumentar','atrasado'];

// ---------- capa
function COVER(){return kitchen(0)+rect(0,0,W,900,0,'url(#gblue)')+rays(W/2,900,'#fff',.07)+''
 +rect(0,1230,W,H-1230,0,'#17308A')+rect(0,1206,W,60,0,'#fff')+rect(0,1266,W,14,0,'#A9B9E4')
 +at(245,1206,pile(17,205))+cup(245,672,C.red)+at(745,868,rect(-296,-306,592,610,34,C.yel,'transform="translate(14 16)"')+rect(-306,-316,612,630,40,'#fff',SH)+`<clipPath id="cp"><rect x="-292" y="-302" width="584" height="602" rx="30"/></clipPath><g clip-path="url(#cp)"><image href="${CAPA}" x="-292" y="-302" width="584" height="602" preserveAspectRatio="xMidYMid slice"/></g>`,1,3)+cup(1000,1212,C.yel)+[0,1].map(i=>fly(150+i*240,610+i*70,1.2,i)).join('')
 +txt('A DESCULPA',W/2,330,fit('A DESCULPA',190,960),'#fff','black','middle',SH)+txt('NÃO LAVA A',W/2,505,fit('NÃO LAVA A',190,960),'#fff','black','middle',SH)+at(W/2,1420,rect(-440,-128,880,256,34,C.yel,SH)+txt('LOUÇA',0,84,236,C.ink),1,-3)}

// ---------- cenas
const A2=wt(9),B=wt(19)-.08,Cc=wt(41)-.05,Dc=wt(56)-.05,E=wt(73)-.05,Eh=wt(100)+.02,Ez=wt(109)-.05,F=wt(127)-.05,G=wt(131)-.05,M=wt(144)-.05,V=wt(151)-.05,Vh=wt(164)-.02,Q=wt(173)-.05,Z=wt(178)-.02;
const SCENES=[
{a:0,d:t=>{ // quer x jeito
  const k=eio(pr(t,.4,.35));return bg('blue',t)+rise(t,.42,W/2,520,'Quando a gente',110,'#fff','bold')+rise(t,wt(3)-.05,W/2,780,'QUER',300,C.yel)+slab(t,wt(6),W/2,1010,'dá um jeito',130,'#fff',C.blue,-3)+check(850,1160,84,back(pr(t,wt(8)+.08,.3)))}},
{a:A2-.05,d:t=>bg('deep',t)+rise(t,A2,W/2,310,'Quando NÃO quer…',112,'#fff')+him(t,A2-.05)+slab(t,wt(18)-.05,W/2,1335,'dá DESCULPA',124,C.red,'#fff',-3)},
{a:B,d:t=>{ // chinelo x escudo
  const hit=wt(27),fl=t0=>pr(t,t0,.42);let s=bg('yel',t)+rise(t,B+.1,W/2,300,'Depois que inventaram',88,C.ink,'bold')+rise(t,wt(22)-.05,W/2,460,'a desculpa…',170,C.ink,'serif');
  const sx=360,sy=960,j=[wt(24),wt(25)+.05,hit].reduce((a,q)=>a+(t>q&&t<q+.25?Math.sin((t-q)*50)*14*(1-(t-q)/.25):0),0);
  s+=at(sx-j,sy,path('M0 -300Q140 -230 280 -240Q292 120 0 290Q-292 120 -280 -240Q-140 -230 0 -300Z',C.ink,SH)+path('M0 -266Q130 -200 248 -208Q256 104 0 250Q-256 104 -248 -208Q-130 -200 0 -266Z','url(#gblue)')+txt('DESCULPA',0,18,76,'#fff')+star(0,-120,44,C.yel)+star(0,110,34,C.yel),back(pr(t,wt(22),.35)));
  [[wt(24),C.red,0],[wt(25)+.05,'#7A3FF0',-120],[hit,'#12A36A',130]].forEach(([q,c,dy],i)=>{const u=pr(t,q-.35,.35),o=pr(t,q,.7);if(u>0&&o<1)s+=o<=0?chinelo(mix(1250,650,u),mix(560+dy,sy+dy*.7,u),u*420+30,.8,c):chinelo(650+650*o,sy+dy*.7-520*o+700*o*o,90+o*520,.8,c);s+=burst(t,q,620,sy+dy*.7,190,9,.4,['#fff',C.red],i+2)});
  return s+slab(t,hit+.05,W/2,1340,'muita gente parou de apanhar',58,C.ink,C.yel,2)}},
{a:wt(28)-.03,d:t=>{ // varinha surge
  const w0=wt(36),k=eio(pr(t,w0-.25,.8)),z=wt(46)+.55;let s=bg('deep',t)+(t<w0?pop(t,wt(28),W/2,560,'Parece que a desculpa',88,'#fff','bold')+pop(t,wt(34),W/2,730,'é algo…',170,C.yel,'serif'):'');
  s+=g(`translate(0 0)`,rays(540,640,C.yel,.1*k,14,t*.3))+at(540,mix(2000,620,k),wand(0,0,mix(40,14,k)+4*Math.sin(t*2.4),1.35,t),1);
  if(t>w0+.4)for(let i=0;i<14;i++){const q=(t*.7+rnd(i))%1;s+=star(540+Math.cos(i*2.4)*(60+260*q),620+Math.sin(i*2.4)*(60+260*q),22*(1-q),i%2?C.yel:'#fff',1-q,q*200)}
  s+=burst(t,w0+.45,540,620,420,26,1)+burst(t,z,540,620,460,30,1.1);
  return s+rise(t,wt(42)-.05,W/2,270,'É incrível o que ela faz',84,'#fff','bold')+(t>wt(52)?at(540,1340,'',1):'')+slab(t,wt(55)-.05,W/2,1360,'“DESCULPA”',128,C.yel,C.ink,-2)}},
{a:Dc,d:t=>{ // carro
  const c0=wt(59)+.1,u=pr(t,Dc,c0-Dc),cr=t>c0,sh=cr?18*Math.sin((t-c0)*70)*(1-pr(t,c0,.35)):0,w=pr(t,wt(66)-.55,.4),z=wt(66)+.05,n=wt(68);
  let s=bg('yel',t)+rect(0,1180,W,760,0,'#2A3150')+rect(0,1180,W,16,0,'#fff')+[0,1,2,3].map(i=>rect(i*320-60,1330,180,18,9,C.yel)).join('');
  s+=g(`translate(${sh} 0)`,rect(950,360,44,840,10,'#5B678F')+path('M972 380H760','none','stroke="#5B678F" stroke-width="30"')+ell(760,396,70,24,'#fff'))+(cr?smoke(900,880,t):'')+at(cr?540:mix(-520,500,u*u),975,carro(cr),1.12)+burst(t,c0,910,960,330,22,.7,['#fff',C.red,C.ink]);
  s+=w>0?wand(mix(300,800,eo(w)),mix(300,850,eo(w))+10*Math.sin(t*5),mix(60,132,eo(w))+(t>z&&t<z+.3?Math.sin((t-z)*30)*10:0),.72,t):'';
  s+=burst(t,z,830,900,380,34,1.2)+rise(t,c0+.05,W/2,250,'Bati o carro…',110,C.ink)+stamp(t,n,W/2,1330,'CONTINUA AMASSADO',78,C.red,-4);return s}},
{a:E,d:t=>{ // pia
  const L=[['lavar a louça',wt(90)],['aquilo lá',wt(96)]];let s=kitchen(t)+at(0,mix(120,0,eo(pr(t,E,.4))),'',1)+sink(t)+rect(0,1110,W,64,0,'#fff')+rect(0,1174,W,14,0,'#A9B9E4');
  const k=back(pr(t,wt(83)-.2,.35));s+=at(765,430,rect(-230,-230,460,420,18,C.yel,SH)+rect(-70,-256,140,46,8,'#fff','opacity=".85"')+txt('TEM QUE FAZER',0,-130,48,C.ink)+L.map(([q,q0],i)=>t>q0-.05?rect(-180,-78+i*110,52,52,10,'#fff',`stroke="${C.ink}" stroke-width="6"`)+txt(q,-104,-36+i*110,50,C.ink,'bold','start'):'').join(''),k,3);
  return s+rise(t,wt(76),300,330,'Pedi pra',88,C.deep)+rise(t,wt(78),300,430,'alguém',88,C.deep)+rise(t,wt(79),300,540,'em casa',110,C.blue,'serif')}},
{a:Eh,d:t=>bg('blue',t)+him(t,Eh)+slab(t,wt(102)-.1,W/2,300,'E NÃO FAZ.',150,C.yel,C.ink,-3)+bubble(t,wt(103),90,1330,'Poxa vida, não fez?',62,false,'#fff',C.ink)},
{a:Ez,d:t=>{ // varinha na louça
  const z=wt(112)+.05,n=wt(115),w=eo(pr(t,Ez+.1,.4)),m=wt(123),out=eio(pr(t,m-.1,.35));
  let s=kitchen(t)+sink(t)+rect(0,1110,W,64,0,'#fff')+rect(0,1174,W,14,0,'#A9B9E4');
  s+=out<1?wand(mix(900,470,w)+700*out,mix(200,790,w)+10*Math.sin(t*5)-300*out,mix(290,232,w)+(t>z&&t<z+.35?Math.sin((t-z)*30)*12:0),.8,t):'';
  s+=burst(t,z,430,860,440,38,1.2)+slab(t,z-.05,W/2,250,'“Desculpa!”',130,C.blue,'#fff',-3);
  s+=(t<m?stamp(t,n,W/2,1330,'NÃO LAVOU',96,C.red,-4)+(t>wt(120)?stamp(t,wt(122)-.05,780,1180,'NEM SECOU',62,C.red,7):''):'');
  if(out>0)s+=rect(0,0,W,H,0,C.deep,`opacity="${.55*out}"`)+slab(t,m,W/2,760,'VAI TER',190,'#fff',C.ink,-3)+slab(t,wt(126)-.12,W/2,990,'QUE FAZER',190,C.yel,C.ink,-3);return s}},
{a:F,d:t=>{ // desculpa disso, daquilo
  let s=bg('deep',t);const n=Math.floor(pr(t,F,2.1)*15);const P=[[300,330],[740,470],[430,640],[690,790],[290,930],[640,1080],[330,1230],[750,1290],[540,250],[270,560],[820,620],[560,860],[850,1010],[250,1120],[600,1330]];
  for(let i=0;i<=n&&i<15;i++){const q=F+i*.14;s+=slab(t,q,P[i][0],P[i][1],'desculpa',58+(i*37%5)*13,[C.yel,'#fff',C.blue,C.red][i%4],i%4<2?C.ink:'#fff',(rnd(i)-.5)*22)}return s}},
{a:G,d:t=>{ // relógio
  const w=pr(t,wt(135)-.3,.4),z=wt(136),r=pr(t,wt(136)+.1,.8),n=wt(137)+.05,b=t>n?back(pr(t,n,.35)):0;const m=t<G+.7?mix(0,40,eio(pr(t,G+.05,.75))):40-14*eo(r)*(1-b)+(r>0&&r<1&&!b?Math.sin(t*60)*.7:0)+pr(t,n,3)*.8;
  let s=bg('blue',t)+slab(t,G+.05,W/2,260,'ENTRADA: 8h00',84,'#fff',C.ink,0)+at(W/2,760,clock(m,350,t),mix(.9,1,eo(pr(t,G,.3))));
  s+=w>0?wand(mix(1100,800,eo(w)),mix(300,560,eo(w)),mix(-90,-24,eo(w))+8*Math.sin(t*8),.75,t):'';s=s+burst(t,z,540,700,430,30,1);
  return s+(t<n?slab(t,wt(132),W/2,1290,'ATRASADO',130,C.red,'#fff',-3):stamp(t,n+.05,W/2,1310,'O TEMPO NÃO VOLTA',80,C.red,-3))}},
{a:M,d:t=>{ // meta
  const k=eo(pr(t,M+.1,.6)),z=wt(150)+.1;const bar=(x,h,c,l,on=1)=>rect(x,1180-h*k*on,190,h*k*on,18,c)+txt(l,x+95,1245,46,C.ink,'bold');
  let s=bg('paper')+rect(70,420,940,880,44,'#fff',SH)+[0,1,2,3].map(i=>line(120,580+i*150,960,580+i*150,'#E3E9F7',5)).join('')+bar(160,250,C.sky,'semana 1')+bar(445,330,C.sky,'semana 2')+bar(730,290,C.blue,'semana 3');
  s+=line(120,620,mix(120,960,eo(pr(t,wt(145)-.1,.4))),620,C.red,10,'stroke-dasharray="28 24"')+slab(t,wt(147)-.15,250,560,'META',64,C.red,'#fff',0);
  return s+rise(t,M+.02,W/2,320,'Não bateu a meta',118,C.ink)+stamp(t,wt(147)+.25,800,800,'FALTOU',70,C.red,-8)}},
{a:V,d:t=>{ // conversa com o chefe
  let s=bg('blue',t)+rise(t,V+.05,W/2,300,'Fala pro chefe:',120,'#fff')+rect(110,380,860,960,70,C.navy,SH)+rect(136,406,808,908,50,'#EAF0FF')+path('M136 456Q136 406 186 406H894Q944 406 944 456V540H136Z',C.ink)+circ(220,474,42,C.yel)+circ(220,462,15,C.ink)+path('M192 500Q194 480 220 480Q246 480 248 500Q220 520 192 500Z',C.ink)+txt('Chefe',290,491,54,'#fff','bold','start');
  return s+bubble(t,V+.35,170,660,'E a meta do mês?',56,false,'#fff',C.ink)+bubble(t,wt(159)-.05,910,830,'Desculpa…',66,true,C.blue,'#fff')+bubble(t,wt(161)-.05,910,1010,'Não bati a meta.',60,true,C.blue,'#fff')+(t>wt(163)+.1?at(170,1180,rect(0,-55,190,110,50,'#fff',SH)+[0,1,2].map(i=>circ(52+i*42,-8*Math.max(0,Math.sin(t*9-i)),12,C.grey)).join('')):'')}},
{a:Vh,d:t=>bg('deep',t)+him(t,Vh)+rise(t,wt(166),W/2,280,'Sua desculpa',120,'#fff')+slab(t,wt(168)-.05,W/2,1345,'NÃO RESOLVE NADA',94,C.yel,C.ink,-2)},
{a:Q,d:t=>{ // quem bateu ganha
  let s=bg('yel',t)+rise(t,Q+.03,W/2,310,'Quem bateu',140,C.ink)+rise(t,wt(176)-.1,W/2,450,'ganha mais',150,C.blue,'serif')+rect(0,1240,W,H,0,C.ink);
  const n=10;for(let i=0;i<n;i++){const q=wt(174)-.1+i*.1,k=pr(t,q,.22);if(k>0)s+=coin(310,mix(520,1200-i*46,ei(k)),1.35)}
  s+=txt('bateu a meta',310,1330,58,C.yel,'bold')+txt('deu desculpa',780,1330,58,'#fff','bold')+coin(780,1200,1.35)+check(310,1410,36,0);return s+wand(770,1120,192+3*Math.sin(t*3),.7,t)}},
{a:Z,d:t=>{const k=eo(pr(t,wt(188)-.15,.35));return bg('blue',t)+him(t,Z,440)+rise(t,wt(180)-.05,W/2,240,'A desculpa',120,'#fff')+rise(t,wt(182)-.05,W/2,370,'não aumenta',134,C.yel,'serif')
  +at(W/2,1370,rect(-420,-92,840,184,36,'#fff',SH)+txt('SALÁRIO',-370,22,64,C.ink,'black','start')+line(-10,20,mix(-10,110,eio(pr(t,wt(183),.9))),20,C.red,14)+(k>0?txt('+ R$ 0',385,26,72*1,C.red,'black','end',`opacity="${k}"`):''),back(pr(t,wt(182),.3)))}},
];
// ---------- sons
cue(0,'hit',-4);cue(wt(8)+.08,'chime');cue(wt(18)-.05,'thud');[wt(24),wt(25)+.05,wt(27)].forEach(q=>cue(q,'slap'));cue(wt(36)+.35,'magic');cue(wt(46)+.5,'magic');
cue(wt(59)+.1,'crash');cue(wt(66)+.05,'magic');cue(wt(68),'fail');cue(wt(68),'thud');cue(wt(83)-.2,'pop');cue(wt(90),'tick');cue(wt(96),'tick');cue(wt(102)-.1,'thud');cue(wt(103),'pop');
cue(wt(112)+.05,'magic');cue(wt(115),'fail');cue(wt(115),'thud');cue(wt(122)-.05,'thud');cue(wt(123),'hit');cue(wt(126)-.12,'hit');for(let i=0;i<15;i++)cue(F+i*.14,'pop',-5);
for(let i=0;i<7;i++)cue(G+.1+i*.14,'tick');cue(wt(132),'thud');cue(wt(136),'magic');cue(wt(139)+.1,'boing',-5);
cue(wt(147)-.15,'pop');cue(wt(147)+.25,'thud');cue(V+.35,'pop');cue(wt(159)-.05,'pop');cue(wt(161)-.05,'pop');cue(wt(168)-.05,'thud');for(let i=0;i<10;i++)cue(wt(174)+.1+i*.1,'coin',-4);cue(wt(188)-.15,'fail');cue(D.dur+.55,'pop');cue(D.dur+1.85,'click');cue(D.dur+1.9,'chime');
