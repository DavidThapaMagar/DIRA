"""Trees with real modelled leaves, shrubs, flowers and lawn tiles. All seeded, so nothing ever moves between frames."""
import numpy as np
from meshkit import MB
def leaves(m,c,nrm,L,W,col,r,mat='leaf',fold=.35):
    """each leaf is two folded quads; nrm = preferred facing"""
    n=len(c);a=r.normal(size=(n,3));a/=np.linalg.norm(a,axis=1,keepdims=True);k=nrm+r.normal(0,.55,(n,3));k/=np.linalg.norm(k,axis=1,keepdims=True);a=a-k*np.sum(a*k,1,keepdims=True);a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9;b=np.cross(k,a);s=r.uniform(.65,1.25,(n,1));l=L*s;w=W*s
    p0=c-a*l*.5;p1=c+a*l*.5-k*l*.12;q0=c-a*l*.05+b*w*.5+k*w*fold*.5;q1=c-a*l*.05-b*w*.5+k*w*fold*.5
    V=np.stack([p0,q0,p1,q1],1).reshape(-1,3);i=np.arange(n)[:,None]*4;F=np.concatenate([i+[0,2,1],i+[0,3,2]],1).reshape(-1,3);uv=np.tile(np.array([[0,0],[.5,.5],[1,0.]]),(2*n,1,1));m.raw(V,F,mat,np.repeat(col,2,0),uv)
def broadleaf(seed,H=8.2,nleaf=52000,wide=1.,leaf=.105,tone=(.095,.138,.036)):
    m=MB();r=np.random.default_rng(seed);tw=[]
    def br(p,d,l,rad,lev):
        n=6 if lev<2 else 4;P=[p];q=p.copy();dd=d.copy()
        for i in range(n): dd=dd+r.normal(0,.13 if lev else .05,3)+np.array([0,0,.05]);dd/=np.linalg.norm(dd);q=q+dd*l/n;P.append(q)
        P=np.array(P)
        if lev<3: m.tube(P,np.linspace(rad,rad*(.62 if lev else .5),n+1)*(1+.0*n),'bark',(2.2,2.2,2.2),[12,8,5][lev],False)
        if lev==3 or(lev==2 and l<.5): tw.extend(P[1:]);return
        for i in range([11,7,6][lev]):
            t=r.uniform(.30 if lev==0 else .25,1.0);k=min(int(t*n),n-1);o=P[k]+(P[k+1]-P[k])*(t*n-k);a=r.uniform(0,2*np.pi)+i*2.4;h=np.array([np.cos(a)*wide,np.sin(a)*wide,r.uniform(.05,.75)]);nd=dd*.35+h;nd/=np.linalg.norm(nd);br(o,nd,l*r.uniform(.42,.66)*(1.1-.35*t),rad*[.42,.5,.5][lev]*(1.1-.4*t),lev+1)
    for k in range(5): a=k*1.26;m.tube([np.array([np.cos(a)*.42,np.sin(a)*.42,-.08]),np.array([np.cos(a)*.22,np.sin(a)*.22,.10]),np.array([np.cos(a)*.08,np.sin(a)*.08,.45])],[.05,.11,.09],'bark',(2.2,2.2,2.2),7,False)
    br(np.array([0,0,-.1]),np.array([r.normal(0,.03),r.normal(0,.03),1.]),H*.66,.21,0);T=np.array(tw);c=T[r.integers(len(T),size=nleaf)]+r.normal(0,.15,(nleaf,3));cen=T.mean(0);v=c-cen;nr=v/np.linalg.norm(v,axis=1,keepdims=True)*.6+[0,0,.8]
    clump=.5+.5*np.sin(c[:,0]*2.1+seed)*np.sin(c[:,1]*2.4)*np.sin(c[:,2]*2.0);col=np.array(tone)*(.72+.45*clump[:,None])*r.uniform(.72,1.35,(nleaf,1));y=r.random(nleaf)<.07;col[y]*=np.array([1.7,1.25,.9]);leaves(m,c,nr,leaf,leaf*.72,col,r);return m
def conifer(seed,H=8.2):
    m=MB();r=np.random.default_rng(seed);m.tube([(0,0,-.1),(0,0,H*.5),(0,0,H)],[.17,.10,.015],'bark',(.8,.75,.7),9,False);C=[];N=[]
    for z in np.arange(.5,H-.1,.17):
        R=(1-z/H)**.85*2.05+.08
        for a in np.arange(0,6.28,6.28/max(5,int(9*(1-z/H)+4)))+r.uniform(0,6):
            L=R*r.uniform(.75,1.1);t=np.linspace(.08,1,max(3,int(L*9)));d=np.array([np.cos(a),np.sin(a),0]);p=np.outer(t*L,d)+np.c_[0*t,0*t,z-.38*L*t**1.5+.10*L*t**4];k=int(38);q=np.repeat(p,k,0)+r.normal(0,.055,(len(p)*k,3));C.append(q)
    C=np.concatenate(C);nr=C*np.array([1,1,0])*.4+[0,0,1.];leaves(m,C,nr,.115,.022,np.array([.032,.060,.030])*r.uniform(.65,1.35,(len(C),1)),r,fold=.1);return m
def bush(seed,n=2600,leaf=.034,tone=(.050,.085,.026),flower=None,tall=1.):
    m=MB();r=np.random.default_rng(seed);v=r.normal(size=(n,3));v/=np.linalg.norm(v,axis=1,keepdims=True);v[:,2]=np.abs(v[:,2]);R=(1+.10*np.sin(v[:,0]*7+seed)*np.sin(v[:,1]*6))*r.uniform(.72,1.0,n)**.4;c=v*R[:,None]*np.array([1,1,tall]);leaves(m,c,v,leaf/.36,leaf*.6/.36,np.array(tone)*(.55+.6*v[:,2:3])*r.uniform(.75,1.3,(n,1)),r,'leaf')
    for k in range(7): a=k*.9;m.tube([(0,0,-.1),(np.cos(a)*.45,np.sin(a)*.45,.5)],[.03,.015],'bark',(2.2,2.2,2.2),4,False)
    if flower is not None:
        k=46;u=r.normal(size=(k,3));u/=np.linalg.norm(u,axis=1,keepdims=True);u[:,2]=np.abs(u[:,2])*.8+.25
        for q in u: c=q*np.array([1,1,tall])*.98+r.normal(0,.055,(26,3));leaves(m,c,np.tile(q,(26,1)),.07,.06,np.array(flower)*r.uniform(.8,1.1,(26,1)),r,'petal')
    return m
def tuftgrass(seed):
    m=MB();r=np.random.default_rng(seed)
    for i in range(170):
        a=r.uniform(0,6.28);l=r.uniform(.7,1.25);b=r.uniform(.25,.9);d=np.array([np.cos(a),np.sin(a),0]);s=np.array([-d[1],d[0],0])*.012;t=np.linspace(0,1,5);p=np.outer(t**1.6*b*l*.7,d)+np.outer((t-.35*b*t**2.6)*l,[0,0,1]);w=(1-t**2)[:,None]+.05;V=np.r_[p-s*w,p+s*w];m.raw(V,[[k,k+1,k+6,k+5] for k in range(4)],'leaf',np.array([.115,.135,.05])*r.uniform(.7,1.3))
    return m
def lawn(seed,size,density):
    """one patch of individually bent blades"""
    m=MB();r=np.random.default_rng(seed);n=int(size*size*density);x,y=r.uniform(-size/2,size/2,(2,n));a=r.uniform(0,6.28,n);h=r.gamma(9,.0062,n)+.012;b=r.uniform(.15,.85,n)*h;w=r.uniform(.0028,.0052,n);d=np.c_[np.cos(a),np.sin(a),0*a];s=np.c_[-d[:,1],d[:,0],0*a]*w[:,None];o=np.c_[x,y,0*x-.004];z=np.array([0,0,1.])
    m1=o+d*(b*.35)[:,None]+z*(h*.62)[:,None];t=o+d*b[:,None]+z*(h*.94)[:,None];V=np.stack([o-s,o+s,m1+s*.75,m1-s*.75,t],1).reshape(-1,3);i=np.arange(n)[:,None]*5;col=np.array([.118,.150,.046])*r.uniform(.62,1.35,(n,1));dry=r.random(n)<.06;col[dry]=np.array([.24,.20,.095])*r.uniform(.7,1.1,(dry.sum(),1));m.raw(V,i+[0,1,2,3],'blade',col);m.raw(V[:0].reshape(-1,3) if False else V,i+[3,2,4],'blade',col*1.12);return m
