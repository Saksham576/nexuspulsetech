"""The face of the watch: eight enamel wedges, midnight to midnight."""
from watch import *
from PIL import Image,ImageDraw,ImageFilter
import os
def dialtex(p='tex/dial.png',N=2400):
    os.makedirs('tex',exist_ok=True)
    cols=['#0b1238','#2b1d55','#8f3557','#d98650','#e8cf98','#c48a2c','#9c2f1c','#2c1338']   # 8 pahar, from midnight, clockwise
    y,x=np.mgrid[0:N,0:N].astype(np.float32); x=(x+.5)/N*2-1; y=1-(y+.5)/N*2; a=(np.arctan2(x,y)/(2*np.pi))%1; r=np.hypot(x,y)
    C=np.array([[int(c[i:i+2],16) for i in(1,3,5)] for c in cols],np.float32); k=a*8; i=np.floor(k).astype(int)%8; u=k-np.floor(k)
    k2=a*8-.5; j=np.floor(k2).astype(int)%8; v=k2-np.floor(k2); v=(v*v*(3-2*v))[...,None]
    im=(C[j]**2*(1-v)+C[(j+1)%8]**2*v)**.5   # one continuous sky, midnight to midnight
    im=im*(1.12-.5*np.clip(r-.25,0,1)[...,None]**1.6)
    # hairline cloisonne wires
    d=np.minimum(u,1-u)*r*2*np.pi/8; w=(d<.0045)|(np.abs(r-.93)<.004)|(np.abs(r-.24)<.004)
    im[w]=(225,190,120); m=np.where(w,255,0).astype(np.uint8)
    Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save(p); Image.fromarray(m).save('tex/dialm.png')
def dialmat():
    m=mat('#ffffff',.16,0,coat=.18); nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; K=nt.links.new
    t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath('tex/dial.png')); K(t.outputs[0],b.inputs['Base Color'])
    q=N('ShaderNodeTexImage'); q.image=bpy.data.images.load(os.path.abspath('tex/dialm.png')); q.image.colorspace_settings.name='Non-Color'
    # enamel over engine turning: metallic below, clear coat above
    mx=N('ShaderNodeMath'); mx.operation='MULTIPLY_ADD'; mx.inputs[1].default_value=.35; mx.inputs[2].default_value=.62; K(q.outputs[0],mx.inputs[0]); K(mx.outputs[0],b.inputs['Metallic'])
    co=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); K(co.outputs['Object'],sp.inputs[0]); at=N('ShaderNodeMath'); at.operation='ARCTAN2'; K(sp.outputs[0],at.inputs[0]); K(sp.outputs[1],at.inputs[1])
    cb=N('ShaderNodeCombineXYZ'); K(sp.outputs[0],cb.inputs[0]); K(sp.outputs[1],cb.inputs[1]); ln=N('ShaderNodeVectorMath'); ln.operation='LENGTH'; K(cb.outputs[0],ln.inputs[0])
    wv=N('ShaderNodeMath'); wv.operation='MULTIPLY'; wv.inputs[1].default_value=34; K(ln.outputs['Value'],wv.inputs[0]); sn=N('ShaderNodeMath'); sn.operation='SINE'; K(wv.outputs[0],sn.inputs[0])
    an=N('ShaderNodeMath'); an.operation='MULTIPLY'; an.inputs[1].default_value=144; K(at.outputs[0],an.inputs[0]); s1=N('ShaderNodeMath'); s1.operation='MULTIPLY_ADD'; s1.inputs[1].default_value=1.0; K(sn.outputs[0],s1.inputs[0]); K(an.outputs[0],s1.inputs[2])
    s2=N('ShaderNodeMath'); s2.operation='SINE'; K(s1.outputs[0],s2.inputs[0]); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.4; bp.inputs['Distance'].default_value=.008; K(s2.outputs[0],bp.inputs['Height']); K(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=.3; b.inputs['Coat Roughness'].default_value=.22
    return m
def crystal():
    """thin anti-reflective sapphire: clear, with only a faint edge reflection"""
    m=bpy.data.materials.new('sapphire'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; K=nt.links.new
    o=N('ShaderNodeOutputMaterial'); t=N('ShaderNodeBsdfTransparent'); g=N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.0; g.inputs['Color'].default_value=(.75,.8,1,1)
    lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.12; mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.28; K(lw.outputs['Fresnel'],mu.inputs[0])
    x=N('ShaderNodeMixShader'); K(mu.outputs[0],x.inputs[0]); K(t.outputs[0],x.inputs[1]); K(g.outputs[0],x.inputs[2]); K(x.outputs[0],o.inputs[0]); return m
def leather(col='#4a2216'):
    m=mat(col,.5,coat=.15); nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; K=nt.links.new
    co=N('ShaderNodeTexCoord'); v=N('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=16; K(co.outputs['Object'],v.inputs['Vector'])
    r=N('ShaderNodeMapRange'); r.inputs[2].default_value=.09; K(v.outputs[0],r.inputs[0]); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.02; K(r.outputs[0],bp.inputs['Height']); K(bp.outputs[0],b.inputs['Normal']); return m
def face(M):
    """returns empties: dial, hands, case, glass, strap (front faces +z, radius 3)"""
    if not os.path.exists('tex/dial.png'): dialtex()
    E={}
    def L(n):
        e=bpy.data.objects.new(n,None); S.collection.objects.link(e); E[n]=e; return e
    d=L('dial'); R=2.86; n=200
    V=[(0,0,0)]+[(R*math.cos(TAU*i/n),R*math.sin(TAU*i/n),0) for i in range(n)]; F=[(0,i+1,(i+1)%n+1) for i in range(n)]
    uv=[]
    for f in F: uv+=[(V[j][0]/R/2+.5,V[j][1]/R/2+.5) for j in f]
    o=obj('dial',V,F,dialmat(),uv,False); o.parent=d
    gold=metal('#e6b566',.09)
    for i in range(8):   # applied markers at each pahar
        a=TAU*i/8; x,y=math.sin(a),math.cos(a); big=i%2==0
        q=box(.085,.52 if big else .3,.07,gold,.03,2); rr=2.36 if big else 2.47; q.location=(x*rr,y*rr,.05); q.rotation_euler.z=-a; q.parent=d
    for i in range(96):
        a=TAU*i/96; q=box(.012 if i%4 else .022,.09 if i%4 else .14,.012,gold,0,1); q.location=(math.sin(a)*2.76,math.cos(a)*2.76,.008); q.rotation_euler.z=-a; q.parent=d
    t=text('PAHAR','gilda.ttf',.24,gold,.012,.003,sp=1.3); t.location=(0,1.0,.02); t.parent=d
    h=L('hands')
    def hand(P,z,w=.05):
        o=curve2d([P],.05,.016,M['blue'],z); o.parent=h; return o
    E['hr']=hand([(-.05,-.35),(.05,-.35),(.045,.95),(.16,1.12),(.05,1.32),(0,1.62),(-.05,1.32),(-.16,1.12),(-.045,.95)],.16)
    E['mn']=hand([(-.045,-.45),(.045,-.45),(.05,1.4),(0,2.42),(-.05,1.4)],.25)
    E['sc']=hand([(-.018,-.7),(.018,-.7),(.008,2.55),(-.008,2.55)],.33); E['sc'].data.bevel_depth=.004; E['sc'].data.extrude=.008; E['sc'].data.offset=0; E['sc'].data.materials[0]=gold
    o=lathe(rnd([(0,.44),(.1,.44),(.12,.40),(.12,.1),(0,.1)],.02),gold,40); o.parent=h
    c=L('case'); st=metal('#d5d7da',.06); br=metal('#c3c6ca',.26,.7,'brush',1.2,.12)
    o=lathe(rnd([(2.86,.02),(2.95,.42),(3.02,.62),(3.22,.62),(3.46,.40),(3.52,.18)],.03),st,220); o.parent=c   # bezel
    o=lathe(rnd([(3.52,.18),(3.66,.05),(3.70,-.4),(3.62,-.85),(3.35,-1.0),(2.95,-1.02)],.05),br,220); o.parent=c
    for s in(-1,1):      # lugs
        for q in(-1,1):
            P=[(q*1.55,s*2.9),(q*2.22,s*2.6),(q*2.18,s*3.9),(q*2.05,s*4.45),(q*1.72,s*4.5),(q*1.58,s*4.1)]
            if s*q<0: P=P[::-1]
            o=curve2d([P],.62,.09,st,-.45); o.parent=c
    kn=curve2d([teeth(36,.0305,.7,.7)],.5,.04,st); kn.rotation_euler=(0,math.pi/2,0); kn.location=(3.98,0,-.35); kn.parent=c
    g=L('glass'); o=lathe([(0,.74),(1.2,.72),(2.2,.66),(2.8,.58),(2.98,.52),(2.98,.46),(2.75,.52),(2.2,.60),(1.2,.66),(0,.68)],crystal(),160); o.parent=g; o.visible_shadow=False
    sp=L('strap'); lm=leather(); th=mat('#c98a4a',.6)
    for s in(-1,1):
        V=[];F=[];K=30
        prof=[(-1.52,-.16),(-1.50,.02),(-1.38,.10),(0,.17),(1.38,.10),(1.50,.02),(1.52,-.16)]
        for i in range(K+1):
            u=i/K; Y=3.75+u*7.5; z=-.42-(u**1.7)*3.1; sc=1-.16*u
            V+=[(x*sc,s*Y,z+zz) for x,zz in prof]
        m=len(prof)
        F=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j)[::s] for i in range(K) for j in range(m-1)]
        o=obj('strap',V,F,lm); o.parent=sp
        for i in range(26):
            u=(i+.5)/26*.98; Y=3.95+u*7.3; z=-.42-(u**1.7)*3.1+.115
            for x in(-1.24,1.24):
                q=stroke([(x*(1-.16*u),s*(Y-.085),z),(x*(1-.16*u),s*Y,z+.025),(x*(1-.16*u),s*(Y+.085),z-.02)],[.022]*3,th,2); q.parent=sp
    return E
