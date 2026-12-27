"""Source of truth for the DiRa house: dimensions, roof planes, walls, piece timing, camera. Metres, Z up, front = -Y."""
import numpy as np
from scipy.interpolate import PchipInterpolator
P23=2/3; OV=.4; EXPO=.143; SH=.337; SW=1.0
# masses ---------------------------------------------------------------
AX0,AX1,AY0,AY1,AE=-5.5,5.0,-3.6,4.2,5.6; ARY=(AY0+AY1)/2; AR=AE+(ARY-AY0)*P23          # two-storey main block
BX,BW,BF=2.6,2.0,-4.9; BR=AE+BW*P23                                                    # front cross gable
GX0,GX1,GY0,GY1,GE=-12.0,-5.5,-5.2,1.8,2.9; GRY=(GY0+GY1)/2; GR=GE+(GRY-GY0)*P23        # garage
HX,HW,HF=-8.75,2.5,-5.7; HR=GE+HW*P23                                                  # garage cross gable
PZ1,PZ0,PY0,PPI=3.62,2.99,-5.7,.3                                                      # metal porch roof (wall height, eave, edge)
FX0,FX1,FY0,FY1,FZ,FP=4.6,9.2,-4.4,1.4,3.0,3.28                                        # flat-roof extension, deck and parapet
class Plane:
    def __init__(s,name,pts,d,pitch):
        s.name=name; c=1/np.hypot(1,pitch); d=np.array(d,float); s.v=np.array([d[0]*c,d[1]*c,pitch*c]); s.n=np.array([-d[0]*pitch*c,-d[1]*pitch*c,c]); s.u=np.cross(s.v,s.n)
        Q=np.array(pts,float); s.o=Q[np.argmin(Q@s.v)]; s.poly=np.c_[(Q-s.o)@s.u,(Q-s.o)@s.v]; m=s.poly[:,0].min(); s.o=s.o+s.u*m; s.poly[:,0]-=m
        a=s.poly; ar=np.sum(a[:,0]*np.roll(a[:,1],-1)-a[:,1]*np.roll(a[:,0],-1))/2; s.area=abs(ar)
        if ar<0: s.poly=s.poly[::-1]
        s.L=s.poly[:,0].max(); s.H=s.poly[:,1].max()
    def at(s,u,v,h=0): return s.o+np.multiply.outer(np.asarray(u,float),s.u)+np.multiply.outer(np.asarray(v,float),s.v)+np.multiply.outer(np.asarray(h,float),s.n)
    def uv(s,X): X=np.asarray(X)-s.o; return np.stack([X@s.u,X@s.v],-1)
    def span(s,v0,v1): q=rect(s.poly,-99,99,v0,v1); return (q[:,0].min(),q[:,0].max()) if len(q)>2 else None
def clip(poly,planes):
    p=[tuple(x) for x in poly]
    for a,b,c in planes:
        out=[]
        for i in range(len(p)):
            A,B=p[i],p[(i+1)%len(p)]; da=a*A[0]+b*A[1]+c; db=a*B[0]+b*B[1]+c
            if da>=0: out.append(A)
            if da*db<0: t=da/(da-db); out.append((A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t))
        p=out
        if len(p)<3: return np.zeros((0,2))
    return np.array(p)
def rect(poly,u0,u1,v0,v1): return clip(poly,[(1,0,-u0),(-1,0,u1),(0,1,-v0),(0,-1,v1)])
zA=lambda y:AE+(ARY-AY0-abs(y-ARY))*P23
zB=lambda x:AE+(BW-abs(x-BX))*P23
zG=lambda y:GE+(GRY-GY0-abs(y-GRY))*P23
zH=lambda x:GE+(HW-abs(x-HX))*P23
def pl(name,z,xy,d,p=P23): return Plane(name,[(x,y,z(x,y)) for x,y in xy],d,p)
fA,fB,fG,fH=(lambda x,y:zA(y)),(lambda x,y:zB(x)),(lambda x,y:zG(y)),(lambda x,y:zH(x))
a0,a1=AX0-OV,AX1+OV; ye=AY0-OV; bl,br=BX-BW-OV,BX+BW+OV; bm=AY0+BW; g0=GX0-OV; ge=GY0-OV; hl,hr=HX-HW-OV,HX+HW+OV; hm=GY0+HW
PL=[pl('MFL',fA,[(a0,ye),(bl,ye),(BX,bm),(BX,ARY),(a0,ARY)],(0,1)),
 pl('MFR',fA,[(br,ye),(a1,ye),(a1,ARY),(BX,ARY),(BX,bm)],(0,1)),
 pl('MB',fA,[(a0,AY1+OV),(a1,AY1+OV),(a1,ARY),(a0,ARY)],(0,-1)),
 pl('BL',fB,[(bl,BF-OV),(BX,BF-OV),(BX,bm),(bl,ye)],(1,0)),
 pl('BR',fB,[(br,BF-OV),(BX,BF-OV),(BX,bm),(br,ye)],(-1,0)),
 pl('GFL',fG,[(g0,ge),(hl,ge),(HX,hm),(HX,GRY),(g0,GRY)],(0,1)),
 pl('GFR',fG,[(hr,ge),(GX1,ge),(GX1,GRY),(HX,GRY),(HX,hm)],(0,1)),
 pl('GB',fG,[(g0,GY1+OV),(GX1,GY1+OV),(GX1,GRY),(g0,GRY)],(0,-1)),
 pl('HL',fH,[(hl,HF-OV),(HX,HF-OV),(HX,hm),(hl,ge)],(1,0)),
 pl('HR',fH,[(hr,HF-OV),(HX,HF-OV),(HX,hm),(hr,ge)],(-1,0)),
 Plane('PO',[(-5.48,PY0,PZ0),(.60,PY0,PZ0),(.60,AY0,PZ1),(-5.48,AY0,PZ1)],(0,1),PPI)]
IX={p.name:i for i,p in enumerate(PL)}; AREA=sum(p.area for p in PL)
CH=(-3.75,-2.85,-1.55,-.75,9.1)      # chimney x0 x1 y0 y1 top
def patch(k,u,v): return .5+.5*np.sin(u*1.7+k*2.1+1.2*np.sin(v*1.9))*np.sin(v*2.3+u*.6+k)
def inchim(P,u,v): x,y,_=P.at(u,v+.15); return P.name=='MFL' and CH[0]+.25<x<CH[1]-.25 and CH[2]+.1<y<CH[3]-.1
def shingles(new):
    r=np.random.default_rng(11 if new else 23); out=[]
    for ip,P in enumerate(PL):
        if new and P.name=='PO': continue
        rows=int(np.ceil(P.H/EXPO)); low=P.name[0] in 'GHP'
        for k in range(rows):
            v0=k*EXPO; sp=P.span(v0,min(v0+EXPO*1.02,P.H-1e-4))
            if sp is None: continue
            a,b=sp; u=a-((k*.38)%1)*SW
            while u<b-.02:
                x0,x1=max(u,a),min(u+SW,b); u+=SW
                if x1-x0<.05: continue
                uc=(x0+x1)/2; vf=v0/5.2; s=r.random()
                if inchim(P,uc,v0): continue
                if new: gv=np.floor(k/6)*6*EXPO/5.2;gu=np.floor(uc/2.4)*2.4/P.L;t0=(.447 if low else .464)+.066*gv+.012*gu+.00012*(k%6)+.0001*((uc/2.4)%1);t1=t0+.030;s=((np.floor(uc/2.4)*12.9+np.floor(k/6)*78.2+ip)*.618)%1
                else:
                    col=np.floor(uc/2.4); band=np.floor(k/6); nb=np.ceil(rows/6); ss=(np.sin(col*12.9+band*78.2+ip)*43758.5)%1
                    t0=.252+(0 if not low else .010)+.042*(1-(band+1)/nb)+.012*(col/max(np.ceil(P.L/2.2),1))+.00008*(1-(k%6)/6); t1=t0+.032; s=ss
                out.append((ip,uc,v0,x1-x0,int(r.integers(4)),t0,t1,s))
    return np.array(out)
NEW=shingles(True); OLD=shingles(False)
_w=np.array([patch(o[0],o[1],o[2]) for o in OLD]); _near=np.array([PL[int(o[0])].name in('MFL','BL','GFL','HL') for o in OLD]); OLD=OLD[~(OLD[:,7]*0+np.random.default_rng(3).random(len(OLD))<.55*_near*np.clip((_w-.80)*7,0,1))]
_xy=np.array([PL[int(o[0])].at(o[1],o[2]+.1) for o in OLD])   # two torn spots under the inspection markers
OLD=OLD[~((np.hypot(_xy[:,0]-.62,_xy[:,1]+1.44)<.95)|(np.hypot(_xy[:,0]+4.6,_xy[:,1]+2.7)<.8)|(np.hypot(_xy[:,0]+10.6,_xy[:,1]+3.6)<.85))]
def sm(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def rot(axis,a):
    x,y,z=axis; c,s=np.cos(a),np.sin(a); C=1-c
    return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def deck():
    out=[];r=np.random.default_rng(5); bad={('MFL',1,1),('MFL',2,1),('MFL',1,2),('BL',0,1),('GFL',0,1),('HL',1,1),('MFL',0,3)}
    for ip,P in enumerate(PL):
        for j in range(int(np.ceil(P.H/1.22))):
            o=-1.22*(j%2)
            for i in range(int(np.ceil((P.L-o)/2.44))):
                q=rect(P.poly,o+i*2.44+.003,o+(i+1)*2.44-.003,j*1.22+.003,(j+1)*1.22-.003)
                if len(q)>2: out.append((ip,q,(P.name,i,j) in bad,r.random()))
    return out
DECK=deck()
# walls that receive siding: origin, direction along wall, outward normal, polygon (s,z), openings (s0,s1,z0,z1), order
W=[]
def wall(name,o,d,n,poly,ops,order): W.append(dict(name=name,o=np.array([*o,0.]),d=np.array([*d,0.]),n=np.array([*n,0.]),poly=np.array(poly,float),ops=ops,order=order))
WINS=dict(A=[(1.1,2.5,3.95,5.2),(3.5,4.9,3.95,5.2),(.55,1.75,1.05,2.45),(4.5,5.7,1.05,2.45)],DOOR=(2.55,3.65,.22,2.5))
wall('A',(AX0,AY0),(1,0),(0,-1),[(0,.2),(6.1,.2),(6.1,AE),(0,AE)],WINS['A']+[WINS['DOOR']],1)
wall('A2',(BX+BW,AY0),(1,0),(0,-1),[(0,.2),(.4,.2),(.4,AE),(0,AE)],[],3)
wall('B',(BX-BW,BF),(1,0),(0,-1),[(0,.95),(2*BW,.95),(2*BW,AE-.1),(0,AE-.1)],[(.75,3.25,1.05,2.55),(.95,3.05,3.85,5.2)],2)
wall('BL',(BX-BW,AY0),(0,-1),(-1,0),[(0,.95),(1.3,.95),(1.3,AE),(0,AE)],[],2)
wall('BR',(BX+BW,BF),(0,1),(1,0),[(0,.95),(1.3,.95),(1.3,AE),(0,AE)],[],3)
wall('AL',(AX0,AY1),(0,-1),(-1,0),[(0,2.6),(7.8,2.6),(7.8,AE),(3.9,AR),(0,AE)],[(1.2,2.4,3.95,5.2)],1)
wall('AR',(AX1,AY0),(0,1),(1,0),[(0,.2),(7.8,.2),(7.8,AE),(3.9,AR),(0,AE)],[(2.6,4.4,3.95,5.2)],3)
wall('AB',(AX1,AY1),(-1,0),(0,1),[(0,.2),(10.5,.2),(10.5,AE),(0,AE)],[],4)
wall('G1',(GX0,GY0),(1,0),(0,-1),[(0,.2),(.75,.2),(.75,GE),(0,GE)],[],0)
wall('G2',(HX+HW,GY0),(1,0),(0,-1),[(0,.2),(.75,.2),(.75,GE),(0,GE)],[],0)
wall('H',(HX-HW,HF),(1,0),(0,-1),[(0,.95),(5,.95),(5,GE-.1),(0,GE-.1)],[(.4,4.6,0,2.45)],0)
wall('HLs',(HX-HW,GY0),(0,-1),(-1,0),[(0,.95),(.5,.95),(.5,GE),(0,GE)],[],0)
wall('HRs',(HX+HW,HF),(0,1),(1,0),[(0,.95),(.5,.95),(.5,GE),(0,GE)],[],0)
wall('GL',(GX0,GY1),(0,-1),(-1,0),[(0,.2),(7,.2),(7,GE),(3.5,GR),(0,GE)],[(2.7,4.3,1.05,2.25)],0)
wall('GR',(GX1,GY0),(0,1),(1,0),[(0,.2),(1.6,.2),(1.6,GE+.5),(0,GE)],[],1)
wall('GB',(GX1,GY1),(-1,0),(0,1),[(0,.2),(6.5,.2),(6.5,GE),(0,GE)],[],4)
def boards():
    """individual lap boards: wall, s0,s1,z0,z1 polygon"""
    out=[];H=.19
    for iw,w in enumerate(W):
        zmin,zmax=w['poly'][:,1].min(),w['poly'][:,1].max(); k=0; z=zmin
        while z<zmax-.03:
            q=rect(w['poly'],-99,99,z,min(z+H,zmax))
            if len(q)>2:
                a,b=q[:,0].min(),q[:,0].max(); cuts=[(o[0],o[1]) for o in w['ops'] if min(o[3],z+H)-max(o[2],z)>.05]; s=[(a,b)]
                for c0,c1 in cuts: s=[t for x,y in s for t in((x,min(y,c0)),(max(x,c1),y)) if t[1]-t[0]>.02]
                for x,y in s:
                    u=x-((k*1.37)%3.0)
                    while u<y:
                        p,r_=max(u,x),min(u+3.0,y); u+=3.0
                        if r_-p<.03: continue
                        c=clip(q,[(1,0,-p),(-1,0,r_)])
                        if len(c)>2: out.append((iw,c,z,k,(p+r_)/2))
            z+=H;k+=1
    return out
BOARDS=boards()
# fence: list of runs (start,end); gate sits in the left front run
FENCE=[((-12.05,-2.6),(-16.6,-2.6)),((-16.6,-2.6),(-16.6,13)),((9.25,.2),(14.2,.2)),((14.2,.2),(14.2,13)),((-16.6,13),(14.2,13))]
GATE=(0,1.15,1.15)  # run, offset, width
def gz(x,y): d=np.maximum(np.hypot(np.asarray(x)*.8,np.asarray(y)+1)-24,0); return -.05+.00012*np.minimum(d,170)**2*np.where(np.asarray(y)>8,1,0)
# camera: one drone move. key progress | azimuth, elevation, distance | look-at | all through C2 splines
from scipy.interpolate import CubicSpline
LENS=38.0
_K=np.array([0,.15,.30,.42,.50,.60,.70,.80,.88,1.])
_C=np.array([(-33,19,52,-1.0,-1.2,8.7),(-31,22,42.5,-1.2,-1.2,7.8),(-27,32,27.5,-1.8,-1.4,5.7),(-28,31.5,27,-1.9,-1.5,5.6),(-26,30.5,27.5,-1.5,-1.8,5.4),(-18,26,31,-.4,-2.0,5.3),(-23,18.5,33,-1.2,-2.0,5.9),(-33,14.5,37,-3.4,-1.8,6.3),(-35,17,44,-2.6,-1.5,7.4),(-31.5,20,52,-1.0,-1.2,8.8)],float)
_s=CubicSpline(_K,_C,bc_type='clamped')
def _q(p): return _s(np.clip(p,0,1))
def CAMP(p): a,e,d,x,y,z=_q(p);a,e=np.radians(a),np.radians(e);return np.array([x+d*np.cos(e)*np.sin(a),y-d*np.cos(e)*np.cos(a),3.5+d*np.sin(e)])
def CAMT(p): return np.array(_q(p)[3:])
if __name__=='__main__': print('roof m2',round(AREA),'sqft',round(AREA*10.764),'new',len(NEW),'old',len(OLD),'deck',len(DECK),'boards',len(BOARDS))
