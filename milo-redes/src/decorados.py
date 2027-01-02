"""Decorados y utilería."""
from actuacion import *
from PIL import Image,ImageDraw,ImageFont
def pil(im): return img('pil',np.asarray(im.convert('RGB'),np.float32)/255.)
PF=RAIZ+'/fonts/Poppins-SemiBold.ttf'
def feed(w=256,h=540,seed=1):
    im=Image.new('RGB',(w,h),'#ffffff'); d=ImageDraw.Draw(im); rg=np.random.default_rng(seed); y=10
    while y<h:
        d.ellipse((12,y,40,y+28),fill=tuple(rg.integers(90,240,3).tolist())); d.rounded_rectangle((48,y+8,150,y+18),5,fill='#c9ced6'); y+=36
        a=rg.integers(80,250,3); d.rectangle((0,y,w,y+190),fill=tuple(a.tolist())); d.ellipse((60,y+40,190,y+170),fill=tuple((255-a//2).tolist())); y+=200; d.ellipse((12,y,30,y+18),fill='#ff5470'); d.rounded_rectangle((40,y+4,200,y+12),4,fill='#d8dce3'); y+=32
    return pil(im.transpose(Image.ROTATE_270))
def errorscreen(w=256,h=540):
    im=Image.new('RGB',(w,h),'#1c2333'); d=ImageDraw.Draw(im); d.ellipse((78,180,178,280),outline='#8fb2e8',width=9); d.line((92,266,164,194),fill='#8fb2e8',width=9); f=ImageFont.truetype(PF,26); d.text((w/2,330),'Sin conexión',font=f,fill='#dfe9ff',anchor='mm'); return pil(im.transpose(Image.ROTATE_270))
# ---------- iconos genéricos (no son logotipos reales)
ICON={'camara':('#f08a1d','#ffd23f'),'nota':('#16181f','#27d5d0'),'chat':('#2f6bea','#5fa0ff'),'play':('#e5383b','#ff6f59'),'corazon':('#8b4be0','#d07bff'),'hash':('#1fa97a','#57dba0')}
def icon(kind,parent=None,s=1.):
    """losa 3D de lado 1, frente -Y"""
    g=empty('icono_'+kind,parent); g.scale=(s,)*3; a,b=ICON[kind]
    ca,cb=[A(rgb(x)[:3])**(1/2.2) for x in(a,b)]; H=64; t=np.linspace(0,1,H); gr=(ca*(1-t[:,None,None])+cb*t[:,None,None])*np.ones((1,H,1)); 
    m=mat('losa_'+kind,a,.25,coat=.6,emit=.25); nt=m.node_tree; bs=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-.5; mr.inputs[2].default_value=.5; mx=nt.nodes.new('ShaderNodeValToRGB'); mx.color_ramp.elements[0].color=rgb(a); mx.color_ramp.elements[1].color=rgb(b)
    nt.links.new(tc.outputs['Object'],sp.inputs[0]); nt.links.new(sp.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],mx.inputs[0]); nt.links.new(mx.outputs[0],bs.inputs['Base Color']); nt.links.new(mx.outputs[0],bs.inputs['Emission Color'])
    n=48; an=np.arange(n)/n*2*np.pi; c,sn=np.cos(an),np.sin(an); ex=.36; x=np.sign(c)*abs(c)**ex; z=np.sign(sn)*abs(sn)**ex; v=[]
    for y,r in((.11,.44),(.10,.48),(.06,.5),(-.06,.5),(-.10,.48),(-.11,.44)): v+= [(x[i]*r,y,z[i]*r) for i in range(n)]
    mesh('losa',v,[f[::-1] for f in gridf(6,n,caps=True)],m,parent=g)
    w=mat('simbolo','#ffffff',.3,emit=.8); Y=-.125
    def ring(r,th,x=0,z=0): t=np.linspace(0,2*np.pi,33); tube('r',np.stack([x+r*np.cos(t),0*t+Y,z+r*np.sin(t)],1),th,m=w,k=8,parent=g)
    if kind=='camara':
        box('cu',(.66,.05,.42),(0,Y+.01,-.04),w,.024,parent=g); box('jo',(.24,.05,.12),(-.02,Y+.01,.20),w,.02,parent=g); dm=mat('lenteic','#c96a10',.3); cyl('l',.145,.05,(0,Y-.02,-.04),dm,rot=(math.pi/2,0,0),parent=g); cyl('l2',.085,.05,(0,Y-.03,-.04),w,rot=(math.pi/2,0,0),parent=g); ball('fl',.03,(.25,Y-.02,.10),dm,parent=g,n=12)
    if kind=='nota':
        ball('n',.11,(-.10,Y,-.19),w,(1.15,.4,.85),parent=g,n=20); box('v',(.05,.05,.46),(.005,Y,.03),w,.015,parent=g); tube('b',spline([V(.005,Y,.25),V(.08,Y,.17),V(.19,Y,.12),V(.20,Y,.02)],12),.03,.04,w,parent=g)
    if kind=='chat':
        ball('b',.3,(0,Y,.03),w,(1,.15,.78),parent=g); mesh('c',[(-.2,Y,-.1),(-.02,Y,-.18),(-.24,Y,-.33),(-.2,Y-.04,-.1),(-.02,Y-.04,-.18),(-.24,Y-.04,-.33)],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)],w,False,parent=g); dm=mat('punto','#2f6bea',.4)
        for i in(-1,0,1): ball('d',.042,(i*.13,Y-.05,.03),dm,(1,.4,1),parent=g,n=12)
    if kind=='play': mesh('t',[(-.14,Y,.22),(-.14,Y,-.22),(.24,Y,0),(-.14,Y-.03,.22),(-.14,Y-.03,-.22),(.24,Y-.03,0)],[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],w,False,parent=g)
    if kind=='corazon':
        t=np.linspace(0,2*np.pi,49)[:-1]; x=16*np.sin(t)**3/17*.27; z=(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))/17*.27; v=[(a,Y+d,b) for d in(0,-.03) for a,b in zip(x,z)]; mesh('h',v,gridf(2,48,caps=True),w,False,parent=g)
    if kind=='hash':
        for i in(-1,1): box('a',(.05,.04,.5),(i*.1,Y,0),w,.015,(0,.15,0),parent=g); box('a',(.5,.04,.05),(0,Y,i*.1),w,.015,parent=g)
    g['mat']=m.name; return g
def dim(kind,e,base=None):
    """apaga la losa: e=1 encendida, 0 muerta"""
    for n,k in(('losa_'+kind,1.2),):
        for m in bpy.data.materials:
            if m.name==n:
                b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Strength'].default_value=k*e
# ---------- vegetación y mobiliario
def tree(loc,h=2.6,seed=0,col='#4f9a45',parent=None):
    rg=np.random.default_rng(seed); x,y,z=loc; tube('tronco',spline([V(x,y,z),V(x+.03,y,z+h*.3),V(x-.03,y+.03,z+h*.6)],8),np.linspace(.085,.05,8),m=mat('tronco','#7a5538',.9,bump=.6,bscale=12),k=10)
    vs=[];fs=[]; o=0; n=520
    for b in range(7):   # racimos de hojas
        c=V(x,y,z+h*.78)+rg.normal(0,1,3)*V(.34,.34,.26)*h*.36; R=h*rg.uniform(.17,.25); d=rg.normal(0,1,(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); P=c+d*R*rg.uniform(.75,1.05,(n,1))*V(1,1,.85)
        a=np.cross(d,rg.normal(0,1,(n,3))); a/=np.linalg.norm(a,axis=1,keepdims=True); e=np.cross(d,a); s=h*.030; e=e*.6+d*.3
        q=np.stack([P-a*s*1.3,P-e*s*.7,P+a*s*1.5,P+e*s*.7],1).reshape(-1,3); vs.append(q); fs+=[(o+4*i,o+4*i+1,o+4*i+2,o+4*i+3) for i in range(n)]; o+=4*n
        ball('copa',R*.86,c,mat('copaint'+col,col,.9,var=.1),(1,1,.85),n=16)
    mesh('hojas',np.vstack(vs),fs,mat('hojas'+col,col,.6,var=.35,bscale=5),False)
def lamp(loc,h=2.3):
    m=mat('hierro','#2e3a40',.5); x,y,z=loc; cyl('poste',.025,h,(x,y,z+h/2),m,k=12); cyl('base',.06,.18,(x,y,z+.09),m,.035,k=16); ball('globo',.10,(x,y,z+h+.08),mat('farol','#fff1cf',.3,emit=.8),n=20); cyl('tapa',.07,.04,(x,y,z+h+.18),m,.02,k=16)
def planter(loc,seed=0):
    x,y,z=loc; cyl('maceta',.13,.22,(x,y,z+.11),mat('barro','#c26a45',.8),.17,k=24); rg=np.random.default_rng(seed); vs=[];fs=[]
    for i in range(70):
        a=rg.uniform(0,6.28); r=rg.uniform(.05,.26); p=V(x,y,z+.22); e=p+V(math.cos(a)*r,math.sin(a)*r,rg.uniform(.12,.34)); P=spline([p,lerp(p,e,.55)+V(0,0,.07),e],6); v=sweepv(P,.003,.018*np.sin(np.linspace(.3,3.1,6))+.002,4,(0,0,1)); o=len(vs)*24; vs.append(v); fs+=[tuple(q+o for q in f) for f in gridf(6,4,caps=True)]
    mesh('planta',np.vstack(vs),fs,mat('planta','#3f8f3e',.6,var=.25,bscale=8))
    for i in range(7): a=rg.uniform(0,6.28); ball('flor',.026,(x+math.cos(a)*.15,y+math.sin(a)*.15,z+.42+rg.uniform(-.05,.08)),mat('flor'+str(seed%3),['#ff6b8a','#ffd04a','#ffffff'][seed%3],.6),n=10)
def building(x,y,w,h,side,col,seed,shop=None,awn='#d84f4f',z0=0.):
    """fachada. side=+1 mira a +X (edificio a la izquierda), -1 mira a -X, 0 mira a -Y"""
    g=empty('edif'); g.location=(x,y,z0); g.rotation_euler=(0,0,{1:math.pi/2,-1:-math.pi/2,0:0}[side]); rg=np.random.default_rng(seed)
    wm=mat('muro'+col,col,.9,bump=.35,bscale=18,var=.05); tr=mat('moldura','#f7efe0',.8); gl=mat('vidrio','#5f86a8',.12,coat=1.); sh=mat('contraventana'+str(seed%4),['#2f6f73','#7a4b2f','#3a5f93','#4d7d46'][seed%4],.7)
    box('muro',(w,1.,h),(0,.5,h/2),wm,.02,parent=g); box('cornisa',(w+.12,.25,.12),(0,-.04,h+.02),tr,.03,parent=g); box('zocalo',(w+.02,.06,.28),(0,-.01,.14),mat('zocalo','#b9a78d',.9),.015,parent=g)
    nx=max(1,int(w/.95)); z=1.95
    while z<h-.6:
        for i in range(nx):
            cx=(i-(nx-1)/2)*w/nx
            box('marco',(.56,.07,.82),(cx,-.01,z),tr,.015,parent=g); box('vid',(.44,.03,.70),(cx,-.045,z),gl,.0,parent=g); box('cr',(.03,.03,.70),(cx,-.06,z),tr,0,parent=g); box('cr',(.44,.03,.03),(cx,-.058,z+.08),tr,0,parent=g)
            for q in(-1,1): box('contra',(.20,.04,.80),(cx+q*.40,-.03,z),sh,.01,parent=g)
            box('alf',(.66,.14,.05),(cx,-.07,z-.44),tr,.015,parent=g)
            if rg.random()<.55:
                box('jard',(.5,.13,.11),(cx,-.13,z-.37),mat('barro','#c26a45',.8),.02,parent=g)
                for k in range(9): ball('fl',.05,(cx-.22+.055*k,-.14+rg.uniform(-.03,.03),z-.29+rg.uniform(-.02,.04)),mat(*[('fl1','#ff6f91',.7),('fl2','#4f9a45',.7),('fl3','#ffd04a',.7)][k%3]),n=8,parent=g)
        z+=1.35
    if shop:
        box('vitrina',(w*.50,.06,1.0),(-w*.18,-.01,.85),tr,.02,parent=g); box('vv',(w*.46,.03,.9),(-w*.18,-.05,.85),mat('vitrina','#ffdf9e',.2,emit=.5,coat=1),0,parent=g); doorx=w*.28
        for k in range(5): box('pan',(.13,.06,.06),(-w*.18+(-.3+.15*k),-.075,.46),mat('pan','#c9854a',.7),.028,parent=g)
        n=12; P=[]; # toldo a rayas
        for k in range(n):
            a=-w*.48+k*w*.96/n; b=a+w*.96/n; mesh('toldo',[(a,-.02,1.68),(b,-.02,1.68),(b,-.55,1.42),(a,-.55,1.42),(a,-.55,1.32),(b,-.55,1.32)],[(0,3,2,1),(3,4,5,2)],mat('toldo'+(awn if k%2 else 'b'),awn if k%2 else '#fff6e6',.8),False,parent=g)
        box('letrero',(w*.86,.07,.30),(0,-.06,1.90-.02),mat('letr','#33413f',.6),.03,parent=g); text(shop,.19,(0,-.105,1.875),m=mat('letras','#ffe9b8',.4,emit=.5),parent=g)
    else: doorx=0.
    box('pm',(.72,.08,1.34),(doorx,-.01,.67),tr,.02,parent=g); box('puerta',(.60,.06,1.26),(doorx,-.04,.63),mat('puerta'+str(seed%3),['#8a4b32','#2f6f73','#b5483f'][seed%3],.6),.015,parent=g); ball('pomo',.025,(doorx+.22,-.09,.62),mat('laton','#d9b45a',.3,metal=1.),n=12,parent=g); return g
PAL=['#f2b56b','#e98a72','#8fc1b5','#f6d78b','#d78fa3','#9fb7de','#f3e3c8','#c7d48d']
def ground(stone='#cdb99c'):
    m=mat('calle',stone,.85); nt=m.node_tree; N=nt.nodes.new; b=nt.nodes['Principled BSDF']; tc=N('ShaderNodeTexCoord'); br=N('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=3.; br.inputs['Color1'].default_value=rgb(stone); br.inputs['Color2'].default_value=rgb('#bda888'); br.inputs['Mortar'].default_value=rgb('#9a8a72'); br.inputs['Mortar Size'].default_value=.014; br.inputs['Mortar Smooth'].default_value=.4
    nt.links.new(tc.outputs['Object'],br.inputs['Vector']); nt.links.new(br.outputs[0],b.inputs['Base Color']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.01; nt.links.new(br.outputs['Fac'],bp.inputs['Height']); bp.invert=True; nt.links.new(bp.outputs[0],b.inputs['Normal'])
    mesh('suelo',[(-30,-30,0),(30,-30,0),(30,60,0),(-30,60,0)],[(0,1,2,3)],m,False)
def street(half=2.4,y0=-4.,n=7,seed=0,shopat=None,trees=True):
    ground(); rg=np.random.default_rng(seed)
    for side in(1,-1):
        y=y0
        for i in range(n):
            w=rg.uniform(2.1,2.9); h=rg.uniform(3.6,5.6); k=(i*3+(0 if side>0 else 4)+seed)%8; sh=None
            if (i+(side>0))%3==1: sh=['FLORES','LIBROS','MERCADO','HELADOS'][(i+(side>0)*2)%4]
            building(-side*half,y+w/2,w,h,side,PAL[k],seed*31+i*7+(side>0),sh,['#d84f4f','#3f8f7a','#e0913a'][i%3]); y+=w
        if trees:
            for j in range(3): tree((-side*(half-.55),y0+2.4+j*3.6+(side>0)*1.5,0),rg.uniform(2.2,2.8),seed*10+j+(side>0)*5); lamp((-side*(half-.45),y0+4.1+j*3.6+(side>0)*1.5,0)); planter((-side*(half-.35),y0+3.2+j*3.6+(side>0)*1.5,0),j+(side>0))
def bunting(y,half,z,seed=0):
    P=spline([V(-half,y,z),V(0,y,z-.35),V(half,y,z)],40); tube('cuerda',P,.006,m=mat('cuerda','#f2ead8',.8),k=6)
    for i in range(2,38,3):
        p=P[i]; c=['#ff6f61','#ffd04a','#3fb5a3','#5a8fe0','#fff3dc'][(i//3+seed)%5]; mesh('ban',[p+V(-.09,0,0),p+V(.09,0,0),p+V(0,.02,-.2)],[(0,1,2)],mat('ban'+c,c,.8),False)
def hills():
    for i,(x,y,r) in enumerate([(-9,46,9),(4,52,12),(14,44,8)]): ball('cerro',r,(x,y,-r*.45),mat('cerro','#8fb58a',1.),(1.5,1,.8),n=32)
    for i in range(9):
        rg=np.random.default_rng(i); x,y,z=rg.uniform(-13,13),45,rg.uniform(9,20)
        for k in range(5): ball('nube',rg.uniform(1,1.9),(x+k*1.3-2.6,y,z+rg.uniform(-.3,.5)),mat('nube','#ffffff',1.,emit=.75),(1.2,.6,.7),n=16)
# ---------- reparto
def milo(): return Char()
def ana(**k): return Char(**{**dict(skin='#d99f78',hair='#2a1a14',iris='#6b4226',top='#f2c14e',cap=None,pants='#6a5aa8',shoe='#e8556d',freckles=False,style='long',hood=False,brow='#2a1a14',scale=1.06,lashes=1,lips=1,hs=.93,seed=5),**k})
def leo(**k): return Char(**{**dict(skin='#a86b48',hair='#1a1411',iris='#4a2d1a',top='#e0653f',cap=None,pants='#37474f',shoe='#ffffff',freckles=False,style='short',hood=True,brow='#1a1411',scale=1.12,hs=.92,seed=8),**k})
def vale(**k): return Char(**{**dict(skin='#f0bd98',hair='#b0522c',iris='#3f7fa8',top='#e86aa6',cap=None,pants='#2f3a5c',shoe='#ffffff',freckles=False,style='bun',hood=False,brow='#8a3526',scale=1.08,lashes=1.2,lips=1,hs=.94,seed=11,part=.3),**k})
def beto(**k): return Char(**{**dict(skin='#c98d63',hair='#4a4542',iris='#4a2d1a',top='#f5f0e6',cap=None,pants='#4b3b32',shoe='#3a2a22',freckles=False,style='short',hood=False,brow='#3a3431',scale=1.24,hs=.88,fat=1.28,armfat=1.12,apron='#3f7f6a',mustache=True,browth=1.5,seed=14),**k})
def dona(**k): return Char(**{**dict(skin='#e7b591',hair='#b9b4b0',iris='#4f6f52',top='#7f9ed1',cap=None,pants='#7a4b5a',shoe='#5a3a42',freckles=False,style='bob',hood=False,brow='#8d8884',scale=1.10,hs=.92,fat=1.15,glasses=True,lashes=.6,lips=1,seed=17),**k})
def nino(**k): return Char(**{**dict(skin='#c68a5e',hair='#241812',iris='#4a2d1a',top='#3b82d6',cap=None,pants='#d9a441',shoe='#e5484d',freckles=False,style='short',hood=False,brow='#241812',scale=.86,hs=1.05,seed=21),**k})
