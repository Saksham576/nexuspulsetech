import bpy, math, os, random, sys, time
from mathutils import Vector, Matrix, Euler
import numpy as np
F='fonts/'; T='tex/'
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
class _P:
    def __getattr__(s,k): return getattr(bpy.context.scene,k)
    def __setattr__(s,k,v): setattr(bpy.context.scene,k,v)
S=_P()
def reset(w,h,samples=20,look='AgX - Punchy',exp=0,world='#ffffff',wstr=.5):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    r=S.render
    r.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=samples; c.use_denoising=True; c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'
    c.use_adaptive_sampling=True; c.adaptive_threshold=.1; c.adaptive_min_samples=5
    c.max_bounces=6; c.transmission_bounces=6; c.diffuse_bounces=2; c.glossy_bounces=3; c.transparent_max_bounces=10
    c.caustics_reflective=False; c.sample_clamp_indirect=4
    r.use_persistent_data=True; r.resolution_x=w; r.resolution_y=h; r.fps=24
    r.image_settings.file_format='JPEG'; r.image_settings.quality=95
    S.view_settings.view_transform='AgX' if look else 'Standard'
    try: S.view_settings.look=look or 'None'
    except Exception as e: print(e)
    S.view_settings.exposure=exp
    W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True
    bg=W.node_tree.nodes.get('Background') or W.node_tree.nodes.new('ShaderNodeBackground')
    out=next((n for n in W.node_tree.nodes if n.type=='OUTPUT_WORLD'),None) or W.node_tree.nodes.new('ShaderNodeOutputWorld')
    W.node_tree.links.new(bg.outputs[0],out.inputs[0])
    bg.inputs[0].default_value=lin(world); bg.inputs[1].default_value=wstr
    return S
def mat(col='#ffffff',rough=.4,metal=0,trans=0,ior=1.45,coat=0,sss=0,sssr=.1,em=0,img=None,film=0,bump=0,bscale=20,absorb=None,alpha=False):
    m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree
    b=nt.nodes['Principled BSDF']; i=b.inputs
    i['Base Color'].default_value=lin(col); i['Roughness'].default_value=rough; i['Metallic'].default_value=metal
    i['Transmission Weight'].default_value=trans; i['IOR'].default_value=ior; i['Coat Weight'].default_value=coat
    i['Coat Roughness'].default_value=.05
    if sss: i['Subsurface Weight'].default_value=sss; i['Subsurface Scale'].default_value=sssr
    if em: i['Emission Color'].default_value=lin(col); i['Emission Strength'].default_value=em
    if film: i['Thin Film Thickness'].default_value=film; i['Thin Film IOR'].default_value=1.33
    if img:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img,check_existing=True)
        nt.links.new(t.outputs[0],i['Base Color'])
        if alpha: nt.links.new(t.outputs[1],i['Alpha'])
        if em: nt.links.new(t.outputs[0],i['Emission Color'])
    if bump:
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=bscale; n.inputs['Detail'].default_value=4
        co=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'],n.inputs['Vector'])
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.05
        nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],i['Normal'])
    if absorb:
        v=nt.nodes.new('ShaderNodeVolumeAbsorption'); v.inputs[0].default_value=lin(absorb[0]); v.inputs[1].default_value=absorb[1]
        o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); nt.links.new(v.outputs[0],o.inputs['Volume'])
    return m
def obj(name,verts,faces,m=None,uvs=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    if uvs is not None:
        l=me.uv_layers.new()
        l.data.foreach_set('uv',np.array(uvs,dtype=np.float32).ravel())
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o)
    if m: me.materials.append(m)
    return o
def lathe(prof,m,n=72,arc=1.0,a0=0,closed_uv=True,name='lathe'):
    """prof list of (r,z)"""
    V=[];Fc=[];U=[]
    N=n+1 if arc<1 else n
    for r,z in prof:
        for k in range(N):
            a=a0+2*math.pi*arc*k/n; V.append((r*math.cos(a),r*math.sin(a),z))
    L=[0]
    for a,b in zip(prof,prof[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    for i in range(len(prof)-1):
        for k in range(n):
            k2=(k+1)%N
            Fc.append((i*N+k,i*N+k2,(i+1)*N+k2,(i+1)*N+k))
            v0=L[i]/L[-1];v1=L[i+1]/L[-1]
            U+=[(k/n,v0),((k+1)/n,v0),((k+1)/n,v1),(k/n,v1)]
    return obj(name,V,Fc,m,U)
def rnd(prof,r=.05,n=5):
    """round the corners of a profile"""
    out=[prof[0]]
    for a,b,c in zip(prof,prof[1:],prof[2:]):
        a,b,c=map(Vector,(a,b,c)); u=(a-b);w=(c-b); d=min(r,u.length*.49,w.length*.49)
        p=b+u.normalized()*d;q=b+w.normalized()*d
        for i in range(n+1):
            t=i/n; out.append(tuple(p*(1-t)**2+b*2*t*(1-t)+q*t*t))
    out.append(prof[-1]); return out
def box(sx,sy,sz,m,bev=.05,seg=6,name='box'):
    x,y,z=sx/2,sy/2,sz/2
    V=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    o=obj(name,V,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg
    return o
def plane(sx,sy,m,name='plane',uv=True):
    x,y=sx/2,sy/2
    return obj(name,[(-x,-y,0),(x,-y,0),(x,y,0),(-x,y,0)],[(0,1,2,3)],m,[(0,0),(1,0),(1,1),(0,1)],False)
def cyc(m,w=60,d=9,h=40,r=5):
    """seamless floor and wall"""
    P=[(-40,0)]+[(d-r+r*math.sin(a),r-r*math.cos(a)) for a in np.linspace(0,math.pi/2,24)]+[(d,h)]
    V=[(x,y,z) for y,z in P for x in(-w,w)]
    return obj('cyc',V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(P)-1)],m)
def ball(r,m,seg=48,name='ball'):
    pr=[(r*math.sin(a)+1e-5,-r*math.cos(a)) for a in np.linspace(0,math.pi,seg//2)]
    return lathe(pr,m,seg,name=name)
def text(s,font,size,m,ext=.05,bev=.01,align='CENTER',sp=1):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=bpy.data.fonts.load(F+font,check_existing=True)
    c.size=size; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=3; c.align_x=align; c.align_y='CENTER'; c.space_character=sp
    o=bpy.data.objects.new('t',c); S.collection.objects.link(o); c.materials.append(m); return o
def stroke(pts,rad,m,res=6):
    c=bpy.data.curves.new('s','CURVE'); c.dimensions='3D'; c.bevel_depth=1; c.bevel_resolution=res; c.use_fill_caps=True
    sp=c.splines.new('POLY'); sp.points.add(len(pts)-1)
    for p,q,r in zip(sp.points,pts,rad): p.co=(*q,1); p.radius=r
    o=bpy.data.objects.new('s',c); S.collection.objects.link(o); c.materials.append(m); sp.use_smooth=True; return o
def aim(o,to):
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(to)-o.location).to_track_quat('-Z','Y')
def light(loc,to,size,power,col='#ffffff',kind='AREA',sy=None):
    l=bpy.data.lights.new('l',kind); l.energy=power; l.color=lin(col)[:3]
    if kind=='AREA':
        l.size=size
        if sy: l.shape='RECTANGLE'; l.size_y=sy
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l); S.collection.objects.link(o); o.location=loc; aim(o,to); return o
def camera(lens=50,fstop=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); S.collection.objects.link(o); S.camera=o
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop
    return o
def look(c,loc,to,roll=0,focus=None):
    c.location=loc; aim(c,to)
    if roll: c.rotation_quaternion=c.rotation_quaternion@Euler((0,0,roll)).to_quaternion()
    if c.data.dof.use_dof: c.data.dof.focus_distance=(Vector(focus or to)-Vector(loc)).length
def vis(o,on): o.hide_render=not on
def ss(a,b,x):
    t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def eo(a,b,x,p=3):
    t=max(0,min(1,(x-a)/(b-a))); return 1-(1-t)**p
def mix(a,b,t): return a+(b-a)*t
def mv(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
Q=float(os.environ.get('Q','1')); SH=int(os.environ.get('SHARD','0')); NS=int(os.environ.get('SHARDS','1'))
def run(name,n,frame,blur=()):
    """args: 'all' (this shard's frames) or a list of frames. frame(f) poses the scene and returns the objects to motion-blur"""
    d=f'out/{name}/'; os.makedirs(d,exist_ok=True); a=sys.argv[1:]
    fr=[f for f in range(n) if f%NS==SH] if a==['all'] else [int(x) for x in a][SH::NS]
    for f in fr:
        p=f'{d}{f:04d}.jpg'
        if a==['all'] and os.path.exists(p): continue
        t=time.time(); obs=[]
        for o in bpy.data.objects:
            if o.animation_data: o.animation_data_clear()
        obs=frame(f) or []
        if obs:   # half-frame shutter, linear motion
            for u in(0,1):
                if u: frame(f+.5)
                for o in obs:
                    o.keyframe_insert('location',frame=1+u*.5); o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=1+u*.5)
            r=S.render; r.use_motion_blur=True; r.motion_blur_shutter=.5; r.motion_blur_position='START'; bpy.context.scene.frame_set(1)
        bpy.context.view_layer.update(); S.render.filepath=p; bpy.ops.render.render(write_still=True)
        print(name,f,round(time.time()-t,1),flush=True)
