"""Procedural, tileable PBR textures. Output: <name>_color / _normal / _rough .jpg"""
import numpy as np, cv2, os, sys
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','textures'); N=1024
rng=np.random.default_rng(7)
def noise(beta=2.0,ax=1.0,ay=1.0,lo=0):
    """periodic power-law noise, 0..1; ax/ay stretch the grain"""
    f=np.fft.fft2(rng.standard_normal((N,N)))
    fy=np.fft.fftfreq(N)[:,None]*N*ay; fx=np.fft.fftfreq(N)[None]*N*ax
    r=np.sqrt(fx**2+fy**2); r[0,0]=1; a=r**(-beta/2); a[r<lo]=0; a[0,0]=0
    n=np.fft.ifft2(f*a).real; n=(n-n.mean())/n.std(); return np.clip(n*.2+.5,0,1)
def mix(a,b,t): t=t[...,None]; return np.array(a)*(1-t)+np.array(b)*t
def save(name,col,h,rough,strength=4):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength
    n=np.dstack([-dx,dy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    w=lambda s,im:cv2.imwrite(f'{OUT}/{name}_{s}.jpg',im,[1,90])
    w('color',(np.clip(col,0,1)*255).astype(np.uint8)[...,::-1]); w('normal',((n*.5+.5)*255).astype(np.uint8)[...,::-1])
    w('rough',(np.clip(rough,0,1)*255).astype(np.uint8))
Y,X=np.mgrid[0:N,0:N]/N
# lap siding: 8 courses per tile
c=(Y*8)%1; g=noise(1.6,.06,1); lap=c; edge=np.clip((c-.94)/.05,0,1)
save('siding',mix([.80,.785,.74],[.70,.685,.645],g)*(1-.55*edge)[...,None],lap*.9+g*.05,.62+.15*g,9)
# planks helper
def planks(rows,joints,gap=.012):
    r=np.floor(Y*rows).astype(int); off=rng.random(rows)[r]; k=np.floor((X+off)*joints).astype(int)%joints
    tone=rng.random((rows,joints))[r,k]; yy=(Y*rows)%1; xx=((X+off)*joints)%1
    g=np.minimum(np.minimum(yy,1-yy)/ (gap*rows/2),np.minimum(xx,1-xx)/(gap*joints/4)); return tone,np.clip(g,0,1)
grain=.6*noise(1.9,.05,1)+.4*noise(1.2,.02,1.2)
t,gp=planks(12,2,.006)
save('floor',mix([.50,.33,.19],[.32,.19,.10],np.clip(grain*.9+t*.45-.2,0,1))*(.35+.65*gp)[...,None],gp*.5+grain*.06,.36+.2*grain,5)
save('wood',mix([.52,.34,.19],[.27,.155,.08],np.clip((grain-.5)*1.7+.5,0,1)),grain*.3,.45+.2*grain,5)
save('lumber',mix([.80,.62,.40],[.62,.43,.24],np.clip((grain-.5)*1.6+.5,0,1)),grain*.3,.75+.1*grain,4)
t,gp=planks(8,1,.012)
save('ceiling',mix([.62,.43,.26],[.42,.27,.15],np.clip(grain*.8+t*.4-.15,0,1))*(.3+.7*gp)[...,None],gp*.6+grain*.05,.55+.1*grain,5)
# ledger stone
rows=14; t,gp=planks(rows,4,.014); n1=noise(2);n2=noise(1.2)
save('stone',mix([.60,.57,.52],[.34,.33,.32],np.clip(t*.75+n1*.5-.15,0,1))*(.25+.75*gp)[...,None]*(.8+.4*n2)[...,None],gp*(.6+t*.7)+n2*.25,.85+.1*n2,8)
# granules
n0=noise(.3);n1=noise(1.6)
save('granule',np.repeat((.62+.55*(n0-.5)*2*.8+.22*(n1-.5)*2)[...,None],3,2),n0*.5,.88+.1*n0,3)
# OSB flakes
osb=np.zeros((N,N,3),np.float32)+[.70,.52,.32]
for i in range(5200):
    cx,cy=rng.integers(0,N,2);a=rng.random()*180;L=rng.integers(22,70);w=rng.integers(8,22);v=rng.uniform(.75,1.15)
    col=[float(q*v) for q in (.72,.54,.34)]
    for ox in(-N,0,N):
        for oy in(-N,0,N):
            if -90<cx+ox<N+90 and -90<cy+oy<N+90:
                cv2.fillPoly(osb,[cv2.boxPoints(((float(cx+ox),float(cy+oy)),(float(L),float(w)),a)).astype(np.int32)],col)
save('osb',osb,osb[...,0]*.5,.8+0*X,3)
# underlayment: woven synthetic with faint printed lines
wv=(np.sin(X*2*np.pi*128)*np.sin(Y*2*np.pi*128))*.5+.5; ln=(np.abs(((Y*4)%1)-.5)<.008)
save('underlay',np.repeat((.60+.05*wv+.10*(noise(2)-.5))[...,None],3,2)*(1-.35*ln)[...,None],wv*.12+noise(2.6)*1.5,.55+.1*wv,3)
save('felt',np.repeat((.5+.5*(noise(2.2)-.5)+.12*(n0-.5))[...,None],3,2),noise(2.6)*3,.9+0*X,4)
n2=noise(2.2)
save('concrete',mix([.60,.585,.56],[.46,.45,.43],n2)*(.92+.16*n0)[...,None],n0*.25,.85+.08*n2,3)
save('grass',mix([.30,.42,.13],[.42,.52,.19],np.clip(noise(1.4)*.7+n0*.4,0,1)),n0,.95+0*X,6)
save('bark',mix([.27,.21,.16],[.12,.09,.07],noise(1.5,1,.12)),noise(1.5,1,.12),.95+0*X,8)
fb=(np.sin(X*2*np.pi*90)*.5+.5)*.5+(np.sin(Y*2*np.pi*90)*.5+.5)*.5
save('fabric',np.repeat((.74+.2*fb+.12*(n1-.5))[...,None],3,2),fb*.5,.95+0*X,4)
# sky domes (equirect, linear-ish 8-bit; strength is set in the scene)
def sky(name,zen,hor,cl_l,cl_d,cover,glow=None,gaz=.0,soft=.16):
    H,W=1024,2048; v=np.linspace(1,-1,H)[:,None]*np.ones((1,W)); el=v*np.pi/2; az=np.linspace(-np.pi,np.pi,W)[None]*np.ones((H,1))
    up=np.clip(np.sin(el),0,1); base=mix(hor,zen,np.clip(up*1.5,0,1)**.55)
    # planar cloud projection keeps perspective toward the horizon
    d=np.stack([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az)]); pr=d/(up+.16)
    n=noise(2.7);q=noise(2.0); s=lambda t,k,o:cv2.remap(t.astype(np.float32),(((pr[0]*k+o)%1)*(N-1)).astype(np.float32),(((pr[1]*k+o)%1)*(N-1)).astype(np.float32),1)
    a=s(n,.10,.3)*.7+s(q,.23,.1)*.3; b=s(n,.10,.325)*.7+s(q,.23,.13)*.3
    m=np.clip((a-(1-cover))/soft,0,1); m=m*m*(3-2*m); hz=np.clip((up-.015)/.055,0,1); m=m*hz*hz*(3-2*hz); sh=np.clip((a-b)*5+.55,0,1)*(1-.45*np.clip((a-.5)*2.5,0,1))
    img=base*(1-m[...,None])+mix(cl_d,cl_l,sh)*m[...,None]
    if glow is not None:
        dd=np.cos(el)*np.cos(az-gaz); img=img+np.array(glow)*((np.clip(dd,0,1)**7)*np.exp(-np.abs(el)*2.6))[...,None]
    cv2.imwrite(f'{OUT}/sky_{name}.jpg',(np.clip(img,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1],[1,92])
sky('day',[.018,.105,.46],[.33,.57,.88],[1.,1.,1.],[.66,.74,.84],.50,soft=.28)
def cut(img,name): cv2.imwrite(f'{OUT}/{name}.png',img)
def cluster(name,n,L,W,cols,seed):
    """leafy twig card with alpha: gives trees soft, readable foliage from few triangles"""
    r=np.random.default_rng(seed); S=1024; im=np.zeros((S,S,4),np.uint8)
    im[...,:3]=[int(c*255) for c in cols[0][::-1]]
    for i in range(n):
        t=i/n; a=r.uniform(0,2*np.pi); d=S*.40*np.sqrt(r.random()); x,y=S/2+d*np.cos(a),S/2+d*np.sin(a); th=a+r.normal(0,.7); l=L*r.uniform(.7,1.2); w=W*r.uniform(.75,1.15)
        c=np.array(cols[r.integers(len(cols))])*(.55+.6*t)*r.uniform(.85,1.15); c=tuple(int(q) for q in np.clip(c[::-1]*255,0,255))+(255,)
        u=np.linspace(0,1,14); prof=np.sin(np.pi*u**.8)*w/2; ax=np.array([np.cos(th),np.sin(th)]); nx=np.array([-ax[1],ax[0]]); o=np.array([x,y])-ax*l/2
        P=np.r_[o+np.outer(u*l,ax)+np.outer(prof,nx),(o+np.outer(u*l,ax)-np.outer(prof,nx))[::-1]]; cv2.fillPoly(im,[(P*16).astype(np.int32)],c,cv2.LINE_8,4)
        q=o+ax*l*.95; dk=tuple(int(k*.78) for k in c[:3])+(255,); cv2.line(im,tuple((o*16).astype(int)),tuple((q*16).astype(int)),dk,2,cv2.LINE_8,4)
    cut(cv2.resize(im,(512,512),interpolation=cv2.INTER_AREA),name)
cluster('leaf',230,92,46,[(.36,.50,.17),(.28,.42,.13),(.44,.56,.21),(.31,.47,.18)],1)
cluster('shrub',420,60,34,[(.25,.40,.15),(.32,.47,.18),(.20,.34,.13)],2)
