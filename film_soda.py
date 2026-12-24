"""Goli soda, a 12 second vertical ad."""
from lib import *
TAU=2*math.pi; CUT=[0,66,132,196,300]; state={}
LEMON='#f3e23a'
def pro(H=5.0):
    """Codd-neck bottle: outer profile"""
    P=[(0,.10),(.55,.02),(.78,0),(.90,.10),(.92,.30),(.92,2.55),(.90,2.80),(.74,3.10),(.50,3.32),(.40,3.44),(.385,3.52),(.42,3.62),(.56,3.78),(.60,3.95),(.60,4.22),(.54,4.40),(.44,4.52),(.41,4.62),(.41,4.72),(.47,4.76),(.485,4.82),(.485,4.96),(.44,5.02)]
    return P
def smoothp(P,n=140):
    from mathutils import geometry
    P=[Vector((a,b,0)) for a,b in P]; out=[]
    for i in range(len(P)-1):
        p0=P[max(0,i-1)];p1=P[i];p2=P[i+1];p3=P[min(len(P)-1,i+2)]
        for j in range(8):
            t=j/8; m1=(p2-p0)*.35; m2=(p3-p1)*.35
            q=p1*(2*t**3-3*t*t+1)+m1*(t**3-2*t*t+t)+p2*(-2*t**3+3*t*t)+m2*(t**3-t*t); out.append((max(0,q.x),q.y))
    out.append((P[-1].x,P[-1].y)); return out
def bottle(m):
    o=smoothp(pro()); th=.085; inn=[(max(0,r-th),max(z,.17)) for r,z in o]
    # pinch dents that hold the marble
    n=120; prof=o+[(.40,5.03)]+inn[::-1]; no=len(o); V=[];F=[]
    for i,(r,z) in enumerate(prof):
        for j in range(n):
            a=TAU*j/n; d=.13*math.exp(-((z-3.55)/.10)**2)*max(0,math.cos(a+math.pi/2))**6; q=max(0,r-d); V.append((q*math.cos(a),q*math.sin(a),z))
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]
    b=obj('bottle',V,F,m); b.visible_shadow=False; return b
def rin(z):
    o=state['prof']
    for (r0,z0),(r1,z1) in zip(o,o[1:]):
        if z0<=z<=z1 and z1>z0: return r0+(r1-r0)*(z-z0)/(z1-z0)-.083
    return .4
def soda(level,t,amp,m):
    n=80; V=[]; Z=list(np.linspace(.18,level,60)); rs=list(np.linspace(1,0,16))[1:]
    for z in Z:
        r=rin(z)
        for j in range(n): V.append((r*math.cos(TAU*j/n),r*math.sin(TAU*j/n),z))
    R=rin(level)
    for q in rs:
        for j in range(n):
            a=TAU*j/n;x,y=q*R*math.cos(a),q*R*math.sin(a); V.append((x,y,level+amp*(math.sin(14*x+t*15)+math.sin(17*y-t*13))*(1-q**4)))
    b=[]; 
    for j in range(n): b.append((0,0,.18))
    V=b+V; N=len(V)//n
    return obj('soda',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(N-1) for j in range(n)],m)
def blobs(L,m,seg=12,rg=7,name='bub'):
    V=[];F=[]
    for x,y,z,s in L:
        b=len(V)
        for j in range(rg+1):
            e=-math.pi/2+math.pi*j/rg
            for k in range(seg): p=TAU*k/seg; V.append((x+s*math.cos(e)*math.cos(p),y+s*math.cos(e)*math.sin(p),z+s*math.sin(e)))
        F+=[(b+j*seg+k,b+j*seg+(k+1)%seg,b+(j+1)*seg+(k+1)%seg,b+(j+1)*seg+k) for j in range(rg) for k in range(seg)]
    return obj(name,V,F,m)
def bubbles(t,level,n,m,speed=1.0,seed=5):
    R=random.Random(seed); L=[]
    for i in range(n):
        a=R.random()*TAU; q=R.random()**.5; s=.010+.026*R.random()**2; v=(.9+s*26)*speed; z=.2+((R.random()*level+v*t)%(level-.2)); r=rin(z)*.94*q
        L.append((r*math.cos(a)+.012*math.sin(9*t+i),r*math.sin(a),z,s*(.7+.5*z/level)))
    return blobs(L,m)
def cond(n,seed,m,zr=(.15,3.05)):
    """condensation: beads on the outside, larger ones have run"""
    R=random.Random(seed); V=[];F=[]; seg,rg=12,5
    o=state['prof']
    def ro(z): return rin(z)+.083
    for _ in range(n):
        z=R.uniform(*zr); a=R.random()*TAU; s=.008+.040*R.random()**4; r=ro(z); st=1+.5*R.random()*(s>.03)
        c=Vector((r*math.cos(a),r*math.sin(a),z)); nn=Vector((math.cos(a),math.sin(a),0)); ta=Vector((-math.sin(a),math.cos(a),0)); up=Vector((0,0,1)); b=len(V)
        for j in range(rg+1):
            e=math.pi/2*j/rg
            for k in range(seg): p=TAU*k/seg; V.append(c+ta*s*math.cos(e)*math.cos(p)+up*s*st*math.cos(e)*math.sin(p)+nn*s*.55*math.sin(e))
        F+=[(b+j*seg+k,b+j*seg+(k+1)%seg,b+(j+1)*seg+(k+1)%seg,b+(j+1)*seg+k) for j in range(rg) for k in range(seg)]
    return obj('cond',V,F,m)
def spray(t,n,seed,m,at=(0,0,5.0)):
    R=random.Random(seed); L=[]
    for i in range(n):
        t0=R.random()**2*.22; q=t-t0
        if q<=0: continue
        a=R.random()*TAU; th=abs(R.gauss(0,.26)); v=R.uniform(5,11.5)*(1-.4*th); k=1.4; d=(1-math.exp(-k*q))/k
        x,y,z=v*math.sin(th)*math.cos(a)*d,v*math.sin(th)*math.sin(a)*d,v*math.cos(th)*d-4.6*q*q; L.append((at[0]+x,at[1]+y,at[2]+z,0.012+.075*R.random()**3))
    return blobs(L or [(0,0,-9,.01)],m,10,6,'spray')
def lemon():
    m=mat('#ffd31f',.32,coat=.5,sss=.25,sssr=.1,bump=.6,bscale=16); pr=[(.0,-1.22),(.13,-1.2),(.2,-1.1)]+[(.86*math.sin(a)**.85+.02,-1.0*math.cos(a)) for a in np.linspace(.26,math.pi-.26,30)]+[(.2,1.1),(.12,1.17),(0,1.18)]; return lathe(pr,m,72)
def slice_():
    N=512; y,x=np.mgrid[0:N,0:N]/N*2-1; r=np.hypot(x,y); a=np.arctan2(y,x); k=(a/TAU*9)%1; e=np.minimum(k,1-k)*r*TAU/9
    im=np.ones((N,N,3))*[250,214,44]; pulp=(r<.80)&(e>.028)&(r>.07); im[r<.90]=[255,248,214]; g=np.sin(a*70+4*np.sin(r*13))*.5+.5; im[pulp]=(np.array([250,218,70])*(1-g[...,None]*.25)+np.array([255,240,150])*g[...,None]*.25)[pulp]
    from PIL import Image; Image.fromarray(im.astype(np.uint8)).save(f'tex/le{os.getpid()}.png')
    m=mat('#ffffff',.18,coat=.9,sss=.35,sssr=.12,img=os.path.abspath(f'tex/le{os.getpid()}.png')); n=96; g=.07
    V=[(math.cos(TAU*i/n)*.8,math.sin(TAU*i/n)*.8,z) for z in(-g,g) for i in range(n)]; F=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    uv=[]
    for f in F: uv+=[(V[j][0]/1.6+.5,V[j][1]/1.6+.5) for j in f] if len(f)>4 else [(.02,.5)]*4
    return obj('slice',V,F,m,uv,False)
def scene(k):
    reset(int(1080*Q),int(1920*Q),44,'AgX - Medium High Contrast',.05,'#bfe9e2',.28); s=state; s.clear(); s['k']=k; s['prof']=smoothp(pro()); s['tmp']=[]
    S.cycles.max_bounces=12; S.cycles.transmission_bounces=12; S.cycles.transparent_max_bounces=16
    bg=mat('#07767a',.5); cyc(bg,40,7,40,5)
    gl=mat('#dff5ea',0,0,1,1.5); s['b']=bottle(gl); s['w']=mat('#ffffff',0,0,1,1.33); s['bub']=mat('#ffffff',0,0,1,1.0/1.33)
    s['soda']=mat('#fff6a8',0,0,1,1.33,absorb=('#ffd822',.85)); s['cond']=cond(1500,3,s['w'])
    s['marble']=ball(.285,mat('#1fae8e',0,0,.85,1.5,coat=1),56); s['ring']=lathe(rnd([(.40,4.86),(.33,4.86),(.33,4.95),(.40,4.95)],.02),mat('#e4371f',.4),60)
    # painted label, straight on the glass
    from PIL import Image,ImageDraw,ImageFont
    W,H=2400,760; im=Image.new('RGBA',(W,H),(255,255,255,0)); d=ImageDraw.Draw(im); F2=ImageFont.truetype('fonts/rozha.ttf',330); 
    d.rounded_rectangle((330,60,1470,700),320,fill=(228,55,31,255)); d.rounded_rectangle((352,82,1448,678),300,outline=(255,240,200,255),width=9)
    d.text((900,330),'Phataka',font=ImageFont.truetype('fonts/rozha.ttf',225),fill=(255,243,205,255),anchor='mm'); d.text((900,530),'NIMBU GOLI SODA',font=ImageFont.truetype('fonts/bigs.ttf',88),fill=(255,214,60,255),anchor='mm'); im.save(f'tex/ph{os.getpid()}.png')
    lm=mat('#ffffff',.35,coat=.3,img=os.path.abspath(f'tex/ph{os.getpid()}.png'),alpha=True); n=160; r=.9235; V=[(r*math.cos(TAU*i/n),r*math.sin(TAU*i/n),z) for z in(.72,2.42) for i in range(n+1)]
    F=[(i,i+1,n+2+i,n+1+i) for i in range(n)]; uv=[]
    for i in range(n): uv+=[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)]
    o=obj('label',V,F,lm,uv); o.rotation_euler.z=-math.pi/2-TAU*.375
    light((-5,-2,6),(0,0,2.6),1.6,330,'#ffffff',sy=7); light((5.5,1,5),(0,0,2.6),1.0,260,'#fff0c0',sy=8); q=light((0,4.6,2.6),(0,0,2.6),3.4,165,'#fff0a8',sy=5.2); q.visible_camera=False; q.visible_transmission=True; light((2,-8,7),(0,0,1.6),4,330,'#fff4dc'); light((-1,3,9),(0,5,3),3,420,'#d9fff6')
    R=random.Random(4)
    if k in(0,3):
        for i,(x,y,z,r) in enumerate([(-1.95,.9,.86,1.2),(1.85,1.5,.86,.3),(-1.1,2.6,.86,2.2)]): q=lemon(); q.location=(x,y,z); q.rotation_euler=(math.pi/2,.2,r)
        for x,y,rz in[(1.35,-.85,.4),(1.95,-.55,1.4)]: q=slice_(); q.location=(x,y,.075 if x<1.5 else .20); q.rotation_euler=(0,0 if x<1.5 else -.28,rz)
        drp=[(R.uniform(-3,3),R.uniform(-2.6,1.5),.0,.015+.05*R.random()**3) for _ in range(260)]; b=blobs(drp,s['w'],14,7); b.scale.z=.55
    s['c']=camera({0:62,1:85,2:80,3:60}[k],{0:.35,1:.32,2:.30,3:.5}[k])
def frame(f):
    k=max(i for i in range(4) if f>=CUT[i]); s=state
    if s.get('k')!=k: scene(k)
    s=state; c=s['c']; u=(f-CUT[k])/(CUT[k+1]-CUT[k]); t=(f-CUT[k])/24
    for o in s['tmp']: bpy.data.objects.remove(o,do_unlink=True)
    s['tmp']=[]; mb=s['marble']; up=4.74; T=lambda *o: s['tmp'].extend(o)
    if k==0:    # closed bottle, glide down the wet glass
        T(soda(3.05,t,.0,s['soda']),bubbles(t*.25,3.05,60,s['bub'])); mb.location=(0,0,up); s['ring'].location.z=0
        a=mix(-1.95,-1.62,ss(0,1,u)); look(c,(5.6*math.cos(a),5.6*math.sin(a),mix(3.6,2.3,ss(0,1,u))),(0,0,mix(3.9,1.75,ss(0,1,u))),focus=(0,-.92,2)); return [c]
    if k==1:    # push: the marble drops
        T0=.95; q=t-T0; z=up
        if q>0: z=max(3.86,up-9*q*q) if q<.33 else 3.86+.10*abs(math.sin((q-.33)*13))*math.exp(-4*(q-.33))
        x=.0 if q<.33 else .16*math.sin((q-.33)*7)*math.exp(-1.6*(q-.33)); mb.location=(x,0,z); mb.rotation_euler=(q*4 if q>0 else 0,.3,0)
        T(soda(3.05+.12*ss(T0,T0+.5,t),t,.02*ss(T0,T0+.2,t),s['soda']),bubbles(t*(.3 if q<0 else .3)+max(0,q)*1.6,3.05,60+int(380*ss(T0,T0+.5,t)),s['bub']))
        if q>0: T(spray(q,1100,8,s['w']))
        # thumb plunger
        if 'pl' not in s: s['pl']=lathe(rnd([(0,5.75),(.55,5.75),(.62,5.5),(.62,5.16),(.30,5.12),(.27,4.95),(0,4.95)],.07),mat('#e4371f',.3,coat=.6),72)
        s['pl'].location.z=1.1*(1-ss(.35,.8,t))-.16*ss(.86,.95,t)+7*ss(1.05,1.5,t)**2
        a=-1.62+.12*u; look(c,(4.6*math.cos(a),4.6*math.sin(a),4.75),(0,0,4.35),focus=(0,-.45,4.4)); return [c,mb,s['pl']]
    if k==2:    # inside the fizz
        T(soda(3.12,t,.02,s['soda']),bubbles(t*1.5+3,3.12,620,s['bub'])); mb.location=(.1*math.sin(t*5),0,3.87); mb.rotation_euler=(t*3,0,t)
        a=mix(-1.45,-1.75,u); look(c,(3.6*math.cos(a),3.6*math.sin(a),mix(2.5,3.6,ss(0,1,u))),(0,0,mix(2.6,3.55,ss(0,1,u))),focus=(0,-.62,3.0)); return [c,mb]
    T(soda(3.08,t,.006*(1-u),s['soda']),bubbles(t*.7+9,3.08,260,s['bub'])); mb.location=(0,-.05,3.86)
    a=mix(-1.40,-1.60,ss(0,1,u)); r=mix(9.0,10.4,ss(0,.8,u)); look(c,(r*math.cos(a),r*math.sin(a),3.0),(0,0,mix(2.7,3.15,ss(0,.8,u))),focus=(0,-.92,2)); return [c]
run('phataka',CUT[-1],frame)
