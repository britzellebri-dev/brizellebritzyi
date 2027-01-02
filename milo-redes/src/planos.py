"""Los planos de la película. Cada plano: montar() y actuar(t) con t en segundos desde su inicio."""
from decorados import *
class Plano: dur=1.; 
def sit(z): return dict(hip=(0,0,z-.455+.085))
# ======================================================= 1. Cuarto
def cuarto():
    pw=mat('pared','#9cc0c9',.9,bump=.1,bscale=40); box('piso',(6,6,.1),(0,0,-.05),mat('madera','#b98555',.5,var=.18,bscale=3.),0)
    for i in range(18): box('duela',(.004,6,.004),(-3+i*.34,0,.0),mat('junta','#7c5433',.9),0)
    # pared del fondo con ventana (hueco)
    Y=1.15; W=(-.95,.05); Z=(.95,2.05)
    box('p1',(3,.1,3),(W[0]-1.5,Y,1.5),pw,0); box('p2',(3,.1,3),(W[1]+1.5,Y,1.5),pw,0); box('p3',(W[1]-W[0],.1,Z[0]),((W[0]+W[1])/2,Y,Z[0]/2),pw,0); box('p4',(W[1]-W[0],.1,1.),((W[0]+W[1])/2,Y,Z[1]+.5),pw,0)
    box('p5',(.1,6,3),(-1.75,0,1.5),mat('pared2','#86b0bc',.9),0); wt=mat('blanco2','#fbf7ee',.6); cx=(W[0]+W[1])/2; cz=(Z[0]+Z[1])/2
    for z in(Z[0],Z[1],cz): box('m',(1.1,.14,.06),(cx,Y-.02,z),wt,.01)
    for x in(W[0],W[1],cx): box('m',(.06,.132,1.16),(x,Y-.02,cz),wt,.01)
    box('rodapie',(6,.03,.12),(0,Y-.06,.06),wt,.01)
    for q,x in((-1,W[0]-.12),(1,W[1]+.12)):   # cortinas
        a=np.linspace(0,1,60); P=[]; 
        v=[(x+q*(-.17+.34*u)*(1 if z else 1),Y-.13+.035*math.sin(u*34),zz) for z,zz in((1,2.25),(0,.72)) for u in a]; mesh('cortina',v,gridf(2,60,False),mat('cortina','#f3b562',.9,sheen=.3))
    cyl('barra',.018,1.9,(cx,Y-.13,2.27),mat('madera2','#7c5433',.6),rot=(0,math.pi/2,0),k=12)
    # cama
    wd=mat('cama','#a8683d',.6,var=.12,bscale=4); box('base',(1.5,.95,.16),(.35,.55,.16),wd,.03); box('colchon',(1.44,.92,.20),(.35,.55,.30),mat('sabana','#fff8ea',.9),.07)
    box('cobija',(1.05,.98,.10),(.10,.54,.375),mat('cobija','#e3735e',.95,bump=.5,bscale=35,sheen=.5),.05); 
    for i in range(4): box('raya',(.05,.985,.102),(-.3+i*.25,.54,.3755),mat('raya','#fbe3b5',.95),.045)
    box('cabec',(.08,.98,.75),(1.1,.55,.45),wd,.03); box('almoh',(.34,.62,.16),(.86,.56,.46),mat('almohada','#cfe3f2',.95,sheen=.3),.07,rot=(0,-.25,0))
    # estante, libros, póster, lámpara, balón, alfombra
    box('rep',(.9,.2,.035),(.75,Y-.15,1.55),wd,.008); rg=np.random.default_rng(4); x=.36
    for i in range(9):
        w=rg.uniform(.03,.06); h=rg.uniform(.17,.26); box('libro',(w,.14,h),(x,Y-.15,1.57+h/2),mat('lib%d'%(i%5),['#d84f4f','#3f7fa8','#f2c14e','#4d9a6a','#f5f0e6'][i%5],.7),.005); x+=w+.004
    cyl('planta',.055,.10,(1.02,Y-.15,1.62),mat('barro','#c26a45',.8),.07); [ball('h',.05,(1.02+.05*math.cos(i),Y-.15+.05*math.sin(i),1.73+.02*(i%3)),mat('planta2','#4d9a55',.7),(1,1,1.4),n=10) for i in range(6)]
    box('poster',(.5,.015,.66),(.72,Y-.06,2.12),mat('poster','#26344d',.6),.004); ball('luna',.13,(.72,Y-.075,2.16),mat('luna','#ffd98a',.6),(1,.06,1),n=24); [ball('e',.012,(.72+a,Y-.07,2.12+b),mat('luna','#ffd98a',.6),(1,.2,1),n=8) for a,b in((-.16,.2),(.15,-.1),(-.1,-.2),(.19,.24),(-.19,-.05),(.05,-.24))]
    cyl('alfombra',.75,.02,(-.1,-.35,.012),mat('alfombra','#f4e2c0',.98,bump=.7,bscale=50),k=64); cyl('alf2',.55,.022,(-.1,-.35,.013),mat('alf2','#5fa39a',.98,bump=.7,bscale=50),k=64)
    ball('balon',.13,(-1.15,.3,.13),mat('balon','#f2f2ee',.5),n=32); [ball('b',.045,(-1.15+.118*a,.3+.118*b,.13+.118*c),mat('balonn','#23262e',.5),n=10) for a,b,c in((0,-.9,.44),(-.7,-.5,-.3),(.75,-.6,.1),(.2,-.5,.85),(.1,-.9,-.5))]
    box('mesita',(.4,.4,.42),(-1.2,.85,.21),wd,.02); cyl('lamp',.05,.2,(-1.2,.85,.52),mat('lampb','#3f7fa8',.5),.03); cyl('pant',.13,.17,(-1.2,.85,.70),mat('pantalla','#fff0cf',.8,emit=.25),.08)
    box('pizarron',(.5,.02,.38),(-1.3,Y-.07,1.35),mat('corcho','#c9995f',.95,bump=.5,bscale=60),.01); [box('nota',(.1,.005,.1),(-1.44+.14*i,Y-.085,1.37+.07*(-1)**i),mat('nota%d'%i,c,.9),0,(0,.1*(-1)**i,0)) for i,c in enumerate(['#ffe27a','#ff9db0','#9fe0c8'])]
    world('#a9d4ff','#fff0d4',1.1); sun((math.radians(-52),math.radians(14),0),5.,'#ffd9a0',.02); area((cx,Y+.25,cz),(0,-.3,.6),38,1.1,'#ffe9c6'); area((1.9,-2.6,2.2),(0,.2,.8),24,1.6,'#ffe2c4'); area((-1.5,-2.2,1.5),(0,.2,.8),6,1.4,'#b9d6ff')
SEAT=dict(pos=(-.18,.22,0))
def sentado(t,**k):
    d=.06*math.sin(t*2.3); e=.05*math.sin(t*2.3+1.6)
    P=dict(pos=(-.18,.13,0),**sit(.425),lean=.16,breath=math.sin(t*1.9),fL=dict(w=(.075,-.235+d,.285),pitch=.30+d),fR=dict(w=(-.075,-.225+e,.280),pitch=.30+e)); P.update(k); return P
class P01(Plano):
    dur=4.8
    def montar(s):
        cuarto(); s.m=milo(); s.ph=phone(s.m,0,feed()); s.c=camera(38,2.2); s.gl=area((-.15,-.20,.80),(-.18,.1,1.0),.18,.09,'#bfe0ff')
    def actuar(s,t):
        sw=sway(t,1); th=.012*math.sin(max(0,t-1)*5.2); nod=.10*math.sin(t*1.1)
        P=sentado(t,head=(.16+sw[0]+.05*math.sin(t*.9),.27+sw[1],sw[2]),hL=holdp(1,(.115,-.185,.735),.62,.25),hR=dict(w=(-.055,-.205+.01,.725+th*1.6),f=(.72,-.18,.35),p=(.1,.9,.1),g='point',pole=(-.7,.3,-.7)))
        P['face']=face(t,expr(t,(0,'contento'),(1.6,'feliz'),(3.6,'contento')),seed=1,look=(.05,-.62)); s.m.pose(P)
        u=ease(t,-1.5,5.2); cam(s.c,(lerp(.95,.42,u),lerp(-2.75,-2.05,u),lerp(1.42,1.12,u)),(lerp(-.10,-.14,u),.1,lerp(.96,.93,u)),(-.18,.0,.95))
class P02(Plano):
    dur=2.9
    def montar(s): cuarto(); s.m=milo(); s.ph=phone(s.m,0,feed()); s.c=camera(58,1.8); s.gl=area((-.12,-.30,.72),(-.18,.0,1.0),.22,.10,'#bfe0ff')
    def actuar(s,t):
        sw=sway(t,2); P=sentado(t+5,head=(.08+sw[0],.16+sw[1]-.06*ease(t,.2,.5)+.06*ease(t,1.6,2.),.06*ease(t,.2,.6)+sw[2]),hL=holdp(1,(.11,-.21,.80),.6,.2),hR=dict(w=(-.06,-.215,.785+.02*math.sin(t*6)),f=(.72,-.18,.35),p=(.1,.9,.1),g='point',pole=(-.7,.3,-.7)))
        P['face']=face(t,expr(t,(0,'contento'),(.25,'feliz'),(2.3,'curioso')),('m1',.45),seed=3,look=(.1,-.55)); s.m.pose(P); s.gl.data.energy=.22+.08*math.sin(t*9)*math.sin(t*3.1)
        u=ease(t,-1,3.4); cam(s.c,(lerp(-.62,-.40,u),lerp(-1.42,-1.30,u),.98),(-.15,.0,.955),(-.18,-.1,1.0))
# ======================================================= 2. Pantalla: desaparecen las apps
class P03(Plano):
    dur=4.0
    def montar(s):
        box('cuerpo',(3.5,.28,7.3),(0,.16,0),mat('marco','#1c1f27',.25,metal=.6,coat=.6),.14,seg=5)
        H=512; y=np.linspace(0,1,H)[:,None,None]; x=np.linspace(0,1,256)[None,:,None]; g=A([.16,.26,.50])*(1-y)+A([.86,.55,.60])*y; g=g*(1-.25*np.sin(x*3+y*5)**2); s.sm=mat('fondo','#ffffff',.15,emit=.55,tex=img('fondo',(g*np.ones((H,256,3))).clip(0,1)))
        mesh('pantalla',[(-1.62,0,-3.5),(1.62,0,-3.5),(1.62,0,3.5),(-1.62,0,3.5)],[(0,1,2,3)],s.sm,False,uv=[(0,0),(1,0),(1,1),(0,1)])
        w=mat('txt','#ffffff',.5,emit=1.4); text('8:00',.72,(0,-.02,2.55),m=w,ext=.005); text('Buenos días, Milo',.2,(0,-.02,2.02),m=w,ext=.004)
        s.k=list(ICON); s.ic=[]; s.lab=[]; nm=['Fotos','Videos','Chat','Canal','Amigos','Temas']
        for i,k in enumerate(s.k):
            g=empty(); g.location=(-1.02+1.02*(i%3),-.10,.95-1.28*(i//3)); icon(k,g,.78); s.ic.append(g); s.lab.append(text(nm[i],.15,(g.location[0],-.02,g.location[2]-.55),m=w,ext=.003))
        d=mat('dock','#dfe7f5',.3,alpha=.35); box('dock',(2.9,.04,.85),(0,-.02,-2.85),d,.02)
        for i,(c,kk) in enumerate([('#3fbf6b',0),('#f5a623',1),('#8a94a6',2)]):
            o=box('app',(.58,.12,.58),(-.9+.9*i,-.08,-2.85),mat('dk%d'%i,c,.3,coat=.5),.055); wm=mat('dw','#ffffff',.4,emit=.5)
            if kk==0: tube('tel',spline([V(-1.05,-.16,-2.72),V(-.98,-.16,-2.93),V(-.77,-.16,-3.0)],10),.045,m=wm)
            if kk==1: ball('sol',.13,(0,-.15,-2.85),wm,(1,.3,1),n=20)
            if kk==2: t=np.linspace(0,2*np.pi,30); tube('rl',np.stack([.9+.17*np.cos(t),0*t-.15,-2.85+.17*np.sin(t)],1),.022,m=wm,k=8); box('a',(.025,.02,.12),(.9,-.16,-2.80),wm,0); box('a',(.09,.02,.025),(.94,-.16,-2.85),wm,0)
        rg=np.random.default_rng(2); s.fr=[]
        for i,k in enumerate(s.k):
            L=[]
            for a in range(4):
                for b in range(4):
                    p=V((a-1.5)*.19,0,(b-1.5)*.19); o=box('frag',(.17,.10,.17),(0,0,0),bpy.data.materials['losa_'+k],.02,seg=1); L.append((o,p,rg.normal(0,1,3)*V(1.1,.8,1.1)+V(p[0]*5,-2.2,p[2]*5+1.2),rg.normal(0,1,3)*5))
            s.fr.append(L)
        world('#1a2236','#46506a',.5); area((-3,-5,4),(0,0,0),420,2.5,'#dbe8ff'); area((4,-3,-1),(0,0,0),220,2,'#ffb08a'); s.c=camera(50,None)
    T0=[1.25,1.60,1.92,2.20,2.45,2.68]
    def actuar(s,t):
        for i,g in enumerate(s.ic):
            a=s.T0[i]; x0=-1.02+1.02*(i%3); z0=.95-1.28*(i//3); q=ease(t,a-.35,a); sh=q*(t<a); al=t<a
            g.location=(x0+sh*.05*math.sin(t*95+i),-.10-.30*q,z0+sh*.04*math.sin(t*81+i*2)); g.rotation_euler=(0,sh*.16*math.sin(t*70+i),0); k=(1+.10*q+.018*math.sin(t*2.5+i)) if al else 1e-4; g.scale=(k,)*3
            s.lab[i].hide_render=not al; bpy.data.materials['losa_'+s.k[i]].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=(.25+.9*q*(1-ease(t,a,a+.5)))
            for o,p,v,w in s.fr[i]:
                u=t-a; on=0<=u<1.0; o.hide_render=not on
                if on: o.location=V(x0,-.4,z0)+p+v*u+V(0,0,-3.2)*u*u; o.rotation_euler=w*u; c=max(.01,1-u/1.0)**.7; o.scale=(c,)*3
        gl=.12*max([math.exp(-(t-a)*9) for a in s.T0 if t>=a] or [0]); d=ease(t,2.7,3.2); s.sm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=lerp(.55,.16,d)+.5*gl
        u=ease(t,-.5,4.2); k=.05*max([math.exp(-(t-a)*9) for a in s.T0 if t>=a] or [0]); cam(s.c,(lerp(-1.9,.5,u)+k*math.sin(t*90),lerp(-9.6,-7.6,u),lerp(-1.3,.5,u)+k*math.cos(t*77)),(0,0,lerp(.35,.1,u)),roll=lerp(.09,-.03,u))
# ======================================================= 3. Susto (dolly zoom)
class P04(Plano):
    dur=5.0
    def montar(s): cuarto(); s.m=milo(); s.ph=phone(s.m,0,errorscreen(),glow=1.2); s.c=camera(50,2.); s.gl=area((-.12,-.32,.74),(-.18,.0,1.02),.22,.12,'#8fb8ff')
    def actuar(s,t):
        sw=sway(t,4,.7); a=m2=.35; b=3.05
        j=key(t,(0,0),(.12,0),(.3,1),(.55,.75),(2.9,.6),(3.05,.4),(3.2,1.1),(3.5,.9),(5,.8))
        w=key(t,(0,(.10,-.21,.80)),(.3,(.10,-.21,.77)),(1.2,(.10,-.21,.76)),(1.7,(.11,-.20,.79)),(3,(.11,-.21,.77)),(3.3,(.17,-.24,.77)),(5,(.18,-.24,.77)))
        shk=.010*math.sin(t*34)*ease(t,1.25,1.4)*(1-ease(t,1.9,2.1)); w=V(*w)+V(shk,0,shk)
        rh=dict(w=key(t,(0,(-.08,-.2,.78)),(.35,(-.17,-.17,.86)),(1.2,(-.16,-.18,.84)),(2.9,(-.15,-.18,.86)),(3.25,(-.215,-.06,1.06)),(5,(-.215,-.055,1.07))),f=key(t,(0,(.5,-.1,.6)),(.35,(.1,-.2,1)),(2.9,(.1,-.2,1)),(3.25,(.35,.1,1)),(5,(.35,.1,1))),p=key(t,(0,(.2,.9,0)),(.35,(.2,-1,0)),(2.9,(.2,-1,0)),(3.25,(1,.1,-.3)),(5,(1,.1,-.3))),g='open',pole=(-.8,.2,-.4))
        lk=key(t,(0,(.1,-.5)),(1.8,(.1,-.45)),(2.1,(.45,-.3)),(2.4,(-.4,-.3)),(2.8,(.1,-.45)),(3.1,(.0,.05)),(5,(0,.05)))
        P=sentado(t+8,lean=.16-.14*j,head=(.06+sw[0]+.10*(lk[0] if t>1.8 and t<3 else 0),.14-.16*j+sw[1],.07*ease(t,1.2,1.6)*(1-ease(t,2.9,3.1))+sw[2]),hL=holdp(1,tuple(w),.6,.15),hR=rh); P['hip']=(0,0,P['hip'][2]+.018*math.sin(math.pi*clamp((t-.15)/.3))+.02*math.sin(math.pi*clamp((t-3.05)/.3)))
        P['face']=face(t,expr(t,(0,'curioso'),(.15,'susto'),(.9,'confuso'),(3.0,'susto'),(4.5,'panico')),('m2',a),('m3',b),seed=5,look=lk,blinks=(1.25,2.9)); s.m.pose(P)
        u=ease(t,2.9,4.4); L=lerp(62,30,u); d=1.62*L/62; d=max(d,.80); cam(s.c,(-.10,-.10-d,1.02),(-.17,0,lerp(.965,.985,u)),(-.18,-.1,1.0),L)
# ======================================================= 4. Apagón de gigantes
class P05(Plano):
    dur=6.6
    def montar(s):
        mesh('suelo',[(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[(0,1,2,3)],mat('espejo','#141b2e',.16,coat=.5),False); world('#070b16','#16223f',.6)
        s.k=['camara','nota','chat']; s.g=[]
        for i,k in enumerate(s.k): g=empty(); icon(k,g,2.2); s.g.append(g)
        s.l=[area((x,-3.2,4.6),(x,0,z),260,1.,c) for x,z,c in((-1.25,1.4,'#ffb48a'),(0,3.,'#8ff2ee'),(1.25,1.4,'#9fc4ff'))]
        s.rim=[area((4,3,5),(0,0,2),380,2,'#5f7fd0'),area((-4,3,4),(0,0,2),260,2,'#d070b0')]
        rg=np.random.default_rng(3); s.p=[]; 
        for i in range(70): o=ball('luz',rg.uniform(.02,.05),(0,0,0),mat('luzp%d'%(i%3),['#ffd59a','#9fe8ff','#ffa8d0'][i%3],1,emit=6),n=8); s.p.append((o,V(rg.uniform(-4.5,4.5),rg.uniform(-1,9),rg.uniform(.2,9)),rg.uniform(0,6),rg.uniform(.6,4.6)))
        s.m=milo(); s.c=camera(40,None); s.key=area((-1.2,-6.3,2.2),(0,-4.6,.9),45,.8,'#cfe0ff')
    def actuar(s,t):
        W=WORDS['n2']; off=.15; tt=[W[1][2]+off,W[3][2]+off,W[5][2]+off]; fin=W[-1][1]+off+.15
        pos=[(-1.35,0,1.6),(0,1.2,3.9),(1.35,0,1.6)]
        for i,g in enumerate(s.g):
            a=tt[i]; on=1-ease(t,a-.05,a+.08); fl=1 if t<a or (a+.1<t<a+.16) else 0; u=max(0,t-a-.25); z=pos[i][2]-4.9*u*u; fz=1.10; tilt=0
            if z<fz:
                uu=math.sqrt((pos[i][2]-fz)/4.9); v=u-uu; z=fz+.55*abs(math.sin(min(v*6,math.pi)))*math.exp(-v*2.5); tilt=(.20,-.35,.28)[i]*ease(v,0,.5)
            g.location=(pos[i][0]+tilt*.4,pos[i][1]*(1-.3*ease(u,0,.6)),z+.08*math.sin(t*1.8+i*2)*on); g.rotation_euler=(-.18*(1-on)*ease(u,0,.5),tilt,.18*math.sin(t*.9+i)*on+(.0,.0,.0)[i])
            bpy.data.materials['losa_'+s.k[i]].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=max(.40*on,.5*fl*(1-on)); s.l[i].data.energy=150*max(on,.02)
        dk=1-ease(t,fin,fin+.25)
        for o,p,f,d in s.p: o.location=p+V(.1*math.sin(t+f),0,.15*math.sin(t*.8+f)); o.hide_render=bool(t>min(fin,d+1.2)); 
        for r,e in zip(s.rim,(380,260)): r.data.energy=e*lerp(.03,1,dk)
        s.key.data.energy=45*lerp(.10,1,dk); bpy.data.materials['simbolo'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.5*dk+.02
        sw=sway(t,6); lk=key(t,(0,(-.35,.1)),(tt[0]+.2,(-.5,0)),(tt[1]-.3,(0,.35)),(tt[1]+.4,(.0,.1)),(tt[2]-.2,(.5,0)),(fin,(0,.1)),(6.6,(0,.1)))
        # Milo de espaldas, pequeño frente a los gigantes
        s.m.pose(dict(pos=(0,-3.2,0),yaw=math.pi,head=(lk[0]*.9+sw[0],-.22-.25*lk[1]+sw[1],sw[2]),breath=math.sin(t*2),hL=dict(w=(.19,-.05,.52),f=(0,-.2,-1)),hR=dict(w=(-.19,-.05,.52),f=(0,-.2,-1)),face=dict(EX['susto'])))
        u=ease(t,-1,6.8); k=.06*sum(math.exp(-(t-a-.72)*7) for a in tt if t>a+.72); cam(s.c,(lerp(-.7,.5,u),lerp(-6.6,-7.9,u),lerp(.75,1.15,u)+k*math.sin(t*60)),(0,0,lerp(2.25,2.0,u)))
# ======================================================= 5. La calle
def dia(gold=False):
    if gold: world('#4a9bea','#ffd79a',1.0); sun((math.radians(50),math.radians(-28),0),5.2,'#ffc47e',.035)
    else: world('#2f86e8','#bfe0fa',1.05); sun((math.radians(42),math.radians(22),0),4.2,'#fff0d6',.03)
def mira_tel(t,sd,q=1,ex='confuso',lines=(),yaw=0.,**k):
    """persona de pie, confundida, sacudiendo/alzando el teléfono"""
    sw=sway(t,sd,1.3); r=.06*max(0,math.sin(t*1.1+sd*1.9))**2; sh=.008*math.sin(t*30+sd)*(math.sin(t*1.4+sd)>.55)
    P=dict(yaw=yaw,hip=(.012*math.sin(t*.9+sd),0,-.008),side=.03*math.sin(t*.9+sd),lean=.05,breath=math.sin(t*1.7+sd),head=(sw[0],.20+sw[1]-r*1.5,sw[2]+.06*math.sin(sd*3))); w=(q*.085+sh,-.22,.685+r)
    P['hL' if q>0 else 'hR']=holdp(q,w,.6,q*.1); P['hR' if q>0 else 'hL']=dict(w=(-q*.18,-.02,.50),f=(0,-.3,-1)); P['face']=face(t,EX[ex],*lines,seed=sd,look=(q*.08,-.5)); P.update(k); return P
class P06(Plano):
    dur=5.6
    def montar(s):
        ground(); hx=0
        H=building(0,2.3,3.0,4.6,0,'#f6d78b',2); # casa de Milo; puerta abierta
        for o in list(H.children):
            if o.name.startswith(('puerta','pomo')): bpy.data.objects.remove(o)
        box('hueco',(.60,.02,1.26),(0,2.235,.63),mat('hueco','#2a1d18',1.),0); d=empty('bisagra',None,(-.30,2.22,0)); d.rotation_euler=(0,0,-1.9); s.d=d; box('hoja',(.60,.05,1.26),(.30,0,.63),mat('hojap','#2f6f73',.6),.015,parent=d); ball('pomo',.025,(.52,-.04,.62),mat('laton','#d9b45a',.3,metal=1.),n=12,parent=d)
        box('escalon',(1.,.4,.08),(0,2.1,.04),mat('zocalo','#b9a78d',.9),.02)
        building(-2.9,2.3,2.7,5.2,0,'#e98a72',5,'LIBROS'); building(2.95,2.3,2.8,4.9,0,'#8fc1b5',8,'HELADOS','#3f8f7a'); building(-5.7,2.3,2.7,4.4,0,'#9fb7de',9); building(5.8,2.3,2.7,5.6,0,'#d78fa3',4)
        tree((-1.72,1.35,0),2.7,3); tree((1.95,1.25,0),2.5,4); lamp((1.35,1.5,0)); planter((.72,1.95,0),1); planter((-.72,1.95,0),2); bunting(1.2,4.2,3.3)
        dia(); area((1.5,-5,3.5),(0,0,.8),110,3,'#fff3e0'); e=errorscreen()
        s.m=milo(); s.a=ana(); s.l=leo(); s.o=dona(); s.b=nino(); phone(s.a,0,e,'#e86aa6'); phone(s.l,0,e); phone(s.o,1,e,'#5a3a42'); s.pm=phone(s.m,1,e); s.c=camera(36,4.)
    def actuar(s,t):
        s.d.rotation_euler=(0,0,-key(t,(0,.15),(.55,1.9),(.7,1.8),(6,1.8)))
        # Milo sale, baja, se detiene y mira alrededor
        y=key(t,(.25,2.45),(.3,2.45)); P,v=walk(t*1.0,T=.74,S=.29); stop=2.75; run=clamp((t-.35)/(stop-.35)); y=2.55-v*max(0,min(t,stop)-.35)*1.0; w=1-ease(t,stop-.25,stop+.1); zz=.08*(1-ss(1.72,1.62,y)) if y<1.95 else .08
        Q=dict(hip=(0,0,-.006),twist=0,side=0,hL=dict(w=(.185,-.03,.52),f=(0,-.3,-1),g='relax'),hR=dict(w=(-.16,-.17,.62),f=(.3,-.8,.3),p=(0,.5,1),g='hold'))
        for k in('fL','fR'):
            b=A(P[k]['w']); r=V((.07 if k=='fL' else -.07),.0,.062); P[k]=dict(w=tuple(b*w+r*(1-w)),pitch=P[k]['pitch']*w,yaw=(.15 if k=='fL' else -.15))
        P['hip']=tuple(A(P['hip'])*w); P['twist']*=w; P['side']*=w
        P['hR']=dict(w=(-.15,-.16,.64+.01*math.sin(t*8)*w),f=(.5,-.7,.3),p=(0,.6,.8),g='hold',pole=(-.6,.5,-.6)); 
        lk=key(t,(2.3,(0,0)),(2.7,(.75,0)),(3.5,(.75,0)),(3.9,(-.8,0)),(4.8,(-.7,0)),(5.1,(0,.1)),(6,(0,.1))); sw=sway(t,7)
        P.update(pos=(0,y,zz),head=(lk[0]*.85+sw[0],sw[1]-.03,sw[2]),breath=math.sin(t*3),face=face(t,expr(t,(0,'preocupado'),(2.5,'confuso'),(3.9,'asombro'),(4.9,'preocupado')),seed=7,look=(lk[0]*.6,0),blinks=(2.5,3.7))); s.m.pose(P)
        c1,c2=1.9,3.35; ta=ease(t,c1-.35,c1)*(1-ease(t,5.3,5.8)); tl=ease(t,c2-.3,c2)
        pa=mira_tel(t,2,1,'confuso',(('c1',c1),),yaw=.25,pos=(-.60,-.35,0)); pa['head']=(ta*.42+.05,lerp(pa['head'][1],0,ta),.06*ta); pa['face']['look']=(ta*.5,lerp(-.5,0,ta)); s.a.pose(pa)
        pl=mira_tel(t,4,1,'preocupado' if t<c2 else 'panico',(('c2',c2),),yaw=-.22,pos=(.44,-.10,0)); pl['head']=(-.45*tl-.1,lerp(pl['head'][1],0,tl)+.05*math.sin(t*16)*tl*(1-ease(t,c2+.5,c2+1)),0); pl['face']['look']=(-.5*tl,lerp(-.5,0,tl)); pl['hR']=dict(w=key(t,(c2-.3,(-.18,-.02,.50)),(c2,(-.23,-.18,.70)),(6,(-.23,-.18,.69))),f=key(t,(c2-.3,(0,-.3,-1)),(c2,(-.8,-.4,.2)),(6,(-.8,-.4,.2))),p=(0,0,1),g='open'); s.l.pose(pl)
        r=.20*ease(t,.6,1.2)+.02*math.sin(t*3); s.o.pose(mira_tel(t,6,-1,'confuso',yaw=-.35,pos=(.92,.42,0),hR=holdp(-1,(-.07,-.24,.92+r),.1,-.1),head=(.0,-.18*ease(t,.6,1.2),.05*math.sin(t)),hL=dict(w=(.15,-.12,.72),f=(-.5,-.5,.6),p=(0,1,0),g='open')))
        sc=dict(w=(-.13,-.03,.99),f=(.4,.2,1),p=(.8,.3,-.2),g='relax',pole=(-1,0,-.2)); s.b.pose(dict(pos=(-.62,.80,0),yaw=.2,breath=math.sin(t*2),hR=dict(sc,w=(-.16,-.05,1.0+.008*math.sin(t*14))),hL=dict(w=(.17,-.02,.5),f=(0,-.2,-1)),head=(.35*math.sin(t*1.1),0,.14),face=face(t,EX['confuso'],seed=9,look=(.4*math.sin(t*1.1),0))))
        u=ease(t,.0,3.6); u2=ease(t,2.,6.5); cam(s.c,(lerp(0,.16,u),lerp(-1.1,-3.2,u),lerp(1.02,1.40,u)-.12*u2),(0,lerp(2.,.6,u),lerp(.78,1.0,u)),(0,y if t<2 else lerp(y,.1,ease(t,2,3)),.9))
# ======================================================= 6. El mundo
class P07(Plano):
    dur=3.3
    def montar(s):
        world('#02040c','#050a1c',1.); im=Image.new('RGB',(1024,512),'#1d4f8c'); d=ImageDraw.Draw(im)
        C=[[(-168,66),(-125,70),(-95,72),(-80,62),(-60,52),(-68,45),(-81,31),(-81,25),(-90,29),(-97,26),(-97,20),(-88,21),(-88,16),(-83,10),(-78,8),(-86,12),(-105,20),(-112,30),(-124,40),(-125,50),(-150,60)],[(-78,8),(-62,10),(-50,0),(-35,-7),(-40,-22),(-52,-33),(-62,-40),(-68,-54),(-74,-48),(-71,-20),(-81,-5)],[(-17,15),(-6,35),(10,37),(32,31),(43,12),(51,11),(40,-5),(35,-24),(20,-35),(13,-20),(9,4),(-8,5)],[(-10,37),(-9,43),(0,48),(5,58),(20,70),(60,72),(100,77),(140,73),(180,67),(160,60),(140,53),(128,38),(120,24),(108,12),(100,14),(95,18),(88,22),(78,8),(70,22),(57,26),(50,14),(43,13),(35,30),(28,37),(15,38)],[(114,-22),(130,-12),(142,-11),(153,-27),(147,-38),(130,-32),(115,-34)],[(-50,60),(-22,70),(-30,82),(-60,80)],[(-85,22),(-75,20),(-77,22)],[(-74,20),(-68,19),(-72,17)],[(96,5),(106,-6),(118,-8),(118,4)],[(131,31),(141,41),(139,35)]]
        for c in C: d.polygon([((x+180)/360*1024,(90-y)/180*512) for x,y in c],fill='#5fae62')
        d.rectangle((0,490,1024,512),fill='#eef6ff'); d.rectangle((0,0,1024,10),fill='#eef6ff')
        n=65; th=np.linspace(1e-3,np.pi-1e-3,n); k=129; a=np.linspace(-np.pi,np.pi,k); v=np.stack([np.outer(np.sin(th),np.sin(a)),-np.outer(np.sin(th),np.cos(a)),np.repeat(np.cos(th)[:,None],k,1)],-1).reshape(-1,3); uv=np.stack([np.repeat(((a+np.pi)/(2*np.pi))[None],n,0),1-np.repeat(th[:,None],k,1)/np.pi],-1).reshape(-1,2)
        s.e=mesh('tierra',v,gridf(n,k,False),mat('tierra','#ffffff',.95,tex=pil(im)),uv=uv)
        ht=mat('halo','#6fb7ff',1.,emit=.0); rg=np.random.default_rng(5); xy=lambda lo,la,r=1.:V(math.cos(la)*math.sin(lo),-math.cos(la)*math.cos(lo),math.sin(la))*r
        cs=[(-66,18),(-99,19),(-74,41),(-118,34),(-58,-34),(-46,-23),(-70,-33),(-74,5),(-77,-12),(-4,40),(2,49),(-87,42),(-80,26),(-123,49),(-69,19),(-90,15),(10,50),(-100,25),(-38,-8),(-3,6),(-82,23),(-67,10),(-79,44),(-64,-3)]
        s.pt=[]; s.ar=[]
        for i,(lo,la) in enumerate(cs):
            p=xy(math.radians(lo),math.radians(la),1.005); m=mat('red%d'%(i%4),['#ffd46b','#ff7fb0','#7fe9ff','#b6ff9a'][i%4],1,emit=1.7); s.pt.append((ball('c',.021,p,m,parent=s.e,n=10),.7+1.5*i/len(cs)))
        for i in range(30):
            a_,b_=rg.choice(len(cs),2,False); p,q=[xy(*map(math.radians,cs[j])) for j in(a_,b_)]; L=np.linalg.norm(p-q); u=np.linspace(0,1,24)[:,None]; P=p*(1-u)+q*u; P=P/np.linalg.norm(P,axis=1,keepdims=True)*(1.005+.32*L*(u*(1-u)))
            s.ar.append((tube('arco',P,.0034,m=mat('red%d'%(i%4),['#ffd46b','#ff7fb0','#7fe9ff','#b6ff9a'][i%4],1,emit=1.7),k=6,parent=s.e),.55+1.6*rg.random()))
        for i in range(260): dd=unit(rg.normal(0,1,3)); ball('est',rg.uniform(.02,.06),dd*V(14,0,14)+V(0,16,0),mat('est','#ffffff',1,emit=4),n=6)
        s.k=area((-4,-4,3),(0,0,0),620,2,'#fff2dc'); area((3.5,2.5,2),(0,0,0),520,2,'#4f8fff'); s.c=camera(45)
    def actuar(s,t):
        s.e.rotation_euler=(math.radians(14),0,math.radians(62+15*t))
        for o,d in s.ar: o.hide_render=bool(t>d+.22 or (t>d and int(t*30)%2==0))
        for o,d in s.pt: o.hide_render=bool(t>d+.3 or (t>d and int(t*30)%2==0))
        s.k.data.energy=lerp(620,300,ease(t,1.8,2.6)); u=ease(t,-.6,3.6); cam(s.c,(lerp(.5,-.2,u),lerp(-4.1,-5.0,u),lerp(.9,.2,u)),(0,0,.0),roll=lerp(-.12,.05,u))
# ======================================================= 7. Creadora
class P08(Plano):
    dur=3.0
    def montar(s):
        box('piso',(8,8,.1),(0,0,-.05),mat('pisor','#d9c3b0',.6),0); box('fondo',(8,.1,5),(0,1.2,2.5),mat('fondor','#c9a6e6',.9),0)
        for i in range(5): z=.55+.42*i; c=['#ffd166','#ff8fab','#7fd8d2'][i%3]; 
        for i in range(9): x=-1.2+.3*i; tube('neon',spline([V(x,1.13,1.9+.12*math.sin(i*1.5)),V(x+.15,1.13,1.9+.12*math.sin(i*1.5+.75)),V(x+.3,1.13,1.9+.12*math.sin(i*1.5+1.5))],8),.016,m=mat('neon','#ff5fa8',.4,emit=5),k=8)
        box('repisa',(.9,.22,.04),(-.95,1.02,1.25),mat('bl','#ffffff',.5),.01); [cyl('v',.045,.16,(-1.25+.19*i,1.02,1.35),mat('vv%d'%i,c,.4),.03) for i,c in enumerate(['#ffd166','#7fd8d2','#ff8fab','#ffffff'])]
        planter((1.05,.75,0),0); planter((-1.15,.6,0),1)
        # aro de luz + trípode con teléfono (de espaldas a cámara)
        t=np.linspace(0,2*np.pi,65); tube('aro',np.stack([.42+.24*np.cos(t),0*t+.45,1.10+.24*np.sin(t)],1),.020,.046,mat('aro','#fff4e6',.4,emit=3.),k=12); tube('aro2',np.stack([.42+.24*np.cos(t),0*t+.48,1.10+.24*np.sin(t)],1),.018,.034,mat('arob','#26282f',.5),k=12)
        dk=mat('tripode','#26282f',.5); cyl('palo',.012,.85,(.42,.50,.42),dk,k=10); [tube('pata',[V(.42,.50,.3),V(.42+.2*math.cos(a),.50+.2*math.sin(a),.0)],.01,m=dk,k=8) for a in(.5,2.6,4.7)]; box('tel',(.10,.012,.2),(.42,.46,1.10),mat('telr','#e86aa6',.3,coat=.5),.006); box('scr',(.09,.004,.185),(.42,.452,1.10),mat('scrr','#5f86d0',.3,emit=.8),0)
        world('#e9d9ff','#ffe3ee',.55); area((.5,-1.6,1.3),(0,0,1.),30,.5,'#fff2e2'); area((-2,-1.6,2.2),(0,0,1),40,1.2,'#ff9fd0'); area((1.9,.5,2.2),(0,0,1),35,1,'#8fd0ff'); s.v=vale(); s.ph=phone(s.v,0,errorscreen(),'#ffd166'); s.c=camera(46,2.8)
    def actuar(s,t):
        a=.35; sw=sway(t,8); g=ease(t,a-.15,a+.15); d=ease(t,2.05,2.35); sh=.012*math.sin(t*38)*(t<.35)
        P=dict(pos=(-.13,0,0),yaw=.10,lean=.05+.10*g-.06*d,breath=math.sin(t*3),hip=(0,0,-.01-.02*d),head=(.05+sw[0]+.07*math.sin(t*13)*g*(1-d),.02-.08*g+.22*d+sw[1],.05*math.sin(t*6.5)*g*(1-d)),
          hL=holdp(1,(.13+sh,-.20,.69+.03*g-.03*d),.5,.3),hR=dict(w=key(t,(0,(-.17,-.13,.66)),(.3,(-.26,-.15,.88)),(.8,(-.27,-.16,.84)),(1.2,(-.26,-.15,.90)),(2.05,(-.26,-.15,.86)),(2.35,(-.15,-.14,1.07)),(3,(-.15,-.14,1.07))),f=key(t,(0,(0,-.6,.5)),(.3,(-.4,-.3,1)),(2.05,(-.4,-.3,1)),(2.35,(.6,-.05,.8)),(3,(.6,-.05,.8))),p=key(t,(0,(0,0,1)),(.3,(.2,-1,.2)),(2.05,(.2,-1,.2)),(2.35,(.4,.9,-.2)),(3,(.4,.9,-.2))),g='open',pole=(-.9,.2,-.4)))
        P['face']=face(t,expr(t,(0,'confuso'),(.3,'panico'),(2.1,'triste')),('c3',a),seed=12,look=key(t,(0,(.2,-.4)),(.3,(.1,0)),(2.05,(.1,0)),(2.3,(0,-.3)),(3,(0,-.3))),amt=1.1); s.v.pose(P)
        u=ease(t,-.5,3.3); cam(s.c,(lerp(-.25,.08,u),lerp(-2.7,-2.3,u),lerp(1.2,1.12,u)),(.06,0,lerp(.96,1.0,u)),(-.12,-.1,1.05))
# ======================================================= 8. Amigos en la banca
class P09(Plano):
    dur=4.6
    def montar(s):
        street(2.8,-1.,5,3); hills(); dia(); area((-2,-3,2.4),(0,.5,.8),60,2,'#ffe9cf'); wd=mat('banca','#a8683d',.6,var=.15,bscale=5); ir=mat('hierro','#2e3a40',.5)
        for i in range(4): box('t',(1.5,.085,.03),(0,.02+.1*i,.28),wd,.01)
        for i in range(3): box('t',(1.5,.03,.085),(0,.40+.02*i,.42+.11*i),wd,.01)
        for x in(-.66,.66): box('p',(.04,.4,.26),(x,.18,.13),ir,.015); box('p',(.04,.04,.42),(x,.43,.55),ir,.01,rot=(-.15,0,0))
        s.l=leo(scale=1.06); s.a=ana(scale=1.02); e=errorscreen(); phone(s.l,0,e); phone(s.a,1,e,'#e86aa6'); s.c=camera(48,2.6)
    def actuar(s,t):
        a,b=.35,2.95
        def base(sd,x,yaw): 
            sw=sway(t,sd); return dict(pos=(x,.14,0),yaw=yaw,hip=(0,0,.29/1.05-.455+.085),breath=math.sin(t*1.8+sd),lean=.10,fL=dict(w=(.075,-.25,.064)),fR=dict(w=(-.075,-.225,.064))),sw
        P,sw=base(3,-.31,.18); lk=ease(t,1.15,1.5); dn=ease(t,3.7,4.1)
        P.update(head=(.62*lk*(1-.5*dn)+sw[0],.24*(1-lk)+.02+sw[1]+.15*dn,.06*lk),hL=holdp(1,(.10,-.22,.66-.07*lk),.6,.2),hR=dict(w=key(t,(0,(-.05,-.21,.60)),(.9,(-.05,-.21,.61)),(1.3,(-.19,-.14,.66)),(5,(-.19,-.13,.60))),f=key(t,(0,(.8,-.3,.1)),(.9,(.8,-.3,.1)),(1.3,(-.3,-.8,.4)),(5,(-.3,-.8,.3))),p=(.1,.8,.5),g='point' if t<1.05 else 'open'),face=face(t,expr(t,(0,'curioso'),(1.2,'asombro'),(3.5,'preocupado')),('c4',a),seed=4,look=(.35*lk,-.5*(1-lk)-.1*dn),blinks=(1.15,)))
        s.l.pose(P); P,sw=base(7,.31,-.18); lk=ease(t,2.55,2.9); no=ease(t,b,b+.1)*(1-ease(t,b+1.,b+1.2)); r=.05*ease(t,1.7,2.)*math.sin(t*3)
        P.update(head=(-.36*lk+sw[0]+.16*math.sin((t-b)*11)*no,.24*(1-lk)+.03+sw[1],-.05*lk),hR=holdp(-1,(-.10+.006*math.sin(t*31)*(1.7<t<2.3),-.22,.64+r),.6,-.2),hL=dict(w=key(t,(0,(.15,-.15,.60)),(2.7,(.15,-.15,.60)),(3.,(.24,-.16,.72)),(4.0,(.24,-.16,.71)),(4.4,(.17,-.15,.60))),f=(.5,-.6,.35),p=(0,.2,1),g='relax' if t<2.8 else 'open'),face=face(t,expr(t,(0,'neutral'),(1.5,'confuso'),(2.8,'preocupado'),(3.9,'triste')),('c5',b),seed=7,look=(-.55*lk,-.5*(1-lk))))
        s.a.pose(P); u=ease(t,-.5,5.); cam(s.c,(lerp(-.5,.4,u),-2.25,lerp(1.05,1.12,u)),(0,0,.74),(0,-.05,.95))
# ======================================================= 9. Beto y su panadería
def tienda(gold=False):
    ground(); building(0,1.,3.1,4.6,0,'#f3e3c8',3,'PANADERÍA BETO','#d84f4f'); building(-3.,1.,2.8,5.,0,'#9fb7de',5); building(3.05,1.,2.9,5.2,0,'#e98a72',6); planter((1.35,.62,0),1); planter((.38,.66,0),2); dia(gold)
class P10(Plano):
    dur=3.6
    def montar(s):
        tienda(); area((-1.5,-3,2.2),(0,0,1),55,1.6,'#ffe9cf'); s.b=beto(); phone(s.b,0,errorscreen()); s.c=camera(44,3.2); wd=mat('piz','#7a4b2f',.7); g=empty('caballete',None,(-.74,-.05,0)); g.rotation_euler=(-.15,0,.3); box('m',(.46,.03,.7),(0,0,.42),wd,.01,parent=g); box('n',(.39,.035,.58),(0,-.004,.44),mat('negra','#27302e',.9),.005,parent=g); text('SÍGUENOS\nEN REDES',.072,(0,-.026,.50),m=mat('tiza','#f4f1e6',.9,emit=.3),ext=.001,bev=0,parent=g)
    def actuar(s,t):
        a=.45; sw=sway(t,9); up=ease(t,.15,.5); d=ease(t,2.6,2.95)
        P=dict(pos=(.10,-.15,0),yaw=-.05,hip=(.01*math.sin(t*2),0,-.008),lean=.03+.05*up-.03*d,breath=math.sin(t*2.2),head=(.28*up*math.sin(t*2.4)+sw[0]-.3*d,.18*(1-up)+.02+.10*d+sw[1],.06*math.sin(t*3)*up),hL=holdp(1,key(t,(0,(.12,-.25,.78)),(.5,(.25,-.24,.74)),(4,(.25,-.24,.72))),.9,.5),
          hR=dict(w=key(t,(0,(-.2,-.06,.55)),(.55,(-.30,-.20,.76)),(1.4,(-.31,-.20,.74)),(2.6,(-.30,-.2,.76)),(2.95,(-.17,-.05,1.03)),(4,(-.17,-.05,1.03))),f=key(t,(0,(0,-.2,-1)),(.55,(-.7,-.6,.2)),(2.6,(-.7,-.6,.2)),(2.95,(.3,.1,1)),(4,(.3,.1,1))),p=key(t,(0,(1,0,0)),(.55,(0,0,1)),(2.6,(0,0,1)),(2.95,(1,.2,-.2)),(4,(1,.2,-.2))),g='relax' if t<.3 or t>2.8 else 'open',pole=(-.9,.2,-.5)))
        P['face']=face(t,expr(t,(0,'confuso'),(.4,'preocupado'),(2.7,'triste')),('c6',a),seed=15,look=key(t,(0,(.1,-.5)),(.4,(0,0)),(2.6,(0,0)),(2.95,(-.5,-.3)),(4,(-.5,-.3))),amt=1.15); s.b.pose(P)
        u=ease(t,-.5,4); cam(s.c,(lerp(-.80,-.30,u),lerp(-3.1,-2.55,u),lerp(1.0,1.15,u)),(lerp(-.08,.04,u),0,lerp(1.05,1.10,u)),(.1,-.2,1.2))
# ======================================================= 10. Levantan la cabeza
class P11(Plano):
    dur=4.3
    def montar(s):
        street(2.6,-3.5,7,1); hills(); bunting(2.2,2.5,3.2); bunting(4.8,2.5,3.4,2); dia(True); area((1.5,-4,2.2),(0,0,1),70,2,'#ffe2bd'); e=errorscreen()
        s.g=[dona(),ana(),leo(),vale(),beto()]; s.q=[1,1,1,-1,1]; [phone(g,0 if q>0 else 1,e,glow=.8) for g,q in zip(s.g,s.q)]; s.c=camera(48,2.4)
    X=[-.95,-.48,.0,.50,1.02]; Y=[.1,-.12,.25,-.10,.2]
    def actuar(s,t):
        for i,(g,q) in enumerate(zip(s.g,s.q)):
            a=1.75+.24*i; u=ease(t,a,a+.55); nb=[.5,.35,-.45,.35,-.5][i]; sm=ease(t,a+.5,a+.9); n=ease(t,a+.75,a+1.1)
            P=mira_tel(t,i+2,q,'preocupado',pos=(s.X[i],s.Y[i],0),yaw=[.15,.1,0,-.1,-.15][i]); sw=sway(t,i)
            P['head']=(nb*n+sw[0],lerp(.30,-.06+.03*n,u)+sw[1],.05*n*(-1)**i); k='hL' if q>0 else 'hR'; w=V(*P[k]['w']); P[k]=dict(P[k],w=tuple(lerp(w,V(q*.13,-.20,.60),ease(t,a+.35,a+1.1))),p=(0,lerp(.85,.3,u),lerp(.6,1,u)))
            E=emix((1-u,EX['preocupado']),(u*(1-sm),EX['asombro']),(sm,EX['feliz'])); P['face']=face(t,E,seed=i+3,look=(nb*.5*n,lerp(-.55,0,u)),blinks=(a+.12,)); P['breath']=math.sin(t*1.8+i)+u
            if i in(1,3):
                wv=ease(t,a+.9,a+1.3); o='hR' if q>0 else 'hL'; P[o]=dict(w=tuple(lerp(V(-q*.18,-.02,.50),V(-q*.24,-.10,.98),wv)),f=(-q*(.15+.35*math.sin(t*11))*wv,-.1,lerp(-1,1,wv)) if wv>.5 or wv==0 else (-q*.9,-.3,lerp(-1,1,wv)),p=(0,-1,.01),g='open' if wv>.3 else 'relax')
            g.pose(P)
        u=ease(t,-.3,4.5); cam(s.c,(lerp(-.95,.35,u),lerp(-2.45,-3.15,u),lerp(1.05,1.18,u)),(lerp(-.55,.05,u),0,lerp(1.05,1.0,u)),(lerp(-.55,.05,u),-.1,1.05))
# ======================================================= 11. Milo redescubre su calle
def telbolsillo(m,emit=0.):
    o=box('telbolsillo',(.062,.008,.098),(0,0,0),mat('telbol','#22252e',.3,coat=.5),.0035,parent=m.root); box('pulso',(.053,.0016,.088),(0,-.0044,0),mat('pulso','#7fd0ff',.3,emit=emit),0,parent=o); m.tel=o; return o
class P12(Plano):
    dur=5.6
    def montar(s):
        street(2.6,-3.5,8,1); hills(); bunting(1.4,2.5,3.1); bunting(4.4,2.5,3.3,2); bunting(7.6,2.5,3.4,1); dia(True); area((1.,-5.5,2.),(0,-1,1),80,2,'#ffe2bd')
        s.m=milo(); s.p=phone(s.m,1,errorscreen(),glow=.8); s.bp=telbolsillo(s.m); s.bp.children[0].hide_render=True; s.n1=nino(); s.n2=Char(skin='#f0bd98',hair='#c98a3c',iris='#3f7fa8',top='#ff8fab',cap=None,pants='#4d9a8a',shoe='#ffffff',freckles=False,style='bob',hood=False,brow='#8a5a26',scale=.84,hs=1.05,lashes=1,seed=31); s.b=beto(); s.o=dona(); s.a=ana(); s.l=leo()
        s.ball=ball('pelota',.11,(0,0,0),mat('pelota','#ff6f3c',.5),n=24); tube('raya',np.stack([.112*np.cos(np.linspace(0,6.28,30)),0*np.linspace(0,1,30),.112*np.sin(np.linspace(0,6.28,30))],1),.006,m=mat('blanco','#ffffff',.7),k=6,parent=s.ball); box('pan',(.26,.1,.09),(0,0,0),mat('pan','#c9854a',.7),.04).location=(-.89,1.72,1.03)
        rg=np.random.default_rng(3); s.pz=[]
        for i in range(7): g=empty('paj'); bm=mat('paj','#ffffff',.8); ball('c',.05,(0,0,0),bm,(.7,1.5,.7),parent=g,n=10); w=[mesh('ala',[(0,-.04,0),(0,.05,0),(.2*q,.03,0)],[(0,1,2)],bm,False,parent=g) for q in(-1,1)]; s.pz.append((g,w,rg.uniform(-1,1,3)))
        s.c=camera(40,2.8)
    def actuar(s,t):
        stop=3.9; P,v=walk(t,T=.98,S=.27); y=.95-v*min(t,stop); w=1-ease(t,stop-.3,stop+.1)
        for k,q in(('fL',1),('fR',-1)): P[k]=dict(w=tuple(A(P[k]['w'])*w+V(q*.07,0,.062)*(1-w)),pitch=P[k]['pitch']*w,yaw=q*.12)
        P['hip']=tuple(A(P['hip'])*w); P['twist']*=w; P['side']*=w
        lk=key(t,(0,(0,-.4)),(.5,(.6,0)),(1.5,(.6,.05)),(2.,(-.65,.1)),(3.1,(-.6,.1)),(3.6,(0,.35)),(4.9,(0,.35)),(5.3,(0,0))); sw=sway(t,1)
        tk=ease(t,.9,1.5); P['hR']=dict(w=key(t,(0,(-.12,-.22,.72)),(.8,(-.13,-.21,.70)),(1.35,(-.15,-.19,.64)),(1.7,(-.085,-.165,.585)),(2.15,(-.185,.0,.52)),(6,(-.185,-.01,.52))),f=key(t,(0,(.6,-.5,.4)),(.8,(.6,-.5,.4)),(1.35,(.7,-.2,.1)),(1.7,(.75,.0,-.35)),(2.1,(.1,-.2,-1)),(6,(.05,-.2,-1))),p=key(t,(0,(0,.7,.6)),(.8,(0,.7,.6)),(1.35,(0,.9,.3)),(1.7,(0,1,.1)),(2.1,(1,0,0)),(6,(1,0,0))),g='hold' if t<1.72 else 'relax'); s.p.hide_render=False
        for c in s.p.children: c.hide_render=t>1.72
        s.bp.hide_render=bool(t<=1.72)
        b=ease(t,3.5,4.2); P['hL']=dict(P['hL'],w=tuple(lerp(V(*P['hL']['w']),V(.185,-.02,.52),1-w)))
        P.update(pos=(-.06,y,0),head=(lk[0]*.75+sw[0],.14*(lk[1]<-.1)-.28*max(lk[1],0)+sw[1],.05*lk[0]),breath=math.sin(t*1.6)+1.4*math.sin(math.pi*clamp((t-3.7)/1.6)),face=face(t,expr(t,(0,'pensativo'),(.6,'asombro'),(1.5,'contento'),(2.3,'feliz'),(4.9,'contento')),('m4',2.15),seed=2,look=(lk[0]*.55,lk[1]*.5),blinks=(1.7,3.55))); s.m.pose(P)
        # niños jugando a la pelota
        x1,x2=.42,1.02; T=1.1; u=(t/T)%2; k=u if u<1 else 2-u; s.ball.location=(lerp(x1,x2,k),1.55,.12+1.5*k*(1-k)); s.ball.rotation_euler=(0,t*9*(1 if u<1 else -1),0)
        for g,x,yw,o in((s.n1,x1-.12,.9,0.),(s.n2,x2+.12,-.9,1.)):
            f=(t/T-o)%2; kk=math.exp(-((min(f,2-f))/.16)**2); q=1 if yw>0 else -1; g.pose(dict(pos=(x,1.6,.05*abs(math.sin(t*6+o))),yaw=yw,lean=-.05,fR=dict(w=(-.065,-.02-.20*kk,.062+.10*kk),pitch=-.3*kk),hL=dict(w=(.24,-.05,.66+.05*kk),f=(.6,-.2,0),g='open'),hR=dict(w=(-.24,-.05,.66+.05*kk),f=(-.6,-.2,0),g='open'),head=(0,.1,0),face=face(t,EX['feliz'],seed=o+4,look=(0,-.2))))
        # Beto regala pan a la vecina; Ana y Leo se ríen
        s.b.pose(dict(pos=(-1.22,1.75,0),yaw=1.25,lean=.08,breath=math.sin(t*2),hR=dict(w=(-.07,-.28,.78),f=(.1,-1,.1),p=(0,0,1),g='open'),hL=dict(w=(.08,-.28,.78),f=(-.1,-1,.1),p=(0,0,1),g='open'),head=(0,.03*math.sin(t*5),0),face=face(t,emix((1,EX['feliz']),(.12+.12*math.sin(t*9),dict(open=1.))),seed=6)))
        s.o.pose(dict(pos=(-.50,1.8,0),yaw=-1.25,breath=math.sin(t*2+1),hR=dict(w=(-.06,-.2,.80),f=(.1,-1,.2),p=(.4,0,1),g='open'),hL=dict(w=(.06,-.2,.80),f=(-.1,-1,.2),p=(-.4,0,1),g='open'),head=(0,.05+.04*math.sin(t*4),0),face=face(t,EX['feliz'],seed=8)))
        lg=.5+.5*math.sin(t*10); s.a.pose(dict(pos=(.25,2.7,0),yaw=.9,lean=-.05+.04*lg,head=(0,-.1+.05*lg,.05),hR=dict(w=(-.07,-.17,.72),f=(.5,-.2,.6),p=(0,1,0),g='relax'),hL=dict(w=(.2,-.05,.5),f=(0,-.2,-1)),face=face(t,emix((1,EX['feliz']),(.3*lg,dict(open=1.))),seed=3))); s.l.pose(dict(pos=(.85,2.75,0),yaw=-.9,lean=.02,head=(0,.04*lg,0),hR=dict(w=(-.24,-.16,.8+.05*math.sin(t*5)),f=(-.5,-.4,.6),p=(0,0,1),g='open'),hL=dict(w=(.22,-.15,.75+.05*math.sin(t*5+1)),f=(.5,-.5,.4),p=(0,0,1),g='open'),face=face(t,emix((1,EX['feliz']),(.25-.2*lg,dict(open=1.))),seed=5)))
        for i,(g,w_,r) in enumerate(s.pz):
            x=-4+1.9*(t-.6)+r[0]*1.1; g.location=(x,5+r[1],3.6+r[2]*.5+.25*(t)); g.rotation_euler=(0,0,math.pi/2); a=.7*math.sin(t*17+i*1.3); w_[0].rotation_euler=(0,a,0); w_[1].rotation_euler=(0,-a,0)
        u=ease(t,-.4,5.8); cam(s.c,(lerp(.55,-.25,u),lerp(-2.0,-2.95,u),lerp(.86,1.02,u)),(0,y*.6,lerp(.98,.92,u)),(-.06,y-.15,1.05))
# ======================================================= 12. Pregunta a cámara
class P13(Plano):
    dur=7.2
    def montar(s):
        street(2.6,-3.5,8,1); hills(); bunting(1.9,2.5,2.9); bunting(4.4,2.5,3.3,2); dia(True); area((1.1,-3.2,1.7),(0,-.9,1),34,1.2,'#ffe2bd'); s.m=milo(); s.c=camera(60,1.5); s.g=area((-.03,-1.24,.62),(-.03,-1.1,.95),0.,.10,'#7fd0ff')
        s.bl=telbolsillo(s.m)
    def actuar(s,t):
        q=.75; sw=sway(t,3); f=ease(t,.25,.6); z=5.35; d=ease(t,z+.10,z+.38); r=ease(t,z+1.05,z+1.3); pl=(0 if t<z else abs(math.sin((t-z)*7.5))*math.exp(-((t-z)%.84)*1.))
        nod=.05*math.sin((t-q)*4.2)*(q<t<q+3.9)
        tr=ease(t,q+.9,q+1.5)*(1-ease(t,4.8,5.3)); P=dict(pos=(0,-1.,0),hip=(.008*math.sin(t*1.2),0,-.006),lean=.02+.07*ease(t,q,q+.8),side=.03*math.sin(t*.9),breath=math.sin(t*1.7),head=(.25*(1-f)+sw[0]-.08*d*(1-r),-.03+nod+sw[1]+.34*d*(1-r),.09*ease(t,q+1.1,q+1.9)*(1-d)+sw[2]))
        P['hR']=dict(w=(-.185,-.03,.52),f=(0,-.2,-1)); P['hL']=dict(w=key(t,(0,(.185,-.03,.52)),(q+.3,(.185,-.03,.52)),(q+.85,(.20,-.26,.84)),(q+1.5,(.17,-.27,.86)),(q+2.5,(.23,-.24,.82)),(q+3.9,(.21,-.24,.80)),(5.2,(.185,-.03,.52))),f=key(t,(0,(0,-.2,-1)),(q+.3,(0,-.2,-1)),(q+.85,(-.05,-.85,.5)),(q+1.5,(-.05,-.85,.5)),(q+2.5,(.45,-.6,.6)),(q+3.9,(.4,-.7,.5)),(5.2,(0,-.2,-1))),p=key(t,(0,(-1,0,0)),(q+.3,(-1,0,0)),(q+.85,(0,-.4,1)),(5,(0,-.3,1)),(5.2,(-1,0,0))),g='point' if q+.5<t<q+1.75 else ('open' if q+1.75<=t<4.9 else 'relax'),pole=(.7,.4,-.7))
        P['face']=face(t,expr(t,(0,'contento'),(q+.1,'curioso'),(q+2.2,'asombro'),(q+3.8,'contento'),(z+.08,'confuso'),(z+1.1,'susto')),('m5',q),seed=6,look=key(t,(0,(.5,.1)),(.4,(0,.02)),(z+.05,(0,.02)),(z+.22,(-.1,-.75)),(z+1.02,(-.1,-.75)),(z+1.15,(0,.02)),(8,(0,.02))),blinks=(.3,z+.02,z+1.05)); s.m.pose(P)
        s.g.data.energy=.28*pl; bpy.data.materials['pulso'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=3.5*pl; s.bl.children[0].hide_render=t<z
        u=ease(t,-.5,5.); w=ease(t,z-.1,z+.9); cam(s.c,(lerp(.28,.03,u),lerp(-3.45,-2.72,u)-.45*w,lerp(1.02,1.06,u)-.05*w),(0,-1.,lerp(.97,1.0,u)-.17*w),(0,-1.18,1.05))
# ======================================================= 13. Continuará
class P14(Plano):
    dur=4.2
    def montar(s):
        world('#04070f','#101a30',.5); mesh('s',[(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[(0,1,2,3)],mat('esp','#101728',.14,coat=.6),False)
        s.l=[]; x=0; W='CONTINUARÁ...'; m=mat('oro','#ffd98f',.3,emit=.9,coat=.6)
        adv=[]
        for ch in W: o=text(ch,.362,(0,0,0),m=m,ext=.05,bev=.008); bpy.context.view_layer.update(); adv.append(o.dimensions[0]+(.050 if ch!='.' else .044)); s.l.append(o)
        T=sum(adv); x=-T/2; s.x=[]
        for a in adv: s.x.append(x+a/2); x+=a
        # teléfono en el suelo con un icono desconocido que late
        g=empty('tel',None,(0,-.95,.03)); g.rotation_euler=(-.62,0,.14); g.location=(0,-.75,.52); box('c',(.60,.045,1.2),(0,0,0),mat('tc','#1b1e26',.25,metal=.5,coat=.6),.022,parent=g); s.scr=mat('tscr','#0a1224',.1,emit=.3); box('p',(.55,.004,1.13),(0,-.024,0),s.scr,0,parent=g)
        s.q=text('?',.34,(0,-.03,.02),m=mat('q','#7fe0ff',.3,emit=4.),ext=.008,parent=g); t=np.linspace(0,2*np.pi,49); s.r=[tube('o',np.stack([.19*np.cos(t),0*t-.032,.02+.19*np.sin(t)],1),.006,m=mat('q','#7fe0ff',.3,emit=4.),k=8,parent=g) for _ in range(1)]
        s.a=area((0,-1.5,1.0),(0,-.6,.6),0,.4,'#7fd8ff'); s.a.visible_glossy=False; area((-2.5,-3,3.2),(0,0,1.3),110,1.2,'#ffd9a0'); area((2.6,1.5,2.5),(0,0,1.2),130,1.2,'#5f8fff'); s.c=camera(42)
    def actuar(s,t):
        for i,o in enumerate(s.l):
            a=.15+.075*i; k=back(t,a,a+.45) if t>a else 1e-4; o.scale=(max(k,1e-4),)*3; o.location=(s.x[i],0,1.42+.02*math.sin(t*2+i*.6)); o.rotation_euler=(math.pi/2,0,.0)
        p=ease(t,1.5,1.7)*(.45+.55*max(0,math.sin((t-1.5)*6.5))); bpy.data.materials['q'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=5*p+.0; s.q.scale=(.9+.12*p,)*3; s.a.data.energy=9*p; s.q.hide_render=s.r[0].hide_render=t<1.5
        u=ease(t,-.3,4.4); cam(s.c,(lerp(-.35,.10,u),lerp(-5.6,-5.0,u),lerp(1.5,1.35,u)),(0,0,.98))
PLANOS=[P01,P02,P03,P04,P05,P06,P07,P08,P09,P10,P11,P12,P13,P14]
# frases: (plano, inicio dentro del plano)
VOZ=dict(n1=(0,.75),m1=(1,.45),m2=(3,.35),m3=(3,3.05),n2=(4,.15),c1=(5,1.9),c2=(5,3.35),n3=(6,.45),c3=(7,.35),c4=(8,.35),c5=(8,2.95),c6=(9,.45),n4=(10,.25),m4=(11,2.15),m5=(12,.75))
INI=np.r_[0,np.cumsum([p.dur for p in PLANOS])]
