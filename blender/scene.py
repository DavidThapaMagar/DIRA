"""Blender side: materials, daylight, camera, ray-cast shading. Used by export.py and still.py"""
import os,numpy as np,bpy,mathutils
from mathutils.bvhtree import BVHTree
import layout as L
from meshkit import MB,TILE
HERE=os.path.dirname(os.path.abspath(__file__));TX=os.path.join(HERE,'..','assets','textures')
TEX=['wood','lumber','stone','granule','osb','underlay','felt','concrete','grass','bark','fabric']
ROUGH=dict(paint=.55,boards=.6,metal=.42,steel=.32,membrane=.5,glass=.05);METAL=dict(metal=.3,steel=.75)
def materials(names,cycles=False):
    M={}
    for k in names:
        m=bpy.data.materials.new(k);m.use_nodes=True;nt=m.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');lk=nt.links.new;M[k]=m;N=nt.nodes.new
        b.inputs['Roughness'].default_value=ROUGH.get(k,.85);b.inputs['Metallic'].default_value=METAL.get(k,0)
        def im(f,d): n=N('ShaderNodeTexImage');n.image=bpy.data.images.load(f'{TX}/{f}',check_existing=True);n.image.colorspace_settings.name='Non-Color' if d else 'sRGB';return n
        col=None
        if k in TEX:
            col=im(f'{k}_color.jpg',0).outputs[0];nm=N('ShaderNodeNormalMap');lk(im(f'{k}_normal.jpg',1).outputs[0],nm.inputs['Color']);lk(nm.outputs[0],b.inputs['Normal'])
            if k!='grass': lk(im(f'{k}_rough.jpg',1).outputs[0],b.inputs['Roughness'])
        if k in('leaf','shrub'): t=im(f'{k}.png',0);col=t.outputs[0];lk(t.outputs[1],b.inputs['Alpha'])
        if k=='glass': b.inputs['Base Color'].default_value=(.035,.05,.065,1);b.inputs['Roughness'].default_value=.04;continue
        if cycles:
            a=N('ShaderNodeVertexColor');a.layer_name='Col'
            if col: x=N('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1;lk(col,x.inputs[6]);lk(a.outputs[0],x.inputs[7]);col=x.outputs[2]
            else: col=a.outputs[0]
            if k in('leaf','shrub'):
                tr=N('ShaderNodeBsdfTranslucent');mx=N('ShaderNodeMixShader');mx.inputs[0].default_value=.35;tp=N('ShaderNodeBsdfTransparent');m2=N('ShaderNodeMixShader');out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
                for l in list(nt.links):
                    if l.to_socket.name=='Alpha': nt.links.remove(l)
                lk(col,tr.inputs[0]);lk(b.outputs[0],mx.inputs[1]);lk(tr.outputs[0],mx.inputs[2]);lk(t.outputs[1],m2.inputs[0]);lk(tp.outputs[0],m2.inputs[1]);lk(mx.outputs[0],m2.inputs[2]);lk(m2.outputs[0],out.inputs[0])
        if col: lk(col,b.inputs['Base Color'])
    return M
ALL=TEX+['paint','boards','metal','steel','membrane','glass','leaf','shrub']
def tris(mb):
    V=np.concatenate(mb.V);F=[]
    for f,_,m,_,_ in mb.c:
        if m in('leaf','shrub','glass'): continue
        for k in range(1,f.shape[1]-1): F.append(f[:,[0,k,k+1]])
    return V,np.concatenate(F)
def bvh(*mbs):
    V=[];F=[];o=0
    for m in mbs: v,f=tris(m);V.append(v);F.append(f+o);o+=len(v)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(),np.concatenate(F).tolist(),all_triangles=True)
_r=np.random.default_rng(0);_n=20;_z=np.sqrt((np.arange(_n)+.5)/_n);_a=np.arange(_n)*2.39996;HEMI=np.c_[np.sqrt(1-_z**2)*np.cos(_a),np.sqrt(1-_z**2)*np.sin(_a),_z]
def ao(tree,mb,dist=1.9,floor=.42,skip=('leaf','shrub','glass','grass')):
    """returns the same builder with per-corner shading multiplied into the colours"""
    out=MB();o=0;n=0;ray=tree.ray_cast;Vec=mathutils.Vector
    for V,(F,uv,m,c,s) in zip(mb.V,mb.c):
        F=F-o;o+=len(V);k=F.shape[1]
        if m in skip: out.raw(V,F,m,c,uv,s);continue
        P=V[F];nr=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-12;cen=P.mean(1,keepdims=True);Q=P+(cen-P)*.04+nr[:,None]*.012;cc=np.repeat(np.asarray(c)[:,None],k,1).copy()
        for i in range(len(F)):
            w=nr[i];u=np.cross(w,(0,0,1) if abs(w[2])<.9 else (1,0,0));u/=np.linalg.norm(u);D=HEMI@np.array([u,np.cross(w,u),w])
            for j in range(k):
                q=Vec(Q[i,j]);h=0.
                for d in D:
                    r=ray(q,Vec(d),dist)
                    if r[0] is not None: h+=1-r[3]/dist*.6
                cc[i,j]*=floor+(1-floor)*(1-min(1,h/_n))**.9
            n+=1
        # colours become per-corner: keep faces unshared
        out.V.append(P.reshape(-1,3));out.c.append((np.arange(len(F)*k).reshape(-1,k)+out.nv,uv,m,cc,s));out.nv+=len(F)*k
    return out
def subdiv(mb,h):
    out=MB();o=0
    for V,(F,uv,m,c,s) in zip(mb.V,mb.c):
        F=F-o;o+=len(V);k=F.shape[1];uv=np.asarray(uv,float)
        if s or k!=4 or m in('leaf','shrub','glass','lumber','fabric'): out.raw(V,F,m,c,uv,s);continue
        for f,t,cc in zip(F,uv,c):
            P=V[f];nx=max(1,int(np.ceil(max(np.linalg.norm(P[1]-P[0]),np.linalg.norm(P[2]-P[3]))/h)));ny=max(1,int(np.ceil(max(np.linalg.norm(P[3]-P[0]),np.linalg.norm(P[2]-P[1]))/h)))
            if nx*ny==1: out.raw(P,[[0,1,2,3]],m,cc,t[None]);continue
            a,b=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,ny+1),indexing='ij');a=a.ravel()[:,None];b=b.ravel()[:,None];B=lambda q:(1-a)*(1-b)*q[0]+a*(1-b)*q[1]+a*b*q[2]+(1-a)*b*q[3];X,T=B(P),B(t);q=np.array([[i*(ny+1)+j,(i+1)*(ny+1)+j,(i+1)*(ny+1)+j+1,i*(ny+1)+j+1] for i in range(nx) for j in range(ny)]);out.raw(X,q,m,cc,T[q])
    return out
def obj(mb,name,M):
    """like MB.obj but accepts per-corner colours"""
    ch=[]
    for f,u,m,c,s in mb.c: ch.append((f,u,m,np.asarray(c),s))
    V=np.concatenate(mb.V);names=[];li=[];ls=[];uv=[];mi=[];co=[];sm=[];n=0
    for F,u,m,c,s in ch:
        if m not in names: names.append(m)
        k=F.shape[1];q=len(F);li.append(F.ravel());ls.append(n+np.arange(q)*k);n+=q*k;uv.append(np.asarray(u).reshape(-1,2));mi.append(np.full(q,names.index(m)));co.append(c.reshape(-1,3) if c.ndim==3 else np.repeat(c,k,0));sm.append(np.full(q,s))
    me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel().astype('f'));li=np.concatenate(li);me.loops.add(len(li));me.loops.foreach_set('vertex_index',li.astype('i'));ls=np.concatenate(ls);me.polygons.add(len(ls));me.polygons.foreach_set('loop_start',ls.astype('i'));me.polygons.foreach_set('material_index',np.concatenate(mi).astype('i'));me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate(uv).ravel().astype('f'))
    c=np.concatenate(co);ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER');ca.data.foreach_set('color',np.c_[c,np.ones(len(c))].ravel().astype('f'));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.concatenate(sm))
    for m in names: me.materials.append(M[m])
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
SUN=np.array([-.62,-.66,.95]);SUN/=np.linalg.norm(SUN)
def daylight(strength=1.15,sun=4.2):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;nt=w.node_tree;nt.nodes.clear();N=nt.nodes.new;o=N('ShaderNodeOutputWorld');b=N('ShaderNodeBackground');e=N('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(f'{TX}/sky_day.jpg');nt.links.new(e.outputs[0],b.inputs[0]);b.inputs[1].default_value=strength;nt.links.new(b.outputs[0],o.inputs[0])
    d=bpy.data.lights.new('sun','SUN');d.energy=sun;d.angle=.009;d.color=(1,.95,.87);q=bpy.data.objects.new('sun',d);bpy.context.scene.collection.objects.link(q);q.rotation_euler=mathutils.Vector(-SUN).to_track_quat('-Z','Y').to_euler()
def camera(pos,tgt,lens=35):
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);bpy.context.scene.collection.objects.link(o);bpy.context.scene.camera=o;c.lens=lens;o.location=pos;o.rotation_euler=mathutils.Vector(np.array(tgt)-np.array(pos)).to_track_quat('-Z','Y').to_euler();c.clip_end=600
def render(path,w,h,samples=40,exposure=.15):
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.samples=samples;c.use_denoising=True;c.max_bounces=5;c.transparent_max_bounces=24;c.adaptive_threshold=.04;c.sample_clamp_indirect=4;s.render.resolution_x,s.render.resolution_y=w,h;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=exposure;s.render.filepath=path;bpy.ops.render.render(write_still=True)
