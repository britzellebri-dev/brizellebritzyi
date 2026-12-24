# Sintetiza la guía de ritmo (120 BPM) y los efectos. python3 sonido.py <salida>
import numpy as np,wave,sys,os
SR=48000;O=sys.argv[1];os.makedirs(O+'/sfx',exist_ok=True);R=np.random.default_rng(7)
T=lambda d:np.arange(int(d*SR))/SR
def bp(n,lo,hi):
    F=np.fft.rfft(n);f=np.fft.rfftfreq(len(n),1/SR);F*=np.exp(-((np.log(f+1)-np.log((lo*hi)**.5))/(np.log(hi/lo)/2))**2);return np.fft.irfft(F,len(n))
def nz(a):return a/np.abs(a).max()
def whoosh(d,lo,hi):
    t=T(d);n=R.normal(size=len(t));p=t/d;a=bp(n,lo,lo*3);b=bp(n,hi/2,hi);return nz((a/a.std()*(1-p)+b/b.std()*p)*np.sin(np.pi*p**.7)**2)
def pop(f=520):
    t=T(.14);return nz(np.sin(2*np.pi*np.cumsum(f*(1+.9*np.exp(-t*60)))/SR)*np.exp(-t*34))
def tick():
    t=T(.04);return nz(bp(R.normal(size=len(t)),3000,9000)*np.exp(-t*160))
def golpe():
    t=T(1.1);return nz(np.sin(2*np.pi*np.cumsum(46+90*np.exp(-t*28))/SR)*np.exp(-t*4.5)+.25*nz(bp(R.normal(size=len(t)),200,2500))*np.exp(-t*22))
def subida(d=1.0):
    t=T(d);p=t/d;return nz(bp(R.normal(size=len(t)),1500,9000)*p**3)
def brillo():
    t=T(1.6);return nz(sum(np.sin(2*np.pi*f*t)*np.exp(-t*(3+i))*(t>i*.06) for i,f in enumerate([1046.5,1318.5,1568,2093])))
def cam():
    t=T(.12);k=bp(R.normal(size=len(t)),1500,7000);return nz(k*(np.exp(-t*120)+.8*np.exp(-np.maximum(t-.055,0)*130)*(t>.055)))
S=dict(whoosh_largo=whoosh(.7,250,3500),whoosh_corto=whoosh(.26,500,6000),whoosh_vertical=whoosh(.3,300,3000),pin_pop=pop(),pin_pop_agudo=pop(780),tick=tick(),obturador=cam(),golpe_grave=golpe(),subida=subida(),brillo=brillo())
def save(p,a):
    a=np.atleast_2d(a.T).T;a=np.repeat(a,2,1) if a.shape[1]==1 else a
    w=wave.open(p,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes());w.close()
for k,v in S.items():save(f'{O}/sfx/{k}.wav',v*.7)
N=30*SR
def put(B,s,at,g):
    i=int(round(at*SR));
    if i<0:s=s[-i:];i=0
    s=s[:len(B)-i];B[i:i+len(s)]+=s*g
fx=np.zeros(N)
E=[]
def ev(t,k,g):E.append((t,k,g));put(fx,S[k],t,g)
ev(0,'golpe_grave',.6);ev(0,'whoosh_largo',.3)
for i in range(1,20):ev(.12+i*.1+.16,'pin_pop' if i%2 else 'pin_pop_agudo',.22)
ev(2.0,'subida',.3);ev(2.6,'whoosh_largo',.35)
for i in range(20):
    t=3+i
    if i==0:ev(t,'golpe_grave',.6)
    elif i<8:ev(t-.03,'whoosh_corto',.3)
    elif i<12:ev(t-.03,'whoosh_vertical',.34)
    else:ev(t,'obturador',.32)
    ev(t+.03,'pin_pop',.24)
    if i in(8,12):ev(t,'golpe_grave',.42)
ev(22,'subida',.35);ev(23,'golpe_grave',.65);ev(23,'brillo',.2);ev(24.9,'whoosh_largo',.3);ev(25.75,'golpe_grave',.6);ev(26.95,'whoosh_corto',.3);ev(27.5,'pin_pop',.4);ev(27.5,'brillo',.16);ev(28,'pin_pop_agudo',.2)
save(f'{O}/pista_efectos_30s.wav',fx*.8)
# guía de ritmo original: bombo, plato y bajo sencillo (sustituir por la música definitiva)
g=np.zeros(N);t=T(.28);K=np.sin(2*np.pi*np.cumsum(48+110*np.exp(-t*40))/SR)*np.exp(-t*13)
h=nz(bp(R.normal(size=int(.06*SR)),6000,14000)*np.exp(-T(.06)*70));cl=nz(bp(R.normal(size=int(.18*SR)),900,4500)*np.exp(-T(.18)*28))
tb=T(.42);notas=[110,110,87.31,98]
for b in range(58):
    s=b*.5
    if s>=2.5 and s!=22.5:put(g,K,s,.55)
    if s>=3:put(g,h,s+.25,.12)
    if s>=3 and b%2:put(g,cl,s,.17)
    f=notas[(b//4)%4];put(g,(np.sin(2*np.pi*f*tb)+.35*np.sin(4*np.pi*f*tb))*np.exp(-tb*5)*np.minimum(1,tb*200),s+.25,.2)
    if b%2==0:
        tc=T(.9);put(g,sum(np.sin(2*np.pi*f*r*tc) for r in(4,4.8 if f==110 else 5,6))*np.exp(-tc*4)*np.minimum(1,tc*150)/3,s,.14)
save(f'{O}/guia_ritmo_120bpm.wav',g*.7)
save(f'{O}/mezcla.wav',np.tanh((g*.55+fx*.8)*1.1)*.9)
# cama para voz en off: música + efectos con hueco en la zona de la voz (1-4 kHz) y golpes contenidos
def hueco(s,db=-4.5):
    F=np.fft.rfft(s);f=np.fft.rfftfreq(len(s),1/SR);F*=10**(db/20*np.exp(-(np.log2((f+1)/2000)/1.1)**2));return np.fft.irfft(F,len(s))
cama=hueco(g*.6)+hueco(fx*.5,-3);cama=np.tanh(cama*1.4)/1.4
n=int(.5*SR);cama[-n:]*=np.linspace(1,0,n)**1.5
save(f'{O}/cama_para_voz.wav',cama*.8/np.abs(cama).max())
