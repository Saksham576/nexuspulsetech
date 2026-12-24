"""Ubaal, a monsoon chai film. 15 seconds."""
from lib import *
TAU=2*math.pi; CUT=[0,78,190,252,360]; state={}
def bokeh(n,seed,box,sz=(.10,.3),cols=('#ff9a3c','#ff7a2c','#ffb45c','#ff9a3c','#ff3a2a','#4fa8d8','#ffc27a')):
    R=random.Random(seed)
    for i in range(n):
        m=mat(R.choice(cols),.5,em=R.uniform(1.5,9)); b=ball(R.uniform(*sz),m,12); b.location=[R.uniform(a,c) for a,c in box]
def water(rough=0): return mat('#ffffff',rough,0,1,1.33)
def drops(n,seed,xr,yr,z,avoid=None,sz=(.012,.07)):
    """beads of water, flattened and merged into one mesh"""
    R=random.Random(seed); V=[];F=[]; seg,rg=16,6
    for _ in range(n):
        x,y=R.uniform(*xr),R.uniform(*yr); r=sz[0]+(sz[1]-sz[0])*R.random()**3
        if avoid and math.hypot(x-avoid[0],y-avoid[1])<avoid[2]+r: continue
        b=len(V); e=R.uniform(.85,1.25); t=R.random()*3
        for j in range(rg+1):
            a=math.pi/2*j/rg
            for k in range(seg):
                p=TAU*k/seg; q=r*math.cos(a)*(1+.10*math.sin(2*p+t)); V.append((x+q*math.cos(p)*e,y+q*math.sin(p),z+r*.55*math.sin(a)))
        F+=[(b+j*seg+k,b+j*seg+(k+1)%seg,b+(j+1)*seg+(k+1)%seg,b+(j+1)*seg+k) for j in range(rg) for k in range(seg)]
    return obj('drops',V,F,water())
def rain(n,seed,box,lenr=(.25,.7),st=1.4,rad=.0045,col='#cfe2ff'):
    """falling streaks: a set of thin quads; rebuilt per frame through object offset"""
    R=random.Random(seed); m=mat(col,.2,em=st); m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.45
    H=box[2][1]-box[2][0]; L=[]
    for g in range(3):
        V=[];F=[]
        for i in range(n//3):
            x,y,z=[R.uniform(a,c) for a,c in box]; l=R.uniform(*lenr); b=len(V)
            for dz in(0,H): V+=[(x-rad,y,z+dz),(x+rad,y,z+dz),(x+rad+.05*l,y,z+l+dz),(x-rad+.05*l,y,z+l+dz)]; F.append((b,b+1,b+2,b+3)); b+=4
        o=obj('rain',V,F,m,smooth=False); L.append((o,H,R.uniform(13,17)))
    return L
def fall(L,t):
    for o,H,v in L: o.location.z=-((v*t)%H)
def tumbler():
    """a cutting chai glass: thick base, vertical flutes, plain lip"""
    H=2.05; n=168; prof=[(0,0),(.50,0),(.545,.03),(.56,.10)]+[(.56+.17*(z/H)**1.1,z) for z in np.linspace(.14,H-.03,40)]+[(.71,H),(.69,H+.004),(.675,H-.03)]+[(.52+.155*(z/H)**1.1,z) for z in np.linspace(H-.06,.30,40)]+[(.46,.24),(.3,.215),(0,.21)]
    V=[];F=[]
    for i,(r,z) in enumerate(prof):
        out=i<44; k=ss(.10,.22,z)*(1-ss(1.36,1.52,z)) if out else 0
        for j in range(n):
            a=TAU*j/n; q=r-.034*k*(1-abs(math.cos(a*7)))**1.0*1.0; V.append((q*math.cos(a),q*math.sin(a),z))
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]
    o=obj('glass',V,F,mat('#fbfffc',0,0,1,1.5)); o.visible_shadow=False; return o
def rin(z): return .52+.155*(max(z,.0)/2.05)**1.1+.003
def chaimat():
    m=mat('#a4714c',.12,coat=.6,sss=.5,sssr=.10); nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; K=nt.links.new
    tc=N('ShaderNodeTexCoord'); rot=N('ShaderNodeMapping'); K(tc.outputs['Object'],rot.inputs[0]); state['spin']=rot; sp=N('ShaderNodeSeparateXYZ'); K(tc.outputs['Object'],sp.inputs[0]); ln=N('ShaderNodeVectorMath'); ln.operation='LENGTH'; cb=N('ShaderNodeCombineXYZ'); K(sp.outputs[0],cb.inputs[0]); K(sp.outputs[1],cb.inputs[1]); K(cb.outputs[0],ln.inputs[0])
    nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3.4; nz.inputs['Detail'].default_value=7; nz.inputs['Distortion'].default_value=1.3; K(rot.outputs[0],nz.inputs['Vector'])
    ad=N('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=1.15; K(ln.outputs['Value'],ad.inputs[0]); K(nz.outputs[0],ad.inputs[2])
    rg=N('ShaderNodeMapRange'); rg.interpolation_type='SMOOTHSTEP'; rg.inputs[1].default_value=.98; rg.inputs[2].default_value=1.36; rg.inputs[4].default_value=.8; K(ad.outputs[0],rg.inputs[0])
    vo=N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=52; K(rot.outputs[0],vo.inputs['Vector']); vr=N('ShaderNodeMapRange'); vr.inputs[1].default_value=.1; vr.inputs[2].default_value=.6; vr.inputs[3].default_value=.55; vr.inputs[4].default_value=1; K(vo.outputs['Distance'],vr.inputs[0])
    ge=N('ShaderNodeNewGeometry'); nn=N('ShaderNodeSeparateXYZ'); K(ge.outputs['Normal'],nn.inputs[0]); up=N('ShaderNodeMath'); up.operation='GREATER_THAN'; up.inputs[1].default_value=.6; K(nn.outputs[2],up.inputs[0])
    f1=N('ShaderNodeMath'); f1.operation='MULTIPLY'; K(rg.outputs[0],f1.inputs[0]); K(vr.outputs[0],f1.inputs[1]); f2=N('ShaderNodeMath'); f2.operation='MULTIPLY'; K(f1.outputs[0],f2.inputs[0]); K(up.outputs[0],f2.inputs[1])
    mx=N('ShaderNodeMixRGB'); mx.inputs[1].default_value=lin('#a4714c'); mx.inputs[2].default_value=lin('#ecc69c'); K(f2.outputs[0],mx.inputs[0]); K(mx.outputs[0],b.inputs['Base Color']); return m
def chai(level,t,amp,m,foam=1,seed=3):
    """liquid body with a rippling surface, plus froth crowded at the wall"""
    n=96; V=[];F=[]; rs=[0]+list(np.linspace(.03,1,34)); 
    lo=[(0,.215),(.3,.22),(rin(.26)-.05,.25)]+[(rin(z),z) for z in np.linspace(.30,level,16)]
    for r,z in lo:
        for j in range(n): V.append((r*math.cos(TAU*j/n),r*math.sin(TAU*j/n),z))
    R=rin(level); nl=len(lo)
    for q in rs[::-1][1:]:
        for j in range(n):
            a=TAU*j/n; x,y=q*R*math.cos(a),q*R*math.sin(a); d=math.hypot(x-.08,y+.03)
            z=level+amp*(math.sin(26*d-t*17)*math.exp(-3.2*d)*1.0+.45*math.sin(9*x+t*7+2*math.sin(6*y-t*5))+.3*math.sin(13*y-t*9))*(1-q**6)+.03*max(0,q-.93)/.07
            V.append((x,y,z))
    N=nl+len(rs)-1
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(N-1) for j in range(n)]
    o=obj('chai',V,F,m); L=[o]
    state['spin'].inputs['Rotation'].default_value=(0,0,-t*.22)
    if foam: L.append(froth(level,t,R,foam,seed,m))
    return L
FM=None
def foammat():
    """thin soap-film bubble: clear in the middle, bright at the rim"""
    m=bpy.data.materials.new('foam'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; K=nt.links.new
    o=N('ShaderNodeOutputMaterial'); tr=N('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=lin('#fff1e0'); gl=N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.04
    df=N('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=lin('#efd0ac'); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5
    p=N('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=3.2; K(lw.outputs['Facing'],p.inputs[0]); q=N('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=.75; K(p.outputs[0],q.inputs[0])
    m1=N('ShaderNodeMixShader'); K(q.outputs[0],m1.inputs[0]); K(tr.outputs[0],m1.inputs[1]); K(df.outputs[0],m1.inputs[2])
    fr=N('ShaderNodeFresnel'); fr.inputs[0].default_value=1.45; m2=N('ShaderNodeMixShader'); K(fr.outputs[0],m2.inputs[0]); K(m1.outputs[0],m2.inputs[1]); K(gl.outputs[0],m2.inputs[2]); K(m2.outputs[0],o.inputs[0]); return m
def froth(level,t,R,amount,seed,m):
    """domes packed against the glass without overlapping"""
    key=('pack',seed,amount if amount>1 else 1)
    if key not in state:
        rr=random.Random(seed); L=[]; grid={}
        for i in range(int(9000*max(1,amount))):
            q=1-abs(rr.gauss(0,.13)) if rr.random()<.93 else rr.random()**.5; r=.006+.05*rr.random()**(3+5*i/9000)*(1-.6*i/9000/max(1,amount)); a=rr.random()*TAU
            if q<.05: continue
            q=min(q,1-r/R); x,y=q*R*math.cos(a),q*R*math.sin(a); c=(int(x/.12),int(y/.12))
            if any(math.hypot(x-X,y-Y)<(r+W)*.93 for u in(-1,0,1) for v in(-1,0,1) for X,Y,W in grid.get((c[0]+u,c[1]+v),())): continue
            grid.setdefault(c,[]).append((x,y,r)); L.append((q,a,r,rr.random()))
        state[key]=L
    V=[];F=[]; seg,rg=20,7
    for q,a,s,h in state[key]:
        if h>amount: continue
        a+=t*.22; x,y=q*R*math.cos(a),q*R*math.sin(a); b=len(V)
        for j in range(rg+1):
            e=math.pi/2*j/rg
            for k in range(seg): p=TAU*k/seg; V.append((x+s*math.cos(e)*math.cos(p),y+s*math.cos(e)*math.sin(p),level+.004+s*.72*math.sin(e)))
        F+=[(b+j*seg+k,b+j*seg+(k+1)%seg,b+(j+1)*seg+(k+1)%seg,b+(j+1)*seg+k) for j in range(rg) for k in range(seg)]
    o=obj('froth',V,F,state['foam']); o.visible_shadow=False; return o
def stream(level,t,m,top=4.6):
    P=[];r=[]
    for z in np.linspace(level-.05,top,90):
        h=max(0,(z-level)/(top-level)); x=.08+.030*math.sin(5*z+t*21)*(1-h)+.012*math.sin(13*z+t*33); y=-.03+.022*math.sin(6*z+t*19+1)*(1-h)
        w=.052+.05*h**1.4+.011*math.sin(15*z+t*40)+.008*math.sin(31*z+t*57); 
        if h<.07: w+=.03*(1-h/.07)**3
        P.append((x,y,z)); r.append(w)
    return stroke(P,r,m,7)
def steam(n,box,seed,size=(1.6,3.2),k=.5):
    """cards of slowly turning vapour"""
    R=random.Random(seed); L=[]
    for i in range(n):
        m=bpy.data.materials.new('steam'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; K=nt.links.new
        o=N('ShaderNodeOutputMaterial'); tr=N('ShaderNodeBsdfTransparent'); em=N('ShaderNodeEmission'); em.inputs[0].default_value=lin('#ffe6cc'); em.inputs[1].default_value=.75; mx=N('ShaderNodeMixShader')
        tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); K(tc.outputs['UV'],mp.inputs[0]); mp.inputs['Scale'].default_value=(1.5,.62,1)
        nz=N('ShaderNodeTexNoise'); nz.noise_dimensions='4D'; nz.inputs['Scale'].default_value=2.1; nz.inputs['Detail'].default_value=3.5; nz.inputs['Distortion'].default_value=1.7; K(mp.outputs[0],nz.inputs['Vector'])
        rg=N('ShaderNodeMapRange'); rg.interpolation_type='SMOOTHSTEP'; rg.inputs[1].default_value=.52; rg.inputs[2].default_value=.80; K(nz.outputs[0],rg.inputs[0])
        sp=N('ShaderNodeSeparateXYZ'); K(tc.outputs['UV'],sp.inputs[0])
        def f(expr,*a):
            q=N('ShaderNodeMath'); q.operation=expr
            for i,x in enumerate(a):
                if hasattr(x,'default_value'): K(x,q.inputs[i])
                else: q.inputs[i].default_value=x
            return q.outputs[0]
        u,v=sp.outputs[0],sp.outputs[1]
        wx=f('MULTIPLY',f('MULTIPLY',u,f('SUBTRACT',1.0,u)),4.0); wx=f('POWER',wx,1.6); wy=f('MULTIPLY',f('MINIMUM',1.0,f('MULTIPLY',v,6.0)),f('POWER',f('SUBTRACT',1.0,v),1.3))
        K(f('MULTIPLY',f('MULTIPLY',f('MULTIPLY',wx,wy),rg.outputs[0]),k),mx.inputs[0]); K(tr.outputs[0],mx.inputs[1]); K(em.outputs[0],mx.inputs[2]); K(mx.outputs[0],o.inputs[0])
        p=plane(size[0],size[1],m); p.location=[R.uniform(a,c) for a,c in box]; L.append((p,mp,nz,R.random()*9,R.uniform(.20,.32))); p.visible_shadow=False; p.visible_glossy=False
    return L
def drift(L,t,c):
    for p,mp,nz,s,v in L:
        mp.inputs['Location'].default_value=(s,-t*v,0); nz.inputs['W'].default_value=s+t*.22
        d=c.location-p.location; p.rotation_euler=(math.pi/2,0,math.atan2(d.y,d.x)+math.pi/2)
def counter():
    """wet painted wood, planks with worn edges"""
    m=mat('#3b1f14',.3,coat=.8); nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; K=nt.links.new
    tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.35,5,1); K(tc.outputs['Object'],mp.inputs[0]); nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nz.inputs['Detail'].default_value=9; nz.inputs['Distortion'].default_value=.6; K(mp.outputs[0],nz.inputs[0])
    cr=N('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.32; e[0].color=lin('#1c0d08'); e[1].position=.70; e[1].color=lin('#6b3a20'); K(nz.outputs[0],cr.inputs[0]); K(cr.outputs[0],b.inputs['Base Color'])
    pn=N('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value=1.1; pn.inputs['Detail'].default_value=2; K(tc.outputs['Object'],pn.inputs[0]); pr=N('ShaderNodeMapRange'); pr.inputs[1].default_value=.44; pr.inputs[2].default_value=.56; K(pn.outputs[0],pr.inputs[0])
    inv=N('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1; K(pr.outputs[0],inv.inputs[1]); bp=N('ShaderNodeBump'); bp.inputs['Distance'].default_value=.04; K(inv.outputs[0],bp.inputs['Strength']); K(nz.outputs[0],bp.inputs['Height']); K(bp.outputs[0],b.inputs['Normal'])
    ro=N('ShaderNodeMath'); ro.operation='MULTIPLY_ADD'; ro.inputs[1].default_value=.38; ro.inputs[2].default_value=.03; K(inv.outputs[0],ro.inputs[0]); K(ro.outputs[0],b.inputs['Roughness']); b.inputs['Coat Roughness'].default_value=.03
    for i in range(-4,7):
        q=box(30,1.34,.3,m,.03,3); q.location=(random.uniform(-6,6),i*1.37,-.15)
def roof():
    m=mat('#8d9aa0',.24,1,bump=.25,bscale=3); n=520; k=.62; V=[];F=[]; Ys=np.linspace(0,9,30)
    for y in Ys:
        for i in range(n+1): x=-8+16*i/n; V.append((x,y,.17*math.cos(TAU*x/k)+y*.30))
    F=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(29) for i in range(n)]
    o=obj('roof',V,F,m); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.025; return k
def teardrop(r,m,l=1.0):
    pr=[(r*math.sin(a)*(1-.55*max(0,-math.cos(a+math.pi))**1.0*l*.0) ,-r*math.cos(a)) for a in np.linspace(.001,math.pi-.001,22)]
    pr=[(x*(1-.62*ss(0,1,z/r)*l),z*(1+.9*l*ss(0,1,z/r))) for x,z in pr]; return lathe(pr,m,28)
def scene(k):
    reset(int(1600*Q),int(900*Q),44,'AgX - Medium High Contrast',.1,'#131a2c',.5); s=state; s.clear(); s['k']=k; random.seed(2); S.cycles.max_bounces=9; S.cycles.transmission_bounces=9; S.cycles.transparent_max_bounces=24
    s['foam']=foammat(); s['tea']=chaimat(); s['tmp']=[]
    if k==0:
        p=roof(); s['c']=camera(58,.16); bokeh(60,5,((-7,9),(9,22),(-9,-1.2)),(.07,.22)); light((-2,-5,1.5),(0,0,0),2.5,260,'#ffc890'); s['p']=p
        s['rain']=rain(420,3,((-6,6),(1.2,7),(-6,5)),(.3,.8),1.8)
        light((-4,-7,3),(0,0,0),3,600,'#ffb878'); light((6,6,6),(0,1,0),4,900,'#8fb6ff'); w=water()
        s['hang']=[teardrop(.062,w) for _ in range(9)]; s['fallw']=[[teardrop(.055,w,.5) for _ in range(3)] for _ in range(9)]
        # water beads lying on the metal
        R=random.Random(8)
        for i in range(150):
            x=R.uniform(-2.8,2.8); y=R.uniform(.05,2.6); b=ball(.02+.05*R.random()**3,w,14); b.scale.z=.6; b.location=(x,y,.17*math.cos(TAU*x/p)+y*.30+.012)
    else:
        counter(); g=tumbler(); s['c']=camera(*{1:(80,.20),2:(75,.3),3:(62,.17)}[k]); drops(950 if k==3 else 500,4,(-4.5,4.5),(-3.4,3.0),0,(0,0,.62))
        bokeh(46,11 if k!=3 else 21,((-14,14),(15,26),(.2,6.5)),(.07,.24))
        light((-4.5,3.0,3.2),(0,0,1),2.2,430,'#ffb06a'); light((4.6,1.5,4.5),(0,0,1),2.2,300,'#8db4ff'); light((-3.2,-4.6,3.6),(0,0,.9),1.6,330,'#ffd2a0',sy=3)
        s['rain']=rain(420,9,((-7,7),(4.2,9),(-1,6)),(.3,.9),1.5,.006)
        s['steam']=steam(6 if k==3 else 3,((-.25,.25),(-.2,.3),(3.35,3.6)),6,k=.55 if k==3 else .35)
        if k==3:   # rusk and biscuits beside the glass
            bm=mat('#b06b2c',.75,bump=.5,bscale=9,sss=.1); 
            for i,(x,y,z,r) in enumerate([(1.75,.35,.09,.3),(1.86,.42,.27,.75),(1.72,.30,.45,.1)]):
                q=box(1.05,.72,.16,bm,.05,4); q.location=(x,y,z); q.rotation_euler.z=r
def frame(f):
    k=max(i for i in range(4) if f>=CUT[i]); s=state
    if s.get('k')!=k: scene(k)
    s=state; c=s['c']; u=(f-CUT[k])/(CUT[k+1]-CUT[k]); t=f/24
    for o in s['tmp']: bpy.data.objects.remove(o,do_unlink=True)
    s['tmp']=[]; fall(s['rain'],t)
    if k==0:
        look(c,mv((-1.7,-3.4,-.35),(-.5,-3.1,-.15),u),mv((-.25,0,-.05),(.25,0,-.02),u),focus=(.1,-.05,-.1))
        for i,(h,L) in enumerate(zip(s['hang'],s['fallw'])):
            x=(i-4)*s['p']+s['p']/2; T0=.62+.17*((i*7)%5)/5; a=(t/T0+i*.37)%1; g=ss(0,.9,a); h.location=(x,-.012,-.19-.10*g); h.scale=(.35+.65*g,)*2+(.35+.9*g,)
            for j,d in enumerate(L): tt=(a+j)*T0; d.location=(x,-.012,-.29-4.9*tt*tt); vis(d,tt<1.0)
        return [c]+[d for L in s['fallw'] for d in L]
    if k==1:
        lv=mix(.42,1.50,ss(-.05,1.02,u)); s['tmp']=chai(lv,t,.030,s['tea'],.35+.65*u); s['tmp'].append(stream(lv,t,s['tea']))
        a=mix(-1.75,-1.35,u); look(c,(6.0*math.cos(a),6.0*math.sin(a),mix(2.3,3.0,u)),(.05,0,mix(1.05,1.45,u)),focus=(.05,-.45,lv)); drift(s['steam'],t,c); return [c]
    if k==2:
        s['tmp']=chai(1.55,t,.012*(1-u)+.003,s['tea'],1.25); a=mix(-1.9,-1.5,u)
        look(c,(1.45*math.cos(a),1.45*math.sin(a),mix(4.3,4.9,u)),(0,0,1.5),focus=(0,-.3,1.55)); drift(s['steam'],t,c); return [c]
    s['tmp']=chai(1.55,t,.0022,s['tea'],1.0); a=mix(-1.72,-1.50,ss(0,1,u)); r=mix(6.9,8.3,ss(0,1,u))
    look(c,(r*math.cos(a),r*math.sin(a),mix(1.75,2.1,u)),(mix(.4,1.75,ss(0,1,u)),0,1.25),focus=(0,-.5,1.3)); drift(s['steam'],t,c); return [c]
run('ubaal',CUT[-1],frame)
