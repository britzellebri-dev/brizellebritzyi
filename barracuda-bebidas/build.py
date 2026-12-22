"""Monta los 4 vídeos. Uso: python3 build.py CARPETA_ORIGINALES CARPETA_TRABAJO [nombre ...]"""
import sys,os,shutil,subprocess as sp,wave
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
from edl import VIDEOS
RAW,W=sys.argv[1:3]; NOM=sys.argv[3:] or list(VIDEOS); AQ=os.path.dirname(os.path.abspath(__file__)); SR=48000; FPS=30
os.makedirs(W,exist_ok=True)
def ff(*a,**k): return sp.run(['ffmpeg','-v','error','-y',*map(str,a)],check=True,stdin=k.pop('stdin',sp.DEVNULL),**k)
def clip(c): return f'{RAW}/IMG_{c}.MOV'
ENC='-c:v libx264 -preset veryfast -crf 13 -pix_fmt yuv420p -r 30 -video_track_timescale 30000 -an'.split()
LOOK='eq=contrast=1.04:saturation=1.05'
# ---------- imagen
def corte(k,j,s):
    o=f'{W}/{k}_{j:02d}.mp4'; n=round(s['d']*FPS); key=o+'.txt'
    if os.path.exists(key) and open(key).read()==repr(s): return o
    if s['t']=='v':
        cw,ch=2160/s['z'],3840/s['z']; x=(2160-cw)*s['x']; y=(3840-ch)*s['y']
        ff('-ss',s['i'],'-t',s['d']*s['v']+.3,'-threads',2,'-i',clip(s['c']),'-vf',f"crop={int(cw)//2*2}:{int(ch)//2*2}:{int(x)}:{int(y)},scale=1080:1920:flags=lanczos,setsar=1,setpts=(PTS-STARTPTS)/{s['v']},fps=30,{LOOK},tpad=stop=10:stop_mode=clone",'-frames:v',n,*ENC,o)
    elif s['t']=='q':
        a=[];f=''
        for i,(c,t) in enumerate(s['q']): a+=['-ss',t,'-t',s['d']+.3,'-i',clip(c)]; f+=f'[{i}]scale=540:960,setsar=1,setpts=PTS-STARTPTS,fps=30,{LOOK},tpad=stop=30:stop_mode=clone[a{i}];'
        ff(*a,'-filter_complex',f+'[a0][a1]hstack[t];[a2][a3]hstack[b];[t][b]vstack,drawbox=x=537:y=0:w=6:h=1920:color=0x0D0D0D:t=fill,drawbox=x=0:y=957:w=1080:h=6:color=0x0D0D0D:t=fill','-frames:v',n,*ENC,o)
    else:
        im=ImageOps.fit(ImageOps.exif_transpose(Image.open(f"{RAW}/{s['c']}")).convert('RGB'),(1620,2880),Image.LANCZOS,centering=(s['x'],s['y']))
        p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-',*ENC,o],stdin=sp.PIPE)
        for f in range(n):
            z=s['a']+(s['b']-s['a'])*f/n; w,h=1620/z,2880/z
            p.stdin.write(im.resize((1080,1920),Image.BICUBIC,box=((1620-w)*s['x'],(2880-h)*s['y'],(1620-w)*s['x']+w,(2880-h)*s['y']+h)).tobytes())
        p.stdin.close(); assert p.wait()==0
    open(key,'w').write(repr(s)); return o
# ---------- textos (Montserrat, sin cursivas)
SB,MD=(f'{AQ}/fonts/Montserrat-{x}.ttf' for x in('SemiBold','Medium')); ROJO,ARENA=(199,61,48),(230,215,198)
def texto(tipo,t,y,o):
    y0=y; L=t.split('|'); capa=Image.new('RGBA',(1080,1920)); d=ImageDraw.Draw(capa)
    def linea(s,f,y,fill=(255,255,255),ast=False):
        w=d.textlength(s,font=f)+(d.textlength(' *',font=f) if ast else 0); x=(1080-w)/2
        d.text((x,y),s,font=f,fill=fill)
        if ast: d.text((x+d.textlength(s+' ',font=f),y),'*',font=f,fill=(232,84,68))
        return y+f.size*1.2
    ft=ImageFont.truetype
    if tipo=='gancho':
        for i,s in enumerate(L): y=linea(s,ft(SB,88 if max(map(len,L))<20 else 60),y,ast=i==len(L)-1)
    elif tipo=='titulo': y=linea(L[0],ft(SB,76),y,ast=True); linea(L[1],ft(SB,42),y+8,ARENA)
    elif tipo=='sub': linea(L[0],ft(SB,52),y)
    elif tipo=='mini': linea(L[0],ft(SB,44),y-22)
    elif tipo=='num':
        d.ellipse((480,y-60,600,y+60),fill=ROJO); f=ft(SB,68); d.text((540,y+1),L[0],font=f,fill='white',anchor='mm'); linea(L[1],ft(SB,52),y+82)
    elif tipo=='quad':
        for i,(a,b) in enumerate(((270,85),(810,85),(270,1090),(810,1090))):
            d.ellipse((a-48,b-48,a+48,b+48),fill=ROJO); d.text((a,b+1),str(i+1),font=ft(SB,54),fill='white',anchor='mm')
        f=ft(SB,54); w=d.textlength(L[0],font=f); d.rounded_rectangle((540-w/2-40,y-58,540+w/2+40,y+58),58,fill=(13,13,13,255)); d.text((540,y),L[0],font=f,fill='white',anchor='mm')
    elif tipo=='cierre':
        linea(L[0],ft(SB,58),y); f=ft(SB,50); s='BARRACUDA'; sp_=16; w=sum(d.textlength(c,font=f)+sp_ for c in s)-sp_; x=(1080-w)/2; yy=y+105
        for c in s: d.text((x,yy),c,font=f,fill='white'); x+=d.textlength(c,font=f)+sp_
        f=ft(SB,29); s='GASTROBAR'; w=sum(d.textlength(c,font=f)+10 for c in s)-10; x=(1080-w)/2
        for a,b in((x-110,x-24),(x+w+24,x+w+110)): d.line((a,yy+90,b,yy+90),fill=(232,84,68),width=3)
        for c in s: d.text((x,yy+74),c,font=f,fill='white'); x+=d.textlength(c,font=f)+10
    a=capa.getchannel('A'); som=Image.new('RGBA',capa.size)
    if y0<600:   # degradado suave arriba: legible sobre cielo, madera o luces sin tapar el trago
        g=np.clip(1-np.arange(1920)/680,0,1)**1.2*170; som.putalpha(Image.fromarray(np.repeat(g[:,None],1080,1).astype('u1')))
    elif tipo in('gancho','sub'):
        x0,yy0,x1,yy1=a.getbbox(); ImageDraw.Draw(som).rounded_rectangle((x0-36,yy0-28,x1+36,yy1+28),28,fill=(13,13,13,205))
    for r,k in((26,.75),(6,.55)): som=Image.alpha_composite(som,Image.merge('RGBA',[Image.new('L',capa.size,0)]*3+[a.filter(ImageFilter.GaussianBlur(r)).point(lambda v,k=k:min(255,int(v*k*1.5)))]))
    Image.alpha_composite(som,capa).save(o)
# ---------- sonido
def pcm(f,i=0,d=None,fil='anull'):
    r=ff('-ss',i,*(['-t',d] if d else []),'-i',f,'-af',fil,'-ac',1,'-ar',SR,'-f','s16le','-',stdout=sp.PIPE).stdout
    return np.frombuffer(r,'<i2')/32768.
rms=lambda x:np.sqrt((x**2).mean())+1e-9
def norm(x,db): return x/rms(x)*10**(db/20)
def biblioteca():
    rng=np.random.default_rng(7); n=SR*4; y=np.zeros(n+SR)   # vertido: burbujas de Minnaert + el chorro real de IMG_6109
    for t0 in np.sort(rng.uniform(0,4,1500)):
        f0=np.exp(rng.normal(np.log(1100),.55)); dur=.006+10/f0; m=int(dur*4*SR); t=np.arange(m)/SR; a=rng.exponential(1)*(700/f0)**.4
        i=int(t0*SR); y[i:i+m]+=(a*np.exp(-t/dur)*np.sin(2*np.pi*(f0*t+f0*1.2*t*t)))[:len(y)-i]
    y=norm(y[:n],-25); real=pcm(clip('6109'),2.65,.85,'highpass=f=250'); ref=pcm(f'{RAW}/ref_1g9596.mp4',6.6,.75,'highpass=f=200')
    for x,g in((real,-24),(ref,-24)):
        for k in range(0,n-len(x),int(len(x)*.8)): y[k:k+len(x)]+=norm(x,g)*np.hanning(len(x))*.8
    fz=pcm(f'{RAW}/ref_1g9596.mp4',9.15,3.3,'highpass=f=700'); hielo=pcm(clip('6108'),1.9,1.6,'highpass=f=200')
    mar=pcm(clip('6149'),0,4,'highpass=f=150,lowpass=f=5000'); mar=np.r_[mar,mar[::-1]]
    bar=pcm(clip('6164'),0,3,'highpass=f=150,lowpass=f=6000')
    return dict(pour=norm(y,-24),fizz=norm(fz,-28),ice=norm(np.r_[hielo,hielo,hielo],-24),bar=norm(np.r_[bar,bar[::-1]],-38),mar=norm(mar,-36))
def audio(k,v,B):
    N=int(sum(s['d'] for s in v['cortes'])*SR); out=np.zeros(N); p=0
    for s in v['cortes']:
        n=int(s['d']*SR); e=np.ones(n); r=int(.02*SR); e[:r]=np.linspace(0,1,r); e[-r:]=np.linspace(1,0,r)
        if s['t']=='v' and s['c'] not in('6121','1439'):
            x=pcm(clip(s['c']),s['i'],s['d'],'highpass=f=220,afftdn=nr=14:nf=-38'); x=np.pad(x,(0,max(0,n-len(x))))[:n]
            # el shaker va al frente; el resto, ambiente contenido sin subir el ruido más de 14 dB
            obj=-19 if s['c']=='6108' and s['i']>7 else -33; g=min(10**(obj/20)/rms(x),10**(14/20)); out[p:p+n]+=x*g*10**(s['amb']/20)*e
        if not any(a[0] in('mar','bar') for a in s['s']): i=p%(3*SR); out[p:p+n]+=np.tile(B['bar'],3)[i:i+n]*e   # nunca queda mudo
        for nom,des,db in s['s']:
            b=B[nom]; i=int(des*SR); x=b[i:i+n]; x=np.pad(x,(0,n-len(x))); out[p:p+n]+=x*10**(db/20)*e
        p+=n
    out=np.tanh(out/.22)*.22   # redondea golpes sueltos (hielo, shaker) antes del limitador
    f=int(.5*SR); out[-f:]*=np.linspace(1,0,f)
    w=wave.open(f'{W}/{k}.wav','w'); w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR); w.writeframes((np.clip(out,-1,1)*32767).astype('<i2').tobytes()); w.close()
B=biblioteca()
def montar(k):
    v=VIDEOS[k]; D=sum(s['d'] for s in v['cortes'])
    with ThreadPoolExecutor(3) as ex: P=list(ex.map(lambda a:corte(k,*a),enumerate(v['cortes'])))
    open(f'{W}/{k}.lst','w').write(''.join(f"file '{p}'\n" for p in P)); audio(k,v,B)
    A='volume=6dB,alimiter=limit=0.8:level=0,loudnorm=I=-14.5:TP=-2:LRA=11,aresample=192000,alimiter=limit=0.75:attack=2:level=0,volume=-2.5dB,aresample=48000,pan=stereo|c0=c0|c1=c0'
    base=['-f','concat','-safe',0,'-i',f'{W}/{k}.lst','-i',f'{W}/{k}.wav']; X=f'-t {D} -c:v libx264 -preset fast -crf 19 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -movflags +faststart -color_primaries bt709 -color_trc bt709 -colorspace bt709'.split()
    img=[];f='';u='0:v'
    C=np.r_[0,np.cumsum([s['d'] for s in v['cortes']])]; pega=lambda x:min(C,key=lambda c:abs(c-x)) if min(abs(C-x))<.21 else x
    for i,(a,b,tp,t,y) in enumerate(v['textos']):
        a,b=float(pega(a)),float(pega(b))   # si el texto cambia en un corte, entra y sale en seco con él
        o=f'{W}/{k}_t{i}.png'; texto(tp,t,y,o); img+=['-loop',1,'-framerate',30,'-t',b-a,'-i',o]
        fi='' if a in C else 'fade=in:st=0:d=0.15:alpha=1,'
        fo='' if b in C else f'fade=out:st={b-a-.15}:d=0.15:alpha=1,'
        f+=f"[{i+2}]format=rgba,{fi}{fo}setpts=PTS+{a}/TB[t{i}];[{u}][t{i}]overlay=eof_action=pass[o{i}];"; u=f'o{i}'
    E=f'{AQ}/entregas/Barracuda_{k}'
    if os.environ.get('SOLO_AUDIO'):   # cambia solo el sonido, sin volver a codificar la imagen
        for x in('_Textos_9x16.mp4','_Limpia_9x16.mp4'):
            ff('-i',E+x,'-i',f'{W}/{k}.wav','-map','0:v','-map','1:a','-c:v','copy','-af',A,'-t',D,'-c:a','aac','-b:a','192k','-movflags','+faststart',f'{W}/tmp_{k}.mp4'); shutil.move(f'{W}/tmp_{k}.mp4',E+x)
        print('sonido',k,D); return
    ff(*base,*img,'-filter_complex',f+f'[1:a]{A}[a]','-map',f'[{u}]','-map','[a]',*X,E+'_Textos_9x16.mp4')
    ff(*base,'-map','0:v','-map','1:a','-af',A,*X,E+'_Limpia_9x16.mp4'); print('listo',k,D)
for k in NOM: montar(k)
