"""Objetos 3D del carrusel, sin fondo. Uso: python escena.py caja|mascara|cinturon|flotador salida.png [ancho] [muestras]"""
import bpy,bmesh,sys,os
from math import *
from mathutils import Vector as V
A=os.path.dirname(os.path.abspath(__file__))+'/../assets/'; Q,OUT=sys.argv[1:3]; W=int(sys.argv[3]) if len(sys.argv)>3 else 2160; SPP=int(sys.argv[4]) if len(sys.argv)>4 else 24
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; co=sc.collection; HW=1
def mat(c,r=.4,met=0,**k):
    m=bpy.data.materials.new('m'); m.use_nodes=True; q=m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=(*c,1); q.inputs['Roughness'].default_value=r; q.inputs['Metallic'].default_value=met
    for a,b in k.items(): q.inputs[a.replace('_',' ')].default_value=b
    return m
def caja(loc,dim,m,b=.04,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=dim; bpy.ops.object.transform_apply(location=False,rotation=False)
    if b: d=o.modifiers.new('b','BEVEL'); d.width=b; d.segments=5
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    return o
def cil(a,b,r,m,n=48):
    a,b=V(a),V(b); d=b-a; bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=d.length,location=(a+b)/2,rotation=d.to_track_quat('Z','Y').to_euler()); o=bpy.context.object; o.data.materials.append(m); k=o.modifiers.new('b','BEVEL'); k.width=min(r*.25,.03); k.segments=3; k.limit_method='ANGLE'
    for p in o.data.polygons: p.use_smooth=True
    return o
def tubo(P,r,m,cyc=False,tilt=None,ext=None):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; s=c.splines.new('NURBS'); s.points.add(len(P)-1)
    for q,p in zip(s.points,P): q.co=(*p,1)
    s.use_cyclic_u=cyc; s.use_endpoint_u=not cyc; s.order_u=4; s.resolution_u=12; c.bevel_depth=r; c.bevel_resolution=8; o=bpy.data.objects.new('c',c); co.objects.link(o); c.materials.append(m); return o
def luz(loc,s,e,to=(0,0,0),c=(1,1,1)): l=bpy.data.lights.new('l','AREA'); l.size=s; l.energy=e; l.color=c; k=bpy.data.objects.new('l',l); co.objects.link(k); k.location=loc; k.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); k.visible_glossy=Q!='caja'; return k
def camara(loc,to,lens=0,orto=0,up='Y'):
    c=bpy.data.cameras.new('c'); c.sensor_width=36
    if orto: c.type='ORTHO'; c.ortho_scale=orto
    else: c.lens=lens
    k=bpy.data.objects.new('c',c); co.objects.link(k); k.location=loc; k.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z',up).to_euler(); sc.camera=k
def foto(f,cx,y,cz,w,em=.0):
    im=bpy.data.images.load(os.path.abspath(A+f)); h=w*im.size[1]/im.size[0]; bpy.ops.mesh.primitive_plane_add(size=1,location=(cx,y,cz),rotation=(pi/2,0,0)); o=bpy.context.object; o.scale=(w,h,1); m=bpy.data.materials.new('f'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); n=t.nodes.new
    i=n('ShaderNodeTexImage'); i.image=im; e=n('ShaderNodeEmission'); tr=n('ShaderNodeBsdfTransparent'); x=n('ShaderNodeMixShader'); u=n('ShaderNodeOutputMaterial'); e.inputs[1].default_value=1.05; t.links.new(i.outputs[0],e.inputs[0]); t.links.new(i.outputs[1],x.inputs[0]); t.links.new(tr.outputs[0],x.inputs[1]); t.links.new(e.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],u.inputs[0]); o.data.materials.append(m); o.visible_diffuse=False; return o
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes['Background']; bg.inputs[0].default_value=(1,.97,.93,1); bg.inputs[1].default_value=.55
if Q!='flotador':   # cielo con degradado: le da brillo al metal
    n=wd.node_tree.nodes.new; tc=n('ShaderNodeTexCoord'); sx=n('ShaderNodeSeparateXYZ'); cr=n('ShaderNodeValToRGB'); k=wd.node_tree.links.new; k(tc.outputs['Generated'],sx.inputs[0]); k(sx.outputs[2],cr.inputs[0]); k(cr.outputs[0],bg.inputs[0]); e=cr.color_ramp.elements; e[0].position=.0; e[0].color=(.30,.30,.33,1); e[1].position=.75; e[1].color=(1.9,1.85,1.8,1); q=e.new(.22); q.color=(.42,.42,.46,1); q=e.new(.30); q.color=(1.25,1.2,1.15,1)
if Q=='caja':   # gabinete rojo de emergencia, visto casi de frente (x ancho, z alto, y hacia el fondo)
    HW=1.25; ro=mat((.62,.012,.012),.28,Coat_Weight=.5); ad=mat((.93,.88,.80),.7); me=mat((.75,.75,.77),.22,1); BW,BH,D,F=6.6,6.3,2.6,.62
    for x in (-1,1): caja((x*(BW/2-F/2),0,0),(F,.5,BH),ro,.09)
    for z in (-1,1): caja((0,.004,z*(BH/2-F/2)),(BW-.02,.5,F),ro,.09)
    for x in (-1,1): caja((x*(BW/2-F+.03),D/2,0),(.1,D,BH-F),ad,.0)
    for z in (-1,1): caja((0,D/2,z*(BH/2-F+.03)),(BW-F,D,.1),ad,.0)
    caja((0,D,0),(BW-F,.1,BH-F),ad,0); caja((0,D/2+.2,0),(BW-.12,D-.1,BH-.12),ro,.1).visible_camera=False
    if '--vacia' not in sys.argv:   # con --vacia sale el gabinete sin plato (cartel del QR, carpeta 38)
        foto('gavilan.webp',0,.8,-(BH/2-F)+.05+4.8*.375,4.8)
        bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=1.0,radius2=2.05,depth=2.5,location=(0,1.25,-(BH/2-F)+1.32)); s=bpy.context.object; s.data.materials.append(mat((.1,.4,.45))); s.visible_camera=False   # hace la sombra adentro
        bpy.ops.mesh.primitive_plane_add(size=1,location=(0,1.0,-(BH/2-F)+.09)); s=bpy.context.object; s.scale=(3.3,2.0,1); m=bpy.data.materials.new('so'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); n=t.nodes.new; k=t.links.new; tc=n('ShaderNodeTexCoord'); vm=n('ShaderNodeVectorMath'); vm.operation='LENGTH'; mr=n('ShaderNodeMapRange'); mr.inputs[1].default_value=.18; mr.inputs[2].default_value=.5; mr.inputs[3].default_value=.72; mr.inputs[4].default_value=0; mr.interpolation_type='SMOOTHSTEP'
        k(tc.outputs['Object'],vm.inputs[0]); k(vm.outputs['Value'],mr.inputs[0]); a=n('ShaderNodeBsdfTransparent'); b=n('ShaderNodeEmission'); b.inputs[0].default_value=(.05,.03,.02,1); x=n('ShaderNodeMixShader'); u=n('ShaderNodeOutputMaterial'); k(mr.outputs[0],x.inputs[0]); k(a.outputs[0],x.inputs[1]); k(b.outputs[0],x.inputs[2]); k(x.outputs[0],u.inputs[0]); s.data.materials.append(m)   # sombra de contacto
    g=caja((0,.02,0),(BW-2*F+.06,.03,BH-2*F+.06),mat((1,1,1),.02),0); g.visible_shadow=False; t=g.data.materials[0].node_tree; t.nodes.clear(); a=t.nodes.new('ShaderNodeBsdfTransparent'); b=t.nodes.new('ShaderNodeBsdfGlossy'); b.inputs['Roughness'].default_value=.03; f=t.nodes.new('ShaderNodeMixShader'); f.inputs[0].default_value=.02; u=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(a.outputs[0],f.inputs[1]); t.links.new(b.outputs[0],f.inputs[2]); t.links.new(f.outputs[0],u.inputs[0])
    for x,w in ((-4.6,1.0),(-3.2,.3)): # ventanas que se reflejan en diagonal en el vidrio
        bpy.ops.mesh.primitive_plane_add(size=1,location=(x*2.2,-15.6,1),rotation=(pi/2,radians(24),0)); o=bpy.context.object; o.scale=(w*2.2,30,1); m=bpy.data.materials.new('e'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,1,1,1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=8; o.data.materials.append(m); o.visible_camera=False; o.visible_diffuse=False
    # martillo colgado con cadena al lado derecho
    x=BW/2+.55; cil((x,-.35,2.55),(x,-.35,-.55),.13,mat((.55,.30,.12),.45)); cil((x-.42,-.35,2.45),(x+.42,-.35,2.45),.27,me); cil((x,-.35,-.62),(x,-.35,-.2),.16,ro)
    for z in (1.35,.2): caja((x-.12,-.18,z),(.75,.34,.2),me,.05)
    tubo([(x,-.35,-.6),(x+.02,-.35,-1.3),(x-.15,-.36,-1.95),(x-.5,-.34,-2.15),(BW/2-.2,-.3,-1.7)],.035,me)
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,D+.1,0),rotation=(pi/2,0,0)); bpy.context.object.is_shadow_catcher=True
    luz((-6,-9,8),5,1350); luz((7,-8,2),5,450); luz((0,.45,BH/2-F-.15),1.6,75,(0,1.2,-2)).data.size_y=.5; camara((1.2,-24,2.7),(.44,0,.86),78)
if Q=='mascara':   # panel del techo del avión, tapa abierta y dos mangueras que sostienen la canasta
    HW=1.0; bl=mat((.56,.59,.62),.42); gr=mat((.32,.35,.38),.5); am=mat((.95,.62,.02),.45); cl=mat((.93,.97,1),.12,Transmission_Weight=.55); me2=mat((.8,.8,.82),.25,1)
    caja((0,1,5.5),(15,3.4,1.5),bl,.25); caja((0,.2,4.72),(4.4,2.6,.12),mat((.05,.055,.06),.7),.03)
    caja((0,-1.62,3.95),(4.5,.14,1.5),mat((.66,.69,.72),.4),.07,(radians(-12),0,0)).location.y=1.7
    for x in (-3.7,3.7):
        cil((x,-.2,4.8),(x,-.2,4.66),.42,gr); cil((x,-.2,4.7),(x,-.2,4.62),.3,mat((1,.95,.8),.3,Emission_Color=(1,.93,.75,1),Emission_Strength=1.6))
    for x in (-1,1):
        tubo([(x*.75,.2,4.9),(x*.78,.1,4.1),(x*1.05,0,3.2),(x*1.6,0,2.4),(x*1.98,0,1.7),(x*2.0,0,1.1)],.085,cl); caja((x*2.0,0,.08),(.44,.24,1.9),am,.09); cil((x*2.0,-.02,1.0),(x*2.0,-.02,1.34),.17,gr); caja((x*2.0,-.15,.55),(.32,.06,.3),me2,.03); caja((x*2.0,-.19,.55),(.16,.05,.1),gr,.01)
    luz((-5,-9,7),5,650); luz((7,-7,1),5,300); camara((0,-24,1.4),(0,0,1.0),80)
if Q=='cinturon':   # cinturón que abraza el bowl de la Torre (borde del bowl: z=0, radio 3, visto a 40° desde arriba); la foto va debajo
    HW=1.05; el=radians(40); te=mat((.03,.035,.05),.8); hi=mat((.20,.22,.27),.8); me=mat((.80,.80,.82),.22,1); ne=mat((.02,.02,.025),.4); K=.24; ZC=-1.12; H=.37
    def r(z): return 2.93+K*z
    def banda(a0,a1,z0,z1,off,m,n=160):
        bm=bmesh.new(); v=[]
        for i in range(n+1): a=radians(a0+(a1-a0)*i/n); v.append([bm.verts.new(((r(z)+off)*sin(a),-(r(z)+off)*cos(a),z)) for z in (z0,z1)])
        for p,q in zip(v,v[1:]): bm.faces.new((p[0],q[0],q[1],p[1]))
        d=bpy.data.meshes.new('b'); bm.to_mesh(d); o=bpy.data.objects.new('b',d); co.objects.link(o); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.06; s.offset=1; k=o.modifiers.new('b','BEVEL'); k.width=.018; k.segments=3; d.materials.append(m)
        for p in d.polygons: p.use_smooth=True
    for a0,a1 in ((-93,-8),(8,93)):
        banda(a0,a1,ZC-H,ZC+H,.02,te)
        for z in (ZC-H+.09,ZC+H-.12): banda(a0,a1,z,z+.035,.055,hi)
    tl=atan(K); C=V((0,-(r(ZC)+.16),ZC)); from mathutils import Matrix; Rx=Matrix.Rotation(tl,3,'X')
    def e(l,d,m,b,rx=0): return caja(C+Rx@V(l),d,m,b,(tl+rx,0,0))
    e((.05,0,0),(1.30,.24,1.02),me,.08); e((.05,-.17,.05),(1.02,.09,.80),me,.05,radians(-5)); e((.05,-.235,.0),(.62,.03,.05),ne,.01,radians(-5)); e((-.86,.06,0),(.52,.10,.94),me,.04); e((-.90,-.005,0),(.17,.05,.70),ne,.02)
    luz((-5,-8,9),4,650); luz((6,-7,4),4,330); camara((0,-24*cos(el),24*sin(el)),(0,0,0),0,6.3)
if Q=='flotador':   # salvavidas visto desde arriba, con cuerda
    HW=1.25; R0,r0=4.45,.78; bl=mat((.93,.93,.91),.33,Coat_Weight=.4); ro=mat((.80,.03,.015),.33,Coat_Weight=.4); cu=mat((.88,.80,.62),.85)
    bpy.ops.mesh.primitive_torus_add(major_radius=R0,minor_radius=r0,major_segments=256,minor_segments=64); o=bpy.context.object; o.scale.z=.72; o.data.materials.append(bl); o.data.materials.append(ro)
    for p in o.data.polygons:
        p.use_smooth=True; a=degrees(atan2(p.center.y,p.center.x))%90; p.material_index=1 if 27<a<63 else 0
    for k in range(4):
        for s in (24.5,65.5): a=radians(k*90+s); bpy.ops.mesh.primitive_torus_add(major_radius=r0+.03,minor_radius=.075,location=(R0*cos(a),R0*sin(a),0),rotation=(pi/2,0,a)); bpy.context.object.scale=(1,.74,1); bpy.context.object.data.materials.append(cu)
        P=[]
        for i in range(13):
            a=radians(k*90+65.5+(49)*i/12); b=sin(pi*i/12); q=R0+r0*(.93+.33*b); P.append((q*cos(a),q*sin(a),.12-.25*b))
        tubo(P,.085,cu)
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-.75)); bpy.context.object.is_shadow_catcher=True
    luz((-6,6,10),5,1050); luz((8,-4,8),6,280); camara((0,1.02,30),(0,1.02,0),0,16.2)
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_denoising=True; cy.max_bounces=8; cy.transparent_max_bounces=16; sc.view_settings.view_transform='Standard'; sc.render.film_transparent=True; sc.render.resolution_x=W; sc.render.resolution_y=int(W*HW); sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=os.path.abspath(OUT); bpy.ops.render.render(write_still=True)
