"""Everything that never moves: structure, windows, stone, wood, neighbourhood."""
import numpy as np
from layout import *
from meshkit import MB
BLK=(.025,.027,.03); WD=(1.05,1.7,2.5); TR=(.90,.89,.86); WRAP=(.80,.82,.80); Z=np.array([0,0,1.])
def lb(m,w,s0,s1,z0,z1,p0,p1,mat,col):
    """box in wall space: s along, z up, p out of the wall"""
    s0,s1=sorted((s0,s1));p0,p1=sorted((p0,p1));o=w['o'];c=o+w['d']*(s0+s1)/2+w['n']*(p0+p1)/2+Z*(z0+z1)/2;ax=0 if abs(w['d'][0])>.5 else 1;sz=[p1-p0,p1-p0,z1-z0];sz[ax]=s1-s0;m.box(c,sz,mat,col)
def W3(w,q,p): q=np.asarray(q);return w['o']+np.outer(q[:,0],w['d'])+np.outer(q[:,1],Z)+w['n']*p
WD_={w['name']:w for w in W}
ROOMS=[]
def room(m,w,o):
    """shallow furnished room so glass shows depth instead of black"""
    r=np.random.default_rng(int(abs(np.sum(w['o'])*97+o[0]*31+o[2]*7)*10)%9999);s0,s1,z0,z1=o;a,b=s0-.35,s1+.35;f,c=z0-(.85 if z0>.5 else .02),z1+.18;D=1.9;wl=np.array([(.74,.70,.63),(.68,.70,.69),(.78,.74,.67)][r.integers(3)])
    lb(m,w,a,b,f,c,-D-.05,-D,'plaster',wl);lb(m,w,a-.05,a,f,c,-D,-.13,'plaster',wl*.95);lb(m,w,b,b+.05,f,c,-D,-.13,'plaster',wl*.95);lb(m,w,a,b,c,c+.04,-D,-.13,'plaster',(.9,.9,.88));lb(m,w,a,b,f-.04,f,-D,-.13,'wood',(1.3,1.3,1.3))
    for s,q in((s0-.06,1),(s1+.06,-1)):   # curtains
        n=22;t=np.linspace(0,.36 if s1-s0>1.5 else .24,n)*q;p=-.20+.028*np.sin(np.arange(n)*1.35);B=w['o']+np.outer(s+t,w['d'])+np.outer(p,w['n']);V=np.r_[B+Z*(z0-.12),B+Z*(z1+.05)];m.raw(V,[[i,i+1,i+1+n,i+n] for i in range(n-1)],'fabric',(1.15,1.12,1.05),smooth=True)
    k=r.integers(3);sc=(s0+s1)/2+r.uniform(-.2,.2)
    if z0<3: lb(m,w,sc-.7,sc+.7,f,f+.42,-D+.1,-D+.85,'fabric',(.55,.52,.47));lb(m,w,sc-.7,sc+.7,f+.42,f+.85,-D+.02,-D+.25,'fabric',(.52,.49,.44))
    lb(m,w,sc-.42,sc+.42,z0+.55,z0+1.05,-D,-D+.03,'metal',(.05,.05,.05));lb(m,w,sc-.38,sc+.38,z0+.59,z0+1.01,-D+.03,-D+.035,'plaster',[(.35,.42,.45),(.62,.48,.34),(.5,.55,.47)][k])
    e=w['o']+w['d']*(s1-.25)+w['n']*(-1.45);m.tube([e+Z*(z0+.18),e+Z*(z0+.42)],[.15,.11],'lampshade',(1,1,1),16,False);m.tube([e+Z*f,e+Z*(z0+.2)],.015,'metal',BLK,6);ROOMS.append(e+Z*(z0+.3))
def window(m,w,o,nv=1,nh=0):
    s0,s1,z0,z1=o;f=.06
    for p in(-.052,-.070): lb(m,w,s0+.03,s1-.03,z0+.03,z1-.03,p-.002,p+.002,'glass',(1,1,1))   # double pane
    room(m,w,o)
    for q in((s0,s0+f,z0,z1),(s1-f,s1,z0,z1),(s0+f,s1-f,z0,z0+f),(s0+f,s1-f,z1-f,z1)): lb(m,w,*q,-.11,.02,'frame',BLK)
    for i in range(1,nv+1): c=s0+(s1-s0)*i/(nv+1);lb(m,w,c-.025,c+.025,z0,z1,-.095,.004,'frame',BLK)
    for i in range(1,nh+1): c=z0+(z1-z0)*i/(nh+1);lb(m,w,s0,s1,c-.016,c+.016,-.09,-.012,'frame',BLK)
def bed(m,x0,x1,y0,y1):
    """mounded mulch with an irregular edge"""
    r=np.random.default_rng(int(abs(x0*13+y0*7)*10));nx=max(6,int((x1-x0)/.12));ny=max(6,int((y1-y0)/.12));u=np.linspace(0,1,nx);v=np.linspace(0,1,ny);U,V_=np.meshgrid(u,v,indexing='ij');e=np.minimum(np.minimum(U,1-U)*(x1-x0),np.minimum(V_,1-V_)*(y1-y0));X=x0+U*(x1-x0)+.05*np.sin(V_*(y1-y0)*5+x0)*(e<.05);Y=y0+V_*(y1-y0)+.05*np.sin(U*(x1-x0)*4.3+y0)*(e<.05);H=-.06+.12*np.clip(e/.25,0,1)**.6+.02*r.random(U.shape)*(e>.02);m.raw(np.c_[X.ravel(),Y.ravel(),H.ravel()],[[i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1] for i in range(nx-1) for j in range(ny-1)],'mulch',(2.1,1.9,1.8),smooth=True)
def lantern(m,x,y,z):
    m.bx(x-.05,x+.05,y-.02,y,z-.09,z+.09,'frame',BLK);m.bx(x-.012,x+.012,y-.12,y-.02,z+.13,z+.15,'frame',BLK);m.bx(x-.085,x+.085,y-.20,y-.03,z+.10,z+.125,'frame',BLK);m.bx(x-.07,x+.07,y-.185,y-.045,z-.17,z-.155,'frame',BLK)
    for a in(-.068,.056):
        for b in(-.183,-.059): m.bx(x+a,x+a+.012,y+b,y+b+.012,z-.16,z+.10,'frame',BLK)
    m.tube([(x,y-.115,z-.14),(x,y-.115,z-.03)],.018,'lampshade',(1,1,1),10)
def furnish(m):
    """signs of life on the porch"""
    for x in(-4.35,-1.05):
        for dx in(-.27,.27): m.bx(x+dx-.025,x+dx+.025,-4.75,-4.0,.2,.62,'cedar',(.9,.9,.9));m.bx(x+dx-.05,x+dx+.05,-4.78,-4.02,.62,.65,'cedar',(1,1,1))
        for i in range(5): m.bx(x-.25+i*.1,x-.17+i*.1,-4.72,-4.1,.42,.44,'cedar',(1,1,1))
        for i in range(5): m.box((x-.21+i*.1,-4.02,.80),(.08,.02,.72),'cedar',(1,1,1),rot((1,0,0),-.22))
        m.soft((x,-4.4,.50),(.46,.52,.11),'fabric',(.35,.42,.48),.04)
    m.bx(-3.35,-2.0,-4.35,-3.72,.2,.215,'fabric',(.32,.29,.26))
    for x in(-3.32,-1.66): m.tube([(x,-3.95,.2),(x,-3.95,.24),(x,-3.95,.62),(x,-3.95,.66)],[.13,.14,.19,.20],'plaster',(.16,.17,.18),20)
    m.bx(GX1-.0,GX1+.05,-4.6,-4.35,1.2,1.6,'metal',(.35,.36,.37));m.bx(8.0,8.9,FY1+.1,FY1+1.0,.0,.12,'concrete',(1,1,1));m.bx(8.05,8.85,FY1+.15,FY1+.95,.12,.95,'metal',(.45,.46,.46))
def house():
    m=MB()
    for x0,x1,y0,y1 in((AX0,AX1,AY0,AY1),(BX-BW,BX+BW,BF,AY0),(GX0,GX1,GY0,GY1),(HX-HW,HX+HW,HF,GY0),(FX0,FX1,FY0,FY1)): m.bx(x0-.02,x1+.02,y0-.02,y1+.02,-.3,.2,'concrete',(.80,.79,.77))
    for w in W:   # sheathing behind the siding
        side=abs(w['d'][1])>.5;off=-.004 if side else 0
        ss=sorted({w['poly'][:,0].min(),w['poly'][:,0].max(),*[v for o in w['ops'] for v in o[:2]]});zs=sorted({w['poly'][:,1].min(),w['poly'][:,1].max(),*[max(v,w['poly'][:,1].min()) for o in w['ops'] for v in o[2:]]})
        for a,b in zip(ss,ss[1:]):
            for c,d in zip(zs,zs[1:]):
                if any(o[0]<(a+b)/2<o[1] and o[2]<(c+d)/2<o[3] for o in w['ops']) or d-c<1e-3: continue
                q=rect(w['poly'],a+(.004 if side and a==ss[0] else 0),b-(.004 if side and b==ss[-1] else 0),c,d)
                if len(q)>2: m.poly(W3(w,q,off),'paint',WRAP,.12,-w['n'])
    for n,ops in(('A',WINS['A']),('B',WD_['B']['ops']),('AL',WD_['AL']['ops']),('AR',WD_['AR']['ops']),('GL',WD_['GL']['ops'])):
        for o in ops: window(m,WD_[n],o,2 if o[1]-o[0]>2 else 1,1 if o[2]>3 else 0)
    a=WD_['A'];d=WINS['DOOR'];lb(m,a,d[0]+.05,d[1]-.05,d[2],d[3]-.05,-.10,-.05,'wood',(1.15,1.4,1.6));lb(m,a,d[1]-.2,d[1]-.16,1.0,1.55,-.05,.0,'metal',BLK)
    for q in((d[0],d[0]+.05,d[2],d[3]),(d[1]-.05,d[1],d[2],d[3]),(d[0],d[1],d[3]-.05,d[3])): lb(m,a,*q,-.10,.02,'metal',BLK)
    [lb(m,a,x0_,x1_,z_,z_+h_,-.055,-.038,'wood',(1.35,1.6,1.8)) for x0_,x1_ in((d[0]+.16,d[0]+.50),(d[1]-.50,d[1]-.16)) for z_,h_ in((.42,.62),(1.18,.40))];lb(m,a,d[0]+.16,d[1]-.16,1.72,2.28,-.052,-.040,'darkglass',(1,1,1))
    # garage door: warm wood with a glazed top row
    h=WD_['H'];g=h['ops'][0]
    for i in range(4):
        for j in range(4):
            x0=g[0]+(g[1]-g[0])*j/4+.02;x1=g[0]+(g[1]-g[0])*(j+1)/4-.02;z0=.02+i*.605;lb(m,h,x0,x1,z0,z0+.59,-.10,-.06,'wood',WD);
            if i==3: lb(m,h,x0+.08,x1-.08,z0+.10,z0+.49,-.07,-.05,'darkglass',(1,1,1))
            else: lb(m,h,x0+.08,x1-.08,z0+.08,z0+.51,-.07,-.048,'wood',(.92,1.5,2.2))
    for q in((g[0]-.09,g[0],0,2.54),(g[1],g[1]+.09,0,2.54),(g[0]-.09,g[1]+.09,2.45,2.56)): lb(m,h,*q,-.1,.03,'metal',BLK)
    # stone wainscot + caps
    def stone(w,s0,s1):
        lb(m,w,s0,s1,-.1,.90,-.02,.085,'stone',(1.15,1.1,1.05));lb(m,w,s0-.01,s1+.01,.90,.96,-.02,.115,'concrete',(.85,.83,.8))
    stone(WD_['B'],-.08,2*BW+.08);stone(WD_['BL'],0,1.3);stone(WD_['BR'],0,1.3);stone(h,-.08,.31);stone(h,4.69,5.08);stone(WD_['HLs'],0,.5);stone(WD_['HRs'],0,.5)
    # timber gable accents
    for w,cx,hw,base,ridge in((WD_['B'],BW,BW,AE-.1,BR),(h,HW,HW,GE-.1,HR)):
        q=[(0,base),(2*hw,base),(2*hw,base+.1),(hw,ridge-.02),(0,base+.1)];m.poly(W3(w,q,-.02),'wood',(1.05,1.7,2.5),.10,-w['n']);lb(m,w,-.02,2*hw+.02,base-.02,base+.12,-.02,.045,'paint',TR)
        s=.16
        while s<2*hw: lb(m,w,s-.006,s+.006,base+.12,base+.1+(hw-abs(s-hw))*P23-.02,-.02,-.012,'metal',(.12,.08,.05));s+=.16
        for k in range(5): lb(m,w,hw-.22,hw+.22,ridge-1.0+k*.085,ridge-.95+k*.085,-.02,.015,'metal',BLK)
        lb(m,w,hw-.27,hw+.27,ridge-1.05,ridge-.54,-.02,.0,'metal',BLK)
    # porch: slab, step, posts on stone piers, beam
    m.bx(-5.5,.6,-5.6,AY0,-.3,.2,'concrete',(.92,.90,.86));m.bx(-3.4,-1.5,-6.0,-5.6,-.3,.08,'concrete',(.92,.90,.86))
    for x in(-5.2,-3.75,-1.05,.3): m.bx(x-.2,x+.2,-5.62,-5.22,.0,.95,'stone',(1.15,1.1,1.05));m.bx(x-.23,x+.23,-5.65,-5.19,.95,1.01,'concrete',(.85,.83,.8));m.bx(x-.09,x+.09,-5.51,-5.33,1.01,2.78,'wood',WD)
    m.bx(-5.45,.55,-5.52,-5.32,2.74,2.95,'wood',WD);m.bx(-5.47,.58,-5.5,AY0,2.90,2.92,'wood',(1.2,1.2,1.2))
    # flat-roof extension with timber cladding
    E=[dict(o=np.array([FX0,FY0,0.]),d=np.array([1.,0,0]),n=np.array([0,-1.,0]),L=FX1-FX0,ops=[(1.0,3.8,.25,2.5)]),dict(o=np.array([FX1-.004,FY0+.004,0.]),d=np.array([0,1.,0]),n=np.array([1.,0,0]),L=FY1-FY0-.008,ops=[(1.6,3.9,.9,2.4)]),dict(o=np.array([FX1,FY1,0.]),d=np.array([-1.,0,0]),n=np.array([0,1.,0]),L=FX1-FX0,ops=[])]
    for w in E:
        w['poly']=np.array([(0,.2),(w['L'],.2),(w['L'],FP),(0,FP)]);ss=sorted({0,w['L'],*[v for o in w['ops'] for v in o[:2]]});zs=sorted({.2,FP,*[v for o in w['ops'] for v in o[2:]]})
        for a_,b in zip(ss,ss[1:]):
            for c,d_ in zip(zs,zs[1:]):
                if not any(o[0]<(a_+b)/2<o[1] and o[2]<(c+d_)/2<o[3] for o in w['ops']): lb(m,w,a_,b,c,d_,-.16,0,'wood',(1.05,1.7,2.5))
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
    for x,y,z in((HX-HW+.2,HF-.04,1.95),(HX+HW-.2,HF-.04,1.95),(-3.17,AY0-.04,1.95),(-1.62,AY0-.04,1.95),(FX0+.6,FY0-.0,1.95)): lantern(m,x,y,z)
    furnish(m)
    # hard landscape near the house shares its soft shading
    for i in range(5): y1=HF-.05-i*2.35;m.bx(-11.0,-6.5,y1-2.33,y1,-.4,.0,'concrete',(1.02,1.0,.96))
    for i in range(3): m.bx(-3.3,-1.6,-6.05-1.2*(i+1)+.03,-6.05-1.2*i,-.4,.0,'concrete',(.98,.96,.92))
    m.bx(-6.48,-1.6,-10.9,-9.7,-.4,.0,'concrete',(.98,.96,.92))
    for x0,x1,y0,y1 in((-5.4,-3.45,-6.75,-5.65),(-1.45,.55,-6.75,-5.65),(.6,5.1,-6.3,-4.95),(5.0,9.2,-5.5,-4.45),(-13.2,-12.1,-5.0,-2.7),(-12.1,-11.1,-6.6,-5.3)): bed(m,x0,x1,y0,y1)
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
    acc=[(.10,.12,.14),(.13,.18,.24),(.20,.11,.09),(.12,.16,.13)][seed%4]
    for sd in(-1,1):
        for fx in((-.36,-.12,.36) if sd<0 else(-.36,-.12,.12,.36)):
            for z in((1.55,4.25) if h>4 else (1.5,)):
                yy=sd*(d/2+.02);W_=1.05
                if sd<0 and z<2 and fx==-.12: B((w*fx,yy,1.05),(.95,.07,2.1),'paint',acc);continue
                B((w*fx,yy,z),(W_+.16,.05,1.46),'paint',(.88,.88,.86));B((w*fx,yy+sd*.02,z),(W_,.05,1.3),'darkglass',(1,1,1));B((w*fx,yy+sd*.035,z),(.035,.05,1.3),'paint',(.9,.9,.88));B((w*fx,yy+sd*.035,z),(W_,.05,.035),'paint',(.9,.9,.88))
                for q in(-1,1): B((w*fx+q*(W_/2+.24),yy,z),(.26,.06,1.42),'paint',acc)
    for sd in(-1,1):
        for y_ in(-1.7,1.7): B((sd*(w/2+.02),y_,4.25 if h>4 else 1.5),(.05,1.1,1.3),'darkglass',(1,1,1))
    B((w*.18,d*.12,h+2.2),(.8,.8,2.6),'stone',(.9,.75,.68));B((-w/2-2.6,-d*.375+.28,1.15),(4,.1,2.2),'paint',(.80,.80,.77))
    for q in(-.6,0,.6): B((-w/2-2.6,-d*.375+.22,1.15+q),(4,.03,.02),'metal',(.3,.3,.3))
def hood(m):
    n=150;t=np.linspace(-1,1,n);ax=np.sign(t)*np.abs(t)**2.6*2600;X,Y=np.meshgrid(ax,ax,indexing='ij');G=gz(X,Y);m.raw(np.c_[X.ravel(),Y.ravel(),G.ravel()],[[i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1] for i in range(n-1) for j in range(n-1)],'grass',(5.0,6.9,3.5),smooth=True)
    m.bx(-90,90,-29,-20.5,-.4,-.035,'asphalt',(3.2,3.2,3.25));
    for y in(-20.5,-29.15): m.bx(-90,90,y,y+.15,-.4,.02,'concrete',(.9,.9,.88))
    for k in range(-44,45): m.bx(k*2-.95+0,k*2+.95,-19.1,-17.6,-.4,-.02,'concrete',(1.0,.98,.95))
    m.bx(-11.0,-6.5,-20.45,-19.12,-.4,-.02,'concrete',(1.02,1.0,.96))
    for x,d,s in((-34,1,1),(32,1,2),(-60,2,3),(58,2,4)):
        pal=[((.58,.53,.44),(.20,.17,.145)),((.34,.41,.46),(.13,.135,.145)),((.66,.64,.58),(.22,.19,.165)),((.47,.45,.36),(.15,.15,.16))][s-1];simple_house(m,x,1.0,11,8,5.6 if s!=2 else 5.4,0,*pal,s);m.bx(x-10.4,x-5.9,-20.4,-3,-.4,-.0,'concrete',(1.0,.98,.95))
    for i,(x,y,a) in enumerate(((-40,42,np.pi),(-14,45,np.pi),(14,44,np.pi),(40,43,np.pi),(-66,40,np.pi),(66,42,np.pi))): simple_house(m,x,y,11,8,5.5,a,[(.52,.47,.38),(.66,.65,.60),(.36,.42,.45),(.60,.54,.44),(.42,.40,.34),(.62,.60,.54)][i],[(.19,.165,.14),(.13,.135,.15),(.22,.19,.165)][i%3],20+i)
    m.bx(-5.6,-5.5,-19.9,-19.8,0,1.05,'wood',(.8,.7,.6));m.bx(-5.67,-5.43,-20.1,-19.6,1.05,1.28,'metal',(.05,.055,.06))
_r=np.random.default_rng(8)
TREES=[(11.5,-12.5,5.6,0),(-29,-13,7.2,1),(-13.0,9.5,6.6,2),(-8,17,8.0,0),(1,19,8.4,1),(9,17,7.6,2),(12.6,9,6.4,0),(19.5,1,9.5,1),(-22.5,4,8,2),(-30,-4,8.0,0),(22,-9,8.8,2),(17,17,11,0),(-19,18,11,1),(43,-13,8,0),(-45,-13,8,1),(-46,7,10,2),(45,8,10,0)]
for q0,q1,n,h0 in((28,60,46,8.2),(52,110,150,10.0),(95,190,330,11.5)):
    k=0
    while k<n:
        a=np.radians(_r.uniform(8,172));q=_r.uniform(q0,q1);x,y=np.cos(a)*q*1.2,np.sin(a)*q
        if .5+.5*np.sin(x*.11+1.3)*np.cos(y*.13)+.25*np.sin(x*.31+y*.23)<_r.random()*.95: continue
        TREES.append((x,y,h0*_r.uniform(.65,1.25),int(_r.integers(3))));k+=1
TREES=[t for t in TREES if not any(abs(t[0]-x)<8 and abs(t[1]-y)<8 for x,y in((-34,1),(32,1),(-60,1),(58,1),(-40,42),(-14,45),(14,44),(40,43),(-66,40),(66,42)))]
BASE_SHRUBS=[(-12.65,-4.5,.42),(-12.65,-3.6,.40),(8.6,-4.95,.45),(3.9,-5.6,.40),(-4.9,-6.2,.38)]
NEW_SHRUBS=[(-4.35,-6.25,.34),(-3.85,-6.2,.30),(-1.1,-6.2,.34),(-.55,-6.25,.38),(.1,-6.2,.34),(1.1,-5.65,.36),(1.75,-5.7,.30),(2.4,-5.65,.34),(3.1,-5.7,.30),(4.65,-5.6,.36),(5.6,-4.95,.36),(6.3,-4.95,.32),(7.0,-4.95,.36),(7.8,-4.95,.34),(-11.7,-6.1,.32),(-12.65,-3.0,.36)]
