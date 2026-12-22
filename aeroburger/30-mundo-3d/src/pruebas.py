"""Varias pruebas en un solo proceso. python pruebas.py carpeta config.json
   config: lista de dict(n, w, s, cam, mira, lente, f, foco, sol, mundo, bomb, alt, az, ch, av, exp)"""
import bpy,sys,math,time,os,json; from mathutils import Vector
from ajustes import render,luz_dia,mira
from ruta import en_via
bpy.ops.wm.open_mainfile(filepath=os.environ['TMP3']+'/mundo.blend'); sc=bpy.context.scene; cam=sc.camera
for d in json.load(open(sys.argv[2])):
    render(sc,d.get('w',270),d.get('s',20),d.get('u',.05)); cam.location=d['cam']; mira(cam,d['mira']); cam.data.lens=d.get('lente',35); cam.data.dof.use_dof=d.get('f',0)>0; cam.data.dof.focus_distance=(Vector(d.get('foco',d['mira']))-cam.location).length; cam.data.dof.aperture_fstop=d.get('f') or 1
    luz_dia(sc,d.get('sol',9),d.get('mundo',.8),d.get('bomb',1),d.get('alt',17),d.get('az',128)); sc.view_settings.exposure=d.get('exp',0); en_via(bpy.data.objects['chiva'],d.get('ch',40)); p=d.get('av'); av=bpy.data.objects['avion']; av.location=p[:3] if p else (0,0,-500); av.rotation_euler=(math.radians(-14),0,math.radians(p[3]) if p else 0)
    sc.render.filepath=f"{sys.argv[1]}/{d['n']}.png"; t=time.time(); bpy.ops.render.render(write_still=True); print('R',d['n'],round(time.time()-t,1),'s',flush=True)
