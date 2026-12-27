"""Geometry Nodes construction rig. One 'Progress' value (0..1, driven by the frame number) positions every part.
DiRa Flight : merged parts travel source -> control -> seat on a quadratic Bezier, turning as they settle
DiRa Shingle: the same flight for instanced shingles
DiRa Unroll : sheets deform around a shrinking roll, so they physically unwind"""
import bpy,numpy as np
class E:
    """tiny expression layer over geometry nodes"""
    def __init__(s,g,k): s.g=g;s.k=k
    def _m(s,op,b=None,c=None):
        n=s.g.nodes.new('ShaderNodeMath');n.operation=op
        for i,v in enumerate((s,b,c)):
            if v is None: continue
            if isinstance(v,E): s.g.links.new(v.k,n.inputs[i])
            else: n.inputs[i].default_value=float(v)
        return E(s.g,n.outputs[0])
    def __add__(s,b): return s._m('ADD',b)
    __radd__=__add__
    def __sub__(s,b): return s._m('SUBTRACT',b)
    def __rsub__(s,b): return (s*-1)+b
    def __mul__(s,b): return V(s.g,b.k).scale(s) if isinstance(b,V) else s._m('MULTIPLY',b)
    __rmul__=__mul__
    def __truediv__(s,b): return s._m('DIVIDE',b)
    def clamp(s): return s._m('MAXIMUM',0.)._m('MINIMUM',1.)
    def ease(s): t=s.clamp();return t*t*(t*-2.+3.)
class V(E):
    def _v(s,op,b=None,sc=None):
        n=s.g.nodes.new('ShaderNodeVectorMath');n.operation=op;s.g.links.new(s.k,n.inputs[0])
        if b is not None: s.g.links.new(b.k,n.inputs[1]) if isinstance(b,E) else setattr(n.inputs[1],'default_value',b)
        if sc is not None: s.g.links.new(sc.k,n.inputs['Scale']) if isinstance(sc,E) else setattr(n.inputs['Scale'],'default_value',float(sc))
        return V(s.g,n.outputs[0])
    def __add__(s,b): return s._v('ADD',b)
    def __sub__(s,b): return s._v('SUBTRACT',b)
    def scale(s,k): return s._v('SCALE',None,k)
    def __mul__(s,k): return s.scale(k)
def group(name):
    g=bpy.data.node_groups.new(name,'GeometryNodeTree');I=g.interface;I.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');p=I.new_socket('Progress',in_out='INPUT',socket_type='NodeSocketFloat');p.min_value=0;p.max_value=1;I.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');a=g.nodes.new('NodeGroupInput');b=g.nodes.new('NodeGroupOutput');return g,a,b
def attr(g,n,vec=False,integer=False):
    q=g.nodes.new('GeometryNodeInputNamedAttribute');q.data_type='FLOAT_VECTOR' if vec else 'INT' if integer else 'FLOAT';q.inputs['Name'].default_value=n;return (V if vec else E)(g,next(o for o in q.outputs if o.enabled and o.name=='Attribute').k if False else next(o for o in q.outputs if o.name=='Attribute'))
def seat(g,p):
    """0 = at the source, 1 = seated. dir>0 arrives, dir<0 leaves"""
    k=((p-attr(g,'t0'))/(attr(g,'t1')-attr(g,'t0'))).clamp();d=attr(g,'dir');return (k*d+(d*-.5+.5)).ease()
def bez(g,e):
    q=1-e;return attr(g,'src',1)*(q*q),attr(g,'ctl',1)*(q*e*2.),attr(g,'piv',1)*(e*e)
def cull(g,geo,e):
    n=g.nodes.new('GeometryNodeDeleteGeometry');n.domain='POINT';c=g.nodes.new('FunctionNodeCompare');c.operation='LESS_THAN';g.links.new(e.k,c.inputs[0]);c.inputs[1].default_value=1e-4;g.links.new(geo,n.inputs[0]);g.links.new(c.outputs[0],n.inputs[1]);return n.outputs[0]
def flight():
    g,a,b=group('DiRa Flight');p=E(g,a.outputs[1]);e=seat(g,p);geo=cull(g,a.outputs[0],e);pos=V(g,g.nodes.new('GeometryNodeInputPosition').outputs[0]);r=g.nodes.new('ShaderNodeVectorRotate');g.links.new((pos-attr(g,'own',1)).k,r.inputs['Vector']);g.links.new(attr(g,'axis',1).k,r.inputs['Axis']);g.links.new((attr(g,'turn')*(1-e)).k,r.inputs['Angle']);s,c,d=bez(g,e);out=V(g,r.outputs[0])+s+c+d+attr(g,'fan',1)*(((e-.88)/.12).ease())
    n=g.nodes.new('GeometryNodeSetPosition');g.links.new(geo,n.inputs['Geometry']);g.links.new(out.k,n.inputs['Position']);g.links.new(n.outputs[0],b.inputs[0]);return g
def shingle(coll,name):
    g,a,b=group(name);p=E(g,a.outputs[1]);e=seat(g,p);geo=cull(g,a.outputs[0],e);s,c,d=bez(g,e);d=d+attr(g,'fan',1)*(((e-.90)/.10).ease());sp=g.nodes.new('GeometryNodeSetPosition');g.links.new(geo,sp.inputs['Geometry']);g.links.new((s+c+d).k,sp.inputs['Position'])
    ci=g.nodes.new('GeometryNodeCollectionInfo');ci.inputs['Collection'].default_value=coll;ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True
    e2=g.nodes.new('FunctionNodeEulerToRotation');g.links.new(attr(g,'rot',1).k,e2.inputs[0]);aa=g.nodes.new('FunctionNodeAxisAngleToRotation');g.links.new(attr(g,'axis',1).k,aa.inputs['Axis']);g.links.new((attr(g,'turn')*(1-e)).k,aa.inputs['Angle']);rr=g.nodes.new('FunctionNodeRotateRotation');g.links.new(e2.outputs[0],rr.inputs['Rotation']);g.links.new(aa.outputs[0],rr.inputs['Rotate By'])
    i=g.nodes.new('GeometryNodeInstanceOnPoints');i.inputs['Pick Instance'].default_value=True;g.links.new(sp.outputs[0],i.inputs['Points']);g.links.new(ci.outputs[0],i.inputs['Instance']);g.links.new(attr(g,'var',integer=True).k,i.inputs['Instance Index']);g.links.new(rr.outputs[0],i.inputs['Rotation']);g.links.new(attr(g,'scl',1).k,i.inputs['Scale']);g.links.new(i.outputs[0],b.inputs[0]);return g
def unroll():
    g,a,b=group('DiRa Unroll');p=E(g,a.outputs[1]);t0,t1,d=attr(g,'t0'),attr(g,'t1'),attr(g,'dir');k=((p-t0)/(t1-t0)).clamp();e=(k*d+(d*-.5+.5)).ease()
    fd=attr(g,'fd');tw=attr(g,'tw');w=(((p-tw)/fd)*(d*.5+.5)+(1-(p-tw)/fd)*(d*-.5+.5)).ease();geo=cull(g,a.outputs[0],w)   # delivery and removal of the roll itself
    L=attr(g,'L');s=attr(g,'s');f=L*e;r=(s-f)._m('MAXIMUM',0.);rem=(L-f)._m('MAXIMUM',.0001);R=(rem*.0014+.0009)._m('SQRT');ang=r/R;Ri=R*(1-(ang/(rem/R+.01))*.35);on=r._m('GREATER_THAN',1e-5)
    dt=(f-s+Ri*ang._m('SINE'))*on;dn=(R-Ri*ang._m('COSINE'))*on;pos=V(g,g.nodes.new('GeometryNodeInputPosition').outputs[0]);x=pos+attr(g,'trv',1)*dt+attr(g,'nrm',1)*dn;S,C,D=bez(g,w);x=x+S+C+D-attr(g,'piv',1)
    n=g.nodes.new('GeometryNodeSetPosition');g.links.new(geo,n.inputs['Geometry']);g.links.new(x.k,n.inputs['Position']);g.links.new(n.outputs[0],b.inputs[0]);return g
def scatter(coll,name='DiRa Scatter'):
    g,a,b=group(name);ci=g.nodes.new('GeometryNodeCollectionInfo');ci.inputs['Collection'].default_value=coll;ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True;i=g.nodes.new('GeometryNodeInstanceOnPoints');i.inputs['Pick Instance'].default_value=True;e2=g.nodes.new('FunctionNodeEulerToRotation');sw=g.nodes.new('ShaderNodeCombineXYZ');p=E(g,a.outputs[1]);ph=attr(g,'phase');am=attr(g,'sway')   # a breath of wind
    g.links.new(((p*70.+ph)._m('SINE')*am).k,sw.inputs[0]);g.links.new(((p*53.+ph*1.7)._m('SINE')*am).k,sw.inputs[1]);g.links.new((attr(g,'rot',1)+V(g,sw.outputs[0])).k,e2.inputs[0]);g.links.new(a.outputs[0],i.inputs['Points']);g.links.new(ci.outputs[0],i.inputs['Instance']);g.links.new(attr(g,'var',integer=True).k,i.inputs['Instance Index']);g.links.new(e2.outputs[0],i.inputs['Rotation']);g.links.new(attr(g,'scl',1).k,i.inputs['Scale']);g.links.new(i.outputs[0],b.inputs[0]);return g
def put(me,name,a,dom='POINT'):
    a=np.asarray(a);t='INT' if a.dtype.kind=='i' else 'FLOAT_VECTOR' if a.ndim==2 else 'FLOAT';x=me.attributes.new(name,t,dom);x.data.foreach_set('vector' if t=='FLOAT_VECTOR' else 'value',a.ravel().astype('i' if t=='INT' else 'f'))
def points(name,P,A):
    me=bpy.data.meshes.new(name);me.vertices.add(len(P));me.vertices.foreach_set('co',np.asarray(P,'f').ravel());[put(me,k,v) for k,v in A.items()];o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
def attach(o,g):
    m=o.modifiers.new('DiRa','NODES');m.node_group=g;return m
