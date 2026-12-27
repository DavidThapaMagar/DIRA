"""DiRa film: builds the Blender scene and renders it with Cycles.
  python3 film.py --frames 144 --w 1280 --h 720 --samples 16            render the sequence (resumes where it stopped)
  python3 film.py --at 0,.5,1                                           single stills at those scroll positions
  add --portrait for the phone framing, --blend dira.blend to save the animated scene for the Blender app"""
import sys,os,argparse,json,time,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import bpy,mathutils
import layout as L,statics as T,parts as P,nature as N,rig as R
from meshkit import MB
VIEW=dict(front=((-13,-24,7.5),(-1.5,-1,3.3),35),shingles=((-9.5,-13.5,12.0),(-1.8,-1.2,6.3),40),metal=((-7.6,-11.5,6.2),(-2.2,-4.6,3.1),42),siding=((-3.5,-13.0,3.2),(1.4,-4.6,3.4),42),damage=((-7.6,-7.2,10.2),(-3.2,-1.0,7.5),50))
A=argparse.ArgumentParser();A.add_argument('--frames',type=int,default=144);A.add_argument('--w',type=int,default=1280);A.add_argument('--h',type=int,default=720);A.add_argument('--samples',type=int,default=16);A.add_argument('--portrait',action='store_true');A.add_argument('--at');A.add_argument('--out',default=os.path.join(HERE,'frames'));A.add_argument('--blend');A.add_argument('--tracks');A.add_argument('--step',default='0/1',help='worker i of n, e.g. 0/2');A.add_argument('--tag',default='');A.add_argument('--view',help='still camera: '+', '.join(VIEW));A.add_argument('--list',help='render exactly these frames, in this order: 0,4,8');A.add_argument('--only',help='first-last: render just this stretch');A.add_argument('--limit',type=int,default=0,help='stop after this many frames of the coarse-to-fine order')
o_=A.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:] if os.path.basename(sys.argv[0])=='film.py' else [])
TX=os.path.join(HERE,'tex');Z=np.array([0,0,1.]);SUN=np.array([-.62,-.66,.98]);SUN/=np.linalg.norm(SUN)
# ---------------------------------------------------------------- materials
TEXD={'granule':.9,'wood':1,'cedar':1,'lumber':1,'paint':.6,'stone':1,'concrete':1,'osb':1,'underlay':1,'felt':1,'grass':.6,'bark':1,'steel':.35,'asphalt':1,'mulch':1,'plaster':.5,'fabric':.8}
BUMP=TEXD
def haze(nt,shader,out):
    """aerial perspective: distant objects drift toward sky colour"""
    N_=nt.nodes.new;c=N_('ShaderNodeCameraData');m=N_('ShaderNodeMapRange');m.interpolation_type='SMOOTHSTEP';m.inputs['From Min'].default_value=120;m.inputs['From Max'].default_value=1300;m.inputs['To Max'].default_value=.93;e=N_('ShaderNodeEmission');e.inputs[0].default_value=(.47,.62,.80,1);e.inputs[1].default_value=.74;x=N_('ShaderNodeMixShader');k=nt.links.new;k(c.outputs['View Distance'],m.inputs['Value']);k(m.outputs[0],x.inputs[0]);k(shader,x.inputs[1]);k(e.outputs[0],x.inputs[2]);k(x.outputs[0],out.inputs['Surface'])
def mat(name,tex=None,rough=.6,metal=0,trans=0,inst=False,spec=.5,coat=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');n_=nt.nodes.new;k=nt.links.new;b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Specular IOR Level'].default_value=spec;b.inputs['Coat Weight'].default_value=coat
    def mul(a,c): x=n_('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1;k(a,x.inputs[6]);k(c,x.inputs[7]);return x.outputs[2]
    a=n_('ShaderNodeAttribute');a.attribute_name='Col';col=a.outputs['Color']
    uv=None
    if inst:
        i=n_('ShaderNodeAttribute');i.attribute_type='INSTANCER';i.attribute_name='icol';col=mul(col,i.outputs['Color']);u=n_('ShaderNodeUVMap');q=n_('ShaderNodeAttribute');q.attribute_type='INSTANCER';q.attribute_name='uvo';ad=n_('ShaderNodeVectorMath');k(u.outputs[0],ad.inputs[0]);k(q.outputs['Vector'],ad.inputs[1]);uv=ad.outputs[0]
    if name in('leaf','blade','petal'):   # every plant gets its own tint
        i=n_('ShaderNodeObjectInfo');h=n_('ShaderNodeHueSaturation');r=n_('ShaderNodeMapRange');r.inputs['To Min'].default_value=.485;r.inputs['To Max'].default_value=.512;k(i.outputs['Random'],r.inputs['Value']);v=n_('ShaderNodeMapRange');v.inputs['To Min'].default_value=.78;v.inputs['To Max'].default_value=1.22;k(i.outputs['Random'],v.inputs['Value']);k(r.outputs[0],h.inputs['Hue']);k(v.outputs[0],h.inputs['Value']);k(col,h.inputs['Color']);col=h.outputs[0]
    if tex:
        def im(s,d):
            t=n_('ShaderNodeTexImage');t.image=bpy.data.images.load(f'{TX}/{tex}_{s}.jpg',check_existing=True);t.image.colorspace_settings.name='Non-Color' if d else 'sRGB'
            if uv: k(uv,t.inputs[0])
            return t.outputs[0]
        col=mul(col,im('color',0));nm=n_('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=TEXD.get(tex,1);k(im('normal',1),nm.inputs['Color']);k(nm.outputs[0],b.inputs['Normal']);k(im('rough',1),b.inputs['Roughness'])
    if name not in('leaf','blade','petal','lampshade'):  # broad discolouration hides tiling
        g=n_('ShaderNodeNewGeometry');z=n_('ShaderNodeTexNoise');z.inputs['Scale'].default_value=.55;z.inputs['Detail'].default_value=5;r=n_('ShaderNodeMapRange');r.inputs['From Min'].default_value=.3;r.inputs['From Max'].default_value=.7;w=.10 if name in('paint','membrane') else .13 if name.startswith('shingle') else .24;r.inputs['To Min'].default_value=1-w;r.inputs['To Max'].default_value=1+w*.45;k(g.outputs['Position'],z.inputs['Vector']);k(z.outputs[0],r.inputs['Value']);col=mul(col,r.outputs[0])
    k(col,b.inputs['Base Color']);s=b.outputs[0]
    if trans: t=n_('ShaderNodeBsdfTranslucent');k(col,t.inputs[0]);x=n_('ShaderNodeMixShader');x.inputs[0].default_value=trans;k(s,x.inputs[1]);k(t.outputs[0],x.inputs[2]);s=x.outputs[0]
    haze(nt,s,out);return m
def materials():
    M={n:mat(n,n) for n in TEXD};M['steel']=mat('steel','steel',metal=.82);M['shingle_new']=mat('shingle_new','granule',inst=True,spec=.35);M['shingle_old']=mat('shingle_old','old',inst=True,spec=.3)
    M['metal']=mat('metal',None,.40,.35);M['frame']=mat('frame',None,.36,.1);M['membrane']=mat('membrane',None,.48);M['darkglass']=mat('darkglass',None,.03,0,spec=.9);M['leaf']=mat('leaf',None,.46,trans=.34,spec=.35);M['blade']=mat('blade',None,.55,trans=.30,spec=.25);M['petal']=mat('petal',None,.6,trans=.3)
    nt=M['darkglass'].node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');[nt.links.remove(l) for l in list(b.inputs['Base Color'].links)];b.inputs['Base Color'].default_value=(.012,.016,.018,1)
    g=bpy.data.materials.new('glass');g.use_nodes=True;nt=g.node_tree;nt.nodes.clear();n_=nt.nodes.new;k=nt.links.new;o=n_('ShaderNodeOutputMaterial');x=n_('ShaderNodeMixShader');ge=n_('ShaderNodeNewGeometry');mr=n_('ShaderNodeMapRange');mr.inputs['To Min'].default_value=1.52;mr.inputs['To Max'].default_value=1/1.52;f=n_('ShaderNodeFresnel');k(ge.outputs['Backfacing'],mr.inputs['Value']);k(mr.outputs[0],f.inputs[0]);ad=n_('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=1.0;ad.inputs[2].default_value=.035;k(f.outputs[0],ad.inputs[0]);t=n_('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.90,.94,.93,1);q=n_('ShaderNodeBsdfGlossy');q.inputs['Roughness'].default_value=.0;k(ad.outputs[0],x.inputs[0]);k(t.outputs[0],x.inputs[1]);k(q.outputs[0],x.inputs[2]);k(x.outputs[0],o.inputs[0]);M['glass']=g
    s=mat('lampshade',None,.8);b=next(n for n in s.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Emission Color'].default_value=(1,.72,.42,1);b.inputs['Emission Strength'].default_value=1.4;M['lampshade']=s;return M
# ---------------------------------------------------------------- sky
def sky_hdri():
    """bakes a physical sky with scattered cumulus to an equirect HDR image"""
    f=os.path.join(TX,'sky_10am.exr')
    if os.path.exists(f): return f
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;nt=w.node_tree;nt.nodes.clear();n_=nt.nodes.new;k=nt.links.new;o=n_('ShaderNodeOutputWorld');bg=n_('ShaderNodeBackground');st=n_('ShaderNodeTexSky');st.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in [e.identifier for e in st.bl_rna.properties['sky_type'].enum_items] else 'NISHITA';st.sun_disc=False;st.sun_elevation=math.asin(SUN[2]);st.sun_rotation=math.atan2(SUN[0],SUN[1])
    c=n_('ShaderNodeTexCoord');sp=n_('ShaderNodeSeparateXYZ');k(c.outputs['Generated'],sp.inputs[0]);cz=n_('ShaderNodeMath');cz.operation='MAXIMUM';cz.inputs[1].default_value=.035;k(sp.outputs[2],cz.inputs[0]);cv=n_('ShaderNodeCombineXYZ');k(sp.outputs[0],cv.inputs[0]);k(sp.outputs[1],cv.inputs[1]);k(cz.outputs[0],cv.inputs[2]);k(cv.outputs[0],st.inputs['Vector'])   # hold the horizon colour below eye level
    def M_(op,a,b=None):
        q=n_('ShaderNodeMath');q.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            k(v,q.inputs[i]) if hasattr(v,'links') else setattr(q.inputs[i],'default_value',v)
        return q.outputs[0]
    z=M_('ADD',M_('MAXIMUM',sp.outputs[2],0.),.09);X=M_('DIVIDE',sp.outputs[0],z);Y=M_('DIVIDE',sp.outputs[1],z)
    def cloud(ox,oy):
        v=n_('ShaderNodeCombineXYZ');k(M_('ADD',X,ox),v.inputs[0]);k(M_('ADD',Y,oy),v.inputs[1]);a=n_('ShaderNodeTexNoise');a.inputs['Scale'].default_value=.62;a.inputs['Detail'].default_value=12;a.inputs['Roughness'].default_value=.56;a.inputs['Distortion'].default_value=.25;k(v.outputs[0],a.inputs['Vector']);b=n_('ShaderNodeTexNoise');b.inputs['Scale'].default_value=.17;b.inputs['Detail'].default_value=2;k(v.outputs[0],b.inputs['Vector']);return M_('ADD',M_('MULTIPLY',a.outputs[0],.72),M_('MULTIPLY',b.outputs[0],.34))
    d0=cloud(3.1,1.7);d1=cloud(3.1+SUN[0]*.22,1.7+SUN[1]*.22);mr=n_('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs['From Min'].default_value=.560;mr.inputs['From Max'].default_value=.665;k(d0,mr.inputs['Value']);sh=n_('ShaderNodeMapRange');sh.inputs['From Min'].default_value=-.05;sh.inputs['From Max'].default_value=.06;sh.inputs['To Min'].default_value=.62;sh.inputs['To Max'].default_value=1.12;k(M_('SUBTRACT',d0,d1),sh.inputs['Value']);fd=n_('ShaderNodeMapRange');fd.interpolation_type='SMOOTHSTEP';fd.inputs['From Min'].default_value=.015;fd.inputs['From Max'].default_value=.10;k(sp.outputs[2],fd.inputs['Value'])
    cc=n_('ShaderNodeCombineColor');[k(M_('MULTIPLY',sh.outputs[0],q),cc.inputs[i]) for i,q in enumerate((.98,.99,1.03))];nr=n_('ShaderNodeVectorMath');nr.operation='SCALE';nr.inputs['Scale'].default_value=1.;k(st.outputs[0],nr.inputs[0]);mx=n_('ShaderNodeMix');mx.data_type='RGBA';k(M_('MULTIPLY',M_('MULTIPLY',mr.outputs[0],fd.outputs[0]),.93),mx.inputs['Factor']);k(nr.outputs[0],mx.inputs[6]);k(cc.outputs[0],mx.inputs[7]);k(mx.outputs[2],bg.inputs[0]);k(bg.outputs[0],o.inputs[0])
    cam=bpy.data.cameras.new('c');cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR';co=bpy.data.objects.new('c',cam);s.collection.objects.link(co);s.camera=co;co.rotation_euler=(math.pi/2,0,-math.pi/2);s.render.engine='CYCLES';s.cycles.samples=4;s.view_settings.view_transform='Raw'
    def shoot(w_,h_,path): s.render.resolution_x,s.render.resolution_y=w_,h_;s.render.image_settings.file_format='OPEN_EXR';s.render.filepath=path;bpy.ops.render.render(write_still=True)
    # normalise the clear sky so exposure is predictable
    t=os.path.join(TX,'_probe.exr');lk=[l for l in nt.links if l.to_socket==bg.inputs[0]][0];nt.links.remove(lk);k(st.outputs[0],bg.inputs[0]);shoot(256,128,t);im=bpy.data.images.load(t);a=np.array(im.pixels[:]).reshape(128,256,4);up=a[70:120,:,:3].mean();print('sky level',up);nr.inputs['Scale'].default_value=.30/max(up,1e-6);[nt.links.remove(l) for l in list(nt.links) if l.to_socket==bg.inputs[0]];k(mx.outputs[2],bg.inputs[0]);shoot(4096,2048,f);os.remove(t);return f
# ---------------------------------------------------------------- construction parts
def route(D,n,dr,s):
    """where a part comes from (or goes to) and the control point that shapes its flight"""
    x,y,z=D
    if n[2]>.4 or (z>7.2): S=np.array([1.6+2.4*s,7.6+.8*s,1.0+.25*s]);C=np.array([x*.62+S[0]*.38,y*.55+S[1]*.45,14.6+.5*s])
    elif y>4.4 or (n[1]>.6): S=np.array([x*.5+1.5,8.5,1.]);C=D+n*4+Z*1.5
    elif n[0]<-.5 or x<-5.6: S=np.array([-8.3+s,6.8,1.0]);C=np.array([-20.5,min(y,1.)*1.0-1.5-(5.5 if n[1]<-.5 else 0),z*.75+3.0])
    else: S=np.array([10.6+s,7.4,1.0]);C=np.array([18.0,-11.5+.6*s,z*.8+3.2])
    return S,C
def below(x,y,z):
    "height of whatever is under a point: a lower roof, the flat roof, the porch floor or the ground"
    h=-.02
    for P in L.PL:
        zz=P.o[2]-(P.n[0]*(x-P.o[0])+P.n[1]*(y-P.o[1]))/P.n[2];u,v=P.uv(np.array([x,y,zz]));q=P.poly;m=len(q)
        if zz<z-.12 and zz>h and all((q[(i+1)%m][0]-q[i][0])*(v-q[i][1])-(q[(i+1)%m][1]-q[i][1])*(u-q[i][0])>-1e-6 for i in range(m)): h=zz
    if L.FX0+.4<x<L.FX1 and L.FY0<y<L.FY1 and z>L.FZ: h=max(h,L.FZ)
    return h
def hoist(D,ex,n,off):
    "straight up its own wall from below, a hand's width clear of it, then pressed home"
    P_=D+n*off;b=below(P_[0],P_[1],D[2]-ex[2]/2+.05);S=np.array([P_[0],P_[1],b-ex[2]/2-.10]);return S,np.array([P_[0],P_[1],D[2]])
class Acc:
    def __init__(s): s.m=MB();s.a={k:[] for k in('t0','t1','dir','src','ctl','piv','axis','turn','own','fan')}
    def add(s,mb,t0,t1,dr,S,C,D,ax,tu,own=None,fan=(0,0,0)):
        o=0;q=0
        for V,(F,uv,m,c,sm) in zip(mb.V,mb.c): s.m.raw(V,F-o,m,c,uv,sm);o+=len(V)
        for k,v in dict(t0=t0,t1=t1,dir=float(dr),src=S,ctl=C,piv=D,axis=ax,turn=tu,own=D if own is None else own,fan=fan).items(): v=np.asarray(v,'f');s.a[k].append(np.broadcast_to(v,(o,)+v.shape))
def assembly(B,M,static):
    acc=Acc();r=np.random.default_rng(6);sec={}
    for i,(t,mb) in enumerate(zip(B.t,B.g)):
        mb,w=mb;t0,t1,dr,mode=t[:4];mats={c[2] for c in mb.c}
        if mode==0:
            o=0
            for V,(F,uv,m,c,sm) in zip(mb.V,mb.c): static.raw(V,F-o,m,c,uv,sm);o+=len(V)
            continue
        if mode==3 and mats&{'felt','underlay','membrane'} and not('felt' in mats and np.concatenate(mb.V)[:,0].min()>4.5 and np.concatenate(mb.V)[:,2].max()<3.1): continue
        V=np.concatenate(mb.V);D=(V.min(0)+V.max(0))/2;ex=np.ptp(V,axis=0);seed=((i*.61803)%1)*.6
        if mode==2: n=np.array(t[11:14])
        else:
            mv=np.array(t[4:7]);n=np.array([0,0,1.]) if D[2]>2.95 and (mats&{'granule','steel','felt'} or(mode==3) or abs(mv[2])>1.2 or (D[0]>4.7 and D[2]>2.9 and D[2]<3.6)) else mv/(np.linalg.norm(mv)+1e-9)
            if n[2]>.4 and D[2]<2.9: n=np.array([-1,0,0.]) if D[0]<-5 else np.array([1.,0,0])
        S,C=route(D,n,dr,seed)
        if 'cedar' in mats and D[2]<2.2:   # the fence grows along its line: posts, rails, then boards, each straight up into place
            S=np.array([D[0],D[1],-ex[2]/2-.12]);acc.add(mb,t0,t1+.012,dr,S,(S+D)/2,D,Z,0);continue
        if mats=={'paint'} and mode==1:   # siding, trim, gutters and downspouts never cross the yard
            h=np.array([mv[0],mv[1],0.]);h/=np.linalg.norm(h)+1e-9;S,C=hoist(D,ex,h,.30 if ex[2]<.45 and ex.max()<3.1 else .42);acc.add(mb,t0,t1+.014,dr,S,C,D,Z,0);continue
        d=max(t1-t0,.0)+(.030 if mode!=3 else .034)
        if dr>0 and D[2]<2.2 and 'cedar' in mats: d=t1-t0+.022
        ax=np.array([0,0,1.]) if n[2]<.4 else np.array([.8,.6,0]);tu=(.9 if n[2]<.4 else .55)*(1 if i%2 else -1)
        if ex.max()>3.2: tu=0
        acc.add(mb,t0,t0+d,dr,S,C,D,ax,tu)
    rr=np.random.default_rng(12)
    ob=acc.m.obj('Construction',M);[R.put(ob.data,k,np.concatenate(v)) for k,v in acc.a.items()];return ob
def sheets(B,M):
    pl_c={}
    m=MB();a={k:[] for k in('t0','t1','tw','fd','dir','src','ctl','piv','trv','nrm','s','L')}
    def strip(at,u0,u1,lo,hi,mat_,col,dd,t0,t1,dr,T_,N_,uvv):
        n=int((u1-u0)/.024)+2;U=np.linspace(u0,u1,n);v0=np.array([lo(u) for u in U]);v1=np.array([hi(u) for u in U]);k=v1-v0>1e-3
        if k.sum()<3: return
        U,v0,v1=U[k],v0[k],v1[k];n=len(U);X=np.concatenate([at(U,v0),at(U,v1)]);F=np.array([[i,i+1,i+1+n,i+n] for i in range(n-1)]);uv=np.stack([np.r_[U,U],np.r_[v0,v1]],1)[F];m.raw(X,F,mat_,col,uv,True);s=(U-u0) if dd>0 else (u1-U);s=np.r_[s,s];D=at(np.array([u0 if dd>0 else u1]),np.array([(v0.mean()+v1.mean())/2]))[0];S,C=route(D,np.array([0,0,1.]),dr,.3)
        tw=t0-.030 if dr>0 else t1
        fd=.030 if dr>0 else .022
        if id(T_) in pl_c: S=D-np.asarray(N_)*.34;C=D-np.asarray(N_)*.17;fd=.009;tw=t0-fd if dr>0 else t1   # rolls never fly: each comes up at the roof edge where its row starts, and slips away where it ends
        for q,v in dict(t0=t0,t1=t1,tw=tw,fd=fd,dir=float(dr),src=S,ctl=C,piv=D,trv=T_*dd,nrm=N_,L=u1-u0).items(): v=np.asarray(v,'f');a[q].append(np.broadcast_to(v,(2*n,)+v.shape))
        a['s'].append(s)
    for pl in L.PL: pl_c[id(pl.u)]=pl.at(0,pl.H*.4)
    fc={k:i for i,k in enumerate(pl_c)};t_in=min(x[6] for x in B.strips if x[8]>0)-.046;t_out=max(x[7] for x in B.strips if x[8]<0);print('SHEETS in',t_in,'out',t_out,len(B.strips),'first felt',min(x[6] for x in B.strips if x[8]<0))
    for pl,q,h,mt,col,dd,t0,t1,dr in B.strips:
        def edge(u,top,q=q):
            y=[]
            for i in range(len(q)):
                (a0,b0),(a1,b1)=q[i],q[(i+1)%len(q)]
                if min(a0,a1)-1e-9<=u<=max(a0,a1)+1e-9: y+= [b0,b1] if abs(a1-a0)<1e-9 else [b0+(b1-b0)*(u-a0)/(a1-a0)]
            return (max(y) if top else min(y)) if y else 0
        strip(lambda U,V,pl=pl,h=h:pl.at(U,V,h+.001),q[:,0].min(),q[:,0].max(),lambda u:edge(u,0),lambda u:edge(u,1),mt,col,dd,t0,t1,dr,pl.u,pl.n,1)
    for x0,x1,y0,y1,z,dd,t0,t1 in B.flat: strip(lambda U,V:np.c_[U,V,np.full(len(U),z)],x0,x1,lambda u:y0,lambda u:y1,'membrane',(.80,.81,.81),dd,t0,t1+.006,1,np.array([1.,0,0]),Z,1)
    n=P.PL[0];o=m.obj('Sheets',M);[R.put(o.data,k,np.concatenate(v)) for k,v in a.items()]
    # old membrane on the flat roof
    return o
def shingle_objects(M):
    out=[]
    for nm in('new','old'):
        co=bpy.data.collections.new('Shingles '+nm)
        for k in range(4 if nm=='new' else 8):
            V,F,C=(P.VN if nm=='new' else P.VO)[k%4];V=V.copy();r=np.random.default_rng(k)
            V[:,1]+=np.where(V[:,1]<.02,r.normal(0,.0016,len(V)),0)*(1 if nm=='new' else 2.2);m=MB()
            if nm=='old' and k>=4:   # weathered butts lift and curl
                m2=MB();m2.raw(V,F,'x',np.repeat(C[:,None],3,1),np.zeros((len(F),4,2)));V=V.copy();V[:,2]+=.030*np.clip(1-V[:,1]/.15,0,1)*(1+.6*np.sin(V[:,0]*9+k*3))
            m.raw(V,F,'shingle_'+nm,np.repeat(C[:,None],3,1),np.stack([V[F][:,:,0],V[F][:,:,1]],2)/.6);ob=m.obj(f'Shingle {nm} {k}',M);bpy.context.scene.collection.objects.unlink(ob);co.objects.link(ob)
        D=L.NEW if nm=='new' else L.OLD;A_={k:[] for k in('t0','t1','dir','src','ctl','piv','axis','turn','fan','rot','scl','var','icol','uvo')};X=[];TL=np.arctan(.0098/L.EXPO);cnt={}
        for ip,u,v,w,k,t0,t1,s in D:
            pl=L.PL[int(ip)];hs=min(1,(pl.H-v+.01)/L.SH);tone=(u*7.7+v*31.3)%1;d=pl.at(u,v)+pl.n*.032;B3=np.c_[pl.u,pl.v,pl.n]@L.rot((1,0,0),-TL)
            var=int(k)
            if nm=='new': c=np.array(P.CHAR)*1.12*(.86+.30*tone)*(1+.035*np.array([np.sin(tone*40),0,-np.sin(tone*40)]))
            else:
                q=L.patch(ip,u,v);var+=4 if q>.66 and tone>.35 else 0;B3=B3@L.rot((0,0,1),(tone-.5)*.05*(q>.72));g=np.array([.215,.178,.145])*(.76+.42*tone);st=np.clip((np.sin(u*2.3+ip)+np.sin(u*5.1))*.22+.05,0,1)*(1-v/7);c=g*(1-.38*st)
            key=(ip,np.floor(u/2.4),np.floor(v/.858));j=cnt[key]=cnt.get(key,-1)+1
            gc=pl.at(min(np.floor(u/2.4)*2.4+1.2,pl.L-.3),min(np.floor(v/.858)*.858+.36,pl.H-.2))+pl.n*(.06+.011*(j%20));S,C=route(gc,np.array([0,0,1.]),1,s);X.append(d)
            for q,val in dict(t0=t0,t1=t1,dir=1. if nm=='new' else -1.,src=S+Z*.011*(j%20),ctl=C+Z*.011*(j%20),piv=gc,fan=d-gc,axis=(.8,.6,0),turn=.5*(1 if s>.5 else -1),rot=np.array(mathutils.Matrix(B3.tolist()).to_euler()),scl=(w,hs,1),var=var,icol=c,uvo=(u*1.67+s*3,v*1.67,0)).items(): A_[q].append(val)
        ob=R.points('Shingles '+nm,X,{k:np.array(v,'i') if k=='var' else np.array(v,'f') for k,v in A_.items()});out.append((ob,R.shingle(co,'DiRa Shingle '+nm)))
    return out
# ---------------------------------------------------------------- landscape
def in_paving(x,y,g=0.):
    b=((-11.0,-6.5,-20.5,-5.6),(-6.6,-1.5,-10.95,-9.65),(-3.35,-1.55,-9.7,-5.9),(-12.1,-5.4,-5.3,1.9),(-5.6,5.1,-5.7,4.3),(4.5,9.3,-4.5,1.5),(-5.45,-3.4,-6.8,-5.6),(-1.5,.6,-6.8,-5.6),(.55,5.15,-6.35,-4.9),(4.95,9.25,-5.55,-4.4),(-13.25,-12.05,-5.05,-2.65),(-12.15,-11.05,-6.65,-5.25),(-90,90,-19.15,-17.55),(-90,90,-40,-20.4),(7.9,9.0,1.4,2.5));z=np.zeros(len(x),bool)
    for a,c,d,e in b: z|=(x>a-g)&(x<c+g)&(y>d-g)&(y<e+g)
    for bx in(-34,32): z|=(np.abs(x-bx)<9)&(np.abs(y-1)<5.5)
    return z
def landscape(M):
    def coll(n,ms):
        c=bpy.data.collections.new(n)
        for i,m in enumerate(ms): o=m.obj(f'{n} {i}',M);bpy.context.scene.collection.objects.unlink(o);c.objects.link(o)
        return c
    r=np.random.default_rng(21);out=[]
    tr=coll('Trees',[N.broadleaf(40),N.broadleaf(41,wide=1.35,tone=(.080,.122,.038)),N.broadleaf(42,wide=.8,tone=(.108,.142,.036)),N.broadleaf(43,nleaf=36000,wide=1.1,tone=(.120,.135,.034)),N.conifer(44)]);X=[];Q={k:[] for k in('rot','scl','var','phase','sway')}
    for i,(x,y,h,k) in enumerate(T.TREES):
        q=np.hypot(x,y);v=int(r.choice(5,p=(.28,.24,.22,.12,.14))) if q>18 else [0,3,1][k]
        if 9<x<14 and -14<y<-10: v=3
        s=h/8.2*r.uniform(.92,1.12);X.append((x+r.normal(0,.6),y+r.normal(0,.6),float(L.gz(x,y))-.05));Q['rot'].append((0,0,r.uniform(0,6.28)));Q['scl'].append((s*r.uniform(.92,1.08),s*r.uniform(.92,1.08),s));Q['var'].append(v);Q['phase'].append(r.uniform(0,6.28));Q['sway'].append(.0035)
    f=lambda Q:{k:np.array(v,'i') if k=='var' else np.array(v,'f') for k,v in Q.items()};out.append((R.points('Trees',X,f(Q)),R.scatter(tr,'DiRa Trees')))
    sh=coll('Shrubs',[N.bush(1),N.bush(2,tone=(.062,.098,.03)),N.bush(3,2000,.045,(.055,.088,.03),(.62,.60,.55)),N.bush(4,1500,.05,(.05,.08,.03),(.42,.20,.33)),N.tuftgrass(5),N.bush(6,1700,.05,(.10,.045,.035))]);X=[];Q={k:[] for k in Q}
    def bush(x,y,s,v,z=.06): X.append((x,y,z));Q['rot'].append((0,0,r.uniform(0,6.28)));Q['scl'].append((s*r.uniform(.92,1.1),s*r.uniform(.92,1.1),s*r.uniform(.88,1.08)));Q['var'].append(v);Q['phase'].append(r.uniform(0,6.28));Q['sway'].append(.012)
    for x,y,s in T.BASE_SHRUBS: bush(x,y,s,int(r.integers(0,2)))
    for bx in(-34,32,-60,58,-40,-14,14,40):
        for k in range(7): bush(bx-4+k*1.4+r.normal(0,.2),(-3.9 if bx in(-34,32,-60,58) else 36.8)+r.normal(0,.2),r.uniform(.45,.75),int(r.integers(0,3)),0)
    for k in range(9): bush(r.uniform(10,14),r.uniform(3,11),r.uniform(.5,.9),int(r.integers(0,2)),-.05)
    out.append((R.points('Shrubs',X,f(Q)),R.scatter(sh,'DiRa Shrubs')))
    # new planting comes up out of its beds, one plant after another
    X=[];A_={k:[] for k in('t0','t1','dir','src','ctl','piv','axis','turn','fan','rot','scl','var','icol','uvo')}
    for i,(x,y,s) in enumerate(T.NEW_SHRUBS):
        d=np.array([x,y,.06]);S=d-Z*1.5*s;C=d-Z*.5*s;X.append(d)
        for q,val in dict(t0=.808+.0022*i,t1=.830+.0022*i,dir=1.,src=S,ctl=C,piv=d,axis=(0,0,1),turn=0,fan=(0,0,0),rot=(0,0,i*2.1),scl=(s,s,s*.95),var=[0,2,4,1,3,4,0,2][i%8],icol=(1,1,1),uvo=(0,0,0)).items(): A_[q].append(val)
    out.append((R.points('New planting',X,{k:np.array(v,'i') if k=='var' else np.array(v,'f') for k,v in A_.items()}),R.shingle(sh,'DiRa Planting')))
    big=coll('Lawn',[N.lawn(60+i,.62,2600) for i in range(5)]);small=coll('Lawn edge',[N.lawn(70+i,.21,2600) for i in range(4)])
    def tiles(c,size,xs,ys,test,nm):
        x,y=np.meshgrid(xs,ys);x=x.ravel()+r.normal(0,.02,x.size);y=y.ravel()+r.normal(0,.02,y.size);k=test(x,y);x,y=x[k],y[k];n=len(x);R_=np.c_[0*x,0*x,r.uniform(0,6.28,n)];s=r.uniform(.8,1.2,n)*(1+.18*np.sin(x*.5+np.sin(y*.4)*2));out.append((R.points(nm,np.c_[x,y,L.gz(x,y)],dict(rot=R_,scl=np.c_[1+0*x,1+0*x,s],var=r.integers(0,5 if nm=='Lawn' else 4,n).astype('i'),phase=x*.4+y*.3,sway=0*x)),R.scatter(c,'DiRa '+nm)));print(nm,n)
    vis=lambda x,y:np.hypot((x+1)/34,(y+6)/27)+.08*np.sin(x*.7)*np.sin(y*.9)<1
    a,b=np.arange(-36,34,.6),np.arange(-20.2,22,.6);tiles(big,.6,a,b,lambda x,y:vis(x,y)&~in_paving(x,y,.31),'Lawn');tiles(small,.2,np.arange(-15,11,.2),np.arange(-20.4,4,.2),lambda x,y:in_paving(x,y,.31)&~in_paving(x,y,.07)&(y<4),'Lawn edge');return out
# ---------------------------------------------------------------- assembly of the whole scene
def build():
    hd=sky_hdri();bpy.ops.wm.read_factory_settings(use_empty=True);M=materials();s=bpy.context.scene;st=MB();h=T.house();o=0;t=time.time()
    B=P.build();con=assembly(B,M,st);[st.raw(V,F-q,m,c,uv,sm) for V,(F,uv,m,c,sm),q in zip(h.V,h.c,np.cumsum([0]+[len(v) for v in h.V]))]
    hs=st.obj('House',M);bv=hs.modifiers.new('Bevel','BEVEL');bv.width=.007;bv.segments=2;bv.limit_method='ANGLE';bv.angle_limit=math.radians(50);bv.harden_normals=False
    ld=MB();T.hood(ld);ld.obj('Neighbourhood',M);L_=[(con,R.flight()),(sheets(B,M),R.unroll()),*shingle_objects(M),*landscape(M)];mods=[(ob,R.attach(ob,g)) for ob,g in L_]
    for e in T.ROOMS: q=bpy.data.lights.new('room','POINT');q.energy=3.5;q.color=(1,.80,.58);q.shadow_soft_size=.2;x=bpy.data.objects.new('room',q);s.collection.objects.link(x);x.location=e+Z*.35
    w=bpy.data.worlds.new('10am');s.world=w;w.use_nodes=True;nt=w.node_tree;nt.nodes.clear();n_=nt.nodes.new;ow=n_('ShaderNodeOutputWorld');bg=n_('ShaderNodeBackground');e=n_('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(hd);tc=n_('ShaderNodeTexCoord');mp=n_('ShaderNodeMapping');mp.name='Drift';nt.links.new(tc.outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.95;lp=n_('ShaderNodeLightPath');gr=n_('ShaderNodeHueSaturation');gr.inputs['Saturation'].default_value=1.25;gr.inputs['Value'].default_value=.62;tn=n_('ShaderNodeMix');tn.data_type='RGBA';tn.blend_type='MULTIPLY';tn.inputs['Factor'].default_value=1;tn.inputs[7].default_value=(.52,.76,1.08,1);nt.links.new(gr.outputs[0],tn.inputs[6]);gx=n_('ShaderNodeMix');gx.data_type='RGBA';nt.links.new(e.outputs[0],gr.inputs['Color']);nt.links.new(lp.outputs['Is Camera Ray'],gx.inputs['Factor']);nt.links.new(e.outputs[0],gx.inputs[6]);nt.links.new(tn.outputs[2],gx.inputs[7]);nt.links.new(gx.outputs[2],bg.inputs[0]);nt.links.new(bg.outputs[0],ow.inputs[0])
    d=bpy.data.lights.new('Sun','SUN');d.energy=5.6;d.angle=.0093;d.color=(1,.945,.86);q=bpy.data.objects.new('Sun',d);s.collection.objects.link(q);q.rotation_euler=mathutils.Vector(-SUN).to_track_quat('-Z','Y').to_euler()
    c=bpy.data.cameras.new('Drone');co=bpy.data.objects.new('Drone',c);s.collection.objects.link(co);s.camera=co;co.rotation_mode='QUATERNION';print('scene built in',round(time.time()-t),'s',flush=True);return mods,co,mp
def inp(m): return next(i.identifier for i in m.node_group.interface.items_tree if i.name=='Progress')
def progress(m,v):
    """Blender 5.3+ exposes modifier inputs as properties; older versions use item access"""
    k=inp(m)
    if hasattr(m,'properties'): getattr(m.properties.inputs,k).value=float(v)
    else: m[k]=float(v)
def pose(p,mods,co,mp,portrait):
    for ob,m in mods:
        if ob.name.startswith('Lawn'): continue   # static, so Cycles can keep it in memory
        progress(m,p);ob.update_tag()
    P_,T_=L.CAMP(p),L.CAMT(p);c=co.data;c.clip_start=1;c.clip_end=900
    if o_.view: v=VIEW[o_.view];P_,T_=np.array(v[0],float),np.array(v[1],float);c.sensor_width=36;c.lens=v[2];c.clip_start=.3
    elif portrait: c.sensor_fit='VERTICAL';c.sensor_height=36;c.lens=36;T2=T_+Z*2.6;P_=T_+(P_-T_)*1.06;T_=T2;c.shift_x=.01;c.shift_y=0
    else: c.sensor_width=36;c.lens=L.LENS;c.shift_x=-.115
    co.location=P_;q=mathutils.Vector(T_-P_).to_track_quat('-Z','Y');q=q if co.rotation_quaternion.dot(q)>=0 else -q;co.rotation_quaternion=q;c.dof.use_dof=True;c.dof.focus_distance=float(np.linalg.norm((T_ if o_.view else np.array([-1.5,-3.,4.]))-P_));c.dof.aperture_fstop=5.6;mp.inputs['Rotation'].default_value[2]=math.radians(1.2)*p;bpy.context.view_layer.update()
def setup(w,h,n):
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.samples=n;hi=n>=48;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='ACCURATE';c.denoising_quality='HIGH';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.max_bounces=8 if hi else 3;c.diffuse_bounces=3 if hi else 1;c.glossy_bounces=3 if hi else 1;c.transmission_bounces=6 if hi else 2;c.transparent_max_bounces=8;c.adaptive_threshold=.015 if hi else .05;c.adaptive_min_samples=8;c.sample_clamp_indirect=3;c.caustics_reflective=c.caustics_refractive=False;c.blur_glossy=.5;c.seed=7;s.render.use_persistent_data=True;s.render.resolution_x,s.render.resolution_y=w,h;v=s.view_settings;v.view_transform='AgX';v.look='AgX - Medium High Contrast';v.exposure=.78;s.render.image_settings.file_format='PNG'
    for dev in('METAL','OPTIX','CUDA','HIP'):
        try:
            p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type=dev;p.get_devices();g=[d for d in p.devices if d.type==dev]
            if g: [setattr(d,'use',True) for d in g];c.device='GPU';print('rendering on',dev);break
        except Exception: pass
def order(n):
    """coarse to fine, so a stopped render is still an evenly spaced film"""
    out=[];seen=set()
    for st in(16,8,4,2,1):
        for f in [*range(0,n,st),n-1]:
            if f not in seen: seen.add(f);out.append(f)
    return out
def main():
    mods,co,mp=build();setup(o_.w,o_.h,o_.samples);s=bpy.context.scene;tag='portrait' if o_.portrait else 'landscape'
    if o_.tracks:
        from bpy_extras.object_utils import world_to_camera_view as wv
        s.render.resolution_x,s.render.resolution_y=o_.w,o_.h;A_=json.load(open(os.path.join(HERE,'anchors.json')));r=[]
        for f in range(o_.frames): pose(f/(o_.frames-1),mods[:0],co,mp,o_.portrait);r.append([round(v,4) for a in A_ for v in (lambda q:(q.x,1-q.y))(wv(s,co,mathutils.Vector(a['at'])))])
        json.dump(dict(ids=[a['id'] for a in A_],points=r),open(o_.tracks,'w'),separators=(',',':'));return
    if o_.blend:
        s.frame_start,s.frame_end=1,o_.frames;s.render.fps=24
        for f in range(o_.frames):
            pose(f/(o_.frames-1),mods,co,mp,o_.portrait);co.keyframe_insert('location',frame=f+1);co.keyframe_insert('rotation_quaternion',frame=f+1);co.data.dof.keyframe_insert('focus_distance',frame=f+1)
        for ob,m in mods:
            for f,v in((1,0.),(o_.frames,1.)):
                progress(m,v)
                if hasattr(m,'properties'): getattr(m.properties.inputs,inp(m)).keyframe_insert('value',frame=f)
                else: m.keyframe_insert(f'["{inp(m)}"]',frame=f)
        cu=bpy.data.curves.new('Drone path','CURVE');cu.dimensions='3D';sp=cu.splines.new('BEZIER');k=np.linspace(0,1,13);sp.bezier_points.add(12)
        for b,p in zip(sp.bezier_points,k): b.co=L.CAMP(p);b.handle_left_type=b.handle_right_type='AUTO'
        s.collection.objects.link(bpy.data.objects.new('Drone path',cu));bpy.ops.file.pack_all() if False else None;bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(o_.blend),compress=True);print('saved',o_.blend);return
    os.makedirs(os.path.join(o_.out,tag),exist_ok=True)
    if o_.at: jobs=[(float(p),os.path.join(o_.out,f'still_{tag}_{int(float(p)*1000):04d}{o_.tag}.png')) for p in o_.at.split(',')]
    else:
        i,n=map(int,o_.step.split('/'));jobs=[(f/(o_.frames-1),os.path.join(o_.out,tag,f'f{f:04d}.png')) for f in order(o_.frames) if (seq:=globals().__setitem__('_k',globals().get('_k',-1)+1)) is None and globals()['_k']%n==i]
    if o_.list: jobs=[(int(f)/(o_.frames-1),os.path.join(o_.out,tag,f'f{int(f):04d}.png')) for f in o_.list.split(',')]
    if o_.only: lo,hi=map(int,o_.only.split('-'));jobs=[j for j in jobs if lo<=int(j[1][-8:-4])<=hi]
    if o_.limit: jobs=jobs[:o_.limit]
    for p,f in jobs:
        if not o_.at and os.path.exists(f) and os.path.getsize(f)>10000: continue
        t=time.time();pose(p,mods,co,mp,o_.portrait);s.render.filepath=f+'.part.png';bpy.ops.render.render(write_still=True);os.replace(f+'.part.png',f);print('FRAME',os.path.basename(f),round(time.time()-t,1),'s',flush=True)
if __name__=='__main__': main()
