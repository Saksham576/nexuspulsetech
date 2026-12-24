"""Pahar: a day has eight."""
import sys; from lib import *
from lib import S
TAU=2*math.pi
def curve2d(loops,depth,bev,m,z=0,name='plate',res=3,curves=False):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=max(depth/2-bev,0.0005); c.bevel_depth=bev; c.bevel_resolution=res; c.offset=-bev
    for l in loops:
        sp=c.splines.new('POLY'); sp.points.add(len(l)-1); sp.use_cyclic_u=True
        for p,q in zip(sp.points,l): p.co=(q[0],q[1],0,1)
    o=bpy.data.objects.new(name,c); S.collection.objects.link(o); c.materials.append(m); o.location.z=z; return o
def circ(r,n=64,cx=0,cy=0,rev=False):
    a=[(cx+r*math.cos(TAU*i/n),cy+r*math.sin(TAU*i/n)) for i in range(n)]; return a[::-1] if rev else a
def teeth(z,m,a=1.0,d=1.2):
    """cycloidal-looking teeth"""
    r=z*m/2; P=[]
    for i in range(z):
        c=TAU*i/z; w=TAU/z
        for f,rr in[(-.27,-d),(-.24,-.2),(-.19,.35),(-.10,.85),(0,1),(.10,.85),(.19,.35),(.24,-.2),(.27,-d)]:
            q=r+rr*m*(a if rr>0 else 1); P.append((q*math.cos(c+f*w),q*math.sin(c+f*w)))
    return P
def spokeholes(r0,r1,n,w):
    """windows between n spokes"""
    H=[]
    for i in range(n):
        A,B=TAU*i/n,TAU*(i+1)/n; L=[]
        a0,a1=A+w/2/r1,B-w/2/r1
        L+=[(r1*math.cos(a0+(a1-a0)*t/24),r1*math.sin(a0+(a1-a0)*t/24)) for t in range(25)]
        b0,b1=A+w/2/r0,B-w/2/r0
        if b1>b0: L+=[(r0*math.cos(b1+(b0-b1)*t/10),r0*math.sin(b1+(b0-b1)*t/10)) for t in range(11)]
        H.append(L[::-1])
    return H
# ---------- metals
def metal(col,rough,aniso=0,kind=None,scale=1,amt=.15):
    m=mat(col,rough,1); nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; K=nt.links.new
    co=N('ShaderNodeTexCoord')
    if aniso:
        b.inputs['Anisotropic'].default_value=aniso
        t=N('ShaderNodeTangent'); t.direction_type='RADIAL'; t.axis='Z'; K(t.outputs[0],b.inputs['Tangent'])
    if kind:
        bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=amt; bp.inputs['Distance'].default_value=.02
        if kind=='brush':      # circular brushing: noise in polar space
            sp=N('ShaderNodeSeparateXYZ'); K(co.outputs['Object'],sp.inputs[0])
            ln=N('ShaderNodeVectorMath'); ln.operation='LENGTH'; cb=N('ShaderNodeCombineXYZ'); K(sp.outputs[0],cb.inputs[0]);K(sp.outputs[1],cb.inputs[1]); K(cb.outputs[0],ln.inputs[0])
            nz=N('ShaderNodeTexNoise'); nz.noise_dimensions='1D'; nz.inputs['Scale'].default_value=90*scale; nz.inputs['Detail'].default_value=5; K(ln.outputs['Value'],nz.inputs['W']); K(nz.outputs[0],bp.inputs['Height'])
        if kind=='stripe':     # Geneva stripes: rough and angle alternate across x
            mp=N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,.5); K(co.outputs['Object'],mp.inputs[0])
            sp=N('ShaderNodeSeparateXYZ'); K(mp.outputs[0],sp.inputs[0])
            fr=N('ShaderNodeMath'); fr.operation='MULTIPLY'; fr.inputs[1].default_value=3.4*scale; K(sp.outputs[0],fr.inputs[0])
            fq=N('ShaderNodeMath'); fq.operation='FRACT'; K(fr.outputs[0],fq.inputs[0])
            pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=1.6; K(fq.outputs[0],pw.inputs[0])
            nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=14; nz.inputs['Detail'].default_value=4
            m2=N('ShaderNodeMapping'); m2.inputs['Scale'].default_value=(9,.05,1); K(mp.outputs[0],m2.inputs[0]); K(m2.outputs[0],nz.inputs[0])
            ad=N('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.10; K(nz.outputs[0],ad.inputs[0]); K(pw.outputs[0],ad.inputs[2]); K(ad.outputs[0],bp.inputs['Height']); bp.inputs['Distance'].default_value=.05
        if kind=='perlage':
            vo=N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=5.2*scale; vo.inputs['Randomness'].default_value=.12; vo.voronoi_dimensions='2D'; K(co.outputs['Object'],vo.inputs['Vector'])
            sn=N('ShaderNodeMath'); sn.operation='MULTIPLY'; sn.inputs[1].default_value=90; K(vo.outputs['Distance'],sn.inputs[0])
            sq=N('ShaderNodeMath'); sq.operation='SINE'; K(sn.outputs[0],sq.inputs[0]); K(sq.outputs[0],bp.inputs['Height']); bp.inputs['Distance'].default_value=.006
        if kind=='grain':
            nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=60*scale; nz.inputs['Detail'].default_value=8; K(co.outputs['Object'],nz.inputs[0]); K(nz.outputs[0],bp.inputs['Height'])
        K(bp.outputs[0],b.inputs['Normal'])
        if kind in('stripe','perlage'):  # only the flat top is decorated, edges stay mirror polished
            ge=N('ShaderNodeNewGeometry'); vt=N('ShaderNodeVectorTransform'); vt.convert_from='WORLD'; vt.convert_to='OBJECT'; vt.vector_type='NORMAL'; K(ge.outputs['Normal'],vt.inputs[0])
            sx=N('ShaderNodeSeparateXYZ'); K(vt.outputs[0],sx.inputs[0]); gt=N('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.995; K(sx.outputs[2],gt.inputs[0])
            ml=N('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=amt; K(gt.outputs[0],ml.inputs[0]); K(ml.outputs[0],bp.inputs['Strength'])
            rg=N('ShaderNodeMath'); rg.operation='MULTIPLY_ADD'; rg.inputs[1].default_value=rough-.07; rg.inputs[2].default_value=.07; K(gt.outputs[0],rg.inputs[0]); K(rg.outputs[0],b.inputs['Roughness'])
    return m
class W: pass
def build():
    w=W(); w.layers={}
    def L(name):
        e=bpy.data.objects.new(name,None); S.collection.objects.link(e); w.layers[name]=e; return e
    def put(o,par): o.parent=par; return o
    M=w.M=dict(plate=metal('#c9c3b8',.32,0,'perlage',1,.35),bridge=metal('#d9d5cd',.24,0,'stripe',1,.5),gold=metal('#e0a95c',.2,.6,'brush',1,.12),rose=metal('#d98f6a',.16,0,'grain',.5,.03),
        steel=metal('#cfd2d6',.1),satin=metal('#b9bcc0',.3,.7,'brush',1.5,.15),blue=metal('#1f49d6',.14),dark=metal('#4a4a4e',.35,0,'grain',1,.1))
    M['ruby']=mat('#e0103a',.02,0,.85,1.76); M['ruby'].node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=1
    M['glass']=mat('#ffffff',0,0,1,1.45)
    # main plate
    pl=L('plate'); put(curve2d([circ(3,160)]+[circ(.09,20,2.7*math.cos(a),2.7*math.sin(a),True) for a in(.4,2.3,3.9,5.4)],.22,.025,M['plate'],-.14),pl)
    put(lathe(rnd([(2.86,.0),(2.86,.07),(3.02,.07),(3.02,-.25)],.02),M['steel'],160),pl)
    mod=.05
    # train positions
    zb,zc,zc_p,zt,zt_p,zf,zf_p,ze_p=78,72,12,66,10,62,10,8
    def nxt(p,r,a): return (p[0]+r*math.cos(a),p[1]+r*math.sin(a))
    m1,m2,m3,m4=.0335,.0285,.0255,.0225
    rb=zb*m1/2; pb=(-1.32,1.12); pc=(0.0,0.0)
    d1=math.hypot(*pb); m1=d1*2/(zb+zc_p)
    pt=nxt(pc,(zc+zt_p)*m2/2,-.42); pf=nxt(pt,(zt+zf_p)*m3/2,-1.98); pe=nxt(pf,(zf+ze_p)*m4/2,2.88)
    w.pos=dict(b=pb,c=pc,t=pt,f=pf,e=pe)
    wh=L('wheels'); w.rot=[]
    def wheel(p,z,m,zz,mt,spk,pin=None,zp=0,speed=1,ph=0,hub=.16):
        e=bpy.data.objects.new('arb',None); S.collection.objects.link(e); e.location=(p[0],p[1],0); e.parent=wh
        r=z*m/2; loops=[teeth(z,m)]+spokeholes(hub+.05,r-.13-m,spk,.09)
        put(curve2d(loops,.055,.008,mt,zz),e)
        put(lathe(rnd([(.0,zz+.05),(hub,zz+.05),(hub,zz-.05),(0,zz-.05)],.015),M['steel'],40),e)
        put(lathe([(0,-.1),(.035,-.1),(.035,.72),(.022,.75),(.022,.86),(0,.87)],M['steel'],24),e)
        if pin: put(curve2d([teeth(pin[0],pin[1],1.1,1.2)],.2,.01,M['steel'],zp),e)
        w.rot.append((e,speed,ph)); return e
    # barrel
    e=bpy.data.objects.new('bar',None); S.collection.objects.link(e); e.location=(*pb,0); e.parent=wh
    rbb=zb*m1/2
    put(curve2d([teeth(zb,m1)],.1,.012,M['gold'],.12),e); put(lathe(rnd([(0,.42),(rbb-.12,.42),(rbb-.12,.1),(0,.1)],.03),M['satin'],120),e)
    put(lathe([(0,.7),(.12,.7),(.12,.4),(0,.4)],M['steel'],40),e); w.rot.append((e,.5,0))
    wheel(pc,zc,m2,.34,M['gold'],5,(zc_p,m1),.12,-3.25,.04)
    wheel(pt,zt,m3,.22,M['gold'],5,(zt_p,m2),.34,-3.25*-7.2/3,.03)
    wheel(pf,zf,m4,.40,M['gold'],4,(zf_p,m3),.22,3.25*7.2/3*-3.2,.02,.12)
    # escape wheel
    e=bpy.data.objects.new('esc',None); S.collection.objects.link(e); e.location=(*pe,0); e.parent=wh; re=.44
    P=[]
    for i in range(15):
        c=TAU*i/15
        for f,rr in[(0,.76),(.13,.80),(.30,1.0),(.40,1.0),(.36,.80),(.6,.74)]: P.append((re*rr*math.cos(c+f*TAU/15),re*rr*math.sin(c+f*TAU/15)))
    put(curve2d([P]+spokeholes(.12,re*.6,4,.055),.05,.006,M['steel'],.24),e); put(curve2d([teeth(ze_p,m4,1.1)],.2,.008,M['steel'],.40),e); put(lathe([(0,-.1),(.03,-.1),(.03,.7),(0,.72)],M['steel'],20),e)
    w.esc=e
    # balance
    ba=nxt(pe,1.32,2.55+.55); w.pos['bal']=ba
    # pallet fork
    pa=((pe[0]*.52+ba[0]*.48),(pe[1]*.52+ba[1]*.48)); w.pos['pal']=pa
    fk=bpy.data.objects.new('fork',None); S.collection.objects.link(fk); fk.location=(*pa,0); fk.parent=wh
    ang=math.atan2(ba[1]-pa[1],ba[0]-pa[0]); w.fork=(fk,ang)
    put(curve2d([[(-.02,-.05),(.34,-.03),(.40,-.09),(.44,-.08),(.40,0),(.44,.08),(.40,.09),(.34,.03),(-.02,.05),(-.1,.32),(-.2,.36),(-.17,.2),(-.12,0),(-.17,-.2),(-.2,-.36),(-.1,-.32)]],.05,.007,M['steel'],.24),fk)
    for s in(-1,1):
        q=box(.13,.05,.07,M['ruby'],.008,3); q.location=(-.2,.33*s,.24); q.rotation_euler.z=.35*s; q.parent=fk
    bw=L('balance'); bb=bpy.data.objects.new('bw',None); S.collection.objects.link(bb); bb.location=(*ba,0); bb.parent=bw; w.bal=bb
    R=.92; put(curve2d([circ(R,120)]+spokeholes(.11,R-.13,3,.085),.13,.018,M['rose'],.62),bb)
    for i in range(18):
        a=TAU*(i+.5)/18; g=lathe(rnd([(0,.09),(.045,.09),(.045,0),(.02,0),(.02,-.05)],.008,3),M['gold'],20); g.rotation_euler=(0,math.pi/2,a); g.location=((R)*math.cos(a),(R)*math.sin(a),.62); g.parent=bb
    put(lathe(rnd([(0,.72),(.085,.72),(.085,.5),(.16,.5),(.16,.44),(0,.44)],.012),M['steel'],40),bb); put(lathe([(0,0),(.025,0),(.025,1.02),(0,1.05)],M['steel'],20),bb)
    j=lathe([(0,.47),(.03,.47),(.03,.36),(0,.36)],M['ruby'],20); j.location=(.1,0,0); j.parent=bb
    w.spring=None; w.ba=ba; w.bwpar=bw
    # bridges
    def jewel(p,z,par,r=.115):
        put(lathe(rnd([(r*1.55,z-.02),(r*1.55,z+.03),(r*1.05,z+.03),(r*1.05,z-.02)],.01,3),M['gold'],48),par).location=(*p,0)
        q=lathe(rnd([(.028,z-.03),(r*1.05,z-.03),(r*1.05,z+.012),(r*.55,z+.022),(.05,z-.004),(.028,z-.01)],.006,3),M['ruby'],48); q.location=(*p,0); q.parent=par
    def screw(p,z,par,r=.13,a=None):
        q=lathe(rnd([(0,z+.045),(r*.86,z+.045),(r,z+.03),(r,z-.03),(0,z-.03)],.008,3),M['blue'],40); q.location=(*p,0); q.parent=par
        s=box(r*2.1,.032,.03,M['dark'],.002,1); s.location=(*p,z+.04); s.rotation_euler.z=random.random()*3 if a is None else a; s.parent=par
        q=lathe(rnd([(r*1.02,z-.01),(r*1.25,z+.012)],.002,1),M['steel'],40); q.location=(*p,0); q.parent=par
    random.seed(4)
    def rr(P,r=.18):  # round a polygon
        out=[]; n=len(P)
        for i in range(n):
            a,b,c=Vector(P[i-1]),Vector(P[i]),Vector(P[(i+1)%n]); u=(a-b).normalized();v=(c-b).normalized(); d=min(r,(a-b).length*.45,(c-b).length*.45)
            p,q=b+u*d,b+v*d; out+=[tuple(p*(1-t)**2+b*2*t*(1-t)+q*t*t) for t in[k/8 for k in range(9)]]
        return out
    def arc(r,a,b,n=24): return [(r*math.cos(a+(b-a)*i/n),r*math.sin(a+(b-a)*i/n)) for i in range(n+1)]
    b1=L('barrelbridge'); zt=.80
    out=arc(2.82,1.05,3.25)+[(-1.9,-.28),(-1.1,-.42),(-.42,.12),(.2,.55),(.95,1.55)]
    put(curve2d([rr(out,.12),circ(.42,48,*pb,True)],.17,.035,M['bridge'],zt),b1); 
    for p in[(-2.35,.25),(.35,2.35),(1.0,2.2),(-2.2,1.35)]: screw(p,zt+.09,b1)
    rt=curve2d([teeth(40,.032)],.05,.008,M['satin'],zt+.12); rt.parent=b1; rt.location=(*pb,zt+.12); put(lathe(rnd([(0,zt+.2),(.17,zt+.2),(.17,zt+.1),(0,zt+.1)],.02),M['blue'],40),b1).location=(*pb,0)
    s=box(.4,.04,.03,M['dark'],.002,1); s.location=(*pb,zt+.195); s.rotation_euler.z=.9; s.parent=b1
    crown=(-.02,1.62); 
    b2=L('trainbridge')
    out=[(-.55,-.12),(-.05,.42),(.55,.78),(1.3,1.55)]+arc(2.82,.72,-.95)+[(1.35,-1.75),(.95,-1.45),(.55,-1.2),(.2,-.75)]
    put(curve2d([rr(out,.14)]+[circ(.12,30,*p,True) for p in(pc,pt,pf)],.17,.035,M['bridge'],zt),b2)
    for p in(pc,pt,pf): jewel(p,zt+.08,b2)
    for p in[(2.35,.95),(2.45,-1.0),(1.0,.75)]: screw(p,zt+.09,b2)
    t=text('PAHAR','gilda.ttf',.27,M['dark'],.004,0,sp=1.25); t.location=(1.62,.28,zt+.087); t.rotation_euler.z=-.08; t.parent=b2
    t=text('EIGHT TO A DAY','gilda.ttf',.105,M['dark'],.003,0,sp=1.3); t.location=(1.63,.04,zt+.087); t.rotation_euler.z=-.08; t.parent=b2
    # balance cock
    b3=L('cock'); a=math.atan2(ba[1],ba[0]); ca,sa=math.cos(a),math.sin(a)
    P=[(2.85-math.hypot(*ba),-.72),(2.95-math.hypot(*ba),0),(2.85-math.hypot(*ba),.72),(.55,.5),(.15,.24),(-.2,.2),(-.26,0),(-.2,-.2),(.15,-.24),(.55,-.5)]
    P=[(ba[0]+x*ca-y*sa,ba[1]+x*sa+y*ca) for x,y in P]
    put(curve2d([rr(P,.2),circ(.1,30,*ba,True)],.16,.035,M['bridge'],1.12),b3); jewel(ba,1.2,b3,.1)
    f=box(.5,.9,.95,M['bridge'],.03,3); f.location=(ba[0]*1.0+ca*(2.62-math.hypot(*ba)),ba[1]+sa*(2.62-math.hypot(*ba)),.56); f.rotation_euler.z=a; f.parent=b3
    screw((ba[0]+ca*.72,ba[1]+sa*.72),1.21,b3,.15)
    return w
def spring(w,k):
    """balance spring breathes with the swing"""
    if w.spring: bpy.data.objects.remove(w.spring,do_unlink=True)
    n=520;turns=11; pts=[]
    for i in range(n):
        t=i/(n-1); a=t*turns*TAU+k*(1-t)*.9; r=.13+(.56)*(t+.05*math.sin(math.pi*t)*k*.35); pts.append((r*math.cos(a),r*math.sin(a),.86))
    w.spring=stroke(pts,[.0075]*n,w.M['blue'],2); w.spring.parent=w.bwpar; w.spring.location=(*w.ba,0)
def tick(w,t,rate=1.6):
    """advance the movement; t in seconds"""
    ph=TAU*rate*t; k=math.sin(ph); w.bal.rotation_euler.z=k*3.6; spring(w,k)
    beats=rate*2*t; n=math.floor(beats); u=beats-n; st=n+ss(0,.22,u)
    for e,s,p in w.rot: e.rotation_euler.z=st*TAU/30*8/62*(-1)*(s/ (3.25*7.2/3*3.2))*-1*-1+p
    w.esc.rotation_euler.z=st*TAU/30
    fk,a=w.fork; side=1 if n%2 else -1; fk.rotation_euler.z=a+.16*side*(2*ss(0,.18,u)-1)
def studio(key=1):
    """long strip boxes in a black room, as for real watch photography"""
    A=[light((-7,2,7),(0,0,0),3,900*key,'#fff1de',sy=9),light((7,5,5),(0,0,0),1.2,520*key,'#cfe0ff',sy=9),light((0,-8,4),(0,0,0),6,120*key,'#ffd9b0',sy=1),light((0,3,10),(0,0,0),2.2,260*key,'#ffffff',sy=8)]
    return A
if __name__=='__main__': print('module')
