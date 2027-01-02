"""Actuación: claves, expresiones, sincronía labial, caminata, manos con teléfono."""
from personaje import *
import json,os,wave
RAIZ=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
FPS=24
WORDS=json.load(open(RAIZ+'/vo/words.json')); _env={}
def wavp(i):
    b=f'{RAIZ}/vo/bri/{i}.wav'; return b if os.path.exists(b) else f'{RAIZ}/vo/{i}.wav'
def env(i):
    if i not in _env:
        w=wave.open(wavp(i)); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768; sr=w.getframerate(); h=sr//100
        x=x[:len(x)//h*h].reshape(-1,h); e=np.sqrt((x**2).mean(1)); e=np.convolve(e,np.ones(5)/5,'same'); _env[i]=e/(np.percentile(e,95)+1e-6)
    return _env[i]
VIS={'a':(.80,0,.1),'á':(.95,0,.1),'e':(.48,0,.45),'é':(.6,0,.45),'i':(.26,0,.65),'í':(.34,0,.65),'y':(.26,0,.5),'o':(.52,.55,0),'ó':(.66,.55,0),'u':(.26,.95,0),'ú':(.3,.95,0),'m':(0,.05,0),'b':(0,.05,0),'p':(0,.05,0),'f':(.08,0,.1),'v':(.06,0,.1)}
def talk(i,t):
    """boca para la frase i en el segundo t (relativo a su inicio)"""
    e=env(i); k=int(t*100)
    if t<0 or k>=len(e): return {}
    acc=np.zeros(3); W=0
    for w,a,b in WORDS[i]:
        L=[c for c in w.lower() if c.isalpha() and c!='h']
        if not L: continue
        wt=A([2. if c in 'aeiouáéíóú' else 1. for c in L]); c=a+(b-a)*(np.cumsum(wt)-wt/2)/wt.sum()
        for ch,x in zip(L,c):
            g=math.exp(-((t-x)/.055)**2); acc+=g*A(VIS.get(ch,(.18,0,.15))); W+=g
    if W<.02: return {}
    o,p,wd=acc/max(W,.35); a=min(1.,float(e[k])*1.15)**.6
    return dict(open=o*a*.95,pucker=p*min(1,a+.2),wide=wd*a)
def key(t,*ks):
    """claves (t,valor) con entrada/salida suave; valor escalar o tupla"""
    if t<=ks[0][0]: return ks[0][1]
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b:
            u=float(ss(a,b,t)); return tuple(lerp(p,q,u) for p,q in zip(x,y)) if isinstance(x,(tuple,list)) else lerp(x,y,u)
    return ks[-1][1]
def emix(*ws):
    o={}
    for w,e in ws:
        for k,v in e.items():
            if k=='look': a=o.get(k,(0,0)); o[k]=(a[0]+v[0]*w,a[1]+v[1]*w)
            else: o[k]=o.get(k,0)+v*w
    return o
EX=dict(
 neutral=dict(smile=.15),feliz=dict(smile=.75,cheek=.5,squint=.22,brow=.25,open=.10),contento=dict(smile=.55,cheek=.25,squint=.08,brow=.15),
 curioso=dict(smile=.3,browL=.6,browR=-.05,brow=.1),confuso=dict(frown=.45,browL=.55,browR=-.35,browin=.1,squint=.15,pucker=.2),
 susto=dict(open=.75,pucker=.35,wide_eye=1.,brow=.95,browin=.25),panico=dict(open=.35,frown=.5,wide_eye=.9,brow=.7,browin=.7),
 preocupado=dict(frown=.7,browin=.95,brow=.2,sad=.5),triste=dict(frown=.8,browin=1.,sad=.8),asombro=dict(smile=.45,open=.28,wide_eye=.55,brow=.7),
 pensativo=dict(smile=.18,browL=.35,brow=.1,squint=.08),molesto=dict(frown=.5,browang=.8,brow=-.35,squint=.35,pucker=.25))
def expr(t,*ks):
    """claves de expresión: (t,'nombre')"""
    for i in range(len(ks)):
        if i==len(ks)-1 or t<ks[i+1][0]:
            a=ks[i]; d=.20
            if i==0: return dict(EX[a[1]])
            p=ks[i-1]; u=clamp((t-a[0])/d); u=u*u*(3-2*u); return emix((1-u,EX[p[1]]),(u,EX[a[1]]))
def blink(t,seed=0,*extra):
    b=0
    for k in range(int(t/2.7)-1,int(t/2.7)+2):
        r=math.sin(k*12.9898+seed*78.233)*43758.5453; r-=math.floor(r); c=k*2.7+r*1.8+.3; b=max(b,_bl(t-c))
    for c in extra: b=max(b,_bl(t-c))
    return b
def _bl(x): return ease(x,-.07,0)*(1-ease(x,.03,.17))
def sway(t,seed=0,a=1.): return tuple(a*(.022*math.sin(t*1.3+seed*2.1+i*1.7)+.014*math.sin(t*2.7+seed+i*2.9)) for i in range(3))
def face(t,ex,*lines,seed=0,look=(0,0),blinks=(),amt=1.):
    """lines: (id,inicio). Mezcla expresión + habla + parpadeo"""
    E=dict(ex); sp={}
    for i,s in lines:
        m=talk(i,t-s)
        for k,v in m.items(): sp[k]=sp.get(k,0)+v*amt
    if sp:
        q=clamp(sum(sp.values())*3); E['open']=E.get('open',0)*(1-q)+sp['open']; E['pucker']=E.get('pucker',0)*(1-q)+sp['pucker']; E['wide']=sp['wide']; E['frown']=E.get('frown',0)*(1-.5*q); E['brow']=E.get('brow',0)+.18*sp['open']
    sx=.03*math.sin(math.floor(t*1.7+seed)*5.1); E['look']=(look[0]+sx,look[1]); E['blink']=max(E.get('blink',0),blink(t,seed,*blinks)); return E
def holdp(q,w,tilt=.5,yaw=0.):
    """mano q (1 izq, -1 der) sosteniendo teléfono en posición w, pantalla hacia el rostro"""
    p=V(-math.sin(yaw),.85,tilt); return dict(w=w,f=(-q*math.cos(yaw),-q*-.0+.12*0,.05),p=p,g='hold',pole=(q*.5,.35,-.9))
def phone(C,i,tex=None,case='#22252e',glow=1.6,col='#9fd0ff'):
    """teléfono sujeto a la mano i de C"""
    g=empty('tel',C.hands[i]); g.location=(.018,.044,.022)
    box('cuerpo',(.142,.071,.009),(0,0,0),mat('tel'+case,case,.3,coat=.5),bev=.0043,parent=g)
    sm=mat('pant'+str(id(tex))+col,col,.2,emit=glow,tex=tex); u=box('pantalla',(.134,.064,.0006),(0,0,.0047),None,bev=0,parent=g); u.data.materials.append(sm)
    cyl('lente',.006,.003,(.05,-.02,-.0055),mat('lente','#0a0a0f',.1),parent=g); cyl('lente',.006,.003,(.05,-.004,-.0055),mat('lente','#0a0a0f',.1),parent=g); g['m']=sm.name; return g
def walk(t,T=.92,S=.27,arms=1.,ph0=0.):
    """devuelve P parcial y velocidad (m/s en escala local)"""
    P={}; ph=t/T+ph0
    for q,k,o in((1,'fL',0.),(-1,'fR',.5)):
        u=(ph+o)%1.
        if u<.6: y=lerp(-S/2,S/2,u/.6); z=.062+.03*ss(.45,.6,u); pit=lerp(-.25,0,ss(0,.12,u))+.45*ss(.42,.6,u)
        else: v=(u-.6)/.4; w=float(ss(0,1,v)); y=lerp(S/2,-S/2,w); z=.062+.03*(1-v)+.055*math.sin(math.pi*v); pit=lerp(.45,-.25,w)
        P[k]=dict(w=(q*.052,y-.01,float(z)),pitch=float(pit),yaw=q*.08)
    c=math.cos(2*math.pi*ph); P['hip']=(.010*math.sin(2*math.pi*ph+.3),0,-.018+.014*math.cos(4*math.pi*ph+2.2)); P['twist']=-.10*c; P['side']=.03*math.sin(2*math.pi*ph)
    for q,k in((1,'hL'),(-1,'hR')): P[k]=dict(w=(q*.175,.0+.13*q*c*arms,.50+.035*abs(c)),f=(0,-.25+.35*q*c,-1),g='relax')
    return P,S/.6/T
