"""python3 still.py name:p:view[:w:h] ...   stills of the DiRa house. views below; 'film' uses the film camera"""
import sys,os,time,numpy as np,bpy
import scene as S,layout as L,statics as T,parts as P
from meshkit import MB
VIEW=dict(hero=((-17,-25,11.5),(-1.2,-1,3.2),35),front=((-13,-24,7.5),(-1.5,-1,3.3),35),roof=((-9.5,-13.5,12.0),(-1.8,-1.2,6.3),40),metal=((-7.6,-11.5,6.2),(-2.2,-4.6,3.1),42),flat=((15.5,-15.5,9.5),(6.6,-1.8,2.8),40),gutter=((-1.2,-10.8,4.0),(1.6,-4.4,5.2),45),siding=((-3.5,-13.0,3.2),(1.4,-4.6,3.4),42),fence=((-23,-11.5,3.2),(-13.5,-1.5,1.5),36),chimney=((-7.6,-7.2,10.2),(-3.2,-1.0,7.5),50))
def commercial():
    "low-rise commercial building with a flat membrane roof, shown only in the services area"
    m=MB();W,D,H,PT=17.0,11.0,5.2,6.0;Z=np.array([0,0,1.]);col=(.86,.85,.82);dk=(.10,.115,.135)
    m.bx(-90,90,-90,90,-.5,-.12,'grass',(.86,.76,.82));m.bx(-40,40,-34,-D-3,-.4,-.05,'concrete',(.36,.37,.38));m.bx(-W-4,W+4,-D-3,D+3,-.4,.02,'concrete',(1.0,.98,.95))
    for k in range(-9,10): m.bx(k*3-.06,k*3+.06,-D-10,-D-4.6,-.05,-.04,'paint',(.95,.95,.95))
    m.bx(-W,W,-D+.25,D,0,H-.02,'paint',col)
    for a,b,c,d in((-W,W,-D,-D+.3),(-W,W,D-.3,D),(-W,-W+.3,-D,D),(W-.3,W,-D,D)): m.bx(a,b,c,d,H-.1,PT,'paint',col);m.bx(a-.05,b+.05,c-.05,d+.05,PT,PT+.06,'metal',P.BRZ)
    m.bx(-W+.3,W-.3,-D+.3,D-.3,H-.02,H,'membrane',(.90,.91,.91))
    for i in range(1,8): y=-D+.3+i*(2*D-.6)/8;m.bx(-W+.3,W-.3,y-.06,y+.06,H,H+.006,'membrane',(.80,.82,.83))
    for x,y,s in((-9,2,1),(-1,3.5,1.2),(8,1,1)): m.bx(x-1.3*s,x+1.3*s,y-.9*s,y+.9*s,H,H+.25,'metal',(.3,.31,.32));m.bx(x-1.2*s,x+1.2*s,y-.8*s,y+.8*s,H+.25,H+1.4*s,'paint',(.70,.72,.72));m.tube([(x,y,H+1.4*s),(x,y,H+1.52*s)],.5*s,'metal',(.2,.21,.22),20)
    for x,y in((-13,-5),(-5,-6),(4,-6),(12,-5)): m.bx(x-.7,x+.7,y-.7,y+.7,H,H+.28,'metal',(.55,.56,.57));m.bx(x-.62,x+.62,y-.62,y+.62,H+.28,H+.34,'glass',(1,1,1))
    for i in range(6):
        a=-W+1.0+i*5.45;m.bx(a,a+4.75,-D-.02,-D+.3,.1,3.3,'glass',(1,1,1));m.bx(a-.7,a,-D-.14,-D+.3,0,3.9,'stone',(1.05,1.0,.95))
        for k in range(4): m.bx(a+k*4.75/3-.04,a+k*4.75/3+.04,-D-.08,-D,.1,3.3,'metal',T.BLK)
        m.bx(a,a+4.75,-D-.08,-D,2.45,2.53,'metal',T.BLK);m.bx(a-.1,a+4.85,-D-1.5,-D,3.42,3.6,'steel',dk)
    m.bx(W-.7,W+.02,-D-.14,-D+.3,0,3.9,'stone',(1.05,1.0,.95));m.bx(-W-.03,W+.03,-D-.05,-D+.2,3.9,PT-.0,'steel',dk)
    for i in range(80): x=-W+i*2*W/80;m.bx(x,x+.03,-D-.08,-D,3.9,PT,'steel',dk)
    for y in np.arange(-8,9,4.0): m.bx(-W-.02,-W+.1,y-1,y+1,1.2,3.2,'glass',(1,1,1))
    r=np.random.default_rng(6)
    for x in np.arange(-15,16,5.45): T.shrub(m,x+1.2,-D-2.2,.45,r)
    return m
def scene(p,view):
    bpy.ops.wm.read_factory_settings(use_empty=True);M=S.materials(S.ALL,True)
    if view=='com':
        commercial().obj('Com',M);S.daylight();S.camera((-29,-31,17.5),(-1.5,-2,3.0),36)
        for i in range(3):
            m=MB();T.tree(m,40+i,1500,.50);o=m.obj(f'T{i}',M);o.location=(0,-900,0)
            for j in range(9): q=bpy.data.objects.new('t',o.data);bpy.context.scene.collection.objects.link(q);k=j*3+i;q.location=(-46+k*3.9,24+6*np.sin(k*2.3)+k%3*5,-.2);q.scale=(.95+.25*np.sin(k),)*3;q.rotation_euler=(0,0,k)
        return
    h=T.house();T.hood(h);r=np.random.default_rng(4)
    for i,(x,y,s) in enumerate(T.BASE_SHRUBS): T.shrub(h,x,y,s,r,z=.03)
    h.obj('Static',M);P.seated(B,p).obj('Parts',M);tv=[]
    for i in range(3): m=MB();T.tree(m,40+i,1500,.50);o=m.obj(f'T{i}',M);o.location=(0,-900,0);tv.append(o)
    for i,(x,y,ht,k) in enumerate(T.TREES): o=bpy.data.objects.new('t',tv[k].data);bpy.context.scene.collection.objects.link(o);o.location=(x,y,float(L.gz(x,y)));o.scale=(ht/8.2,)*3;o.rotation_euler=(0,0,i*2.1)
    S.daylight()
    if view=='film': S.camera(L.CAMP(p),L.CAMT(p),float(L.LENS(p)))
    else: S.camera(*VIEW[view])
if __name__=='__main__':
    B=P.build()
    for a in sys.argv[1:]:
        q=a.split(':');t=time.time();scene(float(q[1]),q[2]);w,h=(int(q[3]),int(q[4])) if len(q)>3 else (1600,1000);S.render(os.path.join(S.HERE,'..','renders',q[0]+'.png'),w,h,int(q[5]) if len(q)>5 else 40);print('DONE',a,round(time.time()-t),flush=True)
