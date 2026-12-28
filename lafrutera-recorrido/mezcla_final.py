# Mezcla final: voz + música + efectos de biblioteca (Pixabay). python3 mezcla_final.py <efectos/> <guia_ritmo.wav> <voz.wav> <salida.wav>
import numpy as np,wave,sys
D,GU,VO,OUT=sys.argv[1:];SR=48000;N=30*SR
def rd(p):
    w=wave.open(p);a=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768;return a.reshape(-1,w.getnchannels())
def save(p,a):
    w=wave.open(p,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes());w.close()
db=lambda x:10**(x/20)
# punto de sincronía (s) de cada archivo: el instante que debe caer sobre la imagen
SY={'chime':.411,'click-soft':.045,'click':.045,'notification':.081,'ping':.318,'pop':.112,'sparkle':.02,'whoosh-short':.164,'whoosh':.164}
W={}
for k in SY:
    a=rd(f'{D}/{k}.wav');a=np.repeat(a,2,1) if a.shape[1]==1 else a
    m=a.mean(1)**2;W[k]=a/np.sqrt(np.convolve(m,np.ones(480)/480,'same').max())   # todos al mismo nivel de pico RMS
fx=np.zeros((N,2));lista=[]
def ev(t,k,g,r=1.,pan=0.):
    a=W[k];n=int(len(a)/r);i=np.arange(n)*r;b=np.stack([np.interp(i,np.arange(len(a)),a[:,c]) for c in(0,1)],1)
    f=min(480,n);b[-f:]*=np.linspace(1,0,f)[:,None]
    b=b*np.array([1-max(0,pan),1+min(0,pan)])*db(g);s=round((t-SY[k]/r)*SR)
    if s<0:b=b[-s:];s=0
    b=b[:N-s];fx[s:s+len(b)]+=b;lista.append((round(t,2),k))
# gancho: caen los pines (uno de cada dos suena, para no saturar), de izquierda a derecha
ev(.2,'whoosh',-21,.85)
for i in range(1,20,2):ev(.12+i*.1+.16,'pop',-27,1+.035*(i%5),-.5+i/19)
ev(1.05,'click-soft',-25)
ev(2.8,'whoosh-short',-19,.9);ev(3.0,'ping',-24)
for i in range(1,20):
    t=3+i
    if i<8:ev(t+.06,'whoosh-short',-21,1.15+.05*(i%3));ev(t+.1,'pop',-25,1+.04*(i%4))       # oeste: desliza
    elif i<12:ev(t+.06,'whoosh-short',-21,.95+.05*(i%3));ev(t+.12,'click-soft',-23)          # sur: sube
    else:ev(t,'click',-21,.96+.04*(i%3));ev(t+.08,'pop',-26,1.05+.04*(i%4))                   # metro: corte
ev(23.0,'chime',-20);ev(23.45,'sparkle',-27)
ev(25.05,'whoosh-short',-21,.95);ev(25.75,'whoosh',-20);ev(25.78,'sparkle',-26,1.1)
ev(27.05,'whoosh-short',-22,1.1);ev(27.5,'pop',-19);ev(27.56,'click',-22);ev(28.0,'notification',-23)
# música sin efectos, con hueco en la zona de la voz
g=rd(GU)[:N].mean(1);F=np.fft.rfft(g);f=np.fft.rfftfreq(N,1/SR);g=np.fft.irfft(F*10**(-4.5/20*np.exp(-(np.log2((f+1)/2000)/1.1)**2)),N)
g/=np.sqrt(np.mean(g**2));v=rd(VO).mean(1);v=np.pad(v,(0,max(0,N-len(v))))[:N]
act=v[np.abs(v)>db(-45)];v=v/np.sqrt(np.mean(act**2))*db(-18)
# la música baja mientras hay voz (ataque 60 ms, vuelta 500 ms); los efectos apenas 2 dB
e=np.sqrt(np.convolve(v**2,np.ones(2400)/2400,'same'))[::48];o=(e>db(-38)).astype(float);s=np.zeros_like(o);y=0
for i,x in enumerate(o):y+=(x-y)*(1/60 if x>y else 1/500);s[i]=y
s=np.interp(np.arange(N),np.arange(len(s))*48,s)
mus=g*db(-25)*db(-9*s)*1.0
m=v[:,None]+mus[:,None]+fx*db(-2*s)[:,None]
k=int(.5*SR);m[-k:]*=(np.linspace(1,0,k)**1.5)[:,None]
print('pico',np.abs(m).max());save(OUT,m/max(1,np.abs(m).max()/.95))
save(OUT.replace('.wav','_solo_efectos.wav'),fx)
r=lambda a,x,z:round(20*np.log10(np.sqrt(np.mean(a[int(x*SR):int(z*SR)]**2))+1e-9),1)
print('4-22 s: voz',r(v,4,22),'música',r(mus,4,22),'efectos',r(fx,4,22),'| 27.5-29.5 música',r(mus,27.5,29.5),'efectos',r(fx,27.5,29.5))
