import sys
from comp import *
def ease(t): t=min(max(t,0),1); return t*t*(3-2*t)
full=obj('full',w=B*1.09); closed=obj('lidc',scale=B/1440)
d=int(.03*B)
S['closed']=[(closed,-int(.01*B),0)]; S['full']=[(full,d,0)]
g=.298; t0=1.19; ev=lambda n:t0+n*g
SEQ=[(ev(0),'bun0'),(ev(1),'bun'),(ev(2),'onion'),(ev(3),'patty'),(ev(4),'bacon1'),(ev(5),'bacon2'),(ev(6),'open'),(ev(7),'closed'),(ev(8),'full')]
P1,P2,PM=ev(8.5),ev(9),ev(10)
def resz(o,s): return o if s==1 else cv2.resize(o,None,fx=s,fy=s,interpolation=cv2.INTER_LINEAR)
def pop(t,te): k=int(round((t-te)*FPS)); return {0:1.045,1:1.02}.get(k,1)
cache={}
def frame(t):
    st=None
    for te,k in SEQ:
        if t>=te-1e-3: st=(te,k)
    if st is None: return BG
    sl=ease((t-ev(8))/.28)*.145
    key=(st[1],pop(t,st[0]),round(sl,4),t>=P1-1e-3,t>=P2-1e-3,t>=PM-1e-3,pop(t,P1),pop(t,P2),pop(t,PM))
    if key in cache: return cache[key]
    cv=BG.copy()
    if key[5]: put(cv,resz(MOJ,key[8]),CW*.255,base-int(70*SS))
    for i,(o,dx,dy) in enumerate(S[st[1]]): put(cv,resz(o,key[1]),CW*(.5+sl)+dx,base+dy,sh=i==0)
    if key[4]: put(cv,resz(PAP,key[7]),CW*.255,base+int(75*SS))
    elif key[3]: put(cv,resz(PAP1,key[6]),CW*.255+int(60*SS),base+int(75*SS))
    cache.clear(); cache[key]=cv; return cv
# icono IG
def icon(sz,mix,ang):
    k=4;n=sz*k; m=Image.new('L',(n,n));dr=ImageDraw.Draw(m); lw=int(n*.095)
    dr.rounded_rectangle([n*.04,n*.04,n*.96,n*.96],n*.27,outline=255,width=lw)
    dr.ellipse([n*.27,n*.27,n*.73,n*.73],outline=255,width=lw); dr.ellipse([n*.70,n*.19,n*.81,n*.30],fill=255)
    a=np.asarray(m.resize((sz,sz),Image.LANCZOS)).astype('f4')/255
    y,x=np.mgrid[0:sz,0:sz]/sz; u=np.clip(((x-.5)*np.cos(ang)+(.5-y)*np.sin(ang))/1.2+.5,0,1)
    cs=np.array([[88,175,254],[60,80,250],[108,42,221],[190,50,130]],'f4')/255
    c=np.stack([np.interp(u,[0,.33,.66,1],cs[:,i]) for i in range(3)],-1); return c*mix+(1-mix),a
def text(s,px):
    fo=ImageFont.truetype(F,px); bb=fo.getbbox(s); m=Image.new('L',(bb[2]+4,bb[3]+6)); ImageDraw.Draw(m).text((2,0),s,255,font=fo); return np.asarray(m).astype('f4')/255
def over(im,c,a,x,y,op=1.):
    h,w=a.shape; a=a[...,None]*op; im[y:y+h,x:x+w]=im[y:y+h,x:x+w]*(1-a)+c*a
HANDLE='@survivalbistrobarpr'; TS=text(HANDLE,27); TB=text(HANDLE,44)
def mixf(t,a,b,c,d_): return ease((t-a)/(b-a))*(1-ease((t-c)/(d_-c)))
def gfx(im,t,END=6.17):
    if t<END:
        cx=1080-60-TS.shape[1]//2
        if t>.15:
            s=int(54*(.6+.4*ease((t-.15)/.15))); c,a=icon(s,mixf(t,2.1,2.5,4.1,4.5),2.4+t); over(im,c,a,cx-s//2,300-s//2)
            over(im,1.,TS,cx-TS.shape[1]//2,338,ease((t-.35)/.2))
    else:
        u=t-END; im*=(1-.70*ease(u/.08)); s=int(150*(1+.18*(1-ease(u/.25)))); s+=s%2
        c,a=icon(s,mixf(t,6.6,7.1,8.5,9.0),2.4+t); over(im,c,a,540-s//2,870-s//2)
        o=ease((u-.12)/.15); over(im,1.,TB,540-TB.shape[1]//2,980,o)
    return im
def full_frame(t,txt):
    cv=frame(t); z=1+.045*ease((t-PM)/(6.1-PM)); 
    if not txt and t>6.1: z+=.02*(t-6.1)/4.1
    w,h=CW/z,CH/z; cx,cy=CW*.5,CH*.62; x=min(max(cx-w/2,0),CW-w); y=min(max(cy-h*.62,0),CH-h)
    M=np.float32([[W/w,0,-x*W/w],[0,H/h,-y*H/h]]); im=cv2.warpAffine(cv,M,(W,H),flags=cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)
    return gfx(im,t) if txt else im
if __name__=='__main__':
    if sys.argv[1]=='test':
        ts=[1,2.5,3.1,3.4,3.6,3.9,6,7.5]
        q=[cv2.resize(full_frame(t,True),(270,480),interpolation=3) for t in ts]
        cv2.imwrite('t.jpg',(np.hstack(q).clip(0,1)*255).astype('u1'))
        cv2.imwrite('t6.jpg',(full_frame(6,True).clip(0,1)*255).astype('u1'))
        cv2.imwrite('t33.jpg',(full_frame(3.4,True).clip(0,1)*255).astype('u1'))
    else:
        txt=sys.argv[1]=='txt'
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 15 -preset fast -threads 1 -pix_fmt yuv420p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 v_{sys.argv[1]}_{sys.argv[2]}.mp4'.split(),stdin=subprocess.PIPE)
        dz=np.random.default_rng(3).random((H,W,3)).astype('f4')
        for i in range(*map(int,sys.argv[2:4])): p.stdin.write((full_frame(i/FPS,txt).clip(0,1)*255+dz*.98).clip(0,255).astype('u1').tobytes())
        p.stdin.close(); p.wait()
