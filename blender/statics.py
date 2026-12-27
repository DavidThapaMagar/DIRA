"""Everything that never moves: structure, windows, stone, wood, neighbourhood."""
import numpy as np
from layout import *
from meshkit import MB
BLK=(.025,.027,.03); WD=(.84,1.0,1.18); TR=(.90,.89,.86); WRAP=(.80,.82,.80); Z=np.array([0,0,1.])
def lb(m,w,s0,s1,z0,z1,p0,p1,mat,col):
    """box in wall space: s along, z up, p out of the wall"""
    s0,s1=sorted((s0,s1));p0,p1=sorted((p0,p1));o=w['o'];c=o+w['d']*(s0+s1)/2+w['n']*(p0+p1)/2+Z*(z0+z1)/2;ax=0 if abs(w['d'][0])>.5 else 1;sz=[p1-p0,p1-p0,z1-z0];sz[ax]=s1-s0;m.box(c,sz,mat,col)
def W3(w,q,p): q=np.asarray(q);return w['o']+np.outer(q[:,0],w['d'])+np.outer(q[:,1],Z)+w['n']*p
WD_={w['name']:w for w in W}
def window(m,w,o,nv=1,nh=0):
    s0,s1,z0,z1=o;f=.06
    lb(m,w,s0,s1,z0,z1,-.10,-.06,'glass',(1,1,1))
    for q in((s0,s0+f,z0,z1),(s1-f,s1,z0,z1),(s0,s1,z0,z0+f),(s0,s1,z1-f,z1)): lb(m,w,*q,-.10,.02,'metal',BLK)
    for i in range(1,nv+1): c=s0+(s1-s0)*i/(nv+1);lb(m,w,c-.025,c+.025,z0,z1,-.07,-.0,'metal',BLK)
    for i in range(1,nh+1): c=z0+(z1-z0)*i/(nh+1);lb(m,w,s0,s1,c-.018,c+.018,-.07,-.02,'metal',BLK)
def house():
    m=MB()
    for x0,x1,y0,y1 in((AX0,AX1,AY0,AY1),(BX-BW,BX+BW,BF,AY0),(GX0,GX1,GY0,GY1),(HX-HW,HX+HW,HF,GY0),(FX0,FX1,FY0,FY1)): m.bx(x0-.02,x1+.02,y0-.02,y1+.02,-.3,.2,'concrete',(.80,.79,.77))
    for w in W:   # sheathing behind the siding
        ss=sorted({w['poly'][:,0].min(),w['poly'][:,0].max(),*[v for o in w['ops'] for v in o[:2]]});zs=sorted({w['poly'][:,1].min(),w['poly'][:,1].max(),*[max(v,w['poly'][:,1].min()) for o in w['ops'] for v in o[2:]]})
        for a,b in zip(ss,ss[1:]):
            for c,d in zip(zs,zs[1:]):
                if any(o[0]<(a+b)/2<o[1] and o[2]<(c+d)/2<o[3] for o in w['ops']) or d-c<1e-3: continue
                q=rect(w['poly'],a,b,c,d)
                if len(q)>2: m.poly(W3(w,q,0),'paint',WRAP,.12,-w['n'])
    for n,ops in(('A',WINS['A']),('B',WD_['B']['ops']),('AL',WD_['AL']['ops']),('AR',WD_['AR']['ops']),('GL',WD_['GL']['ops'])):
        for o in ops: window(m,WD_[n],o,2 if o[1]-o[0]>2 else 1,1 if o[2]>3 else 0)
    a=WD_['A'];d=WINS['DOOR'];lb(m,a,d[0]+.05,d[1]-.05,d[2],d[3]-.05,-.10,-.05,'wood',(.72,.80,.90));lb(m,a,d[1]-.2,d[1]-.16,1.0,1.55,-.05,.0,'metal',BLK)
    for q in((d[0],d[0]+.05,d[2],d[3]),(d[1]-.05,d[1],d[2],d[3]),(d[0],d[1],d[3]-.05,d[3])): lb(m,a,*q,-.10,.02,'metal',BLK)
    lb(m,a,d[0]+.2,d[1]-.35,1.3,2.25,-.052,-.045,'glass',(1,1,1))
    # garage door: warm wood with a glazed top row
    h=WD_['H'];g=h['ops'][0]
    for i in range(4):
        for j in range(4):
            x0=g[0]+(g[1]-g[0])*j/4+.02;x1=g[0]+(g[1]-g[0])*(j+1)/4-.02;z0=.02+i*.605;lb(m,h,x0,x1,z0,z0+.59,-.10,-.06,'wood',WD);
            if i==3: lb(m,h,x0+.08,x1-.08,z0+.10,z0+.49,-.07,-.05,'glass',(1,1,1))
            else: lb(m,h,x0+.08,x1-.08,z0+.08,z0+.51,-.07,-.048,'wood',(.72,.86,1.0))
    for q in((g[0]-.09,g[0],0,2.54),(g[1],g[1]+.09,0,2.54),(g[0]-.09,g[1]+.09,2.45,2.56)): lb(m,h,*q,-.1,.03,'metal',BLK)
    # stone wainscot + caps
    def stone(w,s0,s1):
        lb(m,w,s0,s1,-.1,.90,-.02,.085,'stone',(1.15,1.1,1.05));lb(m,w,s0-.01,s1+.01,.90,.96,-.02,.115,'concrete',(.85,.83,.8))
    stone(WD_['B'],-.08,2*BW+.08);stone(WD_['BL'],0,1.3);stone(WD_['BR'],0,1.3);stone(h,-.08,.31);stone(h,4.69,5.08);stone(WD_['HLs'],0,.5);stone(WD_['HRs'],0,.5)
    # timber gable accents
    for w,cx,hw,base,ridge in((WD_['B'],BW,BW,AE-.1,BR),(h,HW,HW,GE-.1,HR)):
        q=[(0,base),(2*hw,base),(2*hw,base+.1),(hw,ridge-.02),(0,base+.1)];m.poly(W3(w,q,-.02),'wood',(.86,1.02,1.22),.10,-w['n']);lb(m,w,-.02,2*hw+.02,base-.02,base+.12,-.02,.045,'paint',TR)
        s=.16
        while s<2*hw: lb(m,w,s-.006,s+.006,base+.12,base+.1+(hw-abs(s-hw))*P23-.02,-.02,-.012,'metal',(.12,.08,.05));s+=.16
        for k in range(5): lb(m,w,hw-.22,hw+.22,ridge-1.0+k*.085,ridge-.95+k*.085,-.02,.015,'metal',BLK)
        lb(m,w,hw-.27,hw+.27,ridge-1.05,ridge-.54,-.02,.0,'metal',BLK)
    # porch: slab, step, posts on stone piers, beam
    m.bx(-5.5,.6,-5.6,AY0,-.3,.2,'concrete',(.92,.90,.86));m.bx(-3.4,-1.5,-6.0,-5.6,-.3,.08,'concrete',(.92,.90,.86))
    for x in(-5.2,-3.75,-1.05,.3): m.bx(x-.2,x+.2,-5.62,-5.22,.0,.95,'stone',(1.15,1.1,1.05));m.bx(x-.23,x+.23,-5.65,-5.19,.95,1.01,'concrete',(.85,.83,.8));m.bx(x-.09,x+.09,-5.51,-5.33,1.01,2.78,'wood',WD)
    m.bx(-5.45,.55,-5.52,-5.32,2.74,2.95,'wood',WD);m.bx(-5.47,.58,-5.5,AY0,2.90,2.92,'wood',(1.2,1.2,1.2))
    # flat-roof extension with timber cladding
    E=[dict(o=np.array([FX0,FY0,0.]),d=np.array([1.,0,0]),n=np.array([0,-1.,0]),L=FX1-FX0,ops=[(1.0,3.8,.25,2.5)]),dict(o=np.array([FX1,FY0,0.]),d=np.array([0,1.,0]),n=np.array([1.,0,0]),L=FY1-FY0,ops=[(1.6,3.9,.9,2.4)]),dict(o=np.array([FX1,FY1,0.]),d=np.array([-1.,0,0]),n=np.array([0,1.,0]),L=FX1-FX0,ops=[])]
    for w in E:
        w['poly']=np.array([(0,.2),(w['L'],.2),(w['L'],FP),(0,FP)]);ss=sorted({0,w['L'],*[v for o in w['ops'] for v in o[:2]]});zs=sorted({.2,FP,*[v for o in w['ops'] for v in o[2:]]})
        for a_,b in zip(ss,ss[1:]):
            for c,d_ in zip(zs,zs[1:]):
                if not any(o[0]<(a_+b)/2<o[1] and o[2]<(c+d_)/2<o[3] for o in w['ops']): lb(m,w,a_,b,c,d_,-.16,0,'wood',(.88,1.05,1.26))
        s=.18
        while s<w['L']: 
            if not any(o[0]<s<o[1] for o in w['ops']): lb(m,w,s-.007,s+.007,.2,FP,0,.004,'metal',(.12,.08,.05))
            s+=.18
        for o in w['ops']: window(m,w,o,2 if o[1]-o[0]>2.3 else 1)
    m.bx(FX0,FX1-.16,FY0+.16,FY1-.16,FZ-.25,FZ-.02,'osb',(.7,.68,.65))
    # chimney
    x0,x1,y0,y1,zt=CH;m.bx(x0,x1,y0,y1,5.0,zt,'stone',(1.1,1.05,1.0));m.bx(x0-.08,x1+.08,y0-.08,y1+.08,zt,zt+.11,'concrete',(.85,.83,.8));m.tube([((x0+x1)/2,(y0+y1)/2,zt+.1),((x0+x1)/2,(y0+y1)/2,zt+.42)],.14,'metal',BLK,14)
    # rafters show where decking opens
    for P in PL:
        u=.12
        while u<P.L-.10:
            q=clip(P.poly,[(1,0,-(u-.02)),(-1,0,u+.02)])
            if len(q)>2 and np.ptp(q[:,1])>.15: a_,b=q[:,1].min(),q[:,1].max();m.box(P.at(u,(a_+b)/2,-.075),(.045,b-a_-.06,.13),'lumber',np.array([1,.97,.92])*(.85+.25*((u*7.3)%1)),np.c_[P.u,P.v,P.n])
            u+=.5
    m.bx(AX0+.1,AX1-.1,AY0+.1,AY1-.1,5.3,5.42,'fabric',(.80,.66,.56));m.bx(GX0+.1,GX1-.1,GY0+.1,GY1-.1,2.6,2.7,'fabric',(.80,.66,.56))
    for x,y in((HX-HW+.2,HF-.02),(HX+HW-.2,HF-.02),(-3.15,AY0-.02),(-1.65,AY0-.02)): m.bx(x-.05,x+.05,y-.13,y,1.95 if y>-5 else 1.75,2.25 if y>-5 else 2.05,'metal',BLK)
    # hard landscape near the house shares its soft shading
    for i in range(5): y1=HF-.05-i*2.35;m.bx(-11.0,-6.5,y1-2.33,y1,-.4,.0,'concrete',(1.02,1.0,.96))
    for i in range(3): m.bx(-3.3,-1.6,-6.05-1.2*(i+1)+.03,-6.05-1.2*i,-.4,.0,'concrete',(.98,.96,.92))
    m.bx(-6.48,-1.6,-10.9,-9.7,-.4,.0,'concrete',(.98,.96,.92))
    for x0,x1,y0,y1 in((-5.4,-3.45,-6.75,-5.65),(-1.45,.55,-6.75,-5.65),(.6,5.1,-6.3,-4.95),(5.0,9.2,-5.5,-4.45),(-13.2,-12.1,-5.0,-2.7),(-12.1,-11.1,-6.6,-5.3)): m.bx(x0,x1,y0,y1,-.2,.035,'bark',(1.0,.72,.52))
    return m
def simple_house(m,x,y,w,d,h,rot90,wall,roof,seed):
    r=np.random.default_rng(seed);R=rot((0,0,1),rot90);o=np.array([x,y,float(gz(x,y))])
    def B(c,s,mat,col): m.box(o+R@np.array(c),s,mat,col,R)
    def gable(cx,cy,w,d,h,along):
        B((cx,cy,h/2),(w,d,h),'paint',wall);p=.6;hs=(d if along else w)/2;rg=h+hs*p;l=(w if along else d)/2+.4;e=hs+.45
        for s in(-1,1):
            q=[(-l,s*e,h-.45*p),(l,s*e,h-.45*p),(l,0,rg),(-l,0,rg)];q=[(a+cx,b+cy,c) if along else (b+cx,a+cy,c) for a,b,c in q];m.poly([o+R@np.array(t) for t in q],'granule',roof,.12,R@np.array([0,0,1.]))
            t=[(s*(l-.42),-hs,h),(s*(l-.42),hs,h),(s*(l-.42),0,rg)];t=[(a+cx,b+cy,c) if along else (b+cx,a+cy,c) for a,b,c in t];m.poly([o+R@np.array(k) for k in t],'paint',wall,.1,R@(np.array([-s,0,0.]) if along else np.array([0,-s,0.])))
    gable(0,0,w,d,h,True);gable(w*.22,-d/2-.6,w*.34,1.6,h,False);gable(-w/2-2.6,.3,5.6,d*.75,2.8,True)
    for fx in(-.32,-.08,.22):
        for z in((1.6,4.3) if h>4 else (1.5,)): 
            yy=-d/2-.02 if fx!=.22 else -d/2-1.42
            B((w*fx,yy,z),(1.2,.06,1.3),'glass',(1,1,1));B((w*fx,yy+.01,z),(1.4,.05,1.5),'paint',(.92,.92,.9))
    B((-w/2-2.6,-d*.375-.0+.28,1.15),(4,.1,2.2),'paint',(.93,.93,.91))
def hood(m):
    n=70;t=np.linspace(-1,1,n);ax=np.sign(t)*np.abs(t)**1.7*140;X,Y=np.meshgrid(ax,ax,indexing='ij');G=gz(X,Y);m.raw(np.c_[X.ravel(),Y.ravel(),G.ravel()],[[i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1] for i in range(n-1) for j in range(n-1)],'grass',(.86,.76,.82),smooth=True)
    m.bx(-90,90,-29,-20.5,-.4,-.035,'concrete',(.33,.34,.35));
    for y in(-20.5,-29.15): m.bx(-90,90,y,y+.15,-.4,.02,'concrete',(.9,.9,.88))
    for k in range(-44,45): m.bx(k*2-.95+0,k*2+.95,-19.1,-17.6,-.4,-.02,'concrete',(1.0,.98,.95))
    m.bx(-11.0,-6.5,-20.45,-19.12,-.4,-.02,'concrete',(1.02,1.0,.96))
    for x,d,s in((-34,1,1),(32,1,2),(-60,2,3),(58,2,4)):
        pal=[((.80,.76,.68),(.25,.22,.20)),((.55,.62,.68),(.16,.17,.18)),((.86,.85,.80),(.30,.27,.24)),((.70,.66,.58),(.18,.18,.19))][s-1];simple_house(m,x,1.0,11,8,5.6 if s!=2 else 5.4,0,*pal,s);m.bx(x-10.4,x-5.9,-20.4,-3,-.4,-.0,'concrete',(1.0,.98,.95))
    for i,(x,y,a) in enumerate(((-40,42,np.pi),(-14,45,np.pi),(14,44,np.pi),(40,43,np.pi),(-66,40,np.pi),(66,42,np.pi))): simple_house(m,x,y,11,8,5.5,a,[(.78,.74,.66),(.88,.87,.83),(.60,.66,.70),(.82,.78,.70),(.72,.7,.65),(.85,.83,.78)][i],[(.24,.21,.19),(.15,.16,.17),(.28,.25,.23)][i%3],20+i)
    m.bx(-5.6,-5.5,-19.9,-19.8,0,1.05,'wood',(.8,.7,.6));m.bx(-5.67,-5.43,-20.1,-19.6,1.05,1.28,'metal',(.05,.055,.06))
_r=np.random.default_rng(8)
TREES=[(11.5,-12.5,5.6,0),(-29,-13,7.2,1),(-13.0,9.5,6.6,2),(-8,17,8.0,0),(1,19,8.4,1),(9,17,7.6,2),(12.6,9,6.4,0),(19.5,1,9.5,1),(-22.5,4,8,2),(-30,-4,8.0,0),(22,-9,8.8,2),(17,17,11,0),(-19,18,11,1),(43,-13,8,0),(-45,-13,8,1),(-46,7,10,2),(45,8,10,0)]
for d,n,h in((31,13,6.2),(56,26,6.8),(78,36,7.4),(104,48,8.5)):
    for a in np.linspace(np.radians(14),np.radians(166),n): a+=_r.normal(0,.03);q=d+_r.uniform(-5,5);TREES.append((np.cos(a)*q*1.15,np.sin(a)*q,h*_r.uniform(.8,1.2),int(_r.integers(3))))
TREES=[t for t in TREES if not any(abs(t[0]-x)<8 and abs(t[1]-y)<8 for x,y in((-34,1),(32,1),(-60,1),(58,1),(-40,42),(-14,45),(14,44),(40,43),(-66,40),(66,42)))]
def cards(m,c,size,mat,col,r,flat=0):
    n=len(c);a=r.normal(size=(n,3));a[:,2]*=(1-flat);a/=np.linalg.norm(a,axis=1,keepdims=True);b=np.cross(a,r.normal(size=(n,3)));b/=np.linalg.norm(b,axis=1,keepdims=True);s=size*r.uniform(.75,1.2,(n,1))
    V=np.stack([c-a*s-b*s,c+a*s-b*s,c+a*s+b*s,c-a*s+b*s],1).reshape(-1,3);uv=np.broadcast_to(np.array([[0,0],[1,0],[1,1],[0,1.]]),(n,4,2));m.raw(V,np.arange(n*4).reshape(-1,4),mat,col,uv)
def tree(m,seed,ncard,size,limbs=True):
    r=np.random.default_rng(seed);tips=[]
    def br(p,d,l,rad,lev):
        n=5;pts=[p];q=p.copy();dd=d.copy()
        for i in range(n): dd=dd+r.normal(0,.09,3)+np.array([0,0,.05]);dd/=np.linalg.norm(dd);q=q+dd*l/n;pts.append(q)
        if limbs or lev<2: m.tube(pts,np.linspace(rad,rad*.55,n+1),'bark',(1,1,1),7 if lev<2 else 4,False)
        if lev>=1: tips.extend(pts[2:])
        if lev<2:
            for i in range(5 if lev else 9): t=r.integers(2,n+1);a=r.uniform(0,2*np.pi);o=np.array([np.cos(a),np.sin(a),r.uniform(.1,.7)]);nd=dd*.5+o*.85;nd/=np.linalg.norm(nd);br(pts[t].copy(),nd,l*r.uniform(.45,.65),rad*.5,lev+1)
    br(np.array([0,0,-.1]),np.array([0,0,1.]),5.2,.19,0);T=np.array(tips);c=T[r.integers(len(T),size=ncard)]+r.normal(0,.32,(ncard,3));cen=T.mean(0);d=np.clip(np.linalg.norm((c-cen)/np.array([3.0,3.0,3.2]),axis=1),0,1.15);tone=[(1,1,1),(.86,.95,.86),(1.08,1.05,.9)][seed%3]
    cards(m,c,size,'leaf',np.array(tone)*(.50+.55*d[:,None])*r.uniform(.88,1.12,(ncard,1)),r)
def shrub(m,x,y,s,r,col=(1,1,1),n=42,z=0):
    v=r.normal(size=(n,3));v/=np.linalg.norm(v,axis=1,keepdims=True);v[:,2]=np.abs(v[:,2]);c=np.array([x,y,z])+v*s*r.uniform(.45,.85,(n,1));cards(m,c,s*.55,'shrub',np.array(col)*(.62+.45*v[:,2:3])*r.uniform(.9,1.1,(n,1)),r)
BASE_SHRUBS=[(-12.65,-4.5,.42),(-12.65,-3.6,.40),(8.6,-4.95,.45),(3.9,-5.6,.40),(-4.9,-6.2,.38)]
NEW_SHRUBS=[(-4.35,-6.25,.34),(-3.85,-6.2,.30),(-1.1,-6.2,.34),(-.55,-6.25,.38),(.1,-6.2,.34),(1.1,-5.65,.36),(1.75,-5.7,.30),(2.4,-5.65,.34),(3.1,-5.7,.30),(4.65,-5.6,.36),(5.6,-4.95,.36),(6.3,-4.95,.32),(7.0,-4.95,.36),(7.8,-4.95,.34),(-11.7,-6.1,.32),(-12.65,-3.0,.36)]
