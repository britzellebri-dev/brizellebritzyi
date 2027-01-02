"""Utilidades: mallas, materiales y escena (Blender bpy, sin interfaz)."""
import bpy, numpy as np, math
from mathutils import Matrix, Vector
A=np.array
def V(*a): return np.array(a,float)
def unit(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-9)
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def lerp(a,b,t): return a+(b-a)*t
def ss(a,b,x):
    t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def ease(t,a,b): return float(ss(a,b,t))
def back(t,a,b,s=1.7):
    x=clamp((t-a)/(b-a))-1; return x*x*((s+1)*x+s)+1
def rgb(h,a=1.):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(a,)
SSS=False   # dispersión en piel y brillo de tela: más lento, diferencia mínima
_m={}
def mat(name,color='#ffffff',rough=.6,metal=0.,emit=0.,sss=0.,coat=0.,bump=0.,bscale=60.,var=0.,tex=None,alpha=1.,sheen=0.,trans=0.):
    key=(name,color,rough,emit,tex)
    if key in _m: return _m[key]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes.get('Principled BSDF')
    if b is None:
        nt.nodes.clear(); b=nt.nodes.new('ShaderNodeBsdfPrincipled'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0],o.inputs[0])
    I=b.inputs; c=rgb(color); I['Base Color'].default_value=c; I['Roughness'].default_value=rough; I['Metallic'].default_value=metal
    if emit: I['Emission Color'].default_value=c; I['Emission Strength'].default_value=emit
    if sss and SSS: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(1,.35,.2); I['Subsurface Scale'].default_value=.02
    if coat: I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.1
    if sheen and SSS: I['Sheen Weight'].default_value=sheen
    if trans: I['Transmission Weight'].default_value=trans
    if alpha<1: I['Alpha'].default_value=alpha
    if tex:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=tex if not isinstance(tex,str) else bpy.data.images.load(tex); nt.links.new(t.outputs[0],I['Base Color'])
        if emit: nt.links.new(t.outputs[0],I['Emission Color'])
    if bump or var:
        tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=bscale; n.inputs['Detail'].default_value=0
        nt.links.new(tc.outputs['Object'],n.inputs['Vector'])
        if bump:
            bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.01
            nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],I['Normal'])
        if var and not tex:
            r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7
            r.color_ramp.elements[0].color=tuple(x*(1-var) for x in c[:3])+(1,); r.color_ramp.elements[1].color=tuple(min(1,x*(1+var)) for x in c[:3])+(1,)
            nt.links.new(n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],I['Base Color'])
    _m[key]=m; return m
def img(name,arr):
    """arr HxWx3 en sRGB 0..1, fila 0 arriba"""
    h,w=arr.shape[:2]; im=bpy.data.images.new(name,w,h); px=np.ones((h,w,4),np.float32); px[...,:3]=arr[::-1,:,:3]
    im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im
def mesh(name,v,f,m=None,smooth=True,uv=None,sub=0,parent=None,mats=None,fm=None):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(),[],[list(map(int,x)) for x in f]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv is not None:
        u=me.uv_layers.new(name='UV'); li=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',li); u.data.foreach_set('uv',np.asarray(uv)[li].ravel())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    for x in (mats or ([m] if m else [])): me.materials.append(x)
    if fm is not None: me.polygons.foreach_set('material_index',fm)
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=sub; s.render_levels=sub
    if parent: o.parent=parent
    return o
def setv(o,v): o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); o.data.update()
def empty(name='e',parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(o); o.location=loc; o.parent=parent; return o
def gridf(n,k,close=True,caps=False):
    f=[]
    for i in range(n-1):
        for j in range(k if close else k-1):
            j2=(j+1)%k; f.append((i*k+j,i*k+j2,(i+1)*k+j2,(i+1)*k+j))
    if caps: f.append(tuple(range(k-1,-1,-1))); f.append(tuple((n-1)*k+j for j in range(k)))
    return f
def frames(P,up=(0,-1,0)):
    P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
    N=np.zeros_like(P); u=np.asarray(up,float)
    for i,t in enumerate(T):
        n=u-t*np.dot(u,t); n/=np.linalg.norm(n)+1e-9; N[i]=n; u=n
    return T,N,np.cross(T,N)
def sweepv(P,ra,rb,k=16,up=(0,-1,0),pw=1.):
    """tubo: ra = radio en la dirección 'up', rb = radio lateral"""
    P=np.asarray(P,float); T,N,B=frames(P,up); n=len(P); a=np.arange(k)/k*2*np.pi
    c,s=np.cos(a),np.sin(a); c=np.sign(c)*abs(c)**pw; s=np.sign(s)*abs(s)**pw
    ra=np.broadcast_to(ra,(n,)); rb=np.broadcast_to(rb,(n,))
    return (P[:,None]+N[:,None]*(ra[:,None]*c)[...,None]+B[:,None]*(rb[:,None]*s)[...,None]).reshape(-1,3)
def tube(name,P,ra,rb=None,m=None,k=12,up=(0,-1,0),pw=1.,parent=None,sub=0):
    rb=ra if rb is None else rb
    return mesh(name,sweepv(P,ra,rb,k,up,pw),gridf(len(P),k,caps=True),m,sub=sub,parent=parent)
def spline(C,n=16):
    """Catmull-Rom"""
    C=np.asarray(C,float); C=np.vstack([2*C[0]-C[1],C,2*C[-1]-C[-2]]); m=len(C)-3; out=[]
    for x in np.linspace(0,m,n):
        i=min(int(x),m-1); t=x-i; a,b,c,d=C[i:i+4]
        out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return A(out)
def box(name,size,loc=(0,0,0),m=None,bev=.02,rot=(0,0,0),parent=None,seg=3):
    x,y,z=[s/2 for s in size]; v=[(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh(name,v,f,m,smooth=bev>0,parent=parent); o.location=loc; o.rotation_euler=rot
    if bev>0:
        b=o.modifiers.new('b','BEVEL'); b.width=min(bev,min(size)*.49); b.segments=seg; b.harden_normals=False
    return o
def ball(name,r,loc=(0,0,0),m=None,scale=(1,1,1),parent=None,n=32,rot=(0,0,0)):
    th=np.linspace(1e-3,np.pi-1e-3,n//2+1); P=np.stack([0*th,0*th,np.cos(th)*r],1); k=n
    a=np.arange(k)/k*2*np.pi
    v=np.stack([np.outer(np.sin(th),np.cos(a))*r,np.outer(np.sin(th),np.sin(a))*r,np.repeat(np.cos(th)[:,None]*r,k,1)],-1).reshape(-1,3)
    o=mesh(name,v*A(scale),[x[::-1] for x in gridf(len(th),k,caps=True)],m,parent=parent); o.location=loc; o.rotation_euler=rot; return o
def cyl(name,r,h,loc=(0,0,0),m=None,r2=None,k=32,rot=(0,0,0),parent=None,bev=.0):
    r2=r if r2 is None else r2; b=min(bev,h*.3) if bev else 0
    zs=[-h/2,-h/2+b,h/2-b,h/2] if b else [-h/2,h/2]; rs=[r-b,r,r2,r2-b] if b else [r,r2]
    a=np.arange(k)/k*2*np.pi; v=[(q*math.cos(t),q*math.sin(t),z) for z,q in zip(zs,rs) for t in a]
    o=mesh(name,v,gridf(len(zs),k,caps=True),m,parent=parent); o.location=loc; o.rotation_euler=rot
    e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=.9; return o
_fonts={}
def text(s,size=.2,loc=(0,0,0),rot=(math.pi/2,0,0),m=None,ext=.01,bev=.003,font=None,parent=None,align='CENTER'):
    import os
    font=font or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','fonts','Poppins-SemiBold.ttf')
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=ext; c.bevel_depth=bev; c.align_x=align; c.align_y='CENTER'
    if font not in _fonts: _fonts[font]=bpy.data.fonts.load(font)
    c.font=_fonts[font]; o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    if m: c.materials.append(m)
    o.parent=parent; return o
def area(loc,to,power,size=1.,color='#ffffff',sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.size=size; l.color=rgb(color)[:3]
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); bpy.context.scene.collection.objects.link(o); o.location=loc; aim(o,to); return o
def sun(rot,power,color='#fff0d8',ang=.03):
    l=bpy.data.lights.new('s','SUN'); l.energy=power; l.angle=ang; l.color=rgb(color)[:3]
    o=bpy.data.objects.new('s',l); bpy.context.scene.collection.objects.link(o); o.rotation_euler=rot; return o
def aim(o,to,roll=0.):
    d=Vector(to)-Vector(o.location); q=d.to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix().to_4x4()@Matrix.Rotation(roll,4,'Z')).to_euler()
def world(top,hor,strength=1.,bot=None):
    """cielo degradado"""
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); N=nt.nodes.new
    tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); r=N('ShaderNodeValToRGB'); bg=N('ShaderNodeBackground'); o=N('ShaderNodeOutputWorld')
    mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=-1
    nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],bg.inputs[0]); nt.links.new(bg.outputs[0],o.inputs[0])
    e=r.color_ramp.elements; e[0].position=.48; e[0].color=rgb(bot or hor); e[1].position=.60; e[1].color=rgb(top); x=e.new(.505); x.color=rgb(hor); bg.inputs[1].default_value=strength
def camera(lens=45,fstop=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; o=bpy.data.objects.new('c',c); s=bpy.context.scene; s.collection.objects.link(o); s.camera=o
    c.clip_start=.01; c.clip_end=500
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop
    return o
def cam(o,loc,to,focus=None,lens=None,roll=0.):
    o.location=loc; aim(o,to,roll)
    o.data.dof.focus_distance=float(np.linalg.norm(A(loc)-A(focus if focus is not None else to)))
    if lens: o.data.lens=lens
def reset():
    global _m,_fonts
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); _fonts.clear()
def setup(w=720,h=1280,spp=4,bounces=2):
    s=bpy.context.scene; r=s.render; r.engine='CYCLES'; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.use_persistent_data=True
    c=s.cycles; c.device='CPU'; c.samples=spp; c.max_bounces=bounces; c.diffuse_bounces=1; c.glossy_bounces=1; c.use_light_tree=False; c.transmission_bounces=2; c.transparent_max_bounces=6
    c.use_adaptive_sampling=True; c.adaptive_threshold=.05; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_quality='FAST'; c.sample_clamp_indirect=3; c.sample_clamp_direct=8; c.caustics_reflective=False; c.caustics_refractive=False
    s.view_settings.view_transform='AgX'
    for l in ('AgX - Medium High Contrast','Medium High Contrast'):
        try: s.view_settings.look=l; break
        except Exception: pass
    r.image_settings.file_format='JPEG'; r.image_settings.quality=96
