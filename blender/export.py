"""Writes the website's 3D data. python3 export.py"""
import os,json,sys,numpy as np,bpy
import scene as S,layout as L,statics as T,parts as P
from meshkit import MB
OUT=os.path.join(S.HERE,'..','web','public','models');os.makedirs(OUT,exist_ok=True)
def glb(name,objs):
    bpy.context.view_layer.update()
    for x in bpy.context.view_layer.objects: x.select_set(x in objs)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{name}.glb',export_format='GLB',use_selection=True,export_yup=True,export_vertex_color='ACTIVE',export_image_format='WEBP',export_image_quality=82);print('GLB',name,round(os.path.getsize(f'{OUT}/{name}.glb')/1e6,2),sum(len(p.vertices)-2 for o in objs for p in o.data.polygons),'tris',flush=True)
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True);M=S.materials(S.ALL);B=P.build();house=S.subdiv(T.house(),.55);done=P.seated(B,1.0,False);r=np.random.default_rng(4)
    roof=MB()   # simple roof slabs stand in for the shingles when casting shade
    for q in L.PL: P.sheet(roof,q,q.poly,0,.05,'osb',(1,1,1))
    tree=S.bvh(house,done,roof);house=S.ao(tree,house)
    for i,(x,y,s) in enumerate(T.BASE_SHRUBS): T.shrub(house,x,y,s,r,z=.03)
    hood=MB();T.hood(hood)
    g=lambda mb,keep:keep
    glb('house',[S.obj(house,'House',M)]);glb('land',[S.obj(hood,'Land',M)]);t=[]
    for i in range(3):
        for lod,(n,s) in enumerate(((1300,.52),(480,.80),(170,1.25))): m=MB();T.tree(m,40+i,n,s,lod==0);t.append(S.obj(m,f'Tree{i}_{lod}',M))
    glb('trees',t)
    mats={};
    for i,(t_,(mb,w)) in enumerate(zip(B.t,B.g)):
        shaded=S.ao(tree,mb,1.6,.5) if t_[3]!=4 and any(c[2] in('boards','paint','steel','wood','membrane') for c in mb.c) else mb
        o=0
        for V,(F,uv,m,c,s) in zip(shaded.V,shaded.c):
            F=F-o;o+=len(V);k=F.shape[1];X=V[F].reshape(-1,3);c=np.asarray(c);c=c.reshape(-1,3) if c.ndim==3 else np.repeat(c,k,0);tri=np.array([[0,a,a+1] for a in range(1,k-1)]).ravel();ix=(np.arange(len(F))[:,None]*k+tri).ravel()
            d=mats.setdefault(m,dict(p=[],u=[],c=[],i=[],w=[],x=[],n=0));d['p'].append(X);d['u'].append(np.asarray(uv).reshape(-1,2));d['c'].append(c);d['i'].append(np.full(len(X),i));d['w'].append(np.zeros(len(X)) if w is None else w(X));d['x'].append(ix+d['n']);d['n']+=len(X)
    buf=bytearray();meta=dict(pieces=np.round(B.t,4).tolist(),rolls=np.round(B.rolls,4).tolist(),meshes=[],planes=[[*np.round(p.u,5),*np.round(p.v,5),*np.round(p.n,5)] for p in L.PL],variants={},shingles={})
    def put(a,t):
        while len(buf)%4: buf.append(0)
        o=len(buf);buf.extend(np.ascontiguousarray(a,t).tobytes());return o
    for m,d in mats.items():
        C=lambda k:np.concatenate(d[k]);X=C('p');meta['meshes'].append(dict(mat=m,n=len(X),tris=len(C('x'))//3,pos=put(np.clip(np.round((X+[20,15,1])*1800),0,65535),'<u2'),uv=put(C('u'),'<f4') if m in S.TEX+['shrub'] else -1,col=put(np.clip(C('c')*120,0,255),'u1'),id=put(C('i'),'<u2'),wipe=put(np.clip(C('w'),0,1)*65535,'<u2'),idx=put(C('x'),'<u4')))
    for nm,V in(('new',P.VN),('old',P.VO)): meta['variants'][nm]=[dict(p=np.round(v[f],5).reshape(-1,3).tolist(),c=np.round(np.repeat(c,4),3).tolist()) for v,f,c in V]
    for nm,R in P.shingle_rows().items(): meta['shingles'][nm]=[dict(n=len(r_),at=put(r_,'<f4')) for r_ in R]
    q=np.linspace(0,1,241);meta['curves']={n:np.round([np.atleast_1d(f(p)) for p in q],4).tolist() for n,f in dict(cam=L.CAMP,tgt=L.CAMT,lens=L.LENS).items()}
    meta['trees']=np.round([[x,y,float(L.gz(x,y)),h,k] for x,y,h,k in T.TREES],2).tolist()
    open(f'{OUT}/build.bin','wb').write(buf);json.dump(meta,open(f'{OUT}/build.json','w'),separators=(',',':'));print({m['mat']:m['tris'] for m in meta['meshes']},len(buf)/1e6,'MB bin',os.path.getsize(f'{OUT}/build.json')/1e6)
main()
