"""Monta los videos. Uso: python3 build.py <carpeta_de_clips> <carpeta_temporal> [video]
Salida: entregas/Barracuda_<video>_Textos_9x16.mp4 (textos + música) y _Limpia_ (solo sonido real, para audio trending)."""
import sys,os,subprocess as sp,re
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from concurrent.futures import ThreadPoolExecutor
from videos import V
RAW,TMP=sys.argv[1:3]; D=os.path.dirname(os.path.abspath(__file__)); SR=48000; FPS=30
ARENA=(247,240,230);ROJO=(199,61,48)
def run(c): sp.run(c,check=True)
F=lambda n,s: ImageFont.truetype(f"{D}/fonts/Montserrat_{n}.ttf",s)

def burbuja(text,y,path):
    im=Image.new("RGBA",(1080,1920),(0,0,0,0)); f=F("400Regular",56); L=[""]
    for w in text.split():
        t=(L[-1]+" "+w).strip()
        if f.getlength(t)>700: L.append(w)
        else: L[-1]=t
    W=max(f.getlength(l) for l in L)+84; H=len(L)*70+56; x=110
    sh=Image.new("L",im.size,0); ImageDraw.Draw(sh).rounded_rectangle((x,y+10,x+W,y+H+10),44,fill=130); im.paste((0,0,0,255),mask=sh.filter(ImageFilter.GaussianBlur(18)))
    d=ImageDraw.Draw(im); d.rounded_rectangle((x,y,x+W,y+H),44,fill=(250,246,240,255)); d.polygon([(x-26,y+H),(x+4,y+H-60),(x+60,y+H)],fill=(250,246,240,255))
    for i,l in enumerate(L): d.text((x+42,y+24+i*70),l,font=f,fill=(13,13,13,255))
    im.save(path)

def png(style,text,y,path):
    if style=="chat": return burbuja(text,y,path)
    im=Image.new("RGBA",(1080,1920),(0,0,0,0)); big,_,small=text.partition("|")
    size={"hook":84,"sub":60,"fin":76}[style]; f=F("600SemiBold",size); maxw=860; sp_=f.getlength(" ")
    words=[];red=False
    for tok in re.split(r"(\*)",big):
        if tok=="*": red=not red; continue
        words+=[(w,red) for w in tok.split()]
    lines=[[]];w0=0
    for w,r in words:
        l=f.getlength(w)
        if w0 and w0+sp_+l>maxw: lines.append([]);w0=0
        lines[-1].append((w,r)); w0+=l+(sp_ if w0 else 0)
    if len(lines)>1 and len(lines[-1])==1 and len(lines[-2])>2 and not lines[-1][0][1]: lines[-1].insert(0,lines[-2].pop())
    lh=int(size*1.24); boxes=Image.new("RGBA",im.size,(0,0,0,0)); txt=Image.new("RGBA",im.size,(0,0,0,0)); db,dt=ImageDraw.Draw(boxes),ImageDraw.Draw(txt)
    yy=y
    for L in lines:
        W=sum(f.getlength(w) for w,_ in L)+sp_*(len(L)-1); x=(1080-W)/2; i=0
        while i<len(L):
            j=i
            while j<len(L) and L[j][1]==L[i][1]: j+=1
            s=" ".join(w for w,_ in L[i:j]); l=f.getlength(s)
            if L[i][1]: db.rounded_rectangle((x-16,yy-2,x+l+16,yy+size*1.16),14,fill=ROJO+(255,))
            dt.text((x,yy),s,font=f,fill=ARENA+(255,)); x+=l+(20 if j<len(L) and L[j][0] in "?!.,:" else sp_); i=j
        yy+=lh
    if style=="fin":
        g=F("400Regular",44); dt.text((540,yy+22),small,font=g,fill=ARENA,anchor="ma"); yy+=112
        b=F("600SemiBold",40); s="BARRACUDA"; tr=13; W=sum(b.getlength(c)+tr for c in s)-tr; x=(1080-W)/2
        for c in s: dt.text((x,yy),c,font=b,fill=ARENA); x+=b.getlength(c)+tr
        g=F("600SemiBold",22); s="GASTROBAR & ROOFTOP · AGUADILLA"; tr=3; W=sum(g.getlength(c)+tr for c in s)-tr; x=(1080-W)/2
        for c in s: dt.text((x,yy+58),c,font=g,fill=ARENA); x+=g.getlength(c)+tr
        yy+=90
    # sombra suave detrás del texto para que se lea sin tapar la comida
    sh=Image.new("L",im.size,0); ImageDraw.Draw(sh).rounded_rectangle((40,y-40,1040,yy+40),90,fill=60 if style!="fin" else 95)
    sh=sh.filter(ImageFilter.GaussianBlur(70)); im.paste((10,8,8,255),mask=sh)
    a=txt.split()[3].filter(ImageFilter.GaussianBlur(11)).point(lambda v:min(255,int(v*1.25)))
    im=Image.alpha_composite(im,Image.merge("RGBA",[Image.new("L",im.size,c) for c in(10,8,8)]+[a]))
    Image.alpha_composite(Image.alpha_composite(im,boxes),txt).save(path)

def shot(a):
    n,i,t,fr=a; k,s0,_,v=t[:4]; out=f"{TMP}/c_{k.replace(':','')}_{s0}_{v}_{fr}.mp4"
    if os.path.exists(out): return out
    enc=["-an","-frames:v",str(fr),"-r",str(FPS),"-c:v","libx264","-preset","veryfast","-crf","14","-pix_fmt","yuv420p","-threads","2",out]
    grade="eq=contrast=1.035:saturation=1.06"
    if k.startswith("foto:"):
        run(["ffmpeg","-v","error","-y","-loop","1","-framerate","30","-i",f"{RAW}/{k[5:]}.jpg","-vf",
          f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='1+0.07*on/{fr}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s=1080x1920:fps=30,{grade}"]+enc)
    else:
        run(["ffmpeg","-v","error","-y","-ss",str(s0),"-i",f"{RAW}/{k}.mov","-vf",
          f"setpts=(PTS-STARTPTS)/{v},fps={FPS},scale=1080:1920:flags=lanczos,{grade},tpad=stop_mode=clone:stop=30"]+enc)
    return out

def real(n,cut):
    A=np.zeros((int(cut[-1]*SR/FPS)+SR,2))
    hp=butter(2,110,"hp",fs=SR,output="sos")
    for i,t in enumerate(V[n]["tomas"]):
        g=t[4]
        if not g or t[0].startswith("foto"): continue
        d=(cut[i+1]-cut[i])/FPS; p=f"{TMP}/{n}_{i:02d}.wav"
        run(["ffmpeg","-v","error","-y","-ss",str(t[1]),"-t",str(d+.12),"-i",f"{RAW}/{t[0]}.mov","-map","0:a:0","-vn","-ac","2","-ar",str(SR),p])
        x=sosfilt(hp,wavfile.read(p)[1]/32768,axis=0); m=len(x)
        rms=np.sqrt((x**2).mean())+1e-9; x*=min(10**(-19/20)/rms,8)*g; x=np.tanh(x*1.2)/1.2
        e=np.minimum(1,np.minimum(np.arange(m)/(.03*SR),np.arange(m)[::-1]/(.12*SR))); o=int(cut[i]*SR/FPS)
        A[o:o+m]+=(x*e[:,None])[:len(A)-o]
    return A

def musica(n,N,beat):
    """Base original sencilla (sin derechos de terceros): piano eléctrico, bajo, percusión suave."""
    c=V[n]; mood=c["mood"]; rng=np.random.default_rng(7); M=np.zeros((N+4*SR,2)); hz=lambda m:440*2**((m-69)/12)
    def add(t,x,g,pan=0.):
        o=int(t*SR)
        if o<N: x=x[:len(M)-o]; M[o:o+len(x),0]+=x*g*(1-pan*.5); M[o:o+len(x),1]+=x*g*(1+pan*.5)
    def ep(m,d):
        t=np.arange(int(d*SR))/SR; f=hz(m); return np.sin(2*np.pi*f*t+1.1*np.exp(-5*t)*np.sin(2*np.pi*f*2*t))*np.exp(-1.7*t/d*1.6)*np.minimum(1,t/.008)*np.minimum(1,(d-t)/.05)
    def bass(m,d):
        t=np.arange(int(d*SR))/SR; f=hz(m); return (np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t))*np.minimum(1,t/.01)*np.minimum(1,(d-t)/.08)
    def kick():
        t=np.arange(int(.28*SR))/SR; return np.sin(2*np.pi*(48*t+5*(1-np.exp(-28*t))))*np.exp(-13*t)
    def shk(d,lo=5000):
        t=np.arange(int(d*SR))/SR; return sosfilt(butter(2,lo,"hp",fs=SR,output="sos"),rng.normal(0,1,len(t)))*np.exp(-t*5/d)*np.minimum(1,t/.006)
    def wood(f=900):
        t=np.arange(int(.09*SR))/SR; return np.sin(2*np.pi*f*t)*np.exp(-55*t)
    prog={"groove":[(45,[57,60,64,67]),(41,[57,60,65,69]),(48,[55,60,64,67]),(43,[55,59,62,69])],
          "minimo":[(38,[62,65,69]),(38,[62,65,69]),(34,[62,65,70]),(33,[61,64,69])],
          "lofi":[(41,[57,60,64,67]),(40,[55,59,62,66]),(38,[53,57,60,64]),(43,[53,59,62,64])],
          "calido":[(48,[55,60,64,71]),(45,[55,60,64,67]),(41,[57,60,64,69]),(43,[55,59,62,69])]}[mood]
    nb=int(N/SR/beat)+1
    for b in range(nb):
        t=b*beat; r,ch=prog[(b//4)%4]
        if b%4==0:
            for j,m in enumerate(ch): add(t+j*.012,ep(m,beat*4.2),.075,(j-1.5)*.4)
            add(t,bass(r,beat*1.8),.17)
        if b%4==2 and mood!="minimo": add(t+beat/2,bass(r+7 if mood=="groove" else r,beat*.9),.13)
        if mood=="groove":
            if b%2==0 or b%8==7: add(t,kick(),.34)
            if b%2==1: add(t,shk(.13,2500),.035)
            for q in range(4): add(t+q*beat/4,shk(.05),.013+.012*(q==2),.5)
            for q in ([0,1.5] if b%2==0 else [.5]): add(t+q*beat/1.0*.5,wood(820 if b%4 else 1050),.05,-.6)
            if b%4!=0: add(t+beat/2,ep(ch[(b*2)%len(ch)]+12,beat*.7),.035,.5)
        elif mood=="minimo":
            if b%2==0: add(t,kick(),.3)
            add(t+beat/2,wood(620),.05,.5)
            if b%4==3: add(t+beat*.75,wood(760),.045,-.5)
        elif mood=="lofi":
            if b%4 in(0,): add(t,kick(),.3)
            if b%4==2: add(t+beat*.5,kick(),.22)
            if b%2==1: add(t+.012,shk(.16,1800),.03)
            for q in(0,.56): add(t+q*beat,shk(.05),.012,.4)
            if b%4 in(1,3): add(t+beat*.56,ep(ch[(b//2)%len(ch)]+12,beat*1.5),.04,-.4)
        else:
            if b%4==0: add(t,kick(),.24)
            for q in(0,.5,.75): add(t+q*beat,shk(.07,4200),.013+.01*(q==0),.5)
            add(t+(beat/2 if b%2 else 0),ep(ch[b%len(ch)]+12,beat*1.6),.045,(-1)**b*.5)
            if b%8==0: add(t,ep(ch[-1]+24,beat*3),.018,.3)
    t=np.arange(int(1.3*SR))/SR; ir=rng.normal(0,1,(len(t),2))*np.exp(-4.5*t)[:,None]; ir/=np.sqrt((ir**2).sum(0))
    wet=np.stack([fftconvolve(M[:,j],ir[:,j])[:len(M)] for j in(0,1)],1); M=sosfilt(butter(2,9000,"lp",fs=SR,output="sos"),M+.28*wet,axis=0)[:N]
    env=np.ones(N); fo=int(1.4*SR); env[-fo:]=np.linspace(1,0,fo)**1.5
    if "silencio" in c:
        for par in c["silencio"]:
            a,b=[int(x*beat*SR) for x in par]; r=int(.25*SR); env[a:b]=0; env[a:a+r]=np.linspace(1,0,r); env[b-40:b]=np.linspace(0,1,40)
    M*=env[:,None]; return M/np.sqrt((M**2).mean())

def make(n):
    c=V[n]; beat=60/c["bpm"]; acc=[0]
    for t in c["tomas"]: acc.append(acc[-1]+t[2])
    cut=[round(b*beat*FPS) for b in acc]; T=cut[-1]/FPS; N=int(T*SR)
    with ThreadPoolExecutor(3) as p: outs=list(p.map(shot,[(n,i,t,cut[i+1]-cut[i]) for i,t in enumerate(c["tomas"])]))
    open(f"{TMP}/{n}.txt","w").write("".join(f"file '{o}'\n" for o in outs))
    R=real(n,cut)[:N]; M=musica(n,N,beat)
    act=np.convolve((np.abs(R).max(1)>.02).astype(float)[::480],np.ones(40)/40,"same"); duck=np.interp(np.arange(N),np.arange(len(act))*480,1-.45*np.clip(act*1.4,0,1))
    mix=R+M*10**(-22/20)*duck[:,None]
    for nm,x in(("mix",mix),("real",R)): wavfile.write(f"{TMP}/{n}_{nm}.wav",SR,(np.clip(x,-1,1)*32767).astype(np.int16))
    enc=["-c:v","libx264","-preset","fast","-crf","20","-maxrate","10M","-bufsize","20M","-pix_fmt","yuv420p","-r","30","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","192k","-movflags","+faststart","-t",f"{T:.3f}"]
    base=["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{TMP}/{n}.txt"]
    ln="loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.6:level=false:attack=2:release=60"
    if os.environ.get("SOLO_AUDIO"):  # rehace el sonido sin volver a codificar la imagen
        for k,w,l in(("Limpia","real",ln.replace("-14","-16")),("Textos","mix",ln)):
            o=f"{D}/entregas/Barracuda_{n}_{k}_9x16.mp4"; q=f"{TMP}/{n}_{k}.mp4"
            run(["ffmpeg","-v","error","-y","-i",o,"-i",f"{TMP}/{n}_{w}.wav","-map","0:v","-map","1:a","-c:v","copy","-af",l,"-c:a","aac","-b:a","192k","-t",f"{T:.3f}","-movflags","+faststart",q]); os.replace(q,o)
        print(n,"audio"); return
    run(base+["-i",f"{TMP}/{n}_real.wav","-map","0:v","-map","1:a","-af",ln.replace("-14","-16")]+enc+[f"{D}/entregas/Barracuda_{n}_Limpia_9x16.mp4"])
    cmd=base+["-i",f"{TMP}/{n}_mix.wav"]; fc=[];last="0:v"
    for i,(a,b,st,tx,y) in enumerate(c["textos"]):
        p=f"{TMP}/{n}_t{i}.png"; png(st,tx,y,p); s,e=a*beat,min(b*beat,T); d=e-s
        cmd+=["-loop","1","-framerate","30","-t",f"{d:.3f}","-i",p]
        fin="" if s==0 else "fade=in:st=0:d=0.22:alpha=1,"
        fout="" if st=="fin" else f"fade=out:st={d-.16:.3f}:d=0.16:alpha=1,"
        fc+= [f"[{i+2}:v]format=rgba,{fin}{fout}setpts=PTS+{s:.3f}/TB[t{i}]",f"[{last}][t{i}]overlay=0:0:eof_action=pass[o{i}]"]; last=f"o{i}"
    run(cmd+["-filter_complex",";".join(fc),"-map",f"[{last}]","-map","1:a","-af",ln]+enc+[f"{D}/entregas/Barracuda_{n}_Textos_9x16.mp4"])
    print(n,f"{T:.1f}s",flush=True)
for n in ([sys.argv[3]] if len(sys.argv)>3 else V): make(n)
