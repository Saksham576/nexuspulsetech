"""Pahar, a 17 second watch film. python film_pahar.py all | 40 120 200"""
from dial import *
CUT=[0,88,164,264,336,432]
state={}
def scene(k):
    reset(int(1600*Q),int(900*Q),40,'AgX - Medium High Contrast',0,'#0b0e16',.35); random.seed(1)
    S.cycles.glossy_bounces=4; s=state; s.clear(); s['k']=k
    if k<3: s['w']=build()
    if k in(0,1):
        s['L']=studio(); s['c']=camera(85 if k==0 else 70,.30 if k==0 else .3)
    if k==2:
        s['L']=studio(1.15); s['c']=camera(50,.5)
    if k in(3,4):
        s['E']=face(dict(blue=metal('#1f49d6',.14)))
        s['c']=camera(80 if k==3 else 55,.22 if k==3 else .7)
        s['key']=light((-8,3,5),(0,0,0),3.0,900,'#ffffff',sy=9); s['fill']=light((8,-3,6),(0,0,0),1.4,260,'#ffffff',sy=8); s['top']=light((0,9,5),(0,0,0),7,240,'#ffffff',sy=1.2)
        if k==3:   # no crystal in the macro, so nothing hides the enamel
            for o in s['E']['glass'].children: vis(o,False)
            next(o for o in bpy.data.objects if o.name.startswith('dial') and o.type=='MESH').data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=0
        if k==4:
            st=mat('#14141a',.62,0,bump=.25,bscale=3); g=plane(80,80,st); g.location=(0,0,-3.4); light((0,14,9),(0,6,-3),6,1500,'#ffb98a',sy=3); light((-12,-6,7),(0,-4,-1),5,420,'#8fb0ff',sy=3)
# light of the day, by pahar
DAY=['#3f5cff','#6a55ff','#ff7f8f','#ffb26b','#fff2d8','#ffd08a','#ff6a3a','#7a4bff']
def daycol(h):
    h=(h%1)*8-.5; i=math.floor(h); u=ss(.2,.8,h-i); return tuple(mix(a,b,u) for a,b in zip(lin(DAY[i%8])[:3],lin(DAY[(i+1)%8])[:3]))
def hands(E,day,sec):
    E['hr'].rotation_euler.z=-TAU*day; E['mn'].rotation_euler.z=-TAU*day*24; E['sc'].rotation_euler.z=-TAU*sec
def frame(f):
    k=max(i for i in range(5) if f>=CUT[i]); s=state
    if s.get('k')!=k: scene(k)
    s=state; c=s['c']; u=(f-CUT[k])/(CUT[k+1]-CUT[k]); t=f/24
    if k<3:
        w=s['w']; tick(w,t,.42 if k==0 else .6); bl=[w.bal,w.fork[0],w.esc,c]+[e for e,_,_ in w.rot]; b=w.ba
    if k==0:
        a=-1.05-.62*u; r=mix(3.1,2.7,u); look(c,(b[0]+r*math.cos(a),b[1]+r*math.sin(a),mix(2.0,2.75,u)),(b[0]+mix(.1,-.05,u),b[1]+.05,.86),focus=(b[0]+.28*math.cos(a),b[1]+.28*math.sin(a),.86))
        s['L'][0].location.x=-7+5*u; aim(s['L'][0],(0,0,0)); return bl
    if k==1:
        e=w.pos['e']; q=w.pos['f']; x=ss(0,1,u)
        P=mv((e[0]-.5,e[1]-2.7,1.75),(q[0]+1.6,q[1]-2.5,1.9),x); T_=mv((e[0]+.05,e[1]+.05,.3),(q[0]+.25,q[1]+.15,.5),x)
        look(c,P,T_); return bl
    if k==2:
        g=1-ss(.04,.80,u); order=dict(plate=-1.3,wheels=.15,balance=1.35,trainbridge=2.5,barrelbridge=3.2,cock=4.0)
        for n,z in order.items():
            o=w.layers[n]; gg=1-ss(.02+.1*(z+1.3)/5.3,.72+.12*(z+1.3)/5.3,u); o.location.z=z*gg; o.rotation_euler.z=.10*z*gg
        a=-1.15-.55*u; r=mix(17.5,8.8,ss(0,.9,u)); el=mix(.42,.86,ss(0,1,u))
        look(c,(r*math.cos(a)*math.cos(el),r*math.sin(a)*math.cos(el),r*math.sin(el)+.9*g),(0,0,.3+2.0*g)); return bl+list(w.layers.values())
    E=s['E']
    if k==3:
        d=mix(.27,.34,u); hands(E,d,.36+u*3/60*1.0)
        x=ss(0,1,u); look(c,mv((4.0,-3.5,2.3),(3.2,-4.3,3.0),x),mv((1.35,.35,.05),(.75,-.35,.05),x))
        kx=mix(-9,4,u); s['key'].location=(kx,5.5,3.4); aim(s['key'],(1,0,0)); s['key'].data.color=(1,.80,.62); s['key'].data.energy=560; s['top'].data.energy=0; s['fill'].data.color=(.5,.6,1); s['fill'].data.energy=130
        return [E['sc'],E['mn'],c]
    # one whole day passes over the watch
    x=ss(0,.72,u); day=mix(-.02,.80,x); hands(E,day,.13+u*.066); col=daycol(day); s['key'].data.color=col; s['top'].data.color=tuple(.5*q+.5 for q in col)
    A=mix(-2.6,.55,x); s['key'].location=(7.5*math.sin(A),7.5*math.cos(A)*.5+2.4,5.2); aim(s['key'],(0,0,0)); s['key'].data.energy=1150
    a=-1.95+.42*ss(0,1,u); r=mix(13.2,22,ss(0,1,u)); el=mix(.92,1.08,ss(0,1,u))
    look(c,(r*math.cos(a)*math.cos(el),r*math.sin(a)*math.cos(el),r*math.sin(el)),(mix(0,3.3,ss(.35,1,u)),0,0),focus=(0,0,.2)); return [E['mn'],E['sc'],c]
run('pahar',CUT[-1],frame)
