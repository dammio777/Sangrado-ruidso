"""un cuadro suelto: python uno.py salida.png ancho muestras t"""
import sys,os,bpy,time; from rodaje import cuadro; from ajustes import render
o,W,N,t=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]); bpy.ops.wm.open_mainfile(filepath=os.environ['TMP3']+'/mundo.blend'); sc=bpy.context.scene; render(sc,W,N,float(os.environ.get('UMB','.04'))); cuadro(sc,t); sc.render.filepath=o; k=time.time(); bpy.ops.render.render(write_still=True); print('R',t,round(time.time()-k,1),flush=True)
