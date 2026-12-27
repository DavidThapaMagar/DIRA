"""4K procedural PBR sets (albedo, normal, roughness) + sky HDRI clouds. python3 textures.py
Real-world tile sizes live in TILE below; nothing is downloaded."""
import numpy as np,cv2,os,sys
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex');rng=np.random.default_rng(7);cv2.setNumThreads(2)
def noise(N,beta=2.,ax=1.,ay=1.,lo=0,hi=1e9):
    f=np.fft.rfft2(rng.standard_normal((N,N),dtype=np.float32));fy=np.fft.fftfreq(N).astype('f')[:,None]*N*ay;fx=np.fft.rfftfreq(N).astype('f')[None]*N*ax;r=np.sqrt(fx**2+fy**2);r[0,0]=1;a=r**(-beta/2);a[(r<lo)|(r>hi)]=0;a[0,0]=0
    n=np.fft.irfft2(f*a,s=(N,N)).astype('f');return np.clip((n-n.mean())/n.std()*.2+.5,0,1)
mix=lambda a,b,t:np.array(a,'f')*(1-t[...,None])+np.array(b,'f')*t[...,None]
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def save(n,col,h,rough,depth):
    """depth = height range / tile size, so normals are physically scaled"""
    N=h.shape[0];k=depth*N/2;dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;l=1/np.sqrt(dx*dx+dy*dy+1);nm=np.dstack([l,dy*l,-dx*l])
    w=lambda s,i:cv2.imwrite(f'{OUT}/{n}_{s}.jpg',i,[1,93]);w('color',(np.clip(col,0,1)[...,::-1]*255).astype('u1'));w('normal',((nm*.5+.5)*255).astype('u1'));w('rough',(np.clip(rough,0,1)*255).astype('u1'));print(n,N,flush=True)
def grid(N): return np.mgrid[0:N,0:N].astype('f')/N
def wood(name,N,a,b,knots,contrast=1.5,rough=.6):
    Y,X=grid(N);warp=noise(N,2.6,.25,1)*.05
    kn=np.zeros((N,N),'f');dist=np.zeros((N,N),'f')
    for _ in range(knots):
        cx,cy,r=rng.random(),rng.random(),rng.uniform(.006,.015);dx=(X-cx+.5)%1-.5;dy=(Y-cy+.5)%1-.5;q=np.sqrt((dx*.45)**2+dy**2)/r;kn=np.maximum(kn,1-S(q,.7,1.15));dist+=np.sign(dy)*r*1.5*np.exp(-(q/2.2)**2)
    v=Y+warp+dist;rings=.5+.5*np.sin(v*2*np.pi*34+6*noise(N,2.4,.12,1));fine=noise(N,1.1,.012,1.);pores=S(noise(N,.5,.02,1),.68,.8)
    t=np.clip(((.45*rings+.55*fine)-.5)*contrast+.5,0,1);c=mix(a,b,t)*(1-.35*pores[...,None])*(.86+.28*noise(N,2.2,.4,1)[...,None]);c=c*(1-.62*kn[...,None])
    save(name,c,fine*.5+rings*.25-pores*.5-kn*.3,rough+.18*fine+.1*pores,.0016)
which=sys.argv[1:] or ['granule','wood','cedar','lumber','paint','stone','concrete','osb','underlay','felt','grass','bark','steel','asphalt','mulch','plaster','fabric','old']
N=4096
for w in which:
    if w in('granule','old'):   # 0.6 m tile: ceramic-coated mineral granules ~1.5 mm
        g=noise(N,.15,1,1,0,1100);g2=noise(N,.9,1,1,2,300);b=noise(N,2.2);f=S(g,.3,.7)
        if w=='granule': c=np.repeat((.40+.62*(f-.5)+.25*(g2-.5)+.28*(b-.5))[...,None],3,2)*np.array([1.,.995,1.01],'f')*2; warm=S(noise(N,.2,1,1,0,1100),.74,.8);c=c*(1-warm[...,None]*.0)+warm[...,None]*np.array([.18,.13,.08],'f')
        else: bare=S(b*.7+noise(N,1.2)*.3,.52,.66);c=np.repeat((.78+.55*(f-.5)+.3*(g2-.5))[...,None],3,2);c=c*(1-.38*bare[...,None])
        save(w,c,f*.8+g2*.2,.93-.05*f,.0022)
    if w=='wood': wood('wood',N,(.40,.235,.125),(.185,.095,.045),7,1.6,.42)
    if w=='cedar': wood('cedar',N,(.60,.40,.235),(.40,.235,.125),16,1.3,.72)
    if w=='lumber': wood('lumber',2048,(.74,.58,.38),(.58,.41,.23),9,1.2,.75)
    if w=='paint':     # fibre-cement / painted board, 1.2 m tile: faint embossed grain
        e=noise(N,1.3,.03,1);d=noise(N,2.4);c=mix((.93,.93,.92),(.82,.815,.79),d*.75+.25*S(noise(N,1.6,1,.25),.55,.8));save(w,c,e,.52+.16*e+.1*d,.0007)
    if w=='stone':     # 1.7 m tile ledger stone
        n=2048;Y,X=grid(n);h=np.zeros((n,n),'f');c=np.zeros((n,n,3),'f');rows=np.cumsum(np.r_[0,rng.uniform(.6,1.5,15)]);rows/=rows[-1];wx=(noise(n,2.2)-.5)*.012;wy=(noise(n,2.2)-.5)*.012;pal=np.array([(.50,.46,.40),(.40,.38,.35),(.56,.52,.45),(.33,.32,.31),(.46,.40,.33),(.60,.57,.51)],'f');fine=noise(n,1.3);mid=noise(n,2.1)
        for r0,r1 in zip(rows,rows[1:]):
            x=rng.random();end=x+1
            while x<end-.02:
                l=min(rng.uniform(.07,.30),end-x);yy=(Y+wy-r0)/(r1-r0);xx=((X+wx-x)%1)/l;ed=np.minimum(np.minimum(yy,1-yy)*(r1-r0),np.minimum(xx,1-xx)*l);m=(yy>=0)&(yy<1)&(xx>=0)&(xx<1);z=S(ed,.0012,.008);tone=pal[rng.integers(6)]*rng.uniform(.82,1.15);H=rng.uniform(.5,1);h[m]=(z*H)[m];c[m]=(tone*(.35+.65*z[...,None]))[m];x+=l
        c*=(.72+.56*mid[...,None])*(.82+.36*fine[...,None]);save(w,c,h+fine*.16+mid*.25,.86+.1*fine,.018)
    if w=='concrete':  # 2.6 m tile, broom finish + aggregate + stains
        ag=noise(N,.35,1,1,60,1400);br=noise(N,.7,1,.012);st=noise(N,2.7);sp=S(noise(N,1.0,1,1,20,500),.72,.8);c=mix((.56,.54,.505),(.41,.395,.37),st*.65+.35*noise(N,1.8))*(.86+.28*ag[...,None])*(1-.25*sp[...,None]);save(w,c,ag*.5+br*.5-sp*.5,.86+.1*ag,.0009)
    if w=='asphalt': g=noise(2048,.3,1,1,30,900);st=noise(2048,2.4);save(w,mix((.17,.17,.175),(.11,.11,.115),st)*(.7+.6*g[...,None]),g,.92-.1*g,.002)
    if w=='mulch':
        n=2048;im=np.zeros((n,n,3),'f')+.05;h=np.zeros((n,n),'f')
        for i in range(9000):
            cx,cy=rng.integers(0,n,2);L=rng.integers(24,110);wd=rng.integers(6,20);a=rng.random()*180;v=rng.uniform(.5,1.3);col=[float(x*v) for x in((.155,.088,.052),(.12,.072,.045),(.20,.125,.08))[rng.integers(3)]]
            for ox in(-n,0,n):
                for oy in(-n,0,n):
                    if -120<cx+ox<n+120 and -120<cy+oy<n+120: q=cv2.boxPoints(((float(cx+ox),float(cy+oy)),(float(L),float(wd)),a)).astype('i4');cv2.fillPoly(im,[q],col);cv2.fillPoly(h,[q],i/9000*.6+.4)
        save(w,im*(.7+.6*noise(n,1.,1,1)[...,None]),h,.95+0*h,.02)
    if w=='osb':
        n=2048;im=np.zeros((n,n,3),'f')+np.array([.62,.46,.28],'f')
        for i in range(9000):
            cx,cy=rng.integers(0,n,2);L=rng.integers(40,140);wd=rng.integers(14,44);a=rng.random()*180;v=rng.uniform(.72,1.12);col=[float(q*v) for q in(.62,.455,.275)]
            for ox in(-n,0,n):
                for oy in(-n,0,n):
                    if -150<cx+ox<n+150 and -150<cy+oy<n+150: cv2.fillPoly(im,[cv2.boxPoints(((float(cx+ox),float(cy+oy)),(float(L),float(wd)),a)).astype('i4')],col)
        save(w,im*(.86+.28*noise(n,.9,.2,1)[...,None]),im[...,0],.8+0*im[...,0],.002)
    if w=='underlay': n=2048;Y,X=grid(n);wv=(np.sin(X*2*np.pi*220)*np.sin(Y*2*np.pi*220))*.5+.5;ln=np.abs((Y*4)%1-.5)<.006;wr=noise(n,2.6);save(w,np.repeat((.66+.05*wv+.12*(wr-.5))[...,None],3,2)*(1-.4*ln[...,None]),wv*.05+wr,.5+.1*wv,.006)
    if w=='felt': n=2048;wr=noise(n,2.3);save(w,np.repeat((.55+.5*(wr-.5)+.2*(noise(n,.4)-.5))[...,None],3,2),wr,.92+0*wr,.008)
    if w=='grass': n=2048;save(w,mix((.075,.085,.032),(.125,.115,.055),noise(n,1.2)),noise(n,.8),.97+0*noise(n),.01)
    if w=='bark': n=2048;r=noise(n,1.5,1,.10);save(w,mix((.25,.215,.175),(.095,.078,.062),1-r)*(.75+.5*noise(n,.9)[...,None]),r,.95+0*r,.03)
    if w=='steel': n=2048;b=noise(n,.6,1,.006);wv=noise(n,3.0,1,.5);save(w,np.repeat((.94+.06*b)[...,None],3,2),b*.06+wv,.33+.14*b,.0016)
    if w=='plaster': n=1024;d=noise(n,2);save(w,mix((.9,.89,.86),(.84,.83,.80),d),noise(n,1.),.9+0*d,.0008)
    if w=='fabric': n=1024;Y,X=grid(n);f=(np.sin(X*2*np.pi*90)+np.sin(Y*2*np.pi*90))*.25+.5;save(w,np.repeat((.75+.2*f)[...,None],3,2),f,.95+0*f,.004)
