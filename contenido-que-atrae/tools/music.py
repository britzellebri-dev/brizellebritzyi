# Banda sonora original: minimal tech, 120 BPM, La menor. Uso: python3 tools/music.py assets/music.wav
import sys, wave, numpy as np
SR=44100; BPM=120; B=60/BPM; DUR=30.0
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def add(sig,t,pan=0.0,g=1.0):
    i=int(t*SR)
    if i>=N: return
    j=min(N,i+len(sig)); s=sig[:j-i]*g
    L[i:j]+=s*(1-max(pan,0)); R[i:j]+=s*(1+min(pan,0))
def env(n,a=0.005,d=0.3):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def kick():
    n=int(.45*SR); t=np.arange(n)/SR; f=48+90*np.exp(-t*28)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*7)
def hat(o=False):
    n=int((.18 if o else .05)*SR); x=rng.standard_normal(n); x=np.diff(np.concatenate([[0],x]))
    return x*env(n,.001,.06 if o else .012)*.5
def clap():
    n=int(.25*SR); x=rng.standard_normal(n); x=np.diff(np.concatenate([[0],x])); t=np.arange(n)/SR
    e=np.exp(-t*30)+.6*np.exp(-np.maximum(t-.012,0)*30)*(t>.012)
    return x*e*.35
def mtof(m): return 440*2**((m-69)/12)
def pluck(m,d=.25):
    n=int(.5*SR); t=np.arange(n)/SR; f=mtof(m)
    s=np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*2*f*t)+.12*np.sin(2*np.pi*3*f*t)
    return s*env(n,.003,d)*.22
def bass(m,l):
    n=int(l*SR); t=np.arange(n)/SR; f=mtof(m)
    s=np.sin(2*np.pi*f*t)+.25*np.sin(2*np.pi*2*f*t)
    return s*np.minimum(1,t/.01)*np.minimum(1,(l-t)/.03)*.5
def pad(ms,l):
    n=int(l*SR); t=np.arange(n)/SR; s=np.zeros(n)
    for m in ms:
        for dt in (-.08,.08): s+=np.sin(2*np.pi*mtof(m+dt)*t)
    a=np.minimum(1,t/.6)*np.minimum(1,(l-t)/.6)
    return s*a*.03
# progresion Am - F - C - G (un acorde por compas de 2 s)
prog=[(57,[57,60,64]),(53,[53,57,60]),(48,[52,55,60]),(55,[55,59,62])]
arp=[0,2,1,2,0,2,1,2]
bars=int(DUR/(4*B))+1
for b in range(bars):
    t0=b*4*B; root,ch=prog[b%4]
    intro = t0<2.0; outro = t0>=26.0
    add(pad([m+12 for m in ch],4*B),t0,0,1.0)
    for k in range(4):
        tb=t0+k*B
        if not (intro and k<2): add(kick(),tb,0,.9 if not outro else .6)
        if k in (1,3) and not intro: add(clap(),tb,0,.8)
        add(hat(),tb+B/2,.3,.7); add(hat(),tb+B/4,-.3,.35); add(hat(),tb+3*B/4,-.3,.35)
        add(bass(root-12,B*.45),tb+B/2,0,1.0)
    for k in range(8):
        m=ch[arp[k]]+12+(12 if k%4==3 else 0)
        add(pluck(m),t0+k*B/2,(-.35 if k%2 else .35),1.0)
# ducking dinamico ligero en el ultimo compas
fade=np.ones(N); t=np.arange(N)/SR
fade*=np.clip((DUR-t)/1.5,0,1)
L*=fade; R*=fade
# eco simple
d=int(B*0.75*SR)
L[d:]+=.22*R[:-d]; R[d:]+=.22*L[:-d]
st=np.stack([L,R],1); st/=np.max(np.abs(st))*1.12
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st*32767).astype('<i2').tobytes()); w.close()
