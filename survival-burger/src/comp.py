import cv2,numpy as np,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30
SS=1.25; CW,CH=int(W*SS),int(H*SS)
F='/home/user/brizellebritzyi/agua-animacion/fonts/Poppins-SemiBold.ttf'
O={}
def obj(k,scale=None,w=None,sy=1.,flip=False):
    o=cv2.imread(f'obj/{k}.png',-1).astype('f4')
    if k=='moj':
        h,ww=o.shape[:2]; yy,xx=np.mgrid[0:h,0:ww]; o[...,3][(yy>h*.80)&(xx>ww*.945-(yy-h*.8)*.10)]=0
    if flip:o=o[:,::-1]
    s=w/o.shape[1] if w else scale
    o[...,:3]*=o[...,3:]/255
    return cv2.resize(o,(int(o.shape[1]*s),int(o.shape[0]*s*sy)),interpolation=cv2.INTER_AREA)
# --- escena fija ---
def scene():
    t=cv2.imread('st/t30.png').astype('f4')/255; h,w=t.shape[:2]; k=w/640
    hz=int(CH*.575); th=CH-hz
    # mesa real del restaurante
    src=np.float32([[97,666],[546,666],[628,940],[18,940]])*k
    dst=np.float32([[-.06*CW,0],[1.06*CW,0],[1.42*CW,th],[-.42*CW,th]])
    M=cv2.getPerspectiveTransform(src,dst)
    T=cv2.warpPerspective(t,M,(CW,th),flags=cv2.INTER_AREA)
    yy,xx=np.mgrid[0:th,0:CW]
    L=np.exp(-(((xx/CW-.50)/.55)**2+((yy/th-.30)/.55)**2))
    T=(T**1.25)*np.array([.92,1.0,1.12])*(.18+1.15*L)[...,None]
    # pared de listones real, oscura y desenfocada
    p=t[int(150*k):int(560*k),int(115*k):int(440*k)]
    p=cv2.resize(p,(CW,hz+40),interpolation=cv2.INTER_AREA); p=cv2.GaussianBlur(p,(0,0),7)
    yy,xx=np.mgrid[0:hz+40,0:CW]; g=np.exp(-(((xx/CW-.52)/.55)**2+((yy/hz-.95)/.62)**2))
    p=(p**1.8)*np.array([.75,.9,1.0])*(.05+.34*g)[...,None]
    out=np.zeros((CH,CW,3)); out[:hz+40]=p; out[hz:]=T
    yy=np.mgrid[0:CH,0:CW][0]
    s=cv2.GaussianBlur(out,(0,0),7); kk=np.clip(1-np.abs(yy-hz)/70,0,1)[...,None]; out=out*(1-kk)+s*kk
    n=np.random.default_rng(1).normal(0,.004,out.shape); return (out+n).astype('f4').clip(0,1)
BG=scene()
def put(cv,o,x,y,a=1.,sh=True,lit=1.,rot=0):
    """x=centro, y=base, en px del lienzo"""
    h,w=o.shape[:2]
    X,Y=int(x-w/2),int(y-h)
    if sh:
        A=np.zeros((CH+200,CW+800),'f4'); al=(o[...,3]/255).copy(); al[:int(h*.45)]=0
        A[Y+100:Y+100+h,X+400:X+400+w]=al
        def sh_(dx,dy,b): return cv2.GaussianBlur(np.roll(A,(dy,dx),(0,1)),(0,0),b)[100:100+CH,400:400+CW]
        cv*=(1-np.clip(sh_(3,12,6)*.75,0,1))[...,None]
        cv*=(1-np.clip(sh_(40,24,24)*.62,0,1))[...,None]
    x0,y0,x1,y1=max(X,0),max(Y,0),min(X+w,CW),min(Y+h,CH)
    p=o[y0-Y:y1-Y,x0-X:x1-X]; al=p[...,3:]/255
    ramp=np.linspace(1.04,.80,h)[y0-Y:y1-Y,None,None]**1
    c=(p[...,:3]/255)*lit*ramp
    cv[y0:y1,x0:x1]=cv[y0:y1,x0:x1]*(1-al)+c*al
B=int(560*SS)  # ancho del pan
base=int(CH*.715)
S={}
S['bun0']=[(obj('bun0',w=B*1.02,sy=.78),0,0)]
S['bun']=[(obj('bun',w=B*1.02,sy=.70),0,0)]
S['onion']=[(obj('onion',w=B*1.02,sy=.92),0,0)]
S['patty']=S['onion']+[(obj('patty',w=B*.93,sy=.95),-4,-int(B*.21))]
S['bacon1']=[(obj('bacon1',scale=B/1720),int(.035*B),0)]
S['bacon2']=[(obj('bacon2',scale=B/1690),int(.02*B),0)]
S['open']=[(obj('open',scale=B/1400),-int(.02*B),0)]
f=obj('full',w=B*1.09); S['full']=[(f,int(.03*B),0)]
PAP=obj('papas',w=int(500*SS)); PAP1=obj('papas1',w=int(500*SS*1395/1988)); MOJ=obj('moj',scale=780*SS/2538)
if __name__=='__main__':
    T=[]
    for k in S:
        cv=BG.copy()
        for i,(o,dx,dy) in enumerate(S[k]): put(cv,o,CW*.5+dx,base+dy,sh=i==0)
        T.append(cv2.resize(cv,(400,711),interpolation=3))
    cv=BG.copy(); put(cv,MOJ,CW*.24,base-int(70*SS)); 
    o,dx,_=S['full'][0]; put(cv,o,CW*.645,base); put(cv,PAP,CW*.24,base+int(75*SS))
    T.append(cv2.resize(cv,(400,711),interpolation=3)); cv2.imwrite('final.jpg',cv2.resize(cv,(W,H),interpolation=3)*255)
    T.append(cv2.resize(BG,(400,711),interpolation=3))
    cv2.imwrite('comp.jpg',np.vstack([np.hstack(T[:5]),np.hstack(T[5:10])])*255)
