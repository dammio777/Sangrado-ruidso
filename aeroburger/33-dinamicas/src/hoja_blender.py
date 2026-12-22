# hoja y tallo de fruta en Blender, fondo transparente
import bpy, math, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n): m=bpy.data.materials.new(n); m.use_nodes=True; return m,m.node_tree.nodes,m.node_tree.links
# tallo
cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.085; cu.bevel_resolution=10; cu.resolution_u=24
sp=cu.splines.new('BEZIER'); P=[((0,0,-.35),1.25),((.03,0,.35),.85),((.20,0,1.05),1.0),((.30,0,1.28),1.45)]; sp.bezier_points.add(len(P)-1)
for b,(c,r) in zip(sp.bezier_points,P): b.co=c; b.radius=r; b.handle_left_type=b.handle_right_type='AUTO'
cu.use_fill_caps=True; t=bpy.data.objects.new('tallo',cu); sc.collection.objects.link(t)
m,n,l=mat('tallo'); b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.62
no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=9; no.inputs['Detail'].default_value=8; mp=n.new('ShaderNodeMapping'); tc=n.new('ShaderNodeTexCoord'); mp.inputs['Scale'].default_value=(5,5,.8); l.new(tc.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],no.inputs[0])
cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.035,.018,.007,1); cr.color_ramp.elements[0].position=.3; cr.color_ramp.elements[1].color=(.22,.13,.045,1); cr.color_ramp.elements[1].position=.72; l.new(no.outputs[0],cr.inputs[0]); l.new(cr.outputs[0],b.inputs['Base Color'])
bu=n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.6; bu.inputs['Distance'].default_value=.03; l.new(no.outputs[0],bu.inputs['Height']); l.new(bu.outputs[0],b.inputs['Normal']); cu.materials.append(m)
# hoja: malla con nervio central, curvatura y borde ondulado
nx,ny=121,61; V=[];F=[];UV=[]
L=2.25; A=.60
for i in range(nx):
    u=i/(nx-1); w=A*math.sin(math.pi*u**.82)**.80*(1-.18*u)
    for j in range(ny):
        v=j/(ny-1)*2-1; x=u*L; y=v*w
        z=.55*math.sin(u*2.1)-.42*u*u + .26*abs(v)**1.35*w*1.5 + .030*math.sin(u*21+v*1.2)*abs(v)**2.2
        z-=.022*math.exp(-(v*w/.022)**2); ven=math.sin((u*L-abs(y)*.95)*20); z+=.0075*ven*(1-abs(v)**4)*(abs(v)>.03)
        V.append((x,y,z)); UV.append((u,v))
for i in range(nx-1):
    for j in range(ny-1): a=i*ny+j; F.append((a,a+1,a+ny+1,a+ny))
me=bpy.data.meshes.new('h'); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F))
at=me.attributes.new('uvh','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',[c for u,v in UV for c in (u,v,0)])
h=bpy.data.objects.new('hoja',me); sc.collection.objects.link(h); so=h.modifiers.new('s','SOLIDIFY'); so.thickness=.012; h.modifiers.new('d','SUBSURF').render_levels=1
h.location=(.10,-.02,.72); h.rotation_euler=(math.radians(38),math.radians(-14),math.radians(-8))
m,n,l=mat('hoja'); b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.30; b.inputs['Coat Weight'].default_value=.35; b.inputs['Coat Roughness'].default_value=.18
a=n.new('ShaderNodeAttribute'); a.attribute_name='uvh'; sx=n.new('ShaderNodeSeparateXYZ'); l.new(a.outputs['Vector'],sx.inputs[0])
def M(op,x,y=None):
    q=n.new('ShaderNodeMath'); q.operation=op
    for k,z in enumerate((x,y)):
        if z is None: continue
        if isinstance(z,(int,float)): q.inputs[k].default_value=z
        else: l.new(z,q.inputs[k])
    return q.outputs[0]
av=M('ABSOLUTE',sx.outputs[1]); ner=M('LESS_THAN',av,.028); ph=M('SUBTRACT',M('MULTIPLY',sx.outputs[0],45),M('MULTIPLY',av,11)); ve=M('POWER',M('MULTIPLY',M('ADD',M('SINE',ph),1),.5),26)
no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=3.2; no.inputs['Detail'].default_value=6; cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.018,.105,.012,1); cr.color_ramp.elements[1].color=(.085,.29,.022,1); cr.color_ramp.elements[0].position=.32; cr.color_ramp.elements[1].position=.70; l.new(no.outputs[0],cr.inputs[0])
mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(M('MINIMUM',M('ADD',ner,M('MULTIPLY',ve,.45)),1),mx.inputs[0]); l.new(cr.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.30,.50,.10,1); l.new(mx.outputs[2],b.inputs['Base Color'])
b.inputs['Subsurface Weight'].default_value=.12; b.inputs['Subsurface Radius'].default_value=(.1,.25,.05); me.materials.append(m)
# luz cálida de arriba a la izquierda, como la foto
def luz(p,e,s,c,o=(0.6,0,.8)):
    d=bpy.data.lights.new('l','AREA'); d.energy=e; d.size=s; d.color=c; q=bpy.data.objects.new('l',d); q.location=p; q.rotation_euler=(Vector(o)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(q)
luz((-3,-4,5.5),420,2.2,(1,.93,.82)); luz((4,-3,2.5),120,3,(.85,.92,1)); luz((1,4,4),160,2,(1,.95,.85))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.78,.8,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=3.3; o=bpy.data.objects.new('c',c); o.location=(1.05,-8,2.0); o.rotation_euler=(Vector((1.05,0,.72))-Vector(o.location)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o
sc.render.engine='CYCLES'; sc.cycles.samples=int(sys.argv[-1]); sc.cycles.use_denoising=True; sc.render.film_transparent=True; sc.render.resolution_x=1400; sc.render.resolution_y=1100; sc.render.image_settings.color_mode='RGBA'; sc.view_settings.view_transform='Standard'; sc.render.filepath=sys.argv[-2]; bpy.ops.render.render(write_still=True)
