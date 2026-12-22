"""Vuelve a rendir solo la zona del nombre en el costado del avión en 4K; pega.py lo pone sobre la toma
   python arregla.py carpeta_parches paso desfase [cuadro_ini cuadro_fin]"""
import sys,os,json,time,math,numpy as np; from rodaje import *; from bpy_extras.object_utils import world_to_camera_view as wcv
if __name__=='__main__':
    o,paso,des=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); a,b=(int(x) for x in sys.argv[4:6]) if len(sys.argv)>4 else (0,96); os.makedirs(o,exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.environ['TMP3']+'/mundo.blend'); [i.reload() for i in bpy.data.images if 'fuselaje' in i.filepath]; sc=bpy.context.scene; render(sc,2160,24,float(os.environ.get('UMB','.04'))); r=sc.render; r.image_settings.color_depth='16'; r.use_motion_blur=False; r.threads=int(os.environ.get('HILOS',4)); r.use_border=True; r.use_crop_to_border=False
    P=[Vector((-4.3+8.6*u,.46*math.sin(2*math.pi*v),.46*math.cos(2*math.pi*v))) for u in np.linspace(.24,.50,9) for v in (.76,.80,.85,.90,.95)]
    for i in range(a+des,b,paso):
        f=f'{o}/{i:04d}.png'
        if os.path.exists(f): continue
        cuadro(sc,i/FPS); bpy.context.view_layer.update(); M=bpy.data.objects['avion'].matrix_world; q=np.array([wcv(sc,sc.camera,M@p)[:2] for p in P]); x0,y0=q.min(0)-(.022,.014); x1,y1=q.max(0)+(.022,.014); x0,x1,y0,y1=max(0,x0),min(1,x1),max(0,y0),min(1,y1)
        if x1-x0<.01 or y1-y0<.01: continue
        r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0,x1,y0,y1; r.filepath=f; k=time.time(); bpy.ops.render.render(write_still=True); json.dump([float(v) for v in (x0,1-y1,x1,1-y0)],open(f[:-3]+'json','w')); print('R',i,round(time.time()-k,1),flush=True)
