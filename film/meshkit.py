"""Tiny mesh builder: accumulates numpy chunks -> one Blender object with UVs, colours, materials."""
import numpy as np, bpy
TILE=dict(siding=1.2,paint=1.2,wood=1.3,cedar=1.4,lumber=1.2,stone=1.7,granule=.6,osb=1.22,underlay=1.0,felt=1.0,concrete=2.6,asphalt=3.0,grass=3.0,bark=.9,fabric=.35,mulch=1.1,plaster=1.0,steel=1.0,metal=1.0,frame=1.0)
BOXF=np.array([[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
BOXV=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*.5
class MB:
    def __init__(s): s.c=[]; s.nv=0; s.V=[]
    def raw(s,V,F,mat,col=(1,1,1),uv=None,smooth=False,tex=None,bevel=None):
        V=np.asarray(V,float).reshape(-1,3); F=np.atleast_2d(np.asarray(F,int))
        if uv is None:
            t=TILE.get(tex or mat,1.0); P=V[F]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ax=np.abs(n).argmax(1)
            uv=np.empty(F.shape+(2,)); 
            for a,(i,j) in enumerate(((1,2),(0,2),(0,1))): m=ax==a; uv[m]=P[m][:,:,[i,j]]/t
        c=np.asarray(col,float); c=np.broadcast_to(c,(len(F),3)) if c.ndim==1 else c
        s.V.append(V); s.c.append((F+s.nv,uv,mat,c,smooth)); s.nv+=len(V)
    def box(s,ctr,size,mat,col=(1,1,1),R=None,uvo=None):
        size=np.asarray(size,float); L=BOXV*size; F=BOXF; t=TILE.get(mat,1.0)
        lng=int(size.argmax()); P=L[F]; uv=np.empty((6,4,2)); o=np.abs(np.sum(ctr))*.377 if uvo is None else uvo
        for a,(i,j) in enumerate(((1,2),(0,2),(0,1))):
            if lng==j and mat in('wood','lumber','cedar','paint'): i,j=j,i
            for f in ((5,3),(2,4),(0,1))[a]: uv[f]=P[f][:,[i,j]]/t+o
        if mat in('stone','concrete','asphalt'):  # world-aligned
            W=(L+np.asarray(ctr))[F]
            for a,(i,j) in enumerate(((1,2),(0,2),(0,1))):
                for f in ((5,3),(2,4),(0,1))[a]: uv[f]=W[f][:,[i,j]]/t
        V=L if R is None else L@np.asarray(R).T
        s.raw(V+np.asarray(ctr),F,mat,col,uv)
    def bx(s,x0,x1,y0,y1,z0,z1,mat,col=(1,1,1)): s.box(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),mat,col)
    def poly(s,P,mat,col=(1,1,1),thick=None,n=None,**k):
        P=np.asarray(P,float); m=len(P)
        if thick is None: s.raw(P,[range(m)],mat,col,**k); return
        n=np.asarray(n)*thick; nw=np.sum(np.cross(P-P[0],np.roll(P,-1,0)-P[0]),0)
        if nw@n<0: P=P[::-1]                      # keep every face pointing outward
        V=np.r_[P,P+n]; s.raw(V,[range(m,2*m)],mat,col,**k); s.raw(V,[range(m)[::-1]],mat,col,**k)
        s.raw(V,[[i,(i+1)%m,(i+1)%m+m,i+m] for i in range(m)],mat,col,**k)
    def tube(s,pts,rad,mat,col=(1,1,1),n=8,cap=True):
        pts=np.asarray(pts,float); rad=np.broadcast_to(rad,len(pts)); a=np.linspace(0,2*np.pi,n,endpoint=False); R=[]
        for i,p in enumerate(pts):
            d=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]; d/=np.linalg.norm(d)+1e-9
            u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0]); u/=np.linalg.norm(u); w=np.cross(d,u)
            R.append(p+rad[i]*(np.outer(np.cos(a),u)+np.outer(np.sin(a),w)))
        V=np.concatenate(R); F=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(pts)-1) for j in range(n)]
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; t=TILE.get(mat,1.)
        uv=[[[j/n,L[i]/t],[(j+1)/n,L[i]/t],[(j+1)/n,L[i+1]/t],[j/n,L[i+1]/t]] for i in range(len(pts)-1) for j in range(n)]
        s.raw(V,F,mat,col,np.array(uv),True)
        if cap: s.raw(R[0],[range(n)[::-1]],mat,col); s.raw(R[-1],[range(n)],mat,col)
    def soft(s,ctr,size,mat,col=(1,1,1),r=.07,R=None,n=5,puff=.0):
        """rounded box (cushions)"""
        h=np.asarray(size)/2; g=np.linspace(-1,1,2*n+1); V=[];F=[];b=0
        for ax in range(3):
            for sg in(-1,1):
                a,c=np.meshgrid(g,g,indexing='ij'); P=np.empty((a.size,3)); P[:,ax]=sg; P[:,(ax+1)%3]=a.ravel(); P[:,(ax+2)%3]=c.ravel()
                e=np.sign(P)*np.abs(P)**.55; Q=e*h; I=np.clip(Q,-(h-r),h-r); D=Q-I; ln=np.linalg.norm(D,axis=1,keepdims=True); Q=I+D/np.maximum(ln,1e-9)*np.minimum(ln,r)
                if puff: Q[:,2]+=np.sign(P[:,2])*(np.abs(P[:,2])>.99)*puff*(1-e[:,0]**2)*(1-e[:,1]**2)
                V.append(Q); m=2*n+1
                for i in range(2*n):
                    for j in range(2*n):
                        f=[i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1]; F.append([b+x for x in (f if sg>0 else f[::-1])])
                b+=len(Q)
        V=np.concatenate(V); V=V if R is None else V@np.asarray(R).T
        s.raw(V+np.asarray(ctr),F,mat,col,smooth=True)
    def obj(s,name,mats,coll=None):
        if not s.c: return None
        V=np.concatenate(s.V); names=[]; ls=[];lt=[];li=[];uv=[];mi=[];co=[];sm=[];n=0
        for F,u,m,c,smooth in s.c:
            if m not in names: names.append(m)
            k=F.shape[1]; q=len(F); li.append(F.ravel()); ls.append(n+np.arange(q)*k); lt.append(np.full(q,k)); n+=q*k
            uv.append(np.asarray(u).reshape(-1,2)); mi.append(np.full(q,names.index(m))); co.append(np.repeat(c,k,0)); sm.append(np.full(q,smooth))
        me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel().astype('f'))
        li=np.concatenate(li); me.loops.add(len(li)); me.loops.foreach_set('vertex_index',li.astype('i'))
        ls=np.concatenate(ls); me.polygons.add(len(ls)); me.polygons.foreach_set('loop_start',ls.astype('i'))
        me.polygons.foreach_set('material_index',np.concatenate(mi).astype('i')); 
        me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate(uv).ravel().astype('f'))
        c=np.concatenate(co); ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.c_[c,np.ones(len(c))].ravel().astype('f'))
        me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.concatenate(sm)); me.validate()
        for m in names: me.materials.append(mats[m])
        o=bpy.data.objects.new(name,me); (coll or bpy.context.scene.collection).objects.link(o); return o
