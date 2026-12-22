// Curto 1: "A desculpa não lava a louça"
CAPY=1500;
const FIX={19:'Depois',23:'muita',47:'faz.',48:'Parece',108:'Aí',109:'quem',172:'porque',173:'quem'};
const EMPH=['quer','jeito','desculpas','desculpa','apanhar','varinha','desamassar','louça','secar','fazer','relógio','meta','ganhar','salário','aumentar','atrasado'];
const CUES=[];const cue=(t,k,db=0)=>CUES.push([t,k,db]);

// ---------- objetos
const plate=(y,w,dirty,s=0)=>ell(0,y,w,w*.17,'#C9D3EA')+ell(0,y-7,w,w*.17,'#fff')+ell(0,y-8,w*.7,w*.105,'#E3E9F7')+(dirty?ell(-w*.2,y-9,w*.3,w*.05,'#B4662B')+ell(w*.25,y-5,w*.16,w*.035,'#D98E2F')+path(`M${w*(s==1?-.5:s==2?.3:.66)} ${y+4+(s==2?18:0)}q10 ${20+s*8} 0 ${34+s*8}q-12 -8 -10 -36Z`,'#B4662B'):'');
const pile=(n,w,dirty=true)=>{let s='';for(let i=0;i<n;i++)s+=g(`translate(${(rnd(i+3)-.5)*34} 0)`,plate(-i*30,w-(i%3)*12,dirty&&rnd(i*5)>.45,i%3));return s};
const cup=(x,y,c)=>at(x,y,path('M46 -78q46 4 40 38q-6 32 -48 28',"none",`stroke="${c}" stroke-width="14"`)+path('M-52 -98H52L42 0Q0 14 -42 0Z',c)+ell(0,-98,52,13,'#fff')+ell(0,-96,42,9,'#5B3216'));
const pan=(x,y)=>at(x,y,rect(90,-92,230,26,13,'#2A3150')+path('M-120 -100H120V-24Q120 8 84 8H-84Q-120 8 -120 -24Z','#49527A')+rect(-130,-112,260,22,11,'#6C769F')+path('M-90 -90q14 50 30 0q16 74 40 0q14 40 28 0Z','#D98E2F'));
const fly=(x,y,t,i)=>{const a=t*5+i*2.1;return at(x+60*Math.sin(a*.9+i),y+34*Math.cos(a*1.3),ell(-9,-7,10,5,'#fff','opacity=".8" transform="rotate(30)"')+ell(9,-7,10,5,'#fff','opacity=".8" transform="rotate(-30)"')+circ(0,0,7,C.ink))};
const kitchen=t=>{let s=rect(0,0,W,H,0,'#CFE0FF');for(let y=0;y<9;y++)for(let x=0;x<8;x++)s+=rect(x*140-20,y*140-20,132,132,10,(x+y)%2?'#DCE8FF':'#E9F1FF');return s+rect(0,1130,W,800,0,'#17308A')+rect(0,1110,W,64,0,'#fff')+rect(0,1174,W,14,0,'#A9B9E4')+rect(70,1250,440,600,24,'#1E3FB2')+rect(570,1250,440,600,24,'#1E3FB2')+rect(250,1290,80,18,9,C.yel)+rect(750,1290,80,18,9,C.yel)};
const sink=(t,dirty=true)=>path('M770 1110V760Q770 640 660 640Q560 640 560 740V770','none',`stroke="#8FA0C8" stroke-width="44" stroke-linecap="round"`)+path('M760 1100V760Q760 652 660 652','none',`stroke="#fff" stroke-width="10" stroke-linecap="round" opacity=".7"`)+rect(530,770,60,26,10,'#7184B4')+ell(560,830+((t*1.4)%1)*230,8,13,'#5AA2FF',`opacity="${1-((t*1.4)%1)*.4}"`)
 +at(330,1108,pile(12,190,dirty))+at(620,1108,pile(6,165,dirty))+at(850,1104,pan(0,0),.72)+cup(330,752,C.red)+cup(622,930,C.yel)+[0,1,2].map(i=>fly(300+i*220,650+i*60,t,i)).join('');
const carro=(crush)=>{ // carro de lado, frente à direita
 const wheel=x=>circ(x,150,74,'#141830')+circ(x,150,40,'#DDE5F8')+circ(x,150,14,'#7C8AB2');
 return ell(0,224,460,26,'#000','opacity=".18"')+path('M-430 130Q-450 20 -380 -6L-262 -26Q-190 -170 -60 -174H70Q160 -170 226 -36'+(crush?'L262 -58L292 -14L330 -44L336 6L372 14L340 56L368 92L336 130Z':'L370 -12Q430 6 426 130Z'),'url(#gcar)',SH)
 +path('M-226 -34Q-168 -140 -62 -144H-30V-34Z','#0E1B4D')+path('M0 -144H66Q128 -142 184 -34H0Z','#0E1B4D')+path('M20 -128H60L20 -60Z','#fff','opacity=".25"')+line(-14,-40,-14,120,'#1745C4',6)+rect(10,8,54,14,7,'#12307F')+rect(-436,22,40,44,12,C.red)
 +(crush?path('M300 26L346 18L330 58L296 60Z','#FFF1B0')+line(300,30,334,56,C.ink,5)+line(326,20,308,60,C.ink,5)+path('M232 -30L262 20L240 60L280 96','none','stroke="#0E2E92" stroke-width="8"')+path('M282 0L300 40','none','stroke="#0E2E92" stroke-width="7"')+line(352,96,410,190,'#8FA0C8',20):rect(372,20,48,40,12,'#FFF1B0'))+wheel(-262)+wheel(222)};
const smoke=(x,y,t)=>[0,1,2,3].map(i=>{const k=(t*.55+i*.25)%1;return circ(x+40*Math.sin(i*2+k*3),y-k*260,30+60*k,'#fff',`opacity="${.75*(1-k)}"`)}).join('');
const chinelo=(x,y,r,k,c)=>at(x,y,path('M0 -190C74 -190 92 -110 80 -30C72 30 84 80 74 130C64 190 -52 190 -66 130C-78 70 -66 30 -78 -30C-94 -120 -70 -190 0 -190Z',c,SH)+path('M0 -160C52 -160 66 -100 56 -28C48 32 60 80 50 124C42 160 -34 160 -44 124C-54 74 -42 32 -54 -28C-66 -104 -48 -160 0 -160Z','#fff','opacity=".22"')+path('M-66 6Q-40 -90 0 -112Q40 -90 68 6','none','stroke="#fff" stroke-width="24" stroke-linecap="round"')+circ(0,-112,16,'#fff'),k,r);
const clock=(m,R,t)=>{const h=8+m/60;let s=circ(0,0,R+34,C.ink,SH)+circ(0,0,R+10,C.yel)+circ(0,0,R-8,'#fff');for(let i=0;i<60;i++){const a=i*6,b=i%5==0;s+=`<rect x="${b?-7:-2.5}" y="${-R+26}" width="${b?14:5}" height="${b?44:20}" rx="3" fill="${b?C.ink:'#A9B4D2'}" transform="rotate(${a})"/>`}
 return s+path(`M0 0L0 ${-R+80}A${R-80} ${R-80} 0 ${m>30?1:0} 1 ${(R-80)*Math.sin(m*Math.PI/30)} ${-(R-80)*Math.cos(m*Math.PI/30)}Z`,C.red,'opacity=".2"')+`<g transform="rotate(${h*30})">${rect(-15,-R*.5,30,R*.5+30,15,C.ink)}</g><g transform="rotate(${m*6})">${rect(-10,-R*.78,20,R*.78+40,10,C.red)}</g>`+circ(0,0,28,C.ink)+circ(0,0,11,C.yel)};
const coin=(x,y,k=1)=>at(x,y,ell(0,8,84,27,'#C98E12')+ell(0,0,84,27,C.yel)+ell(0,0,62,18,'#FFE48A')+txt('R$',0,11,30,'#B57D08'),k);
const check=(x,y,r,k)=>at(x,y,circ(0,0,r,C.green,SH)+path(`M${-r*.42} 0L${-r*.1} ${r*.34}L${r*.46} ${-r*.34}`,'none',`stroke="#fff" stroke-width="${r*.24}" stroke-linecap="round" stroke-linejoin="round"`),k);
const xis=(x,y,r,k)=>at(x,y,circ(0,0,r,C.red,SH)+line(-r*.36,-r*.36,r*.36,r*.36,'#fff',r*.24)+line(r*.36,-r*.36,-r*.36,r*.36,'#fff',r*.24),k);

// ---------- capa
function COVER(){return kitchen(0)+rect(0,0,W,900,0,'url(#gblue)')+rays(W/2,900,'#fff',.07)+`<g filter="url(#out)"><image href="${CAPA}" x="235" y="545" width="1090" height="1090"/></g>`
 +rect(0,1230,W,H-1230,0,'#17308A')+rect(0,1206,W,60,0,'#fff')+rect(0,1266,W,14,0,'#A9B9E4')
 +at(245,1206,pile(17,205))+cup(245,672,C.red)+at(850,1206,pile(5,190))+cup(560,1204,C.yel)+[0,1].map(i=>fly(150+i*240,610+i*70,1.2,i)).join('')
 +txt('A DESCULPA',W/2,330,fit('A DESCULPA',190,960),'#fff','black','middle',SH)+txt('NÃO LAVA A',W/2,505,fit('NÃO LAVA A',190,960),'#fff','black','middle',SH)+at(W/2,1420,rect(-440,-128,880,256,34,C.yel,SH)+txt('LOUÇA',0,84,236,C.ink),1,-3)}

// ---------- cenas
const A2=wt(9),B=wt(19)-.08,Cc=wt(41)-.05,Dc=wt(56)-.05,E=wt(73)-.05,Eh=wt(100)+.02,Ez=wt(109)-.05,F=wt(127)-.05,G=wt(131)-.05,M=wt(144)-.05,V=wt(151)-.05,Vh=wt(164)-.02,Q=wt(173)-.05,Z=wt(178)-.02;
const SCENES=[
{a:0,d:t=>{ // quer x jeito
  const k=eio(pr(t,.4,.35));return bg('blue',t)+rise(t,.42,W/2,520,'Quando a gente',110,'#fff','bold')+rise(t,wt(3)-.05,W/2,780,'QUER',300,C.yel)+slab(t,wt(6),W/2,1010,'dá um jeito',130,'#fff',C.blue,-3)+check(850,1160,84,back(pr(t,wt(8)+.08,.3)))}},
{a:A2-.05,d:t=>bg('deep',t)+rise(t,A2,W/2,300,'Quando NÃO quer…',112,'#fff')+him(t,540,1170,1.6,158)+rect(0,1165,W,H,0,C.blue)+rect(0,1165,W,14,0,C.yel)+slab(t,wt(18)-.05,W/2,1290,'dá DESCULPA',124,C.red,'#fff',-3)},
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
{a:Eh,d:t=>bg('blue',t)+him(t,540,1170,1.55,165)+rect(0,1165,W,H,0,C.deep)+rect(0,1165,W,14,0,C.yel)+slab(t,wt(102)-.1,W/2,300,'E NÃO FAZ.',150,C.yel,C.ink,-3)+bubble(t,wt(103),70,1270,'Poxa vida, não fez?',62,false,'#fff',C.ink)},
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
{a:Vh,d:t=>bg('deep',t)+him(t,540,1170,1.55,165)+rect(0,1165,W,H,0,C.yel)+rect(0,1165,W,14,0,'#fff')+rise(t,wt(166),W/2,280,'Sua desculpa',120,'#fff')+slab(t,wt(168)-.05,W/2,1300,'NÃO RESOLVE NADA',94,C.ink,C.yel,-2)},
{a:Q,d:t=>{ // quem bateu ganha
  let s=bg('yel',t)+rise(t,Q+.03,W/2,310,'Quem bateu',140,C.ink)+rise(t,wt(176)-.1,W/2,450,'ganha mais',150,C.blue,'serif')+rect(0,1240,W,H,0,C.ink);
  const n=10;for(let i=0;i<n;i++){const q=wt(174)-.1+i*.1,k=pr(t,q,.22);if(k>0)s+=coin(310,mix(520,1200-i*46,ei(k)),1.35)}
  s+=txt('bateu a meta',310,1330,58,C.yel,'bold')+txt('deu desculpa',780,1330,58,'#fff','bold')+coin(780,1200,1.35)+check(310,1410,36,0);return s+wand(770,1120,192+3*Math.sin(t*3),.7,t)}},
{a:Z,d:t=>{const k=eo(pr(t,wt(188)-.15,.35));return bg('blue',t)+him(t,540,1130,1.4,165)+rect(0,1125,W,H,0,C.deep)+rect(0,1125,W,14,0,C.yel)+rise(t,wt(180)-.05,W/2,270,'A desculpa',130,'#fff')+rise(t,wt(182)-.05,W/2,410,'não aumenta',140,C.yel,'serif')
  +at(W/2,1280,rect(-420,-92,840,184,36,'#fff',SH)+txt('SALÁRIO',-370,22,64,C.ink,'black','start')+line(-10,20,mix(-10,110,eio(pr(t,wt(183),.9))),20,C.red,14)+(k>0?txt('+ R$ 0',385,26,72*1,C.red,'black','end',`opacity="${k}"`):''),back(pr(t,wt(182),.3)))}},
];
// ---------- sons
cue(0,'hit',-4);cue(wt(8)+.08,'chime');cue(wt(18)-.05,'thud');[wt(24),wt(25)+.05,wt(27)].forEach(q=>cue(q,'slap'));cue(wt(36)+.35,'magic');cue(wt(46)+.5,'magic');
cue(wt(59)+.1,'crash');cue(wt(66)+.05,'magic');cue(wt(68),'fail');cue(wt(68),'thud');cue(wt(83)-.2,'pop');cue(wt(90),'tick');cue(wt(96),'tick');cue(wt(102)-.1,'thud');cue(wt(103),'pop');
cue(wt(112)+.05,'magic');cue(wt(115),'fail');cue(wt(115),'thud');cue(wt(122)-.05,'thud');cue(wt(123),'hit');cue(wt(126)-.12,'hit');for(let i=0;i<15;i++)cue(F+i*.14,'pop',-5);
for(let i=0;i<7;i++)cue(G+.1+i*.14,'tick');cue(wt(132),'thud');cue(wt(136),'magic');cue(wt(137)+.05,'boing');cue(wt(137)+.1,'thud');
cue(wt(147)-.15,'pop');cue(wt(147)+.25,'thud');cue(V+.35,'pop');cue(wt(159)-.05,'pop');cue(wt(161)-.05,'pop');cue(wt(168)-.05,'thud');for(let i=0;i<10;i++)cue(wt(174)+.1+i*.1,'coin',-4);cue(wt(188)-.15,'fail');cue(D.dur+.55,'pop');cue(D.dur+1.85,'click');cue(D.dur+1.9,'chime');
