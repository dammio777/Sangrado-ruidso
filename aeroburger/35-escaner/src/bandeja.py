"""Bandeja gris de control de seguridad vista desde arriba (40°), fondo transparente. Uso: python bandeja.py salida.png [ancho=2160] [muestras=96]"""
import bpy,bmesh,sys,os
from math import *
from mathutils import Vector
A=os.path.dirname(os.path.abspath(__file__))+'/..'; OUT=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 2160; SPP=int(sys.argv[3]) if len(sys.argv)>3 else 96
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; co=sc.collection
def red(w,h,r,z,k=12): return [(sx*(w/2-r)+r*cos(a+pi/2*i/k),sy*(h/2-r)+r*sin(a+pi/2*i/k),z) for sx,sy,a in ((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)) for i in range(k+1)]
X,Y,Z=7.6,5.7,1.05; bm=bmesh.new()
C=[red(X-.75,Y-.75,.45,0),red(X-.6,Y-.6,.5,.07),red(X-.12,Y-.12,.6,Z-.2),red(X-.10,Y-.10,.6,Z-.14),red(X+.14,Y+.14,.68,Z-.12),red(X+.18,Y+.18,.7,Z-.06),red(X+.14,Y+.14,.68,Z),red(X-.10,Y-.10,.6,Z),red(X-.2,Y-.2,.58,Z-.06),red(X-.68,Y-.68,.46,.16),red(X-.85,Y-.85,.4,.10)]
V=[[bm.verts.new(p) for p in c] for c in C]; n=len(C[0])
for a,b in zip(V,V[1:]):
    for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
bm.faces.new(V[0][::-1]); bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('b'); bm.to_mesh(me); o=bpy.data.objects.new('b',me); co.objects.link(o)
for p in me.polygons: p.use_smooth=True
b=o.modifiers.new('b','BEVEL'); b.width=.025; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=radians(25)
m=bpy.data.materials.new('p'); m.use_nodes=True; q=m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=(.17,.19,.22,1); q.inputs['Roughness'].default_value=.42; t=m.node_tree
ns=t.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=55; bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.05; t.links.new(ns.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],q.inputs['Normal']); me.materials.append(m)
el=radians(40); obj=Vector((0,.1,.45)); d=Vector((0,-cos(el),sin(el))); cam=obj+d*20
# bulto invisible con la forma de la hamburguesa: solo hace la sombra; la foto se pone encima en post.html
bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=1.5,radius2=2.2,depth=2.6,location=(.05,.02,1.78)); s=bpy.context.object; s.visible_camera=False
m=bpy.data.materials.new('s'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.75,.6,.45,1); s.data.materials.append(m)
bpy.ops.mesh.primitive_plane_add(size=60); g=bpy.context.object; g.is_shadow_catcher=True
def luz(loc,s,e): l=bpy.data.lights.new('l','AREA'); l.size=s; l.energy=e; k=bpy.data.objects.new('l',l); co.objects.link(k); k.location=loc; k.rotation_euler=(Vector((0,0,.8))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
luz((-5,-6,9),5,900); luz((7,-7,5),6,320); luz((0,6,8),6,350)
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.75,.85,1,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.55
c=bpy.data.cameras.new('c'); c.lens=78; c.sensor_width=36; k=bpy.data.objects.new('c',c); co.objects.link(k); k.location=cam; k.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.camera=k
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.render.film_transparent=True; sc.render.resolution_x=W; sc.render.resolution_y=W; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
