"""Divide em 2 partes os desenhos com mais de 60 s (limite do Stories), sempre numa troca de cena com pausa na fala.
Uso: python3 lib/stories.py <pasta dos .json de cues> <pacote> <saida> NN=pasta ..."""
import json,sys,glob,os,subprocess,concurrent.futures as cf
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); R,P,O=sys.argv[1:4]
def go(x):
    n,d=x.split('='); f=glob.glob(f'{P}/{n}_*.mp4')[0]; b=os.path.basename(f)[:-4]; q=json.load(open(f'{R}/{d}.json')); D=q['dur']; w=json.load(open(f'{A}/{d}/dados.json'))['words']
    C=[]
    for a,y in zip(w,w[1:]):   # entre duas palavras: fim de frase + pausa longa + (de preferência) troca de cena
        t=y['t']; g=max(0,t-a['e'])
        if max(D*.36,D-57)<=t<=min(D*.68,57): C.append((min(g,.8)+(.5 if a['w'][-1:] in '.?!' else 0)+(.4 if any(abs(t-c)<.12 for c in q['cuts']) else 0),g,t))
    _,g,t=max(C); c=round((t-min(.07,g/2))*30)/30
    for i,(x0,x1) in enumerate(((0,c),(c,D)),1):
        l=x1-x0; subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{x0:.4f}','-i',f,'-t',f'{l:.4f}','-vf','setpts=PTS-STARTPTS','-af',f'afade=in:d=0.03,afade=out:st={l-.04:.3f}:d=0.04','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-r','30','-c:a','aac','-aac_pns','0','-aac_tns','0','-b:a','192k','-movflags','+faststart',f'{O}/{b}_parte{i}.mp4'],check=True)
    pre=' '.join(y['w'] for y in w if y['t']<t)[-55:]; pos=' '.join(y['w'] for y in w if y['t']>=t)[:45]
    return f'{b} corte {c:.2f}/{D} pausa {g:.2f}s  …{pre} || {pos}'
with cf.ThreadPoolExecutor(3) as e:
    for r in e.map(go,sys.argv[4:]): print(r)
