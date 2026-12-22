"""Rueda la toma. python rodaje.py carpeta ancho muestras paso desfase [t0 t1]   -> carpeta/0000.png ... (30 cps)"""
import bpy,sys,math,time,os; from mathutils import Vector
from ajustes import render,luz_dia,mira
from ruta import en_via
FPS=30; DUR=7.2; q=lambda x:min(1,max(0,x)); sua=lambda x:(lambda t:t*t*t*(t*(6*t-15)+10))(q(x)); mix=lambda a,b,u:a+(b-a)*u
def camara(t):
    u=sua((t-2.3)/3.9); g=.060*min(t,2.6)  # respiro lento antes de salir
    d=17.4*(178/17.4)**u; az=math.radians(mix(-125.6+g*22,-90,sua((t-2.0)/4.0))); el=math.radians(mix(-2.6,25.5,sua((t-2.3)/3.6)))
    m=Vector((mix(-1.,0,u),mix(-2.,0,u),mix(4.7+g*2,-3.6,u))); p=m+Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)))*d
    fo=d; return p,m,mix(28,44,u),mix(.15,2.4,u**1.3),fo
def avion(t): g=math.radians(134-27*t); r=16.5; return (4+r*math.cos(g),-15.5+r*math.sin(g),mix(12.6,22.5,sua((t-1.2)/5.6))),(math.radians(-15),math.radians(3),g+math.pi/2)
def cuadro(sc,t):
    cam=sc.camera; p,m,le,ap,fo=camara(t); cam.location=p; mira(cam,m); cam.data.lens=le; cam.data.dof.use_dof=True; cam.data.dof.focus_distance=fo; cam.data.dof.aperture_fstop=le/1000/ap
    n=sua((t-2.2)/3.4); b=q((t-.75)/.12)*.55+q((t-1.0)/.25)*.45 if t>.75 else 0.; b*=1-.5*(.93<t<1.0)
    luz_dia(sc,mix(18,5.5,n),mix(.55,.20,n),b*mix(1.,2.1,n),mix(23,30,n),mix(160,150,n)); sc.view_settings.exposure=mix(0,.45,n)
    bpy.data.materials['salon'].node_tree.nodes['cielo'].inputs[1].default_value=mix(1.,.012,sua((t-2.3)/2.1)); f=bpy.data.node_groups['niebla'].nodes; f['brillo'].inputs[1].default_value=mix(.70,.25,n); f['densidad'].outputs[0].default_value=mix(.026,.050,n); f['viento'].inputs['Location'].default_value=(.02*t,0,0)
    en_via(bpy.data.objects['chiva'],34.2+6.3*t); a=bpy.data.objects['avion']; a.location,a.rotation_euler=avion(t)
if __name__=='__main__':
    o,W,N,paso,des=sys.argv[1],*map(int,sys.argv[2:6]); t0,t1=(float(x) for x in sys.argv[6:8]) if len(sys.argv)>6 else (0,DUR); os.makedirs(o,exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.environ['TMP3']+'/mundo.blend'); sc=bpy.context.scene; render(sc,W,N,float(os.environ.get('UMB','.04'))); sc.render.image_settings.color_depth='16'; sc.render.use_motion_blur=False
    if os.environ.get('HILOS'): sc.render.threads=int(os.environ['HILOS'])
    for i in range(int(t0*FPS)+des,int(t1*FPS),paso):
        f=f'{o}/{i:04d}.png'
        if os.path.exists(f): continue
        cuadro(sc,i/FPS); sc.render.filepath=f; k=time.time(); bpy.ops.render.render(write_still=True); print('R',i,round(time.time()-k,1),flush=True)
