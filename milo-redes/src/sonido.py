"""Banda sonora: música (FluidSynth, FluidR3 GM, licencia MIT) + efectos sintetizados + voces -> out/mezcla.wav"""
import numpy as np,json,os,subprocess,wave,struct
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
import planos_t as T
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); O=R+'/out'; os.makedirs(O,exist_ok=True)
SR=48000; INI,DUR,VOZ=T.INI,T.DUR,T.VOZ; TOT=INI[-1]; N=int(TOT*SR)+SR
rng=np.random.default_rng(1); sfx=np.zeros((N,2)); vox=np.zeros((N,2)); amb=np.zeros((N,2))
def at(p,t): return INI[p-1]+t
def put(bus,t,x,g=1.,pan=0.):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; l,r=np.cos((pan+1)*np.pi/4)*1.414,np.sin((pan+1)*np.pi/4)*1.414; bus[i:i+len(x),0]+=x*g*l; bus[i:i+len(x),1]+=x*g*r
def tt(d): return np.arange(int(d*SR))/SR
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def noise(d): return rng.normal(0,1,int(d*SR))
def envl(d,a,r): t=tt(d); return np.clip(t/a,0,1)*np.exp(-np.maximum(t-a,0)/r)
def tone(f,d,a=.003,r=.1,h=(1,)): t=tt(d); return sum(g*np.sin(2*np.pi*f*(k+1)*t) for k,g in enumerate(h))*envl(d,a,r)
def gliss(f0,f1,d,r=.1): t=tt(d); f=f0*(f1/f0)**(t/d); return np.sin(2*np.pi*np.cumsum(f)/SR)*envl(d,.004,r)
def whoosh(d,lo=300,hi=3500,pk=.5):
    x=noise(d); t=tt(d)/d; e=np.where(t<pk,(t/pk)**2.2,((1-t)/(1-pk))**1.6); a=bp(x,lo,lo*2.5); b=bp(x,hi*.5,hi); return (a*(1-e)+b*e)*e*.5
def thump(d=.5,f=70): t=tt(d); return np.sin(2*np.pi*(f*t+30*(1-np.exp(-t*22))/22))*np.exp(-t*9)+lp(noise(d),500)*np.exp(-t*35)*.6
def pop(f=600): return gliss(f,f*2.2,.09,.03)
def step(): return (bp(noise(.09),180,1100)*envl(.09,.002,.018)+.5*lp(noise(.09),160)*envl(.09,.002,.03))
def glass(): 
    x=np.zeros(int(.7*SR))
    for _ in range(16):
        f=rng.uniform(2200,7500); s=int(rng.uniform(0,.14)*SR); y=tone(f,.35,.001,rng.uniform(.03,.09)); m=min(len(y),len(x)-s); x[s:s+m]+=y[:m]*rng.uniform(.05,.2)
    return x+bp(noise(.7),3000,9000)*envl(.7,.001,.05)*.35
def glitch(d=.3):
    t=tt(d); x=np.sign(np.sin(2*np.pi*np.repeat(rng.uniform(90,1400,len(t)//960+1),960)[:len(t)]*t))*.3; g=np.repeat(rng.random(len(t)//720+1)>.35,720)[:len(t)]; return lp(x*g,5000)*np.linspace(.3,1,len(t))
def bird(f=3200):
    o=np.zeros(int(.5*SR)); s=0
    for k in range(rng.integers(2,5)):
        y=gliss(f*rng.uniform(.9,1.2),f*rng.uniform(1.1,1.5),.07,.03); o[s:s+len(y)]+=y; s+=int(rng.uniform(.08,.11)*SR)
    return o
def buzz(d=.3): t=tt(d); return lp(np.sign(np.sin(2*np.pi*150*t)),900)*np.clip(t/.01,0,1)*np.clip((d-t)/.02,0,1)*.5+.0
def laugh(f,n=5):
    o=np.zeros(int(n*.16*SR)+SR//4)
    for k in range(n):
        d=.11; t=tt(d); ff=f*(1.15-.05*k); s=sum(np.sin(2*np.pi*ff*h*t)/h for h in range(1,12)); y=(bp(s,500,1400)+.5*bp(noise(d),1500,5000))*np.sin(np.pi*t/d)**1.2; i=int(k*.155*SR); o[i:i+len(y)]+=y*(1-.1*k)
    return o
# ---------- ambientes
def ambient(a,b,x,g,fade=.25):
    n=int((b-a)*SR); x=np.resize(x,n)*np.clip(np.arange(n)/(fade*SR),0,1)*np.clip((n-np.arange(n))/(fade*SR),0,1); put(amb,a,x,g)
def walla(d,seed,dens=10,lo=110,hi=230):
    """murmullo de gente"""
    r=np.random.default_rng(seed); o=np.zeros(int(d*SR))
    for _ in range(int(d*dens)):
        L=r.uniform(.12,.3); t=tt(L); f=r.uniform(lo,hi)*(1+.1*np.sin(2*np.pi*r.uniform(2,5)*t)); ph=2*np.pi*np.cumsum(f)/SR; s=sum(np.sin(ph*h)/h for h in range(1,14)); c=r.uniform(400,1100); y=bp(s,c*.7,c*1.5)*np.sin(np.pi*t/L); i=int(r.uniform(0,d-L)*SR); o[i:i+len(y)]+=y*r.uniform(.3,1)
    return lp(o,2600)
wind=lambda d:lp(noise(d),380)*(.7+.3*np.sin(np.arange(int(d*SR))/SR*.9))
ambient(0,at(3,0),wind(8),.05); ambient(at(4,0),at(5,0),wind(6),.05)
for t in (.3,1.1,2.9,4.0,5.6,6.9): put(amb,t,bird(rng.uniform(2800,3800)),.035,rng.uniform(-.7,.7))
ambient(at(6,0),at(7,0),walla(5.6,2,16),.05); ambient(at(6,0),at(7,0),wind(6),.06)
ambient(at(9,0),at(11,0),walla(8.2,5,7),.022); ambient(at(9,0),at(11,0),wind(8),.06)
ambient(at(11,0),at(14,0),wind(17.2),.06); ambient(at(11,2.4),at(13,1),walla(8.5,8,20,140,300),.05,1.); ambient(at(13,0),at(14,0),walla(7.2,9,9,140,300),.022,.5)
for t in np.r_[np.arange(at(11,2.2),at(13,0),.55),np.arange(at(13,.3),at(13,5),1.4)]: put(amb,t+rng.uniform(0,.3),bird(rng.uniform(2600,4200)),.06,rng.uniform(-.9,.9))
# ---------- efectos por plano
put(sfx,0,tone(1318,1.2,.002,.35,(1,.3,.1)),.08); put(sfx,.16,tone(1760,1.4,.002,.4,(1,.3,.1)),.08)
for k in range(4): put(sfx,at(1,1.2+k*1.05),lp(noise(.05),2500)*envl(.05,.01,.02),.06,.2)
for k in (.3,1.3,1.8,2.2): put(sfx,at(2,k),pop(900),.07,.2)
for i,a in enumerate([1.25,1.60,1.92,2.20,2.45,2.68]):
    p=(i%3-1)*.5; put(sfx,at(3,a-.32),glitch(.32),.16,p); put(sfx,at(3,a),glass(),.42,p); put(sfx,at(3,a),gliss(900-90*i,140,.35,.12),.22,p); put(sfx,at(3,a),thump(.3,90),.3)
put(sfx,at(3,2.75),gliss(420,45,1.1,.5),.3); put(sfx,at(4,.10),whoosh(.35,500,4500,.6),.35); put(sfx,at(4,1.25),sum(np.pad(lp(noise(.05),1800)*envl(.05,.003,.015),(int(k*.09*SR),int((8-k)*.09*SR)))[:int(.75*SR)] for k in range(8)),.18,.2)
put(sfx,at(4,2.9),whoosh(1.6,200,2600,.85),.5); put(sfx,at(4,3.1),thump(.7,55),.5)
W=json.load(open(R+'/vo/words.json')); w2=W['n2']; off=VOZ['n2'][1]
for i,j in enumerate((1,3,5)):
    a=at(5,w2[j][2]+off); p=(-.5,0,.5)[i]; put(sfx,a-.04,tone(110,.35,.001,.08,(1,.8,.6,.5,.4)),.30,p); put(sfx,a,gliss(1400,80,.6,.2),.16,p); put(sfx,a+(.60,.95,.60)[i]+.0,thump(1.0,46),1.05,p*.5); put(sfx,a+(.60,.95,.60)[i],bp(noise(.5),100,900)*envl(.5,.002,.12),.35,p)
fin=at(5,w2[-1][1]+off+.15); put(sfx,fin,gliss(300,28,1.3,.45),.5); put(sfx,fin,thump(1.2,40),.7); ambient(at(5,0),fin+.2,lp(np.sin(2*np.pi*60*tt(6.5))+.5*np.sin(2*np.pi*120*tt(6.5)),400),.045)
put(sfx,at(6,.12),bp(noise(.4),250,900)*np.linspace(.2,1,int(.4*SR))*.5+gliss(210,330,.4,.3)*.25,.35); put(sfx,at(6,.5),thump(.25,120),.3)
for k in range(7): put(sfx,at(6,.45+k*.37),step(),.35,0)
for t in (1.1,2.4,4.2,4.9): put(sfx,at(6,t),tone(330,.14,.002,.05,(1,.5))+np.pad(tone(262,.07,.002,.03),(int(.07*SR),0))[:int(.14*SR)],.08,rng.uniform(-.7,.7))
put(sfx,at(7,0),whoosh(1.0,150,1800,.4),.35)
for k in range(38): a=.55+1.6*rng.random(); put(sfx,at(7,a),tone(rng.choice([1568,1760,2093,2349])*(1-.22*(a-.5)),.16,.001,.04),.05,rng.uniform(-.9,.9))
put(sfx,at(7,2.1),gliss(260,38,1.2,.5),.38)
put(sfx,at(8,.1),tone(294,.2,.002,.08,(1,.6,.3)),.12); put(sfx,at(8,.27),tone(220,.3,.002,.1,(1,.6,.3)),.12); put(sfx,at(8,2.1),whoosh(.25,400,2500),.12)
put(sfx,at(9,.2),whoosh(.3,900,5000,.7),.14,-.3); put(sfx,at(9,2.45),tone(294,.16,.002,.06,(1,.5)),.10,.3); put(sfx,at(9,2.60),tone(233,.25,.002,.08,(1,.5)),.10,.3)
put(sfx,at(10,.2),tone(2350,.9,.001,.25,(1,.4,.25)),.10,.3); put(sfx,at(10,.3),tone(2793,.9,.001,.25,(1,.4,.2)),.07,.3)
for i in range(5): put(sfx,at(11,1.9+.24*i),tone([784,988,1175,1568,1976][i],1.2,.002,.35,(1,.25,.1)),.09,-.6+.3*i)
for k,(f,t,p) in enumerate([(300,2.9,-.3),(190,3.3,.1),(330,3.7,.4)]): put(sfx,at(11,t),laugh(f,4),.10,p)
for k in range(8): put(sfx,at(12,.05+k*.49),step(),.36,(-1)**k*.1)
for k in range(6): put(sfx,at(12,k*1.1),thump(.16,150)+np.pad(tone(420,.1,.001,.03),(0,int(.06*SR))),.20,.5 if k%2==0 else .8)
for f,t,p in((420,.5,.6),(470,1.7,.8),(300,3.0,.3),(440,4.3,.6),(190,4.5,.3),(170,1.2,-.6)): put(sfx,at(12,t),laugh(f,5),.07,p)
put(sfx,at(12,1.5),lp(noise(.18),2200)*envl(.18,.05,.06),.25)
z=5.35
for k in range(2): put(sfx,at(13,z+k*.84),buzz(.34),.34); put(sfx,at(13,z+k*.84),tone(1245,.8,.002,.25,(1,.3)),.12); put(sfx,at(13,z+.13+k*.84),tone(1865,.9,.002,.3,(1,.3)),.12)
put(sfx,at(13,6.3),whoosh(1.0,150,3000,.92),.55)
put(sfx,at(14,0),thump(1.5,42),1.0)
for i in range(11): put(sfx,at(14,.2+.075*i),tone(520+45*i,.12,.001,.03)+bp(noise(.12),1500,5000)*envl(.12,.001,.012)*.5,.13,-.7+.14*i)
for k in range(3): put(sfx,at(14,1.55+k*.97),tone(932,1.2,.01,.35,(1,.2)),.13); put(sfx,at(14,1.55+k*.97),thump(.4,50),.3)
# ---------- música: partitura en eventos (canal, nota, inicio, dur, vel)
E=[]
def n(c,p,t,d,v): E.append((t,c,p,d,v))
PROG={0:12,1:45,2:48,3:73,4:0,5:32,6:11,7:49}  # marimba, pizzicato, cuerdas, flauta, piano, bajo acústico, vibráfono, cuerdas lentas
b=60/112  # alegre: mañana
ch=[(60,64,67),(57,60,64),(65,69,72),(67,71,74)]; t0=.0; fin1=at(3,1.2); k=0
mel=[76,79,84,83,79,76,74,76, 72,76,81,79,76,72,71,72, 77,81,84,86,84,81,79,77, 79,83,86,88,86,83,79,74]
while t0+k*b/2<fin1:
    t=t0+k*b/2; c=ch[(k//8)%4]; n(1,c[[0,2,1,2][k%4]],t,.2,58); 
    if k%2==0: n(5,c[0]-24,t,.35,62) if k%4==0 else n(1,c[1]+12,t,.15,42)
    if k%8 in(0,1,2,4,6) and k>3: n(0,mel[k%32],t,.3,66)
    k+=1
for p in (48,54,60,66): n(7,p,at(3,1.25),at(5,0)-at(3,1.25)-.2,46)   # tensión
for i in range(9): n(1,[48,49,48,51][i%4],at(4,.3)+i*.5,.2,52)
for p in (36,43,50,53): n(7,p,at(5,0),fin-at(5,0),56)
for i in range(14): n(4,[62,65,69,72][i%4],at(5,.1)+i*.42,.8,38)
b=60/100; t0=at(6,0); pr=[(57,60,64),(53,57,60),(50,53,57),(52,56,59)]; k=0    # confusión simpática
while t0+k*b/2<at(11,-.25):
    t=t0+k*b/2; c=pr[(k//8)%4]; n(1,c[0]-12 if k%4==0 else c[1+(k%4==3)],t,.18,60 if k%4==0 else 48)
    if k%8 in(3,6,7): n(0,c[2]+12-(k%2),t,.2,50)
    if k%16==8: n(6,c[1]+12,t,.9,40)
    k+=1
b=60/92; t0=at(11,1.6); pr=[(60,64,67,71),(67,71,74,76),(57,60,64,67),(65,69,72,76)]; k=0   # esperanza
for j,p in enumerate((60,67)): n(4,p,at(11,.1)+j*.8,2.,40)
mel2=[79,None,76,79,84,None,83,79, 81,None,79,76,74,None,76,None, 72,None,76,79,81,None,79,76, 77,None,81,84,86,84,81,79]
while t0+k*b/2<at(13,z):
    t=t0+k*b/2; c=pr[(k//8)%4]; soft=.72 if at(13,.4)<t<at(13,5) else 1; n(4,c[[0,2,1,3,2,1,3,2][k%8]],t,.9,int(56*soft))
    if k%8==0:
        for p in c[:3]: n(2,p,t,b*4.1,int(54*soft)); 
        n(5,c[0]-24,t,b*3.5,int(64*soft))
    m=mel2[k%32]
    if m and t>at(12,-.3): n(3,m,t,b*.55,int(64*soft)); n(6,m-12,t,.5,int(30*soft))
    k+=1
for p in (48,55,58,61): n(7,p,at(13,z+.1),1.7,50)
for p in (36,48,55,63,67): n(7,p,at(14,0),3.6,72)
for i,p in enumerate((72,75,79,82,86)): n(6,p,at(14,.9)+i*.22,1.5,56)
def midi(ev,fn):
    q=[]; 
    for c,p in PROG.items(): q.append((0,bytes([0xC0|c,p]))); q.append((0,bytes([0xB0|c,91,55])))
    for t,c,p,d,v in ev: v=int(np.clip(v+rng.integers(-4,5),1,127)); q.append((max(t,0)+rng.uniform(0,.008),bytes([0x90|c,int(p),v]))); q.append((max(t,0)+d,bytes([0x80|c,int(p),0])))
    q.sort(key=lambda x:x[0]); out=b'\0\xff\x51\x03'+(500000).to_bytes(3,'big'); last=0
    for t,m in q:
        k=round(t*960); dl=k-last; last=k; vb=[dl&127]; dl>>=7
        while dl: vb.append((dl&127)|128); dl>>=7
        out+=bytes(vb[::-1])+m
    out+=b'\0\xff\x2f\0'; open(fn,'wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,480)+b'MTrk'+struct.pack('>I',len(out))+out)
midi(E,O+'/musica.mid'); subprocess.run(['fluidsynth','-ni','-g','.8','-r',str(SR),'-F',O+'/musica.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',O+'/musica.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
sr,m=wavfile.read(O+'/musica.wav'); m=m.astype(float)/32768; mus=np.zeros((N,2)); L=min(N,len(m)); mus[:L]=m[:L]
# ---------- voces
narr=('n1','n2','n3','n4'); sin_narr=os.environ.get('SIN_NARRADOR')=='1'; PAN=dict(c1=-.25,c2=-.1,c4=-.3,c5=.3)
for i,(p,t) in VOZ.items():
    if sin_narr and i in narr: continue
    f=f'{R}/vo/bri/{i}.wav'; f=f if os.path.exists(f) else f'{R}/vo/{i}.wav'; sr,x=wavfile.read(f); x=x.astype(float)/32768; x=x if x.ndim==1 else x.mean(1)
    if sr!=SR: x=np.interp(np.arange(0,len(x),sr/SR),np.arange(len(x)),x)
    x=sosfilt(butter(2,90,'high',fs=SR,output='sos'),x); a=np.abs(x); x=x/np.sqrt((x[a>.02]**2).mean())*.13; x=np.tanh(x*1.6)/1.6; put(vox,INI[p]+t,x,1.,PAN.get(i,0))
def rev(x,d=.9,g=.12):
    k=int(d*SR); ir=rng.normal(0,1,(k,2))*np.exp(-np.arange(k)/SR/(d/5))[:,None]; ir/=np.sqrt((ir**2).sum(0)); n_=1<<int(np.ceil(np.log2(len(x)+k))); return np.stack([np.fft.irfft(np.fft.rfft(x[:,c],n_)*np.fft.rfft(ir[:,c],n_),n_)[:len(x)] for c in(0,1)],1)*g
e=np.abs(vox).max(1); e=np.convolve(e,np.ones(SR//4)/(SR//4),'same'); duck=1-.58*np.clip(e/.05,0,1); duck=np.convolve(duck,np.ones(SR//5)/(SR//5),'same')[:,None]
mx=vox+rev(vox,.5,.05)+(sfx*.62+rev(sfx,1.2,.14))*(1-(1-duck)*.5)+amb*.8+mus*duck*.85
fo=np.clip((TOT-np.arange(N)/SR)/.6,0,1)[:,None]; mx=(mx*fo)[:int(TOT*SR)]; mx=np.tanh(mx*1.1)/1.1; mx/=max(1,np.abs(mx).max()/.95)
fn=O+('/mezcla_sin_narrador.wav' if sin_narr else '/mezcla.wav'); wavfile.write(fn,SR,(mx*32767).astype(np.int16)); print(fn,TOT); 
for nme,b_ in(('voz',vox),('musica',mus*duck*.85),('sfx',sfx*.62),('amb',amb*.8)): print(nme,round(20*np.log10(np.sqrt((b_**2).mean())+1e-9),1))
