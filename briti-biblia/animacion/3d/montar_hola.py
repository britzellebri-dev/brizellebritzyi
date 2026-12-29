"""Une imagen 3D + voz + música original + subtítulos palabra por palabra.  python3 montar_hola.py video.mp4 voz.wav salida.mp4"""
import sys, os, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from PIL import Image, ImageDraw, ImageFont
A=os.path.dirname(os.path.abspath(__file__));T=tempfile.mkdtemp();vid,voz,sal=sys.argv[1:4];r,v=wavfile.read(voz);v=v/32768;D=len(v)/r;m=np.zeros(len(v)+r*2)
def nota(t,f,vol,d,arm=(1,.35,.12)):
    n=int(d*r);x=np.arange(n)/r;y=sum(a*np.sin(2*np.pi*f*(k*k*.02+k)*x) for k,a in enumerate(arm,1))*np.exp(-5*x/d)*np.minimum(x*200,1);i=int(t*r)
    if i<len(m): y=y[:len(m)-i];m[i:i+len(y)]+=y*vol
hz=lambda n:440*2**((n-69)/12);p=60/108
mel=[72,76,79,76,81,79,76,74, 72,76,79,84,83,79,81,79];baj=[48,48,53,55]
for i in range(int(D/(p/2))+1): nota(i*p/2,hz(mel[i%16]),.16,.5)
for i in range(int(D/p)+1):
    nota(i*p,hz(baj[i//2%4]),.3,.45,(1,.2)); [nota(i*p+p/2,hz(baj[i//2%4]+q),.07,.25) for q in (12,16,19)]
    n=int(.05*r);k=int((i*p+p/2)*r);m[k:k+n]+=np.random.default_rng(i).normal(0,.05,n)*np.exp(-np.arange(n)/r*70) # palmadita suave
for t0 in (3.42,6.35): [nota(t0+j*.05,hz(84+q),.12,.5) for j,q in enumerate((0,4,7,12))] # brillo mágico
m=m[:len(v)];e=np.convolve(np.abs(v),np.ones(r//5)/(r//5),'same');m*=.75/(1+9*e/e.max()*.35);f=int(.35*r);m[-f:]*=np.linspace(1,0,f)
x=v+m*.55;wavfile.write(f'{T}/a.wav',r,(x/np.abs(x).max()*.9*32767).astype(np.int16))
P=[(.6,1.12,'¡Hola,'),(1.12,1.6,'hola,'),(1.6,2.6,'destellitos!'),(3.0,3.42,'Soy'),(3.42,4.45,'Briti'),(4.6,5.2,'¿Listos'),(5.2,5.5,'para'),(5.5,6.5,'descubrir?')]
ft=ImageFont.truetype(f'{A}/../fuentes/Baloo2-ExtraBold.ttf',118);ent=['-i',vid];g='[0:v]null[v0];'
for i,(a,b,t) in enumerate(P):
    im=Image.new('RGBA',(1080,240));ImageDraw.Draw(im).text((540,120),t,font=ft,anchor='mm',fill=(255,214,40) if t in('destellitos!','Briti','descubrir?') else 'white',stroke_width=15,stroke_fill=(74,12,130));im.save(f'{T}/{i}.png');ent+=['-i',f'{T}/{i}.png']
    g+=f"[v{i}][{i+1}:v]overlay=0:'1500+40*exp(-14*max(t-{a},0))':enable='between(t,{a},{b}-0.001)'[v{i+1}];"
subprocess.run(['ffmpeg','-v','error','-y',*ent,'-i',f'{T}/a.wav','-filter_complex',g+f'[{len(P)+1}:a]loudnorm=I=-15:TP=-1.5,aresample=48000:async=1:first_pts=0[a]','-map',f'[v{len(P)}]','-map','[a]','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',sal],check=True)
