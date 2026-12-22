// render.js <cenas.js> <pasta_dados> <fonte Instrument Serif> sheet out.jpg t1,t2,... | video out.mp4 | cues out.json
const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');
const [,,CENAS,DIR,SERIF,MODE,OUT,TS]=process.argv;const D=JSON.parse(fs.readFileSync(DIR+'/dados.json'));
const b64=(f,m)=>`data:${m};base64,`+fs.readFileSync(f).toString('base64');
async function page(b){const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error('ERRO',e.message);process.exit(1)});
 await p.exposeFunction('getImg',i=>b64(`${DIR}/ele/${String(i).padStart(5,'0')}.webp`,'image/webp'));
 await p.setContent(`<style>@font-face{font-family:ISerif;src:url(${b64(SERIF,'font/ttf')})}*{margin:0}body{background:#000}</style><svg id="s" width="1080" height="1920" viewBox="0 0 1080 1920"></svg><p style="position:absolute;top:-300px;font-family:ISerif">a</p>`);
 await p.addScriptTag({content:`const D=${JSON.stringify(D)};const CAPA="${fs.existsSync(DIR+'/capa.png')?b64(DIR+'/capa.png','image/png'):''}";\n`+fs.readFileSync(__dirname+'/lib.js','utf8')+'\n'+fs.readFileSync(__dirname+'/objetos.js','utf8')+'\n'+fs.readFileSync(CENAS,'utf8')+'\nbuildCaps();'});
 await p.evaluate(()=>Promise.all([document.fonts.load('40px ISerif'),document.fonts.ready]));return p}
(async()=>{const b=await chromium.launch();
 if(MODE=='ele'){const p=await page(b);fs.writeFileSync(OUT,JSON.stringify(await p.evaluate(()=>({ele_out:SCENES.map((s,i)=>s.h?[s.a-.06,(SCENES[i+1]?SCENES[i+1].a:D.dur)+.02]:0).filter(Boolean),...CFG}))));return b.close()}
 if(MODE=='cues'){const p=await page(b);fs.writeFileSync(OUT,JSON.stringify(await p.evaluate(()=>({cues:CUES,cuts:SCENES.map(s=>s.a),dur:D.dur,tail:TAIL}))));return b.close()}
 if(MODE=='sheet'){const p=await page(b),ts=TS.split(',').map(Number),shots=[];for(const t of ts){await p.evaluate(t=>draw(t),t);shots.push((await p.screenshot({type:'jpeg',quality:88})).toString('base64'))}
  const q=await b.newPage({viewport:{width:7*290,height:Math.ceil(ts.length/7)*516}});await q.setContent('<style>*{margin:0}body{background:#888;font-size:0}img{width:286px;margin:2px}</style>'+shots.map(s=>`<img src="data:image/jpeg;base64,${s}">`).join(''));await q.screenshot({path:OUT,type:'jpeg',quality:88});return b.close()}
 const N=Math.round((D.dur+3.5)*30),K=4,step=Math.ceil(N/K);
 await Promise.all([...Array(K).keys()].map(async w=>{const p=await page(b),ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-vf','scale=in_range=pc:out_range=tv,format=yuv420p','-c:v','libx264','-threads','2','-preset','fast','-crf','18',`${OUT}.${w}.mp4`],{stdio:['pipe','inherit','inherit']});
  for(let i=w*step;i<Math.min(N,(w+1)*step);i++){await p.evaluate(t=>draw(t),i/30);if(!ff.stdin.write(await p.screenshot({type:'jpeg',quality:95})))await new Promise(r=>ff.stdin.once('drain',r))}
  ff.stdin.end();await new Promise(r=>ff.on('close',r))}));
 fs.writeFileSync(OUT+'.txt',[...Array(K).keys()].map(w=>`file '${require('path').basename(OUT)}.${w}.mp4'`).join('\n'));await b.close()})();
