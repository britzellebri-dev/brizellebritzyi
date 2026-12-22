import cv2,numpy as np
from scipy import ndimage as nd
def poly(sh,p):
    m=np.zeros(sh[:2],'u1');cv2.fillPoly(m,[np.array(p,'i4')],255);return cv2.GaussianBlur(m,(0,0),2)/255.
def save(k,im,m,base=None,g=1.0):
    m=np.clip((m-.12)/.76,0,1)
    l,n=nd.label(m>.3); sz=nd.sum(np.ones_like(l),l,range(1,n+1)); keep=nd.binary_dilation(l==1+np.argmax(sz),iterations=6); m=m*keep
    # descontaminar borde: extender color interior
    core=(m>.97); core=nd.binary_erosion(core,iterations=3)
    idx=nd.distance_transform_edt(~core,return_distances=False,return_indices=True)
    near=im[idx[0],idx[1]]; near=cv2.blur(near,(5,5)); w=np.clip((1-m)*1.6,0,1)[...,None]
    im=im*(1-w)+near*w
    ys,xs=np.where(m>.3); a,b,c,d=max(ys.min()-6,0),ys.max()+7,max(xs.min()-6,0),xs.max()+7
    out=np.dstack([im[a:b,c:d]*g,m[a:b,c:d]*255]).clip(0,255).astype('u1'); cv2.imwrite(f'obj/{k}.png',out); print(k,out.shape)
import os;os.makedirs('obj',exist_ok=True)
R=lambda k:(cv2.imread(f'st/{k}.png').astype('f4'),cv2.imread(f'mk/{k}.png',0)/255.)
for k in ['bun0','bun','onion','patty','open','donec','moj','f4.4']:
    im,m=R(k)
    if k=='f4.4':
        save('full',im,m); 
        continue
    save(k,im,m)
im,m=R('bacon1')
m=m*poly(im.shape,[(140,1440),(150,1395),(230,1360),(290,1400),(360,1445),(430,1415),(520,1400),(560,1480),(640,1530),(700,1540),(820,1495),(930,1560),(1080,1525),(1200,1560),(1310,1620),(1400,1535),(1640,1560),(1760,1640),(1830,1730),(1930,1725),(1990,1880),(1880,1890),(1830,1900),(1830,2100),(1900,2250),(1910,2500),(1600,2750),(1300,2880),(900,2915),(700,2880),(350,2700),(210,2480),(230,2320),(165,2230),(180,2200),(330,2215),(340,2180),(250,2060),(290,1950),(310,1880),(290,1840),(310,1700),(330,1620),(250,1560),(240,1470)])
save('bacon1',im,m)
im,m=R('bacon2')
m=m*poly(im.shape,[(0,2005),(60,2005),(130,2040),(230,2040),(290,2080),(345,2050),(360,2000),(410,1955),(560,1950),(700,1915),(880,1940),(1000,1915),(1080,1935),(1140,1985),(1230,1945),(1260,2060),(1310,2180),(1420,2210),(1530,2300),(1620,2375),(1710,2385),(1765,2540),(1700,2540),(1600,2490),(1580,2700),(1660,2800),(1690,3000),(1600,3180),(1300,3380),(900,3500),(650,3500),(200,3330),(50,3150),(0,3000),(0,2720),(140,2710),(60,2600),(90,2480),(90,2320),(170,2240),(110,2200),(130,2180),(80,2140),(60,2060),(0,2050)])
save('bacon2',im,m)
# papas
im=cv2.imread('st/w88.png').astype('f4'); H=im.shape
P=[(430,3330),(560,3170),(700,3110),(640,3060),(530,3010),(620,2930),(770,2925),(880,3010),(1000,2995),(1060,2975),(1290,3030),(1330,3010),(1400,3050),(1460,3180),(1470,3350),(1590,3340),(1700,3370),(1840,3450),(1830,3540),(1900,3500),(2080,3450),(2240,3460),(2250,3520),(2330,3520),(2420,3620),(2430,3850),(2300,4080),(2000,4380),(1700,4530),(1500,4510),(1330,4350),(1150,4330),(1040,4230),(1050,4170),(900,4200),(750,4150),(650,3990),(740,3920),(740,3880),(600,3820),(520,3700),(560,3590),(700,3540),(700,3480),(660,3400),(500,3400)]
b=P2=np.zeros(H[:2],'u1');cv2.fillPoly(b,[np.array(P)],1)
y0,y1,x0,x1=2850,4600,350,2500; c=im[y0:y1,x0:x1]; bb=b[y0:y1,x0:x1]
hsv=cv2.cvtColor(c.astype('u1'),cv2.COLOR_BGR2HSV); sat=cv2.GaussianBlur(hsv[...,1],(0,0),4); warm=(c[...,2]-c[...,0])
gc=np.where(bb==0,0,np.where((warm>45),3,2)).astype('u1')
s=cv2.resize(c.astype('u1'),None,fx=.5,fy=.5,interpolation=3); g=cv2.resize(gc,(s.shape[1],s.shape[0]),interpolation=0)
cv2.grabCut(s,g,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK)
mm=((g==1)|(g==3)); mm=nd.binary_fill_holes(nd.binary_closing(nd.binary_opening(mm,iterations=2),iterations=5)); 
m=cv2.GaussianBlur(cv2.resize(mm.astype('f4'),(c.shape[1],c.shape[0])),(0,0),2.5)
save('papas',c,m)
sel=np.zeros(c.shape[:2],'u1');cv2.fillPoly(sel,[np.array([(1040,4170),(1300,3950),(1480,3830),(1690,3700),(1770,3660),(1830,3790),(2050,3640),(2230,3500),(2450,3560),(2460,3900),(2000,4500),(1400,4530),(1000,4350)])-[x0,y0]],1)
save('papas1',c,m*cv2.GaussianBlur(sel.astype('f4'),(0,0),2))
# hoja de control
T=[]
for k in ['bun0','bun','onion','patty','bacon1','bacon2','open','full','papas1','papas','moj','donec']:
    o=cv2.imread(f'obj/{k}.png',-1).astype('f4');s=min(400/o.shape[0],320/o.shape[1]);o=cv2.resize(o,None,fx=s,fy=s,interpolation=3);a=o[...,3:]/255
    q=np.full((400,320,3),(45,30,15),'f4');h,w=o.shape[:2];q[:h,:w]=q[:h,:w]*(1-a)+o[...,:3]*a;T.append(q)
cv2.imwrite('obj/sheet.jpg',np.vstack([np.hstack(T[:6]),np.hstack(T[6:])]))
