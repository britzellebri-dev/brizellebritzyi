"""python3 casitas/montar.py imagen.mp4 salida.mp4 — une imagen, voz, música original, efectos, subtítulos y logo."""
import sys, os, json, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from PIL import Image, ImageDraw, ImageFont
A=os.path.dirname(os.path.abspath(__file__));T=tempfile.mkdtemp();vid,sal=sys.argv[1:3];AN=int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width','-of','csv=p=0',vid],capture_output=True,text=True).stdout)>1080;J=json.load(open(f'{A}/tiempos.json'));L=J['L'];E={l['id']:l for l in L};D=J['dur']
R,v=wavfile.read(f'{A}/voz.wav');v=v/32768;N=len(v);mu=np.zeros(N+R*3);fx=np.zeros(N+R*3);rng=np.random.default_rng(4)
def nota(b,t,f,vol,d,arm=(1,.35,.12),dec=5):
    n=int(d*R);x=np.arange(n)/R;y=sum(a*np.sin(2*np.pi*f*k*x) for k,a in enumerate(arm,1))*np.exp(-dec*x/d)*np.minimum(x*200,1);i=int(t*R)
    if 0<=i<len(b): y=y[:len(b)-i];b[i:i+len(y)]+=y*vol
def barrido(t,f0,f1,vol,d):
    n=int(d*R);u=np.linspace(0,1,n);f=f0*(f1/f0)**u;i=int(t*R);fx[i:i+n]+=vol*np.sin(2*np.pi*np.cumsum(f)/R)*np.sin(np.pi*u)**.6
def viento(t,d,vol):
    n=int(d*R);y=rng.normal(0,1,n);lo=sosfilt(butter(2,[250,900],'band',fs=R,output='sos'),y);hi=sosfilt(butter(2,[900,2400],'band',fs=R,output='sos'),y);u=np.linspace(0,1,n);env=np.minimum(u*6,1)*np.minimum((1-u)*4,1);i=int(t*R);fx[i:i+n]+=vol*env*(lo*(.8+.2*np.sin(u*d*9))+hi*.45*(.5+.5*np.sin(u*d*13)))
hz=lambda m:440*2**((m-69)/12);p=60/108
mel=[72,None,76,79,None,76,72,None,74,None,77,81,None,77,74,None,76,None,79,84,83,79,76,None,74,77,76,74,72,None,None,None];baj=[48,45,53,55];ac=[(60,64,67),(57,60,64),(60,65,69),(59,62,67)]
hoy=lambda t:any(E[f]['a']-.1<t<E[f]['b'] for f in('fu1','fu2','fu3'))
triste=lambda t:E['e2']['a']-.2<t<E['f1']['a']-.1
for i in range(int(D/(p/2))):
    t=i*p/2;c=(i//8)%4;f=t>E['f1']['b'];g=.35 if triste(t) else 1
    if hoy(t): continue
    m=mel[i%32]
    if m: nota(mu,t,hz(m),.17*(1.25 if f else 1)*(.8 if triste(t) else 1),.55)
    if m and f: nota(mu,t,hz(m+12),.05,.4)
    if i%4==0: nota(mu,t,hz(baj[c]),.3*g,.5,(1,.25))
    if i%2 and not triste(t): [nota(mu,t,hz(n),.06,.22) for n in ac[c]]
    if i%4==2 and not triste(t): n=int(.05*R);k=int(t*R);mu[k:k+n]+=rng.normal(0,.06 if f else .035,n)*np.exp(-np.arange(n)/R*70)
for h in('b1','c1','d1'): # la casita se arma: gotitas que suben
    for j in range(9): barrido(E[h]['a']+.25+j*.11,320+j*55,620+j*90,.13,.07)
    [nota(fx,E[h]['a']+1.35+j*.06,hz(84+q),.1,.6) for j,q in enumerate((0,4,7))]
for h,vol in(('fu1',.16),('fu2',.16),('fu3',.2)): viento(E[h]['a'],E[h]['b']-E[h]['a']+.1,vol*2.2)
for h in('fu1','fu2'):
    t=E[h]['a']+.35;barrido(t,300,1100,.16,.7);[nota(fx,t+.05+j*.07,hz(76-j*2+(j%3)*5),.07,.12,(1,.5,.3)) for j in range(12)];barrido(t+1.1,900,350,.12,.45)
for j,q in enumerate((72,76,79,84,88)): nota(fx,E['d3']['a']-.12+j*.07,hz(q),.15,.8)
for j in range(4): barrido(E['e2']['a']+.3+j*.6,900,600,.035,.12)
barrido(E['f1']['b']-.45,400,1000,.13,.5)
for j,q in enumerate((84,88,91,96,100)): nota(fx,E['f1']['b']+.1+j*.06,hz(q),.1,.9);nota(fx,E['soy']['a']+.45+j*.06,hz(q),.1,.9)
e=np.convolve(np.abs(v),np.ones(R//4)/(R//4),'same');mu=mu[:N]*.5/(1+2.2*e/e.max());fx=fx[:N]*.8/(1+.8*e/e.max());x=v+mu+fx;x[-int(.5*R):]*=np.linspace(1,0,int(.5*R));wavfile.write(f'{T}/a.wav',R,(x/np.abs(x).max()*.9*32767).astype(np.int16))
P=[]
for l in L:
    if l['id'][:2]=='fu': P.append((l['a']+.15,l['b']-.05,l['x'],'g'));continue
    w=l['x'].split();q=[len(s)+2+(4 if s[-1] in '.!?…,' else 0) for s in w];a=l['a'];tot=l['b']-a+.12
    # grupos de hasta 2 palabras cortas, para que se alcance a leer
    G=[];
    for s,z in zip(w,q):
        if G and len(G[-1][0])+len(s)<11 and G[-1][0][-1] not in '.!?…,': G[-1]=[G[-1][0]+' '+s,G[-1][1]+z]
        else: G.append([s,z])
    for s,z in G: d=tot*z/sum(q);P.append((a,a+d,s,'v' if l['q']=='V' else 'n'));a+=d
F=lambda n:ImageFont.truetype(f'{A}/../../fuentes/Baloo2-ExtraBold.ttf',n)
clave=('estrellita','casita','Uno','Dos','Tres','Vientito','destellitos','Briti','amigo','Sopla','cayó');ent=['-i',vid];g='[0:v]null[v0];'
for i,(a,b,s,c) in enumerate(P):
    im=Image.new('RGBA',(1080,340));dr=ImageDraw.Draw(im);f=F((190 if AN else 215) if c=='g' else 100 if AN else 116)
    while dr.textlength(s,font=f)>960: f=F(f.size-4)
    dr.text((540,170),s,font=f,anchor='mm',fill=(120,214,255) if c in 'gv' else (255,214,40) if any(k in s for k in clave) else 'white',stroke_width=20 if c=='g' else 15,stroke_fill=(74,12,130))
    im.save(f'{T}/{i}.png');ent+=['-i',f'{T}/{i}.png'];y=f"{-10 if AN else 105}+10*sin(t*30)" if c=='g' else f"{812 if AN else 1415}+40*exp(-14*max(t-{a:.3f},0))";X=f"(W-w)/2-{330 if AN else 0}+14*sin(t*41)" if c=='g' else '(W-w)/2'
    g+=f"[v{i}][{i+1}:v]overlay='{X}':'{y}':enable='between(t,{a:.3f},{b-.001:.3f})'[v{i+1}];"
n=len(P);l=Image.open(f'{A}/../../../laminas/logo-briti.png').convert('RGBA');l.resize((520,int(520*l.height/l.width)),Image.LANCZOS).save(f'{T}/l.png');a=E['soy']['a']+.45
g+=f"[v{n}][{n+1}:v]overlay=(W-w)/2+{400 if AN else 0}:'{560 if AN else 1390}+90*exp(-6*max(t-{a},0))*cos(13*(t-{a}))':enable='gte(t,{a})'[v];"
subprocess.run(['ffmpeg','-v','error','-y',*ent,'-i',f'{T}/l.png','-i',f'{T}/a.wav','-filter_complex',g+f'[{n+2}:a]loudnorm=I=-15:TP=-1.5,aresample=48000:async=1:first_pts=0[a]','-map','[v]','-map','[a]','-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',sal],check=True);print(sal,D)
