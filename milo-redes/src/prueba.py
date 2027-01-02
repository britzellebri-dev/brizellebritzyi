import sys,time; from personaje import *
S='/tmp/claude-0/s/901181871413/scratchpad/'
setup_=(440,600,12)
reset(); setup(*setup_); world('#9fc4e8','#f5e6d0',.7)
c=Char(); mesh('piso',[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[(0,1,2,3)],mat('p','#c9b79c',.8))
area((-1.5,-2,2.4),(0,0,1),45,1.2,'#ffe6c8'); area((2,1.2,2),(0,0,1),50,.8,'#bcd8ff'); k=camera(70)
import bpy
def shot(n,P,loc,to): c.pose(P); cam(k,loc,to); bpy.context.scene.render.filepath=S+n+'.jpg'; t=time.time(); bpy.ops.render.render(write_still=True); print('##',n,time.time()-t,flush=True)
ph=dict(w=(.10,-.24,.72),f=(-.2,-.3,1),p=(0,1,.3),g='hold')
shot('t1',dict(face=dict(smile=.5)),(.5,-3.0,1.2),(0,0,.66))
shot('t2',dict(face=dict(smile=.7,open=.35)),(0,-1.6,1.1),(0,0,1.06))
shot('t3',dict(head=(.5,0,.05),face=dict(open=.7,pucker=.3,wide_eye=1,brow=1),hL=dict(w=(.2,-.2,.95),f=(0,-.2,1),p=(0,-1,0),g='open'),hR=dict(w=(-.2,-.2,.95),f=(0,-.2,1),p=(0,-1,0),g='open')),(.3,-2.0,1.15),(0,0,.98))
