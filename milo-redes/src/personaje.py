"""Personaje paramétrico. Milo y los secundarios salen de la misma clase.
Cada fotograma: P = dict de pose -> pose(P). Frente = -Y. Unidades locales ~ metros (Milo 1,30 m)."""
from base import *
HR=.205            # radio de la cabeza
ZM=-.43; MW=.34    # boca: altura y medio ancho (unidades de cabeza)
MILO=dict(skin='#f4bf9c',hair='#6b3a1e',iris='#5a8f3c',top='#3f8f4f',cap='#d9c19a',pants='#3d5a80',shoe='#f4efe6',sole='#ffffff',freckles=True,style='milo',hood=True,brow='#5a2f18',scale=1.)
def G(p,c,s): return np.exp(-np.sum(((p-A(c))/A(s))**2,-1))
def headshape(d):
    """direcciones unitarias -> superficie de la cabeza"""
    p=d*A([.97,.93,1.0]); z=d[...,2]; low=ss(.1,-1,z); fr=ss(.3,-.6,d[...,1])
    p=p.copy(); p[...,0]*=1-.10*low; p[...,1]*=1-.08*low*(1-fr)
    n=d
    def add(a,c,s): 
        nonlocal p; p=p+n*(a*G(d,c,s))[...,None]
    for s in(-1,1):
        add(.10,(s*.55,-.74,-.38),(.30,.4,.26)); add(-.10,(s*.37,-.90,.08),(.23,.4,.21)); add(.035,(s*.34,-.85,.42),(.3,.4,.12))
        add(.035,(s*.085,-.98,-.185),(.055,.3,.05))
    add(.27,(0,-.98,-.16),(.115,.4,.10)); add(.05,(0,-1,.02),(.07,.4,.16)); add(.04,(0,-.72,-.78),(.28,.4,.16)); add(.035,(0,-.9,-.42),(.34,.4,.2))
    return p
class Face:
    NR,NC=150,193
    def __init__(s,root,C):
        nr,nc=s.NR,s.NC; C=C
        # filas: latitud; columna nc-1 = costura duplicada
        th=np.linspace(.02,np.pi-.02,nr); zr=np.cos(th); j0=int(np.argmin(abs(zr-ZM))); th[j0]=math.acos(ZM)
        az=np.linspace(-np.pi,np.pi,nc)          # 0 = frente
        T,Z=np.meshgrid(th,az,indexing='ij'); d=np.stack([np.sin(T)*np.sin(Z),-np.sin(T)*np.cos(Z),np.cos(T)],-1)
        p=headshape(d); idx=np.arange(nr*nc).reshape(nr,nc)
        ins=np.where(abs(np.sin(T[j0])*np.sin(az))*(abs(az)<1)+(abs(az)>=1)*9<MW)[0]
        uv=np.stack([(az+np.pi)/(2*np.pi)*np.ones_like(T),1-T/np.pi],-1)
        v=p.reshape(-1,3); uvv=uv.reshape(-1,2); dd=d.reshape(-1,3)
        side=np.sign(dd[:,2]-ZM); side[idx[j0]]=1
        low=np.arange(len(ins)-2)+len(v); inn=ins[1:-1]
        v=np.vstack([v,v[idx[j0,inn]]]); uvv=np.vstack([uvv,uvv[idx[j0,inn]]]); dd=np.vstack([dd,dd[idx[j0,inn]]]); side=np.r_[side,-np.ones(len(inn))]
        mp=dict(zip(inn,low)); f=[]; fm=[]
        for i in range(nr-1):
            for j in range(nc-1):
                q=[idx[i,j],idx[i+1,j],idx[i+1,j+1],idx[i,j+1]]
                if i==j0:
                    if j in mp: q[0]=mp[j]
                    if j+1 in mp: q[3]=mp[j+1]
                f.append(tuple(q)); fm.append(0)
        loop=[idx[j0,ins[0]]]+[idx[j0,c] for c in inn]+[idx[j0,ins[-1]]]+[mp[c] for c in inn[::-1]]
        s.loop=A(loop); k=len(loop); n0=len(v); s.rings=[(.03,.0),(.09,.0),(.22,.0),(.45,.0)]
        prev=s.loop
        for r,_ in s.rings:
            new=np.arange(k)+len(v); v=np.vstack([v,v[s.loop]+A([0,r,0])]); uvv=np.vstack([uvv,uvv[s.loop]]); dd=np.vstack([dd,dd[s.loop]]); side=np.r_[side,side[s.loop]]
            for a in range(k): f.append((prev[a],prev[(a+1)%k],new[(a+1)%k],new[a])); fm.append(0 if r<.05 else 1)
            prev=new
        f.append(tuple(prev)); fm.append(1)
        s.v0=v; s.n0=n0; s.k=k
        # --- labios en reposo
        u=v[:,0]/MW; dz=dd[:,2]-ZM; front=ss(.0,-.4,dd[:,1]); inside=np.clip(1-u*u,0,1)**.5
        lipw=np.exp(-((abs(dz)-.035)/.035)**2)*inside*front
        s.v0=s.v0+dd*(lipw*.022)[:,None]
        wc=np.clip(1-u*u,0,1)**.55; B={}
        def vec(x=0,y=0,z=0): return np.stack([np.zeros(len(v))+x,np.zeros(len(v))+y,np.zeros(len(v))+z],1)
        lo=(side<0); up=~lo
        fl=np.where(lo,np.exp(-(np.minimum(dz,0)/.55)**2),np.exp(-(np.maximum(dz,0)/.10)**2))*front
        wide=np.exp(-(v[:,0]/.55)**2)
        B['open']=vec(z=np.where(lo,-(.30*wc+.13*wide*ss(0,-.2,dz))*fl,.05*wc*fl), y=np.where(lo,.05*wc*fl,0))
        cor=sum(np.exp(-((v[:,0]-q*MW)/.15)**2-(dz/.15)**2)*front*A([q]) for q in(-1,1)); ca=abs(cor)
        chk=sum(np.exp(-((v[:,0]-q*.52)/.2)**2-((dd[:,2]+.24)/.14)**2) for q in(-1,1))*front
        mid=np.exp(-(v[:,0]/.22)**2-(dz/.12)**2)*front
        B['smile']=vec(x=cor*.10,y=ca*.05-chk*.03,z=ca*.115+chk*.045-mid*.03)
        B['frown']=vec(x=-cor*.01,z=-ca*.10+mid*.03)
        nm=np.exp(-(v[:,0]/.45)**2-(dz/.2)**2)*front
        B['pucker']=vec(x=-v[:,0]*.52*nm,y=-.075*nm)
        B['wide']=vec(x=cor*.09,y=ca*.03)
        B['lowlip']=vec(z=np.where(lo,-.05*wc*fl,0))
        B['cheek']=dd*(chk*.07)[:,None]
        s.B=B
        # --- textura: pecas, rubor, labios
        W,H=2048,1024; az2=(np.arange(W)+.5)/W*2*np.pi-np.pi; t2=(np.arange(H)+.5)/H*np.pi; AZ,TT=np.meshgrid(az2,t2)
        D=np.stack([np.sin(TT)*np.sin(AZ),-np.sin(TT)*np.cos(AZ),np.cos(TT)],-1); hx=lambda h:A([int(h[i:i+2],16)/255 for i in(1,3,5)])
        sk=hx(C['skin']); im=np.ones((H,W,3))*sk; fr=D[...,1]<0
        def mix(w,c): 
            nonlocal im; im=im*(1-w[...,None])+A(c)*w[...,None]
        bl=sk*A([1.0,.66,.62]); 
        mix(.50*fr*sum(np.exp(-((D[...,0]-q*.56)/.24)**2-((D[...,2]+.27)/.19)**2) for q in(-1,1)).clip(0,1),bl)
        mix(.40*fr*G(D,(0,-.98,-.16),(.13,.5,.11)),bl)
        uu=D[...,0]/MW; dz2=D[...,2]-ZM; lp=fr*ss(1.02,.8,abs(uu))*ss(.066,.030,abs(dz2)/np.clip(1-uu*uu,.05,1)**.5)
        mix(lp*(.62 if C.get('lips') else .42),sk*A([.88,.52,.50]))
        if C.get('freckles'):
            rg=np.random.default_rng(7); pts=[]
            while len(pts)<40:
                q=rg.choice([-1,1]); x=q*abs(rg.normal(.40,.19)); z=rg.normal(-.19,.085)
                if abs(x)>.82 or z>-.02 or z<-.37: continue
                if any((x-a)**2+(z-b)**2<.0028 for a,b,_ in pts): continue
                pts.append((x,z,rg.uniform(.008,.0145)))
            pts+= [(-.06,-.07,.011),(.05,-.10,.012),(.0,-.02,.009),(-.13,-.13,.011),(.14,-.12,.011)]
            w=np.zeros((H,W))
            for x,z,r in pts: w=np.maximum(w,fr*ss(r*1.25,r*.7,np.sqrt((D[...,0]-x)**2+(D[...,2]-z)**2)))
            mix(w*.60,sk*A([.66,.44,.34]))
        ski=img('piel'+C['skin'],im.clip(0,1)); s.skinm=mat('pielcara'+str(id(root)),C['skin'],.5,sss=.12,tex=ski); s.skinm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.35
        s.o=mesh('cara',s.v0,f,mats=[s.skinm,mat('boca','#8e2a30',.5)],fm=fm,uv=uvv,parent=root)
        # dientes y lengua
        t=np.linspace(-1,1,25); P=np.stack([t*.235,-.845+.20*t*t,0*t+ZM-.012],1); s.teeth=tube('dientes',P,.02,.075,mat('diente','#fffaf0',.2,coat=.5),k=12,up=(0,-1,0),pw=.6,parent=root)
        s.tongue=ball('lengua',.16,(0,-.62,ZM-.24),mat('lengua','#d9585c',.35),(1,1.25,.5),parent=root)
    def set(s,E):
        v=s.v0.copy()
        for k,b in s.B.items():
            w=E.get(k,0.)
            if abs(w)>1e-4: v+=b*w
        L=v[s.loop]; c=L.mean(0)
        for i,(r,_) in enumerate(s.rings):
            q=L.copy(); q[:,1]+=r; q[:,2]=c[2]+(q[:,2]-c[2])*(1+.10*i); v[s.n0+i*s.k:s.n0+(i+1)*s.k]=q
        setv(s.o,v); o=E.get('open',0); s.teeth.location=(0,.0,.03*o); pk=E.get('pucker',0); s.teeth.scale=(1-.35*pk,1,1)
        s.tongue.location=(0,-.60+.0*o,ZM-.14-.20*o); s.tongue.scale=(1-.3*pk,1,1); s.tongue.hide_render=bool(o<.12); s.teeth.hide_render=bool(o<.05)
class Eye:
    R=.25; NB=33; NA=18
    def __init__(s,root,C,q):
        s.q=q; s.c=V(q*.36,-.705,.075); s.g=empty('ojo',root,s.c)
        n=40; th=np.linspace(1e-3,np.pi-1e-3,n+1); a=np.arange(48)/48*2*np.pi
        v=np.stack([np.outer(np.sin(th),np.cos(a)),-np.repeat(np.cos(th)[:,None],48,1),np.outer(np.sin(th),np.sin(a))],-1)*s.R
        # textura radial: u=ángulo, v=theta
        W,H=512,512; A_,T_=np.meshgrid(np.arange(W)/W*2*np.pi,(np.arange(H)+.5)/H*np.pi); hx=lambda h:A([int(h[i:i+2],16)/255 for i in(1,3,5)])
        ir=hx(C['iris']); ri=.60; rp=.27; im=np.ones((H,W,3))*A([.985,.98,.97])
        st=.86+.14*np.sin(A_*23+np.sin(A_*7)*2)*ss(rp,ri,T_); lo=.75+.55*ss(.4,-1,np.sin(A_)); ic=(ir[None,None]*(st*lo)[...,None]*(1.25-.55*ss(rp,ri,T_))[...,None]).clip(0,1)
        w=ss(ri+.015,ri-.015,T_)[...,None]; im=im*(1-w)+ic*w
        w=(ss(ri-.10,ri-.02,T_)*ss(ri+.03,ri,T_)*.75)[...,None]; im=im*(1-w)+ir*.22*w
        w=ss(rp+.015,rp-.015,T_)[...,None]; im=im*(1-w)+.012*w
        uv=np.stack([np.repeat((a/(2*np.pi))[None],n+1,0),1-np.repeat(th[:,None],48,1)/np.pi],-1)
        # costura: columna extra
        v=np.concatenate([v,v[:,:1]],1); u1=uv[:,:1].copy(); u1[...,0]=1; uv=np.concatenate([uv,u1],1)
        s.ball=mesh('globo',v.reshape(-1,3),gridf(n+1,49,False),mat('ojo'+C['iris'],'#ffffff',.06,coat=1.,tex=img('iris',im)),uv=uv.reshape(-1,2),parent=s.g)
        gl=mat('brillo','#ffffff',.3,emit=3.); s.spec=ball('brillo',.034,(0,0,0),gl,(1,.35,1),parent=s.g,n=16); s.spec2=ball('brillo2',.016,(0,0,0),gl,(1,.35,1),parent=s.g,n=12)
        s.up=mesh('parpado',np.zeros((s.NA*s.NB,3)),gridf(s.NA,s.NB,False),C['_lid'],parent=s.g); s.dn=mesh('parpadoinf',np.zeros((s.NA*s.NB,3)),gridf(s.NA,s.NB,False),C['_lid'],parent=s.g)
        s.lash=mesh('pestana',np.zeros((21*8,3)),gridf(21,8,caps=True),mat('pestana','#2a1710',.5),parent=s.g); s.long=C.get('lashes',0)
    def lid(s,edge,far,r):
        b=np.linspace(-1.42,1.42,s.NB); c=np.cos(b)**.75; cc=-.10
        e=cc+(edge-cc)*c; k=np.r_[0,0,np.linspace(0,1,s.NA-2)]; rr=np.r_[s.R*.98,r*.992,np.full(s.NA-2,r)]
        a=e[None]+(far-e[None])*k[:,None]
        return np.stack([np.repeat((np.sin(b))[None],s.NA,0)*rr[:,None],-np.cos(b)[None]*np.cos(a)*rr[:,None],np.cos(b)[None]*np.sin(a)*rr[:,None]],-1),e,b
    def set(s,E):
        q=s.q; w=E.get('blink',0.); w=max(w,E.get('winkL' if q>0 else 'winkR',0.)); o=E.get('wide_eye',0.); sq=E.get('squint',0.); sad=E.get('sad',0.); lk=E.get('look',(0,0))
        U=.80+.30*o-.30*sq-.16*sad+.28*lk[1]*(lk[1]<0)+.15*lk[1]*(lk[1]>0); D=-.62-.16*o+.34*sq+.10*E.get('smile',0)
        U=lerp(U,-.24,w); D=lerp(D,-.27,w); U=max(U,D+.02)
        r=s.R*1.055; v,e,b=s.lid(U,2.9,r); setv(s.up,v.reshape(-1,3)); v,_,_=s.lid(D,-2.9,r*.995); setv(s.dn,v.reshape(-1,3))
        i=np.linspace(2,s.NB-3,21).astype(int); bb=b[i]; ee=e[i]; rl=r*1.015
        P=np.stack([np.sin(bb)*rl,-np.cos(bb)*np.cos(ee)*rl,np.cos(bb)*np.sin(ee)*rl],1); t=np.linspace(-1,1,21)
        rad=.0135*(1-.75*abs(t)**3); 
        if s.long: P[:,0]+=q*.05*ss(.45,1,t*q)*s.long; P[:,2]+=.05*ss(.45,1,t*q)*s.long; rad=rad*(1+.4*s.long)
        setv(s.lash,sweepv(P,rad,rad,8))
        yaw=lk[0]*.5-(q*E.get('cross',0.03)); pit=lk[1]*.42; s.ball.rotation_euler=(-pit,0,yaw) ; s.ball.rotation_euler.order='XYZ'
        M=(Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(-pit,4,'X')); s.ball.matrix_local=M
        for sp,(x,z) in((s.spec,(-.22,.27)),(s.spec2,(.2,-.2))):
            d=unit(A(M@Vector((0,-1,0)))*1.+V(x,0,z)); sp.location=d*s.R*1.0; sp.rotation_euler=(0,0,math.atan2(d[0],-d[1])); sp.hide_render=bool(w>.55)
        if not s.up.visible_shadow: pass
def clumpv(P,w,n,th=.45,k=8,up=(0,-1,0)):
    t=np.linspace(0,1,len(P)); pr=(ss(0,.18,t)*.35+.65)*np.sqrt(np.clip(1-t**2.2,0,1))+.01; return sweepv(P,w*pr*th,w*pr,k,up)
def hair_style(C,root):
    """mechones sobre la superficie de la cabeza"""
    hm=mat('pelo'+C['hair'],C['hair'],.42,bump=.35,bscale=14,var=.22,coat=.15); st=C['style']; rg=np.random.default_rng(C.get('seed',3)); vs=[];fs=[]
    def strand(d0,steps,w,th=.4,lift=.03,sub=10):
        """d0: dirección inicial (az,z); steps: lista de (daz,dz,lift)"""
        pts=[]; 
        for az,z,l in steps:
            zz=clamp(z,-.999,.999); rr=math.sqrt(1-zz*zz); d=V(rr*math.sin(az),-rr*math.cos(az),zz); p=headshape(d[None])[0]; 
            if z<-.999: p[2]+=(z+.999)
            pts.append(p+unit(d*V(1,1,.3))*l)
        P=spline(pts,sub); mid=P[len(P)//2]; k=8; v=clumpv(P,w,0,th,k,up=unit(mid*V(1,1,.4))); o=sum(len(x) for x in vs); vs.append(v); fs.extend([tuple(a+o for a in q) for q in gridf(len(P),k,caps=True)])
    if st=='milo':
        # laterales y nuca, asoman bajo la gorra; flequillo revuelto
        for a in np.linspace(.95,2*np.pi-.95,34):
            sd=abs(math.sin(a)); bk=ss(.2,-.8,math.cos(a)); j=rg.uniform(-.05,.05); L=lerp(.10,-.45,bk)+rg.uniform(-.08,.08)
            if .95<=a<1.25 or a>2*np.pi-1.25: L=.02+rg.uniform(-.06,.06)
            strand(0,[(a+j,.66,.03),(a+j*1.6,.42,.085),(a+j*2+rg.uniform(-.07,.07),lerp(.42,L,.6),.10),(a+j*3+rg.uniform(-.12,.12),L,.07+rg.uniform(0,.06))],rg.uniform(.10,.15))
        for a,w,l,sw in [(-.78,.13,.24,-.10),(-.56,.14,.36,-.16),(-.34,.13,.36,-.18),(-.12,.14,.40,-.2),(.10,.13,.37,-.18),(.30,.14,.40,.10),(.52,.14,.34,.16),(.76,.13,.22,.12),(.0,.10,.45,.16)]:
            strand(0,[(a,.74,.04),(a+sw*.2,.60,.10),(a+sw*.6,lerp(.68,l+.14,.6),.12),(a+sw*1.25,l+.14,.085)],w)
    else:
        # casco base + mechones
        nr,nc=40,97; hl={'short':.50,'bob':.48,'long':.48,'bun':.52,'bald':.3}.get(st,.5)
        az=np.linspace(-np.pi,np.pi,nc); bt=np.where(abs(az)<.85,hl,np.where(abs(az)<1.5,lerp(hl,-.1,ss(.85,1.5,abs(az))),lerp(-.1,-.55,ss(1.5,2.3,abs(az)))))
        t=np.linspace(0,1,nr)[:,None]; z=.999-(.999-bt[None])*t**1.3; rr=np.sqrt(1-z*z); d=np.stack([rr*np.sin(az),-rr*np.cos(az),z],-1)
        p=headshape(d)+d*(.085*np.sqrt(np.clip(1-t**6,0,1))+.0)[...,None]; vs.append(p.reshape(-1,3)); fs.extend([q[::-1] for q in gridf(nr,nc,False)])
        part=C.get('part',-.35)
        if st in('short','bald'):
            for i in range(46 if st=='short' else 0):
                a=rg.uniform(-np.pi,np.pi); z0=rg.uniform(.55,.97); fr=abs(a)<1.; e=(hl-.0) if fr else lerp(.0,-.42,ss(1,2.2,abs(a)))
                strand(0,[(a,z0,.07),(a+.1,lerp(z0,e,.4),.13),(a+.22,lerp(z0,e,.75),.13),(a+.3,e+rg.uniform(-.05,.05),.08)],rg.uniform(.13,.19))
        else:
            end={'bob':-.72,'long':-1.55,'bun':-.25}[st]
            for a in np.linspace(.62,2*np.pi-.62,40):
                f=min(a,2*np.pi-a); e=end+rg.uniform(-.07,.07)+(.25 if f<.8 and st!='long' else 0); q=1 if a<np.pi else -1; hz=.62
                strand(0,[(a*1+(part*.0),.93,.07),(a,.55,.13),(a+q*.05,.0,.13 if st!='bun' else .09),(a+q*.02*(st=='bob'),max(e,-.5)*.8,.15 if st!='bun' else .07),(a-q*(.12 if st=='bob' else 0),e,.10 if st=='bob' else .2 if st=='long' else .03)],rg.uniform(.13,.17),sub=14)
            for i,a in enumerate(np.linspace(-.8,.8,9)):
                q=1 if a>part else -1; strand(0,[(part+(a-part)*.3,.93,.07),(part+(a-part)*.7,.78,.13),(a+q*.12,.56,.13),(a+q*.35,.36 if abs(a)>.3 else .46,.09)],.15)
            if st=='bun':
                for i in range(12):
                    an=i/12*2*np.pi; P=[V(0,.1,1.02),V(.26*math.cos(an),.15+.26*math.sin(an),1.10),V(.30*math.cos(an+.5),.15+.30*math.sin(an+.5),1.32),V(.05*math.cos(an+.9),.15+.05*math.sin(an+.9),1.50)]
                    P=spline(P,12); v=clumpv(P,.14,0,.5,8,up=(math.cos(an),math.sin(an),0)); o=sum(len(x) for x in vs); vs.append(v); fs.extend([tuple(x+o for x in q) for q in gridf(12,8,caps=True)])
    return mesh('pelo',np.vstack(vs),fs,hm,parent=root)
def cap(C,root):
    cm=mat('gorra'+C['cap'],C['cap'],.85,bump=.25,bscale=90,sheen=.3); g=empty('gorra',root); g.rotation_euler=(math.radians(-10),0,0)
    k=72; n=20; a=np.arange(k)/k*2*np.pi; t=np.linspace(0,1,n); R=1.09; z0=.47
    def dome(t,a,o=0.):
        ph=t*math.acos(.0); r=np.sin(ph)**.92; z=np.cos(ph)
        seam=1-.022*np.exp(-((np.mod(a+np.pi/6,np.pi/3)-np.pi/6)/.035)**2)*ss(.05,.3,t)
        return np.stack([(R*.985+o)*r*np.sin(a)*seam,-(R*1.0+o)*r*np.cos(a)*seam+.02,z0+(z*.86+o*(z>0))*seam],-1)
    TT,AA=np.meshgrid(t,a,indexing='ij'); v=dome(TT,AA); v=np.vstack([v.reshape(-1,3),(v[-1]*A([.95,.95,1])+A([0,0,.0]))]); mesh('copa',v,gridf(n+1,k),cm,parent=g)
    # visera
    nu,nv=41,14; u=np.linspace(-1,1,nu); w=np.linspace(0,1,nv); U,W=np.meshgrid(u,w,indexing='ij'); an=U*.74
    L=.60*np.clip(1-abs(U)**3.2,0,1)**.5
    x=(R*.985)*np.sin(an)*(1+.05*W); y=-(R)*np.cos(an)-L*W+.02; zc=z0+.01-.30*(x**2)*.75-.02*W*L
    top=np.stack([x,y,zc+.02],-1).reshape(-1,3); bo=mesh('visera',top,gridf(nu,nv,False),mat('visera'+C['cap'],C['cap'],.8,bump=.2,bscale=90,sheen=.3),parent=g,sub=1)
    so=bo.modifiers.new('so','SOLIDIFY'); so.thickness=.04; so.offset=0
    P=np.stack([R*1.0*np.sin(np.linspace(0,2*np.pi,49)),-R*1.005*np.cos(np.linspace(0,2*np.pi,49))+.02,np.full(49,z0+.02)],1); tube('cinta',P,.018,.045,cm,up=(0,-1,0),parent=g,k=8)
    ball('boton',.075,(0,.02,z0+.86),cm,(1,1,.5),parent=g)
    # parche bordado
    P=[]; 
    return g
def ears(C,root,lm):
    for q in(-1,1):
        o=ball('oreja',.2,(q*.93,.03,-.05),lm,(.42,.85,1.1),parent=root); o.rotation_euler=(0,q*.15,q*-.35)
        ball('orejaint',.12,(q*1.0,-.04,-.05),mat('orejaint'+C['skin'],C['skin'],.6),(.35,.7,1.),parent=root)
def handmesh(name,curl,thumb,m,spread=.12,splay=None):
    """muñeca en origen, dedos hacia +Y, palma hacia +Z, pulgar hacia +X; fusionada con remesh"""
    vs=[];fs=[]
    def add(P,r,r2=None):
        o=sum(len(x) for x in vs); v=sweepv(P,r if r2 is None else r2,r,10,(0,0,1)); vs.append(v); fs.extend([tuple(x+o for x in q) for q in gridf(len(P),10,caps=True)])
    s=np.linspace(0,1,9); pr=np.sqrt(np.clip(1-(2*s-1)**4,.05,1))
    add(np.stack([0*s+.001,-.012+s*.072,0*s],1),.036*pr,.0175*pr)
    add(np.stack([0*s,-.05+s*.06,0*s],1),.020,.019)
    for i in range(4):
        x=-.0265+.0175*i; L=[.050,.060,.064,.056][i]; c=curl[i] if np.ndim(curl) else curl; a=(x/.03)*spread; p=V(x,.048,0); P=[p-V(0,.02,0),p]; an=0.
        for j,l in enumerate((.42,.33,.25)):
            an+=c*[.9,1.25,.9][j]; d=V(math.sin(a)*math.cos(an),math.cos(a)*math.cos(an),math.sin(an)); p=p+d*L*l; P.append(p)
        P=spline(P,12); q=np.linspace(0,1,12); add(P,.0108*np.sqrt(np.clip(1.02-q**9,.05,1)))
    p=V(.022,.0,.004); P=[p,p+V(.022,.014,.004),p+V(.034,.034,.008)+V(-.02,0,.018)*thumb,p+V(.040,.055,.01)+V(-.038,-.002,.022)*thumb]
    P=spline(P,12); q=np.linspace(0,1,12); add(P,.0125*np.sqrt(np.clip(1.02-q**9,.05,1)))
    o=mesh(name,np.vstack(vs),fs,m); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.0024; r.use_smooth_shade=True; sm=o.modifiers.new('s','SMOOTH'); sm.factor=.5; sm.iterations=5
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.clear(); me.materials.append(m); bpy.data.objects.remove(o); return me
HANDS={'relax':(.42,.5,.08),'open':(.07,0,.5),'hold':((.62,.62,.62,.58),.55,.05),'fist':(1.35,1.1,0),'point':((1.35,1.35,1.3,.04),1.1,0)}
def ik(S,W,l1,l2,pole):
    S,W=A(S,float),A(W,float); d=W-S; L=np.linalg.norm(d); m=(l1+l2)*.999
    if L>m: W=S+d/L*m; L=m; d=W-S
    a=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(l1*l1-a*a,0)); u=d/L; p=A(pole,float); p=p-u*np.dot(p,u); return S+u*a+unit(p)*h,W
def limb(S,E,W,n=22,rnd=.16):
    t=np.linspace(0,1,n); P=A([ (1-2*x)*S+2*x*E if x<.5 else (2-2*x)*E+(2*x-1)*W for x in t]); Q=P.copy()
    for i in range(4): Q[1:-1]=(Q[:-2]+Q[1:-1]*2+Q[2:])/4
    return Q
class Char:
    """P: pos,yaw | hip(dx,dy,dz) lean side twist | head(yaw,pitch,roll) | hL,hR: dict(w=muñeca local, f=dedos, p=palma, g=gesto, pole) | fL,fR: dict(w=tobillo,pitch,yaw) | face"""
    def __init__(s,**kw):
        C=dict(MILO); C.update(kw); s.C=C; s.root=empty('raiz'); s.root.scale=(C['scale'],)*3
        C['_lid']=mat('piel'+C['skin'],C['skin'],.5,sss=.12); lm=C['_lid']
        s.head=empty('cabeza',s.root); s.hg=empty('hg',s.head); s.hg.scale=(HR*C.get('hs',1.),)*3
        s.face=Face(s.hg,C); s.eyes=[Eye(s.hg,C,1),Eye(s.hg,C,-1)]; ears(C,s.hg,lm); hair_style(C,s.hg)
        if C.get('cap') and C['style']=='milo': cap(C,s.hg)
        bm=mat('ceja'+C['brow'],C['brow'],.6,bump=.3,bscale=20); s.brows=[mesh('ceja',np.zeros((16*10,3)),gridf(16,10,caps=True),bm,parent=s.hg) for _ in 'LR']
        if C.get('glasses'):
            gm=mat('gafas','#2b2b33',.3)
            for q in(-1,1):
                a=np.linspace(0,2*np.pi,33); P=np.stack([q*.36+.29*np.cos(a),-1.03+.10*np.cos(a)*q*1.0*0+0*a,.07+.27*np.sin(a)],1); tube('gafa',P,.02,m=gm,k=8,parent=s.hg)
                tube('patilla',[V(q*.64,-1.0,.1),V(q*.96,-.5,.1),V(q*1.0,.0,.05)],.018,m=gm,k=8,parent=s.hg)
            tube('puente',spline([V(-.08,-1.03,.1),V(0,-1.09,.13),V(.08,-1.03,.1)],6),.018,m=gm,k=8,parent=s.hg)
        if C.get('mustache'):
            for q in(-1,1): 
                P=spline([V(0,-1.05,-.30),V(q*.15,-1.06,-.33),V(q*.30,-.98,-.37),V(q*.42,-.88,-.30)],12); t=np.linspace(0,1,12); tube('bigote',P,.05*np.sqrt(1.02-t**3),.065*np.sqrt(1.02-t**3),bm,parent=s.hg)
        cl=mat('tela'+C['top'],C['top'],.9,bump=.35,bscale=160,sheen=.4); cd=mat('puno'+C['top'],C['top'],.95,bump=.6,bscale=220); pm=mat('jean'+C['pants'],C['pants'],.85,bump=.3,bscale=200)
        s.NT=24; KT=40; s.torso=mesh('torso',np.zeros((s.NT*KT,3)),gridf(s.NT,KT,caps=True),cl,parent=s.root)
        s.hem=mesh('bajo',np.zeros((7*KT,3)),gridf(7,KT),cd,parent=s.root)
        s.neck=mesh('cuello',np.zeros((6*16,3)),gridf(6,16),lm,parent=s.root)
        s.sl=[mesh('manga',np.zeros((22*16,3)),gridf(22,16,caps=True),cl,parent=s.root) for _ in 'LR']
        s.cf=[mesh('puno',np.zeros((6*16,3)),gridf(6,16,caps=True),cd,parent=s.root) for _ in 'LR']
        s.lg=[mesh('pierna',np.zeros((22*18,3)),gridf(22,18,caps=True),pm,parent=s.root) for _ in 'LR']
        s.pel=ball('cadera',.118,(0,0,0),pm,(1.0,.82,.72),parent=s.root)
        s.hm={k:handmesh('mano_'+k,c,t,lm,sp) for k,(c,t,sp) in HANDS.items()}
        s.hands=[]
        for i in range(2):
            o=bpy.data.objects.new('mano',s.hm['relax']); bpy.context.scene.collection.objects.link(o); o.parent=s.root; s.hands.append(o)
        s.chest=empty('pecho',s.root)
        if C['hood']:
            t=np.linspace(0,2*np.pi,41)[:-1]; n=40; k=14; v=[]
            for a in t:   # capucha caída: aro grueso, más volumen atrás
                bk=ss(-.2,1,math.cos(a)); c=V(.088*math.sin(a),.083*math.cos(a)+.004,.0+.020*bk); r1=lerp(.026,.062,bk); r2=lerp(.022,.050,bk); o=unit(V(math.sin(a),math.cos(a),0)); 
                for b in np.arange(k)/k*2*np.pi: v.append(c+o*(r1*math.cos(b)+.02*bk)+V(0,0,1)*r2*math.sin(b)+V(0,0,-.02)*bk*math.cos(b))
            f=[(i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j) for i in range(n) for j in range(k)]
            h=mesh('capucha',v,f,cl,parent=s.chest,sub=1); h.location=(0,0,.008)
            wm=mat('cordon','#f3ead8',.8)
            for q in(-1,1):
                tube('cordon',spline([V(q*.030,-.086,-.006),V(q*.036,-.118,-.035),V(q*.034,-.128,-.085),V(q*.037,-.130,-.125+.012*q)],14),.0042,m=wm,k=8,parent=s.chest); ball('punta',.0065,(q*.037,-.131,-.128+.012*q),mat('metalito','#c9c2b4',.3,metal=.9),(1,1,1.6),parent=s.chest,n=12)
            s.pocket=mesh('bolsillo',np.zeros((12*16,3)),gridf(12,16,False),cl,parent=s.root); so=s.pocket.modifiers.new('s','SOLIDIFY'); so.thickness=.007; so.offset=1
        else: s.pocket=None
        if C.get('apron'):
            s.apron=mesh('delantal',np.zeros((16*16,3)),gridf(16,16,False),mat('delantal'+C['apron'],C['apron'],.9,bump=.2,bscale=150),parent=s.root); so=s.apron.modifiers.new('s','SOLIDIFY'); so.thickness=.008; so.offset=1
        else: s.apron=None
        s.shoes=[s.shoe(C) for _ in 'LR']
    def shoe(s,C):
        g=empty('zapato',s.root); um=mat('zap'+C['shoe'],C['shoe'],.6,bump=.1,bscale=120); sm=mat('suela'+C['sole'],C['sole'],.5)
        # origen = tobillo; suelo a z=-.062
        y=np.linspace(.055,-.125,16); t=np.linspace(0,1,16); e=np.sqrt(np.clip(1-(2*t-1)**6,.04,1)); w=(.036+.014*ss(.2,.8,t))*e
        h=lerp(.066,.036,ss(.28,.85,t))*np.sqrt(np.clip(1-np.clip((t-.6)/.4,0,1)**2.6,.15,1)); tube('empeine',np.stack([0*y,y,-.052+h*.5],1),h*.62,w*.95,um,k=20,up=(0,0,1),parent=g,sub=1)
        tube('suela',np.stack([0*y,y,0*y-.050],1),.012,w*1.10,sm,k=20,up=(0,0,1),pw=.55,parent=g,sub=1)
        for i in range(3): tube('cordones',spline([V(-.022,-.035-.02*i,.006-.010*i),V(0,-.037-.02*i,.016-.0095*i),V(.022,-.035-.02*i,.006-.010*i)],8),.0035,m=mat('blanco','#ffffff',.7),k=6,parent=g)
        cyl('media',.032,.05,(0,.022,.03),mat('media','#f5f5f5',.9),parent=g); return g
    def torso_ring(s,t,a,o=0.):
        """t 0=bajo 1=cuello"""
        t=np.asarray(t,float); rx=np.interp(t,[0,.12,.45,.75,.88,.96,1],[.124,.133,.124,.122,.110,.078,.058]); ry=np.interp(t,[0,.12,.45,.75,.88,.96,1],[.100,.112,.104,.092,.082,.062,.052])
        f=s.C.get('fat',1.); rx=rx*(1+(f-1)*ss(1,.5,t)); ry=ry*(1+(f-1)*1.4*ss(1,.5,t))
        sn,cs=np.sin(a),np.cos(a); fold=.0035*np.sin(a*5+t*9)*ss(.5,.05,t)
        return np.stack([(rx+o+fold)*np.sign(sn)*abs(sn)**.9,-(ry+o+fold)*np.sign(cs)*abs(cs)**.9],-1)
    def pose(s,P):
        g=lambda k,d:P.get(k,d); s.root.location=g('pos',(0,0,0)); s.root.rotation_euler=(0,0,g('yaw',0.))
        hp=V(0,0,.455)+A(g('hip',(0,0,0))); lean,side,tw=g('lean',0.),g('side',0.),g('twist',0.); br=g('breath',0.)
        L=.385; KT=40; a=np.arange(KT)/KT*2*np.pi
        def sp(t):  # espina curva
            an=lean*t; sn=side*t; c=hp+V(math.sin(sn)*L*t*.9,-math.sin(an*.75)*L*t,math.cos(an*.75)*L*t-.03)
            M=Matrix.Rotation(tw*t,3,'Z')@Matrix.Rotation(an,3,'X')@Matrix.Rotation(sn,3,'Y'); return c,np.array(M)
        def ring(t,a,o=0.,dz=0.):
            c,M=sp(t); q=s.torso_ring(t,a,o+br*.004*math.sin(math.pi*clamp(t)))
            return c+np.c_[q,np.full(len(q),dz)]@M.T
        ts=np.linspace(0,1,s.NT); setv(s.torso,np.vstack([ring(t,a) for t in ts]))
        setv(s.hem,np.vstack([ring(0,a,o,dz) for o,dz in((-.012,.034),(.002,.034),(.006,.024),(.005,.004),(.004,-.012),(-.002,-.018),(-.02,-.014))]))
        cN,MN=sp(1.); s.chest.matrix_local=Matrix.Translation(cN)@Matrix(MN.tolist()).to_4x4()
        y,p,r=g('head',(0,0,0)); ho=A(g('headoff',(0,0,0)))
        HM=Matrix.Translation(Vector(cN+MN@V(0,-.012,.03)+ho))@(Matrix.Rotation(tw+y,4,'Z')@Matrix.Rotation(lean*.25+p,4,'X')@Matrix.Rotation(side*.3+r,4,'Y'))@Matrix.Translation((0,-.005,.178*s.C.get('hs',1.)))
        s.head.matrix_local=HM; hb=A(HM@Vector((0,.02,-.16)))
        setv(s.neck,sweepv(np.linspace(cN-V(0,0,.03),hb,6),.043,.046,16))
        if s.pocket:
            u=np.linspace(-1,1,16); vs=[]
            for t in np.linspace(.07,.40,12):
                w=lerp(.95,.62,ss(.15,.40,t)); vs.append(ring(t,u*w*.82,.0045+.011*ss(.16,.38,t)*np.clip(1-u*u,0,1)**.5))
            setv(s.pocket,np.vstack(vs))
        if getattr(s,'tel',None):
            s.tel.location=ring(.405,np.array([-.20]),.0065)[0]; s.tel.rotation_euler=(lean*.4+.05,.13,-.10)
        if s.apron:
            u=np.linspace(-1,1,16); vs=[]
            for t in np.linspace(-.42,.78,16): vs.append(ring(max(t,0),u*lerp(1.35,.62,ss(.35,.6,t)),.008,dz=min(t,0)*L))
            setv(s.apron,np.vstack(vs))
        for i,q in enumerate((1,-1)):
            H=g('hL' if q>0 else 'hR',None) or {}; S0=cN+MN@V(q*.098,0,-.062+ .03*H.get('shrug',0.)); W=A(H.get('w',(q*.20,-.01,hp[2]+.0)),float); arm=s.C.get('arm',1.)
            E,W=ik(S0,W,.150*arm,.150*arm,H.get('pole',(q*.6,.7,-.3))); Q=limb(S0-MN@V(q*.03,0,-.012),E,W); t=np.linspace(0,1,22)
            rr=np.interp(t,[0,.08,.25,.5,.8,1],[.030,.047,.046,.041,.037,.036])*s.C.get('armfat',1.); rr=rr*(1+.05*np.sin(t*40)*ss(.25,.5,t)*ss(1,.8,t)); fd=unit(W-E)
            setv(s.sl[i],sweepv(Q,rr,rr,16)); setv(s.cf[i],sweepv(A([W-fd*.012,W-fd*.008,W,W+fd*.012,W+fd*.019,W+fd*.017]),A([.030,.036,.037,.035,.031,.018]),A([.030,.036,.037,.035,.031,.018]),16))
            fdir=unit(H['f']) if 'f' in H else fd; pn=A(H.get('p',(-q,0,0)),float); pn=unit(pn-fdir*np.dot(pn,fdir)); xa=np.cross(fdir,pn)
            # pulgar hacia +X local; mano izquierda reflejada
            th=xa*1.; M=Matrix(np.c_[th*(1 if q<0 else -1),fdir,pn].tolist()).to_4x4(); M.translation=Vector(W+fdir*.030); s.hands[i].matrix_local=M; 
            me=s.hm[H.get('g','relax')]
            if s.hands[i].data!=me: s.hands[i].data=me
            F=g('fL' if q>0 else 'fR',None) or {}; K=A(F.get('w',(q*.068,.0,.062)),float); SH=hp+V(q*.062,0,-.03); KN,K=ik(SH,K,.19,.19,F.get('pole',(q*.15,-1,0)))
            Q=limb(SH+V(0,0,.03),KN,K+V(0,.018,-.012)); rr=np.interp(t,[0,.15,.5,.85,1],[.066,.072,.058,.052,.054]); rr=rr*(1+.045*np.sin(t*55)*ss(.72,.95,t)); setv(s.lg[i],sweepv(Q,rr,rr,18))
            s.shoes[i].location=K; s.shoes[i].rotation_euler=(F.get('pitch',0.),0,F.get('yaw',q*.12))
        s.pel.location=hp+V(0,0,-.015)
        E=dict(g('face',{})); s.face.set(E); [e.set(E) for e in s.eyes]
        up,inn,ang=E.get('brow',0.),E.get('browin',0.),E.get('browang',0.)
        for i,q in enumerate((1,-1)):
            t=np.linspace(0,1,16); x=lerp(.13,.60,t); z=.385+.10*up+.045*np.sin(t*np.pi*.9+.15)+(ang*-.10+inn*.10)*(1-t)**1.2+ang*.05*t + (E.get('browL',0) if q>0 else E.get('browR',0))*.1
            d=np.stack([q*x,-np.sqrt(np.clip(1-x*x-z*z,.05,1)),z],1); p=headshape(d)+d*.022; w=s.C.get('browth',1.)*.046*np.sqrt(np.clip(1-(1.9*t-.85)**2*.8,.05,1)); setv(s.brows[i],sweepv(p,w*.45,w,10,up=unit(d[8])))
