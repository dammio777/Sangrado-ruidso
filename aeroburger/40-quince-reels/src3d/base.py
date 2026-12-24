"""Base 3D de los 15 reels: materiales, piezas, fotos recortadas, luces y cámara. Blender (bpy) con Cycles en procesador."""
import bpy,bmesh,os,sys
from math import *
from mathutils import Vector as V, Matrix as M, Euler, noise
import numpy as np
AQUI=os.path.dirname(os.path.abspath(__file__)); AB=os.path.normpath(AQUI+'/../..')+'/'; AS=AB+'40-quince-reels/assets/'; R36=AB+'36-en-caso-de-hambre/assets/'; R37=AB+'37-detector-de-mentiras/assets/'; R35=AB+'35-escaner/assets/'; R34=AB+'34-tres-posts/assets/'
FD='/usr/share/fonts/opentype/inter/InterDisplay-%s.otf'; FPS=24; R=radians
q01=lambda x:min(1.,max(0.,x)); mix=lambda a,b,u:a+(b-a)*u
def ss(a,b,t): x=q01((t-a)/(b-a)); return x*x*(3-2*x)
def s5(a,b,t): x=q01((t-a)/(b-a)); return x*x*x*(x*(6*x-15)+10)
def eo(a,b,t,p=3): return 1-(1-q01((t-a)/(b-a)))**p
def ei(a,b,t,p=3): return q01((t-a)/(b-a))**p
def res(a,t,f=2.4,d=7.): x=t-a; return 0. if x<=0 else 1-exp(-d*x)*cos(2*pi*f*x)
def escena():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
sc=escena(); co=sc.collection
class Nodo:
    def __init__(s,m): s.m=m; s.t=m.node_tree; s.p=s.t.nodes.get('Principled BSDF'); s.o=next(n for n in s.t.nodes if n.type=='OUTPUT_MATERIAL')
    def n(s,k,**a):
        x=s.t.nodes.new(k)
        for i,j in a.items(): setattr(x,i,j)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def img(s,f,vec=None,ext='EXTEND',cs='sRGB'):
        x=s.n('ShaderNodeTexImage',extension=ext); x.image=bpy.data.images.load(os.path.abspath(f),check_existing=True); x.image.colorspace_settings.name=cs
        if vec: s.l(vec,x.inputs[0])
        return x
    def ruido(s,e=5,d=4,vec=None,rug=.55):
        x=s.n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=e; x.inputs['Detail'].default_value=d; x.inputs['Roughness'].default_value=rug
        if vec is None: vec=s.n('ShaderNodeTexCoord').outputs['Object']
        s.l(vec,x.inputs['Vector']); return x.outputs[0]
    def rampa(s,f,ps):
        r=s.n('ShaderNodeValToRGB'); e=r.color_ramp.elements
        while len(e)<len(ps): e.new(.5)
        for q,(p,c) in zip(e,ps): q.position=p; q.color=(tuple(c)+(1,))[:4]
        s.l(f,r.inputs[0]); return r.outputs[0]
    def bump(s,h,f=.3,d=.02):
        b=s.n('ShaderNodeBump'); b.inputs['Strength'].default_value=f; b.inputs['Distance'].default_value=d; s.l(h,b.inputs['Height']); s.l(b.outputs[0],s.p.inputs['Normal'])
def mat(c=(.8,.8,.8),r=.4,met=0.,n='m',emi=None,ef=0.,ruido=None,var=.2,bump=0.,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; w=Nodo(m); q=w.p; q.inputs['Base Color'].default_value=(*c,1); q.inputs['Roughness'].default_value=r; q.inputs['Metallic'].default_value=met
    if emi: q.inputs['Emission Color'].default_value=(*emi,1); q.inputs['Emission Strength'].default_value=ef
    for a,b in k.items(): q.inputs[a.replace('_',' ')].default_value=b
    if ruido:
        f=w.ruido(ruido,5); w.l(w.rampa(f,[(.3,[x*(1-var) for x in c]),(.7,[min(1,x*(1+var)) for x in c])]),q.inputs['Base Color'])
        if bump: w.bump(f,bump)
    return m
def metal(c=(.72,.72,.74),r=.24,cep=.35,n='metal'):
    """metal con cepillado y golpecitos"""
    m=mat(c,r,1,n); w=Nodo(m); tc=w.n('ShaderNodeTexCoord'); mp=w.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.2,1.2,26); w.l(tc.outputs['Object'],mp.inputs[0]); f=w.ruido(3,6,mp.outputs[0],.7); w.l(w.rampa(f,[(.25,(max(.05,r-.10),)*3),(.8,(r+cep*.5,)*3)]),w.p.inputs['Roughness']); g=w.ruido(1.6,2); w.bump(g,.10,.08); return m
def madera(esc=1.,giro=0.,off=(0,0),osc=1.,rug=.42,sat=.8,img='mesa.jpg'):
    """tabla real del local (foto cenital de una mesa)"""
    m=mat((1,1,1),rug,n='madera'); w=Nodo(m); tc=w.n('ShaderNodeTexCoord'); mp=w.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(esc,esc*.75,1); mp.inputs['Rotation'].default_value=(0,0,giro); mp.inputs['Location'].default_value=(*off,0); w.l(tc.outputs['Object'],mp.inputs[0]); i=w.img(AS+img,mp.outputs[0],'MIRROR'); h=w.n('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=osc; h.inputs['Saturation'].default_value=sat; w.l(i.outputs[0],h.inputs['Color']); w.l(h.outputs[0],w.p.inputs['Base Color']); w.bump(i.outputs[0],.35,.015); w.l(w.rampa(i.outputs[0],[(.0,(rug-.12,)*3),(.8,(rug+.14,)*3)]),w.p.inputs['Roughness']); return m
def emision(c=(1,1,1),f=1.,n='emi'):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=f; o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); return m
def suave(o,ang=None):
    for p in o.data.polygons: p.use_smooth=True
    return o
def obj(me,m=None,loc=(0,0,0),rot=(0,0,0),n='o'):
    o=bpy.data.objects.new(n,me); co.objects.link(o); o.location=loc; o.rotation_euler=rot
    if m: me.materials.append(m)
    return o
def bisel(o,w=.04,s=4,ang=None):
    d=o.modifiers.new('b','BEVEL'); d.width=w; d.segments=s; d.limit_method='ANGLE'; d.angle_limit=ang or R(35); d.harden_normals=False; return o
def caja(loc,dim,m,b=.04,rot=(0,0,0),n='caja'):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1,matrix=M.Diagonal((*dim,1))); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o=suave(obj(me,m,loc,rot,n)); return bisel(o,b,4) if b else o
def cil(a,b,r,m,n=48,r2=None,bis=None):
    a,b=V(a),V(b); d=b-a; bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=d.length); me=bpy.data.meshes.new('cil'); bm.to_mesh(me); bm.free(); o=suave(obj(me,m,(a+b)/2,d.to_track_quat('Z','Y').to_euler(),'cil')); return bisel(o,min(r*.25,.03) if bis is None else bis,3)
def torno(per,m,n=96,loc=(0,0,0),nom='torno'):
    """perfil [(r,z)] girado sobre z"""
    p=np.array(per,float); g=np.linspace(0,2*pi,n,endpoint=False); Vv=np.stack([np.outer(p[:,0],np.cos(g)),np.outer(p[:,0],np.sin(g)),np.repeat(p[:,1:2],n,1)],-1).reshape(-1,3); i=np.arange(n); j=(i+1)%n; F=np.concatenate([np.stack([k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i],1) for k in range(len(p)-1)]); me=bpy.data.meshes.new(nom); me.from_pydata(Vv.tolist(),[],F.tolist()); b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); return suave(obj(me,m,loc,n=nom))
def tubo(P,r,m,cyc=False,res=10):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; s=c.splines.new('NURBS'); s.points.add(len(P)-1)
    for q,p in zip(s.points,P): q.co=(*p,1)
    s.use_cyclic_u=cyc; s.use_endpoint_u=not cyc; s.order_u=min(4,len(P)); s.resolution_u=res; c.bevel_depth=r; c.bevel_resolution=6; c.use_fill_caps=True; o=bpy.data.objects.new('c',c); co.objects.link(o); c.materials.append(m); return o
def esfera(r,m,loc=(0,0,0),n=32): bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=n//2,radius=r); me=bpy.data.meshes.new('esf'); bm.to_mesh(me); bm.free(); return suave(obj(me,m,loc))
def plano(w,h,m,loc=(0,0,0),rot=(0,0,0),n='plano'):
    """plano con uv 0-1; de pie mira hacia -y con rot=(pi/2,0,0)"""
    me=bpy.data.meshes.new(n); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]); u=me.uv_layers.new(); u.data.foreach_set('uv',[0,0,1,0,1,1,0,1]); return obj(me,m,loc,rot,n)
def mat_foto(f,ef=1.,alfa=True,ext='CLIP',ton=(1,1,1),n='foto'):
    m=bpy.data.materials.new(n); m.use_nodes=True; w=Nodo(m); w.t.nodes.remove(w.p); i=w.img(f,ext=ext); e=w.n('ShaderNodeEmission',name='luzfoto'); x=w.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); x.inputs[0].default_value=1; x.inputs[7].default_value=(*ton,1); w.l(i.outputs[0],x.inputs[6]); w.l(x.outputs[2],e.inputs[0]); e.inputs[1].default_value=ef
    if alfa: tr=w.n('ShaderNodeBsdfTransparent'); mx=w.n('ShaderNodeMixShader'); w.l(i.outputs[1],mx.inputs[0]); w.l(tr.outputs[0],mx.inputs[1]); w.l(e.outputs[0],mx.inputs[2]); w.l(mx.outputs[0],w.o.inputs[0])
    else: w.l(e.outputs[0],w.o.inputs[0])
    return m
def foto(f,w,loc=(0,0,0),ef=1.,rot=(pi/2,0,0),base=True,ton=(1,1,1)):
    """recorte de comida de pie; loc es el centro de la base"""
    im=bpy.data.images.load(os.path.abspath(f),check_existing=True); h=w*im.size[1]/im.size[0]; o=plano(w,h,mat_foto(f,ef,ton=ton),loc,rot,'foto')
    if base: o.data.transform(M.Translation((0,h/2,0)))
    o.visible_shadow=False; o.visible_diffuse=False; o['h']=h; return o
def luz(loc,s,e,to=(0,0,0),c=(1,1,1),sy=None,spec=1.,cam=False,n='luz'):
    l=bpy.data.lights.new(n,'AREA'); l.size=s; l.energy=e; l.color=c
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    k=bpy.data.objects.new(n,l); co.objects.link(k); k.location=loc; k.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); k.visible_camera=cam; l.specular_factor=spec; return k
def punto(loc,e,c=(1,1,1),r=.1): l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=c; l.shadow_soft_size=r; k=bpy.data.objects.new('p',l); co.objects.link(k); k.location=loc; return k
def camara(loc,to,lens=50,f=None,foco=None):
    c=bpy.data.cameras.new('cam'); c.sensor_fit='VERTICAL'; c.sensor_height=36; c.sensor_width=36; c.lens=lens; c.clip_end=500; k=bpy.data.objects.new('cam',c); co.objects.link(k); k.location=loc; k.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); sc.camera=k
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=(V(foco or to)-V(loc)).length
    return k
def apunta(o,p): o.rotation_euler=(V(p)-V(o.location)).to_track_quat('-Z','Y').to_euler()
def mundo(c=(.5,.5,.55),f=.4,hdr=None,giro=0.):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; b=t.nodes['Background']; b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=f
    if hdr: i=t.nodes.new('ShaderNodeTexEnvironment'); i.image=bpy.data.images.load(os.path.abspath(hdr)); m=t.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value=(0,0,giro); g=t.nodes.new('ShaderNodeTexCoord'); t.links.new(g.outputs['Generated'],m.inputs[0]); t.links.new(m.outputs[0],i.inputs[0]); t.links.new(i.outputs[0],b.inputs[0])
    return b
def texto(t,tam,m,loc=(0,0,0),rot=(0,0,0),w='Bold',ex=.02,bis=.004,al='CENTER',fuente=None):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.size=tam; c.font=bpy.data.fonts.load(fuente or FD%w,check_existing=True); c.extrude=ex; c.bevel_depth=bis; c.bevel_resolution=2; c.align_x=al; c.align_y='CENTER'; o=bpy.data.objects.new('t',c); co.objects.link(o); o.location=loc; o.rotation_euler=rot; c.materials.append(m); return o
def fantasma(o):
    """no se ve, pero hace sombra"""
    o.visible_camera=False; o.visible_glossy=False; return o
def hijo(o,p): o.parent=p; return o
def vacio(loc=(0,0,0),n='vacio'): o=bpy.data.objects.new(n,None); co.objects.link(o); o.location=loc; return o
def baldecito(m,ma,logo=True):
    """balde de lata de las papas, boca abajo: centro de la boca en el origen"""
    e=.045; o=torno([(0,2.0),(.76,2.0),(.80,1.985),(.815,1.95),(.82,1.90),(.985,.24),(1.0,.20),(1.03,.17),(1.03,.12),(1.0,.09),(1.01,.06),(1.045,.045),(1.06,.02),(1.045,0),(1.01,0),(.99,.03),(.985,.2),(.80,1.90),(.76,1.94),(0,1.94)],m,128,nom='balde')
    for s in (-1,1):
        k=torno([(0,-.05),(.09,-.05),(.10,-.03),(.10,.0),(.0,.01)],ma,24); k.rotation_euler=(0,s*pi/2,0); k.location=(s*.985,0,.42); hijo(k,o)
    g=np.linspace(0,pi,18); a=tubo([(1.06*cos(x),-.12-.98*sin(x)*.18,.42-1.02*sin(x)*.0-.30*sin(x)) for x in g],.028,ma); hijo(a,o); return o
