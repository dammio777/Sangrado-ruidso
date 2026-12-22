"""Utilidades para construir el mundo con Blender (bpy) desde numpy: mallas, materiales por nodos e instancias."""
import bpy, numpy as np, math, os
AQUI=os.path.dirname(os.path.abspath(__file__)); AB=os.path.normpath(AQUI+'/../..'); DAT=AQUI+'/../datos/'
rs=np.random.default_rng(7)
def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def col(nombre,oculta=False):
    c=bpy.data.collections.new(nombre); bpy.context.scene.collection.children.link(c)
    if oculta: c.hide_render=True; c.hide_viewport=True
    return c
def malla(nombre,V,F,mats=(),mi=None,uv=None,suave=True,c=None,attrs=None,loc=None):
    """V (n,3); F lista de arreglos (k,3|4) o uno solo; mi índice de material por cara; uv por vértice"""
    F=F if isinstance(F,(list,tuple)) and isinstance(F[0],np.ndarray) and F[0].ndim==2 else [np.asarray(F)]; F=[np.asarray(f,np.int32) for f in F if len(f)]; me=bpy.data.meshes.new(nombre); V=np.asarray(V,np.float32)
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); L=np.concatenate([f.ravel() for f in F]); n=np.concatenate([np.full(len(f),f.shape[1],np.int32) for f in F]); me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L)
    me.polygons.add(len(n)); me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(n)[:-1]]).astype(np.int32))
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    if uv is not None: u=me.uv_layers.new(name='UV'); u.data.foreach_set('uv',np.asarray(uv,np.float32)[L].ravel())
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.full(len(n),bool(suave)))
    for k,(t,a) in (attrs or {}).items(): at=me.attributes.new(k,t,'POINT'); at.data.foreach_set('vector' if t=='FLOAT_VECTOR' else 'color' if t=='FLOAT_COLOR' else 'value',np.asarray(a).ravel())
    for m in mats: me.materials.append(m)
    o=bpy.data.objects.new(nombre,me); (c or bpy.context.scene.collection).objects.link(o)
    if loc is not None: o.location=loc
    return o
class Junta:
    """acumula piezas en una sola malla con varios materiales"""
    def __init__(s): s.V=[];s.F3=[];s.F4=[];s.m3=[];s.m4=[];s.U=[];s.n=0
    def add(s,V,F,m=0,uv=None):
        V=np.asarray(V,np.float32); F=np.asarray(F,np.int32); s.V.append(V); s.U.append(np.zeros((len(V),2),np.float32) if uv is None else np.asarray(uv,np.float32))
        (s.F3 if F.shape[1]==3 else s.F4).append(F+s.n); (s.m3 if F.shape[1]==3 else s.m4).append(np.full(len(F),m)); s.n+=len(V); return s
    def obj(s,nombre,mats,suave=False,c=None,loc=None):
        F=[];mi=[]
        if s.F3: F.append(np.concatenate(s.F3)); mi.append(np.concatenate(s.m3))
        if s.F4: F.append(np.concatenate(s.F4)); mi.append(np.concatenate(s.m4))
        return malla(nombre,np.concatenate(s.V),F,mats,np.concatenate(mi),np.concatenate(s.U),suave,c,loc=loc)
def caja(x0,x1,y0,y1,z0,z1):
    V=np.array([[x,y,z] for z in (z0,z1) for y in (y0,y1) for x in (x0,x1)],np.float32); return V,np.array([[0,2,3,1],[4,5,7,6],[0,1,5,4],[2,6,7,3],[0,4,6,2],[1,3,7,5]])
def tubo(P,R,n=10,tapa=True):
    """tubo a lo largo de una curva P con radios R"""
    P=np.asarray(P,np.float64); R=np.broadcast_to(np.asarray(R,np.float64),(len(P),)); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; a=np.array([0,0,1.]) if abs(T[0,2])<.9 else np.array([1.,0,0]); V=[]
    for p,t,r in zip(P,T,R):
        u=np.cross(a,t); u/=np.linalg.norm(u)+1e-9; w=np.cross(t,u); a=w; g=np.linspace(0,2*np.pi,n,endpoint=False); V.append(p+r*(np.cos(g)[:,None]*u+np.sin(g)[:,None]*w))
    V=np.concatenate(V); m=len(P); i=np.arange(n); j=(i+1)%n; F=np.concatenate([np.stack([k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i],1) for k in range(m-1)])
    if tapa: V=np.concatenate([V,P[[0,-1]]]); q=len(V)-2; F=np.concatenate([F,np.stack([j,i,np.full(n,q),np.full(n,q)],1),np.stack([(m-1)*n+i,(m-1)*n+j,np.full(n,q+1),np.full(n,q+1)],1)]); 
    return V,F
def torno(perfil,n=48,eje='z'):
    """superficie de revolución: perfil [(r,z)]"""
    p=np.asarray(perfil,np.float64); g=np.linspace(0,2*np.pi,n,endpoint=False); V=np.stack([np.outer(p[:,0],np.cos(g)),np.outer(p[:,0],np.sin(g)),np.repeat(p[:,1:2],n,1)],-1).reshape(-1,3); i=np.arange(n); j=(i+1)%n
    F=np.concatenate([np.stack([k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i],1) for k in range(len(p)-1)])
    if eje=='x': V=V[:,[2,0,1]]
    if eje=='y': V=V[:,[1,2,0]]
    return V,F
def esfera(r=1,n=12,m=8): a=np.linspace(-np.pi/2,np.pi/2,m+1); return torno(np.stack([np.cos(a)*r,np.sin(a)*r],1),n)
def quita_degeneradas(o):
    import bmesh; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); return o
class Mat:
    """atajo para armar materiales"""
    def __init__(s,nombre):
        s.m=bpy.data.materials.new(nombre); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.out=s.t.nodes.new('ShaderNodeOutputMaterial'); s.p=s.n('ShaderNodeBsdfPrincipled'); s.l(s.p.outputs[0],s.out.inputs[0])
    def n(s,tipo,**k):
        x=s.t.nodes.new(tipo)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def l(s,a,b): s.t.links.new(a,b); return s
    def pon(s,**k):
        N={'base':'Base Color','rug':'Roughness','metal':'Metallic','capa':'Coat Weight','caparug':'Coat Roughness','spec':'Specular IOR Level','emi':'Emission Color','emif':'Emission Strength','sss':'Subsurface Weight','trans':'Transmission Weight','alfa':'Alpha','ior':'IOR','sheen':'Sheen Weight'}
        for a,b in k.items():
            i=s.p.inputs[N[a]]
            if hasattr(b,'is_output'): s.l(b,i)
            else: i.default_value=(tuple(b)+(1,))[:4] if isinstance(b,(tuple,list)) else b
        return s
    def coord(s,tipo='Object',esc=1.):
        c=s.n('ShaderNodeTexCoord'); m=s.n('ShaderNodeMapping'); m.inputs['Scale'].default_value=(esc,)*3 if not isinstance(esc,(tuple,list)) else esc; s.l(c.outputs[tipo],m.inputs[0]); return m.outputs[0]
    def ruido(s,esc=5,det=4,rug=.55,vec=None,dist=0.): x=s.n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=esc; x.inputs['Detail'].default_value=det; x.inputs['Roughness'].default_value=rug; x.inputs['Distortion'].default_value=dist; s.l(vec or s.coord(),x.inputs['Vector']); return x.outputs[0]
    def rampa(s,f,ps):
        r=s.n('ShaderNodeValToRGB'); e=r.color_ramp.elements
        while len(e)<len(ps): e.new(.5)
        for q,(p,c) in zip(e,ps): q.position=p; q.color=tuple(c)+(1,)
        s.l(f,r.inputs[0]); return r.outputs[0]
    def mez(s,f,a,b,modo='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=modo); 
        for i,v in ((0,f),(6,a),(7,b)):
            if hasattr(v,'is_output'): s.l(v,x.inputs[i])
            else: x.inputs[i].default_value=v if not isinstance(v,(tuple,list)) else (tuple(v)+(1,))[:4]
        return x.outputs[2]
    def mat(s,op,a,b=0.,c=0.):
        x=s.n('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b,c)):
            if hasattr(v,'is_output'): s.l(v,x.inputs[i])
            else: x.inputs[i].default_value=v
        return x.outputs[0]
    def img(s,ruta,vec=None,ext='EXTEND',cs='sRGB'):
        x=s.n('ShaderNodeTexImage',extension=ext); x.image=bpy.data.images.load(ruta,check_existing=True); x.image.colorspace_settings.name=cs
        if vec: s.l(vec,x.inputs[0])
        return x
    def relieve(s,h,fuerza=.3,dist=.02):
        b=s.n('ShaderNodeBump'); b.inputs['Strength'].default_value=fuerza; b.inputs['Distance'].default_value=dist; s.l(h,b.inputs['Height']); s.l(b.outputs[0],s.p.inputs['Normal']); return s
    def atributo(s,n,tipo='GEOMETRY'): x=s.n('ShaderNodeAttribute',attribute_name=n,attribute_type=tipo); return x
def simple(n,base,rug=.6,metal=0.,ruido=None,var=.25,bump=0.,**k):
    m=Mat(n); m.pon(rug=rug,metal=metal,**k)
    if ruido:
        f=m.ruido(ruido,5); d=[max(0,x*(1-var)) for x in base]; a=[min(1,x*(1+var)) for x in base]; m.pon(base=m.rampa(f,[(.3,d),(.7,a)]))
        if bump: m.relieve(f,bump,.02)
    else: m.pon(base=base)
    return m.m
def hoja_mat(n,c1,c2,trans=.35,rug=.5):
    """follaje: difuso + luz que atraviesa; cada instancia trae su tono"""
    m=Mat(n); at=m.atributo('tono','INSTANCER'); c=m.mez(at.outputs['Fac'],c1,c2); m.pon(base=c,rug=rug,spec=.35); t=m.n('ShaderNodeBsdfTranslucent'); h=m.n('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=1.15; h.inputs['Value'].default_value=1.5; m.l(c,h.inputs['Color']).l(h.outputs[0],t.inputs[0]); x=m.n('ShaderNodeMixShader'); x.inputs[0].default_value=trans; m.l(m.p.outputs[0],x.inputs[1]).l(t.outputs[0],x.inputs[2]).l(x.outputs[0],m.out.inputs[0]); return m.m
def instancias(nombre,P,coleccion,esc=1.,rotz=None,inc=.06,idx=None,tono=None,c=None):
    """reparte los objetos de una colección sobre puntos (nodos de geometría)"""
    n=len(P); k=len(coleccion.objects); esc=np.broadcast_to(np.asarray(esc,np.float32),(n,)); R=np.stack([rs.normal(0,inc,n),rs.normal(0,inc,n),rs.uniform(0,2*np.pi,n) if rotz is None else np.broadcast_to(rotz,(n,))],1).astype(np.float32)
    o=_puntos(nombre,P,dict(esc=("FLOAT",esc.astype(np.float32)),giro=("FLOAT_VECTOR",R),cual=("INT",(rs.integers(0,k,n) if idx is None else idx).astype(np.int32)),tono=("FLOAT",(rs.random(n) if tono is None else tono).astype(np.float32))),c)
    g=bpy.data.node_groups.new(nombre,'GeometryNodeTree'); g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N=g.nodes; L=g.links
    i=N.new('NodeGroupInput'); s=N.new('NodeGroupOutput'); q=N.new('GeometryNodeInstanceOnPoints'); ci=N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=coleccion; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
    def at(nm,t): a=N.new('GeometryNodeInputNamedAttribute'); a.data_type=t; a.inputs['Name'].default_value=nm; return next(x for x in a.outputs if x.enabled and x.name=='Attribute')
    q.inputs['Pick Instance'].default_value=True; L.new(i.outputs[0],q.inputs['Points']); L.new(ci.outputs[0],q.inputs['Instance']); L.new(at('cual','INT'),q.inputs['Instance Index']); e=N.new('FunctionNodeEulerToRotation'); L.new(at('giro','FLOAT_VECTOR'),e.inputs[0]); L.new(e.outputs[0],q.inputs['Rotation']); L.new(at('esc','FLOAT'),q.inputs['Scale']); L.new(q.outputs[0],s.inputs[0])
    m=o.modifiers.new('inst','NODES'); m.node_group=g; return o
def _puntos(nombre,P,attrs,c):
    me=bpy.data.meshes.new(nombre); P=np.asarray(P,np.float32); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.ravel())
    for k,(t,a) in attrs.items(): at=me.attributes.new(k,t,'POINT'); at.data.foreach_set('vector' if t=='FLOAT_VECTOR' else 'value',np.asarray(a).ravel())
    me.update(); o=bpy.data.objects.new(nombre,me); (c or bpy.context.scene.collection).objects.link(o); return o
