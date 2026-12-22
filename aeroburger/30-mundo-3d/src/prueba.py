"""python prueba.py salida.png ancho muestras  px py pz  mx my mz  lente foco abertura  sol mundo bombillos [avion x y z rz]"""
import bpy,sys,math,time,os; from mathutils import Vector
a=sys.argv[1:]; bpy.ops.wm.open_mainfile(filepath=os.environ['TMP3']+'/mundo.blend'); sc=bpy.context.scene; v=[float(x) for x in a[1:]]; W,N=int(v[0]),int(v[1]); cam=sc.camera
from ajustes import render,luz_dia,mira
render(sc,W,N); cam.location=v[2:5]; mira(cam,v[5:8]); cam.data.lens=v[8]; cam.data.dof.use_dof=v[10]>0; cam.data.dof.focus_distance=v[9] or (Vector(v[5:8])-cam.location).length; cam.data.dof.aperture_fstop=v[10] or 1
luz_dia(sc,v[11],v[12],v[13]); p=v[14:18]; av=bpy.data.objects['avion']; av.location=p[:3] if p else (0,0,-500); av.rotation_euler=(math.radians(-14),0,math.radians(p[3]) if p else 0)
from ruta import en_via
en_via(bpy.data.objects['chiva'],float(os.environ.get('CH','40')))
sc.render.filepath=a[0]; t=time.time(); bpy.ops.render.render(write_still=True); print('render',round(time.time()-t,1),'s')
