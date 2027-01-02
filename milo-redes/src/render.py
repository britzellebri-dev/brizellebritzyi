"""python render.py OUT W H SPP [plano[:t,t,...] ...]   sin planos = todo; omite fotogramas ya hechos"""
import sys,os,time; from planos import *
out,w,h,spp=sys.argv[1],*map(int,sys.argv[2:5]); sel=sys.argv[5:] or [str(i+1) for i in range(len(PLANOS))]; os.makedirs(out,exist_ok=True)
for q in sel:
    n,_,ts=q.partition(':'); n=int(n); reset(); p=PLANOS[n-1](); N=round(p.dur*FPS); fr=[round(float(x)*FPS) for x in ts.split(',')] if ts else range(0,N,int(os.environ.get('PASO',1)))
    fr=[f for f in fr if ts or not os.path.exists(f'{out}/p{n:02d}_{f:04d}.jpg')]
    if not fr: continue
    t0=time.time(); setup(w,h,spp); p.montar(); tb=time.time()-t0; s=bpy.context.scene; t1=time.time()
    for f in fr:
        p.actuar(f/FPS); fn=f'{out}/p{n:02d}_{f:04d}.jpg'; s.render.filepath=out+'/_tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(out+'/_tmp.jpg',fn)
    print(f'## plano {n} montaje {tb:.1f}s  {(time.time()-t1)/len(fr):.2f}s/fotograma x{len(fr)}',flush=True)
