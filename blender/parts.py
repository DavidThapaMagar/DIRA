"""Moving parts. Each is (geometry, t0, t1, direction, mode). dir +1 arrives, -1 leaves.
modes: 0 fixed 1 slide 2 flight 3 wipe along length 4 grow from pivot"""
import numpy as np
from layout import *
from meshkit import MB,TILE,BOXF,BOXV
from statics import W3,lb,WD_,TR,BLK,WD,shrub,NEW_SHRUBS
CHAR=np.array([.150,.153,.162]);Z=np.array([0,0,1.]);BRZ=(.045,.048,.052)
def one(f): m=MB();f(m);return m
class Bag:
    def __init__(s): s.t=[];s.g=[];s.rolls=[]
    def add(s,mb,t0=0,t1=1,dir=0,mode=0,move=(0,0,0),seed=.5,pivot=(0,0,0),n=(0,0,1),wipe=None):
        s.t.append([t0,t1,dir,mode,*move,seed,*pivot,*n]);s.g.append((mb,wipe))
def variant(k,new):
    r=np.random.default_rng(60+k);B=[(0,.0,1,SH,0,.004,1.0)]
    if new:
        x=-.5
        while x<.48:
            w=min(r.uniform(.10,.21),.5-x)
            if r.random()<.72 or x==-.5: B.append((x+w/2,.0,w-.006,EXPO+.012,.004,.0060,r.uniform(.78,1.25)))
            else: B.append((x+w/2,.0,w,EXPO+.010,.004,.0006,r.uniform(.52,.70)))
            x+=w
    else:
        for i in range(3): B.append(((i-1)/3,.0,1/3-.012,EXPO+.012,.004,.002,r.uniform(.82,1.15)))
    V=[];F=[];C=[]
    for i,(uc,v0,w,h,z,t,c) in enumerate(B): V.append(BOXV*np.array([w,h,t])+np.array([uc,v0+h/2,z+t/2]));F.append(BOXF+8*i);C+=[c]*6
    return np.concatenate(V),np.concatenate(F),np.array(C)
VN=[variant(k,1) for k in range(4)];VO=[variant(k,0) for k in range(4)]
def sheet(m,P,poly,h,t,mat,col):
    if len(poly)<3: return
    Q=P.at(poly[:,0],poly[:,1],h);b=len(Q);uv=(poly/TILE.get(mat,1.))[None];V=np.r_[Q,Q+P.n*t];m.raw(V,[range(b,2*b)],mat,col,uv);m.raw(V,[range(b)[::-1]],mat,col,uv[:,::-1]);m.raw(V,[[i,(i+1)%b,(i+1)%b+b,i+b] for i in range(b)],mat,np.array(col)*.9)
zz=lambda y0,z:z
ze,zg=AE-OV*P23,GE-OV*P23
EAVES=[((a0,ye,ze),(bl,ye,ze),(0,-1)),((br,ye,ze),(a1,ye,ze),(0,-1)),((a0,AY1+OV,ze),(a1,AY1+OV,ze),(0,1)),((bl,BF-OV,ze),(bl,ye,ze),(-1,0)),((br,BF-OV,ze),(br,ye,ze),(1,0)),
 ((g0,ge,zg),(hl,ge,zg),(0,-1)),((hr,ge,zg),(GX1,ge,zg),(0,-1)),((g0,GY1+OV,zg),(GX1,GY1+OV,zg),(0,1)),((hl,HF-OV,zg),(hl,ge,zg),(-1,0)),((hr,HF-OV,zg),(hr,ge,zg),(1,0)),((-5.48,PY0,PZ0),(.60,PY0,PZ0),(0,-1))]
RAKES=[((a0,ye,ze),(a0,ARY,AR),(1,0)),((a0,AY1+OV,ze),(a0,ARY,AR),(1,0)),((a1,ye,ze),(a1,ARY,AR),(-1,0)),((a1,AY1+OV,ze),(a1,ARY,AR),(-1,0)),((bl,BF-OV,ze),(BX,BF-OV,BR),(0,1)),((br,BF-OV,ze),(BX,BF-OV,BR),(0,1)),
 ((g0,ge,zg),(g0,GRY,GR),(1,0)),((g0,GY1+OV,zg),(g0,GRY,GR),(1,0)),((hl,HF-OV,zg),(HX,HF-OV,HR),(0,1)),((hr,HF-OV,zg),(HX,HF-OV,HR),(0,1))]
def along(a,b): a,b=np.array(a,float),np.array(b,float);d=b-a;l=d@d;return lambda X:np.clip((X-a)@d/l,0,1)
def cbox(m,a,b,w,h,mat,col,off=(0,0,0)):
    a,b=np.array(a,float)+off,np.array(b,float)+off;d=b-a;l=np.linalg.norm(d);X=d/l;Y=np.cross(Z,X);Y/=np.linalg.norm(Y);m.box((a+b)/2,(l,w,h),mat,col,np.c_[X,Y,np.cross(X,Y)])
def trimwork(B,old):
    col=np.array((.62,.57,.48) if old else TR);t0,t1=(.612,.640) if old else(.700,.722);d=-1 if old else 1
    for i,(a,b,o) in enumerate(EAVES):
        o=np.array([*o,0.]);dep=OV if i<10 else .15
        def f(m): cbox(m,a,b,.025,.20,'paint',col,-o*.013+Z*-.085);cbox(m,np.array(a)-o*dep/2,np.array(b)-o*dep/2,dep,.02,'paint',col,Z*-.165)
        B.add(one(f),t0+.001*i,t1+.001*i,d,1,o*1.1+Z*(-.5))
    for i,(a,b,inn) in enumerate(RAKES):
        inn=np.array([*inn,0.]);a_,b_=np.array(a,float),np.array(b,float)
        def f(m):
            D=Z*-.24;U=Z*.018;m.poly([a_+U,b_+U,b_+D,a_+D],'paint',col,.025,inn);q=inn*(OV+.01);s=Z*-.20;m.poly([a_+s,b_+s,b_+s+q,a_+s+q],'paint',col,.02,-Z)
        B.add(one(f),t0+.0012*i,t1+.0012*i,d,1,-inn*1.1+Z*(-.5))
    # casings and corner boards
    k=0
    for w in W:
        for o in w['ops']+([] if w['name']!='A' else []):
            if o[2]<.1: continue
            s0,s1,z0,z1=o
            def f(m):
                for q in((s0-.10,s0,z0,z1),(s1,s1+.10,z0,z1),(s0-.13,s1+.13,z1,z1+.13),(s0-.13,s1+.13,z0-.07,z0)):
                    lb(m,w,*q,0,.036,'paint',col)
            tt=(.604+.001*k,.625+.001*k) if old else(.733+.0008*k,.745+.0008*k);B.add(one(f),*tt,d,1,w['n']*.9);k+=1
    for x,y,z0,z1,nx,ny in((AX0,AY0,2.9,AE,-1,-1),(AX1,AY0,.2,AE,1,-1),(BX-BW,BF,.96,AE-.1,-1,-1),(BX+BW,BF,.96,AE-.1,1,-1),(GX0,GY0,.2,GE,-1,-1),(HX-HW,HF,.96,GE-.1,-1,-1),(HX+HW,HF,.96,GE-.1,1,-1),(GX1,GY0,.2,GE,1,-1),(AX0,AY1,2.6,AE,-1,1),(AX1,AY1,.2,AE,1,1)):
        def f(m): m.bx(*sorted((x+nx*.036,x-nx*.10)),*sorted((y,y+ny*.036)),z0,z1,'paint',col);m.bx(*sorted((x,x+nx*.036)),*sorted((y,y-ny*.10)),z0,z1,'paint',col)
        tt=(.606,.628) if old else(.735,.747);B.add(one(f),*tt,d,1,(nx*.6,ny*.6,0))
def siding(B):
    r=np.random.default_rng(12);N=max(b[3] for b in BOARDS)+1
    for iw,q,z,k,s in BOARDS:
        w=W[iw]
        for old in(1,0):
            c=(np.array([.53,.47,.37])*(.86+.2*r.random())*(1-.10*np.sin(s*2.1+iw)**2)) if old else np.array([.90,.895,.875])*(.97+.05*r.random())
            def f(m):
                h=lambda y:.008+.020*(1-(y-z)/.19);n=len(q);F=W3(w,q,0)+np.outer(h(q[:,1]),w['n']);K=W3(w,q,0);g=np.cross(F[1]-F[0],F[2]-F[0])@w['n'];ix=list(range(n)) if g>0 else list(range(n))[::-1];uv=(q/1.2+[r.random(),0])[None];m.raw(F,[ix],'boards',c,uv if g>0 else uv[:,::-1])
                V=np.r_[F,K]
                for i in range(n):
                    j=(i+1)%n
                    if min(q[i,1],q[j,1])<z+.01 or abs(q[i,0]-q[j,0])<1e-4: m.raw(V,[[i,i+n,j+n,j]] if g>0 else [[i,j,j+n,i+n]],'boards',c*(.55 if abs(q[i,0]-q[j,0])>1e-4 else .8))
            vf=k/N;o=w['order']
            if old: t0=.603+.030*(1-vf)+.003*o+.001*r.random();B.add(one(f),t0,t0+.016,-1,1,w['n']*.8-Z*.25)
            else: t0=.640+.056*vf+.0032*o+.0045*((s/3)%1);B.add(one(f),t0,t0+.013,1,1,w['n']*.75+w['d']*.25)
def roofing(B):
    j=0
    for ip,q,bad,s in DECK:
        P=PL[ip]
        if not bad: B.add(one(lambda m:sheet(m,P,q,0,.016,'osb',np.array([1,.97,.93])*(.72+.14*s))));continue
        j+=1;c=P.at(*q.mean(0),0)
        for t,dr,col in((.332+.0016*j,-1,np.array([.34,.30,.26])*(.8+.4*s)),(.350+.002*j,1,np.array([1.15,1.09,1.0]))): B.add(one(lambda m:sheet(m,P,q,0,.016,'osb',col)),t,t+.016,dr,2,P.u,s,c,P.n)
    order={n:i for i,n in enumerate(('GFL','HL','HR','GFR','PO','MFL','BL','BR','MFR','GB','MB'))}
    def strip(P,H_,lap,h,mat,col,dirn,T,dr):
        i=0;v=0
        while v<P.H:
            sp=P.span(v,min(v+H_,P.H-1e-4))
            if sp and sp[1]-sp[0]>.05:
                a,b=sp;t0,t1=T(i);q=rect(P.poly,a-1,b+1,v,v+H_);dd=dirn(i);w=(lambda X,a=a,b=b:((X-P.o)@P.u-a)/(b-a)) if dd>0 else (lambda X,a=a,b=b:(b-(X-P.o)@P.u)/(b-a))
                B.add(one(lambda m:sheet(m,P,q,h+.0006*(i%2),.0012,mat,col)),t0,t1,dr,3,wipe=w);s0,s1=(a,b) if dd>0 else(b,a);B.rolls.append([*P.at(s0,v,h),*(P.u*(s1-s0)),*(P.v*(min(v+H_,P.H)-v)),*P.n,t0,t1,dr,*np.array(col)*1.05])
            v+=H_-lap;i+=1
    for P in PL:
        o=order[P.name];strip(P,1.0,.1,.017,'felt',np.array([.20,.16,.125]),lambda i:1,lambda i:(.318+.0025*(5-i)+.0006*o,.333+.0025*(5-i)+.0006*o),-1)
        q=rect(P.poly,-1,P.L+1,0,.92);t=(.374+.0008*o,.388+.0008*o);B.add(one(lambda m:sheet(m,P,q,.0185,.0015,'underlay',(.10,.125,.16))),*t,1,3,wipe=lambda X:((X-P.o)@P.u)/P.L);B.rolls.append([*P.at(0,0,.0185),*(P.u*P.L),*(P.v*min(.92,P.H)),*P.n,*t,1,.12,.15,.19])
        strip(P,1.0,.12,.0205,'underlay',np.array([.60,.66,.72]),lambda i:1 if i%2==0 else -1,lambda i:(.384+.0045*i+.0008*o,.398+.0045*i+.0008*o),1)
    for a,b,_ in EAVES[:10]+RAKES: B.add(one(lambda m:cbox(m,a,b,.035,.07,'metal',BRZ)),.420,.434,1,3,wipe=along(a,b))
    for a,b,pp in(((bl,ye,ze),(BX,bm,BR),('MFL','BL')),((br,ye,ze),(BX,bm,BR),('MFR','BR')),((hl,ge,zg),(HX,hm,HR),('GFL','HL')),((hr,ge,zg),(HX,hm,HR),('GFR','HR'))):
        for n in pp:
            P=PL[IX[n]];A,E=P.uv(a),P.uv(b);t=(E-A)/np.linalg.norm(E-A);nn=np.array([-t[1],t[0]]);nn=nn if (P.poly.mean(0)-A)@nn>0 else -nn;q=np.array([A,E,E+nn*.27,A+nn*.27]);q=q if t[0]*nn[1]-t[1]*nn[0]>0 else q[::-1];q=clip(q,[(0,1,0)]);B.add(one(lambda m:sheet(m,P,q,.0225,.0012,'metal',(.34,.35,.36))),.430,.444,1,3,wipe=along(a,b))
    TW=np.arctan(P23)
    for a,b,t in(((a0,0,0),(a1,0,0),.560),((BX,BF-OV,BR),(BX,bm+.05,BR),.556),((g0,GRY,GR),(GX1,GRY,GR),.546),((HX,HF-OV,HR),(HX,hm+.05,HR),.542)):
        if t==.560: a,b=(a0,ARY,AR),(a1,ARY,AR)
        a_,b_=np.array(a,float),np.array(b,float);l=np.linalg.norm(b_-a_);X=(b_-a_)/l;Y=np.cross(Z,X);N=np.c_[X,Y,Z]
        def vent(m):
            for s in(-1,1): Q=N@rot((1,0,0),-s*TW);m.box(a_+X*l/2+Q@np.array([0,s*.10,.047]),(l,.2,.022),'metal',(.03,.031,.033),Q)
        B.add(one(vent),t-.006,t+.006,1,3,wipe=along(a,b));n=int(l/EXPO)
        for i in range(n):
            f=(np.sin(i*12.9)*43758.5)%1
            for old in(0,1):
                if old and f<.07: continue
                def cap(m):
                    for s in(-1,1): Q=N@rot((1,0,0),-s*(TW-(.10*f if old else 0)))@rot((0,1,0),.025+(.04*f if old else 0));m.box(a_+X*(i*EXPO+.12)+Q@np.array([0,s*.075,.040 if old else .064]),(.24,.155,.007),'granule',np.array([.36,.30,.245])*(.7+.5*f) if old else CHAR*(.8+.4*((i*.37)%1)),Q)
                if old: t0=.252+.003*np.floor(i*EXPO/2.2)/6;B.add(one(cap),t0,t0+.02,-1,1,(0,0,6))
                else: t0=t+.005+.018*i/n;B.add(one(cap),t0,t0+.010,1,1,(0,0,1.3))
    P=PL[0]
    for u,v in((4.9,3.7),(7.0,4.1)):
        def vp(m): o=P.at(u,v);m.tube([o,o+Z*.40],.045,'metal',BRZ,16);sheet(m,P,np.array([[u-.16,v-.2],[u+.16,v-.2],[u+.16,v+.16],[u-.16,v+.16]]),.046,.004,'metal',BRZ);m.tube([o,o+Z*.10],[.085,.05],'metal',BRZ,16)
        B.add(one(vp),.545,.558,1,1,(0,0,1.4))
    # chimney flashing: rusted set leaves, new stepped set arrives
    x0,x1,y0,y1,_=CH
    for old in(1,0):
        c=np.array((.13,.08,.052) if old else (.13,.135,.14));e=.012
        def fl(m):
            for y,s in((y0,-1),(y1,1)): z=zA(y);m.bx(x0-e,x1+e,*sorted((y,y+s*.014)),z-.05,z+.20,'metal',c)
            for x,s in((x0,-1),(x1,1)):
                n=5
                for i in range(n): ya=y0+(y1-y0)*i/n;yb=y0+(y1-y0)*(i+1)/n;m.bx(*sorted((x,x+s*(.014+.002*(i%2)))),ya-.02,yb+.02,zA(ya)-.03,zA(yb)+.17,'metal',c*(.92+.08*(i%2)))
            u0,v0=P.uv((x0,y0,zA(y0)));u1,v1=P.uv((x1,y1,zA(y1)));u0,u1=sorted((u0,u1));o=.05 if old else .046
            for q in((u0-.14,u0,v0-.14,v1+.1),(u1,u1+.14,v0-.14,v1+.1),(u0,u1,v0-.16,v0)): sheet(m,P,np.array([[q[0],q[2]],[q[1],q[2]],[q[1],q[3]],[q[0],q[3]]]),o,.003,'metal',c)
        B.add(one(fl),*((.256,.276) if old else(.520,.534)),-1 if old else 1,1,(-.5,-.9,2.2))
    # hail bruises sit on the old shingles
    r=np.random.default_rng(31)
    for i in range(64):
        P_=PL[IX[['MFL','MFL','BL','HL'][i%4]]];u=r.uniform(.5,P_.L-.5);v=r.uniform(.4,P_.H-.5);s=r.uniform(.032,.06)
        if len(rect(P_.poly,u-.1,u+.1,v-.1,v+.1))<4: continue
        a=np.linspace(0,2*np.pi,8)[:-1];B.add(one(lambda m:sheet(m,P_,np.c_[u+s*np.cos(a),v+s*np.sin(a)],.047,.001,'metal',(.085,.075,.065))),.252,.258,-1,1,(0,0,.3))
    # standing-seam porch roof
    P=PL[IX['PO']];n=14;pw=P.L/n
    for i in range(n):
        def pan(m):
            sheet(m,P,np.array([[i*pw,-.03],[(i+1)*pw,-.03],[(i+1)*pw,P.H],[i*pw,P.H]]),.026,.004,'steel',(.20,.215,.24));R=np.c_[P.u,P.v,P.n]
            for u in([i*pw+.012] if i<n-1 else [i*pw+.012,(i+1)*pw-.012]): m.box(P.at(u,P.H/2-.015,.048),(.018,P.H+.03,.040),'steel',(.20,.215,.24),R)
        B.add(one(pan),.528+.0017*i,.541+.0017*i,1,1,-P.v*2.4+Z*.25)
    B.add(one(lambda m:(m.bx(-5.48,.6,AY0-.03,AY0-.012,PZ1-.02,PZ1+.14,'steel',(.20,.215,.24)),cbox(m,(-5.48,AY0-.09,PZ1+.03),(.6,AY0-.09,PZ1+.03),.18,.012,'steel',(.20,.215,.24)))),.556,.566,1,3,wipe=along((-5.48,0,0),(.6,0,0)))
    # flat roof: tired membrane out, insulation down, bright membrane rolled on, coping
    x0,x1,y0,y1=FX0+.02,FX1-.16,FY0+.16,FY1-.16
    def flat(m,a,b,c,d,z,t,mat,col): m.bx(a,b,c,d,z,z+t,mat,col)
    B.add(one(lambda m:flat(m,x0,x1,y0,y1,FZ-.018,.012,'felt',(.33,.32,.31))),.300,.325,-1,3,wipe=lambda X:(X[:,1]-y0)/(y1-y0))
    k=0
    for i in range(3):
        for j in range(4): xa=x0+(x1-x0)*i/3;ya=y0+(y1-y0)*j/4;B.add(one(lambda m:flat(m,xa+.004,xa+(x1-x0)/3-.004,ya+.004,ya+(y1-y0)/4-.004,FZ-.018,.05,'paint',(.86,.76,.52))),.395+.0015*k,.408+.0015*k,1,1,(0,0,1.7));k+=1
    n=3;hh=(y1-y0)/n
    for i in range(n):
        ya=y0+i*hh;t=(.548+.007*i,.566+.007*i);d=1 if i%2==0 else -1;B.add(one(lambda m:flat(m,x0,x1,ya-(.06 if i else 0),ya+hh,FZ+.033+.002*(i%2),.003,'membrane',(.88,.89,.89))),*t,1,3,wipe=(lambda X:(X[:,0]-x0)/(x1-x0)) if d>0 else (lambda X:(x1-X[:,0])/(x1-x0)));B.rolls.append([x0 if d>0 else x1,ya,FZ+.035,(x1-x0)*d,0,0,0,hh,0,0,0,1,*t,1,.92,.93,.93])
    for old in(1,0):
        c=(.50,.48,.45) if old else BRZ
        for i,(a,b) in enumerate((((FX0,FY0),(FX1,FY0)),((FX1,FY0),(FX1,FY1)),((FX1,FY1),(FX0,FY1)))):
            inn=np.array([(0,1,0),(-1,0,0),(0,-1,0)][i],float);B.add(one(lambda m:(cbox(m,(*a,FP+.02),(*b,FP+.02),.24,.03,'metal',c,inn*.08),cbox(m,(*a,FP-.03),(*b,FP-.03),.015,.12,'metal',c,-inn*.035))),*((.292,.306) if old else(.572+.003*i,.584+.003*i)),-1 if old else 1,1,-inn*.9+Z*.8)
def gutters(B):
    prof=np.array([[0,0],[0,-.125],[.085,-.125],[.105,-.07],[.125,-.045],[.125,-.0],[.118,-.0],[.118,-.042],[.098,-.066],[.079,-.118],[.007,-.118],[.007,0]])
    for old in(1,0):
        c=(.50,.48,.43) if old else (.89,.885,.86)
        for i,(a,b,o) in enumerate(EAVES):
            a_,b_=np.array(a,float),np.array(b,float);o=np.array([*o,0.]);n=9;t=np.linspace(0,1,n);pts=a_+np.outer(t,b_-a_)-Z*.012
            if old and i in(0,5): pts[:,2]-=.10*np.sin(np.pi*t)**2
            def f(m):
                V=(pts[:,None]+prof[None,:,:1]*o+Z*prof[None,:,1:]).reshape(-1,3);q=len(prof);m.raw(V,[[x*q+y,x*q+(y+1)%q,(x+1)*q+(y+1)%q,(x+1)*q+y] for x in range(n-1) for y in range(q)],'paint',c)
                for e in(0,n-1): m.raw(V[e*q:e*q+q][[0,1,2,3,4,5]],[range(6)],'paint',c);m.raw(V[e*q:e*q+q][[5,4,3,2,1,0]],[range(6)],'paint',c)
            B.add(one(f),*((.254+.001*i,.272+.001*i) if old else(.716+.0016*i,.731+.0016*i)),-1 if old else 1,1,o*1.3+Z*(1.0 if old else .5)+(b_-a_)*(0 if old else .25))
        for i,(x,y,ox,oy,zt) in enumerate(((BX+BW+.075,BF+.2,1,0,ze),(AX1-.12,AY0-.075,0,-1,ze),(GX0-.075,GY0+.2,-1,0,zg),(HX+HW+.075,HF+.22,1,0,zg),(.50,-5.68,0,-1,PZ0),(AX0-.075,AY0+.2,-1,0,ze))):
            o=np.array([ox,oy,0.]);b=.12 if i<5 else 4.45;tt=zt-(.42 if i<4 or i==5 else .16)
            def f(m):
                m.bx(x-.045,x+.045,y-.045,y+.045,b,tt,'paint',c)
                if i!=4: m.tube([np.array([x,y,tt-.03]),np.array([x,y,zt-.10])+o*(OV-.03)],.045,'paint',c,8)
                if i<5: m.box(np.array([x,y,.10])+o*.14,(.09+.22*abs(ox),.09+.22*abs(oy),.08),'paint',c)
                for z in np.arange(b+.6,tt,1.6): m.bx(x-.055,x+.055,y-.055,y+.055,z,z+.03,'paint',np.array(c)*.92)
            B.add(one(f),*((.258,.276) if old else(.731+.0022*i,.743+.0022*i)),-1 if old else 1,1,o*1.2+Z*(.6 if old else -.0))
def fence(B):
    r=np.random.default_rng(2);H=1.83;ced=np.array([.86,.82,.80])
    for ir,(a,b) in enumerate(FENCE):
        a_,b_=np.array([*a,0.]),np.array([*b,0.]);L=np.linalg.norm(b_-a_);X=(b_-a_)/L;N=np.cross(X,Z);N=N if ir not in(1,) else -N if N[0]>0 else N;s0=GATE[1]+GATE[2] if ir==0 else 0;nb=max(1,int(round((L-s0)/2.35)));bw=(L-s0)/nb;base=[.752,.758,.762,.768,.772][ir];R=np.c_[X,np.cross(Z,X),Z];rate=.052/max(nb,1) if ir in(1,3,4) else .030/max(nb,1)
        for i in range(nb+1+(1 if ir==0 else 0)):
            s=s0+i*bw if i<=nb else GATE[1];s=s+(.05 if s==0 else 0);p=a_+X*s;B.add(one(lambda m:(m.box(p+Z*(H+.05)/2,(.10,.10,H+.05),'lumber',ced*.92,R),m.box(p+Z*(H+.09),(.14,.14,.03),'metal',BRZ,R))),base+rate*i*.7,base+rate*i*.7+.011,1,1,(0,0,1.5))
        for i in range(nb):
            s=s0+i*bw;t=base+.012+rate*i
            for z in(.28,.95,1.62): B.add(one(lambda m:m.box(a_+X*(s+bw/2)+Z*z,(bw-.10,.045,.09),'lumber',ced*.86,R)),t,t+.008,1,1,X*.0+N*.9)
            np_=int(bw/.150);w=bw/np_
            def pk(m,j): m.box(a_+X*(s+(j+.5)*w)+N*.035+Z*(H/2+.03),(w-.008,.02,H-.06),'lumber',ced*r.uniform(.86,1.12),R)
            if ir in(0,1,2):
                for j in range(np_): tt=t+.007+rate*.9*j/np_;B.add(one(lambda m:pk(m,j)),tt,tt+.008,1,1,N*.55+Z*.55)
            else: B.add(one(lambda m:[pk(m,j) for j in range(np_)]),t+.008,t+.018,1,1,N*.8+Z*.4)
        if ir==0:
            g0_,gw=GATE[1]+.08,GATE[2]-.14
            def gate(m):
                for j in range(8): m.box(a_+X*(g0_+gw*(j+.5)/8)+N*.035+Z*.95,(gw/8-.008,.022,1.70),'lumber',ced*r.uniform(.88,1.08),R)
                for z in(.3,1.6): m.box(a_+X*(g0_+gw/2)+N*.06+Z*z,(gw,.03,.10),'lumber',ced*.84,R);m.box(a_+X*(g0_+.18)+N*.08+Z*z,(.34,.012,.035),'metal',BLK,R)
                q=np.array([gw,0,1.2]);l=np.linalg.norm(q);m.box(a_+X*(g0_+gw/2)+N*.06+Z*.95,(l-.1,.03,.09),'lumber',ced*.84,R@rot((0,1,0),-np.arctan2(1.2,gw)));m.box(a_+X*(g0_+gw-.10)+N*.085+Z*1.05,(.04,.03,.20),'metal',BLK,R)
            B.add(one(gate),.822,.838,1,1,N*1.3)
    for i,(x,y,s) in enumerate(NEW_SHRUBS): rr=np.random.default_rng(90+i);B.add(one(lambda m:shrub(m,x,y,s,rr,[(1.1,1.12,1.0),(1.25,1.18,.8),(1.0,1.05,1.05)][i%3],36,.03)),.803+.002*i,.820+.002*i,1,4,pivot=(x,y,.03))
def build():
    B=Bag();roofing(B);trimwork(B,1);trimwork(B,0);siding(B);gutters(B);fence(B);return B
def shingle_rows():
    out={}
    for nm,D in(('new',NEW),('old',OLD)):
        rows=[[] for _ in range(4)]
        for ip,u,v,w,k,t0,t1,s in D:
            p=PL[int(ip)];hs=min(1,(p.H-v+.01)/SH);tone=(s*7.7)%1;curl=0;skew=0
            if nm=='new': c=np.ones(3)*(.80+.42*tone)
            else:
                q=patch(ip,u,v);curl=.040*np.clip((q-.62)*2.6,0,1)*(.4+s);skew=(s-.5)*.05*(q>.75);g=np.array([.40,.335,.275])*(.74+.44*tone);st=np.clip((np.sin(u*2.3+ip)+np.sin(u*5.1))*.22+.05,0,1)*(1-v/7);c=g*(1-.35*st)
            rows[int(k)].append([*p.at(u,v),ip,w,hs,t0,t1,*c,s,curl,skew,u,v])
        out[nm]=[np.array(r) for r in rows]
    return out
def seated(B,p,shingles=True):
    """static geometry of everything in place at progress p (used for stills and shading)"""
    m=MB()
    def put(mb):
        o=0
        for V,(F,uv,mt,c,s) in zip(mb.V,mb.c): m.raw(V,F-o,mt,c,uv,s);o+=len(V)
    for t,(g,_) in zip(B.t,B.g):
        k=(p-t[0])/(t[1]-t[0])
        if t[3]==0 or (t[2]>0 and k>=1) or (t[2]<0 and k<=0): put(g)
    if shingles:
        TL=np.arctan(.0098/EXPO);S=shingle_rows()
        for nm in('new','old'):
            for k,R in enumerate(S[nm]):
                V,F,C=(VN if nm=='new' else VO)[k]
                for r in R:
                    q=(p-r[6])/(r[7]-r[6])
                    if (nm=='new' and q<1) or (nm=='old' and q>0): continue
                    P=PL[int(r[3])];X=V*np.array([r[4],r[5],1]);X[:,2]+=r[12]*np.clip(1-X[:,1]/.14,0,1)*(1+.6*np.sin(X[:,0]*9+r[11]*20));X=X@rot((0,0,1),r[13]).T@rot((1,0,0),-TL).T;X[:,2]+=.032
                    m.raw(r[:3]+X@np.array([P.u,P.v,P.n]),F,'granule',r[8:11]*(CHAR if nm=='new' else 1)*C[:,None],np.stack([V[F][:,:,0]*r[4]+r[14],V[F][:,:,1]+r[15]],2)/.55+r[11]*3)
    return m
