"""Rueda una escena. python rueda.py e01_bolita carpeta ini fin [paso] [escala%] [muestras]
La escena define DUR, arma() y cuadro(t). Los objetos en MUEVE se graban con llaves para el desenfoque de movimiento. Salta cuadros que ya existen."""
import sys,os,time,importlib,base; from base import *
def ajusta(N,esc,um=.05,reb=4,trans=2,transp=8):
    r=sc.render; r.engine='CYCLES'; r.resolution_x=1080; r.resolution_y=1920; r.resolution_percentage=esc; r.fps=FPS; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; r.image_settings.compression=25; r.use_persistent_data=True; r.threads_mode='AUTO'
    c=sc.cycles; c.device='CPU'; c.samples=N; c.use_adaptive_sampling=True; c.adaptive_threshold=um; c.adaptive_min_samples=8; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'; c.max_bounces=reb; c.diffuse_bounces=2; c.glossy_bounces=min(3,reb); c.transmission_bounces=trans; c.transparent_max_bounces=transp; c.volume_bounces=0; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.blur_glossy=.5
    v=sc.view_settings; v.view_transform='Khronos PBR Neutral'; v.look='None'; v.exposure=0
if __name__=='__main__':
    nom,out=sys.argv[1:3]; a,b=int(sys.argv[3]),int(sys.argv[4]); paso=int(sys.argv[5]) if len(sys.argv)>5 else 1; esc=int(sys.argv[6]) if len(sys.argv)>6 else 100; N=int(sys.argv[7]) if len(sys.argv)>7 else 0
    e=importlib.import_module(nom); os.makedirs(out,exist_ok=True); e.arma(); T=round(e.DUR*FPS); b=min(b,T); ajusta(N or getattr(e,'N',20),esc,**getattr(e,'AJ',{}))
    if getattr(e,'NEUTRO',True) is False: sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    mv=getattr(e,'MUEVE',[]); borr=mv and getattr(e,'BORROSO',True)
    if borr:
        sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=getattr(e,'OBT',.45)
        for f in range(a-1,b+2):
            e.cuadro(f/FPS)
            for o in mv:
                o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=f); o.keyframe_insert('scale',frame=f)
    ant=None; fant=None; import shutil
    def firma(f):
        r=[]
        for d in ((-.5,0,.5) if borr else (0,)):
            e.cuadro(f/FPS+d/FPS); r+=[round(x,4) for o in mv+[sc.camera] for x in (*o.location,*o.rotation_euler,*o.scale)]
        return r+[round(float(x),4) for x in getattr(e,'estado',lambda t:[f])(f/FPS)]
    for f in range(a,b,paso):
        p=f'{out}/{f:04d}.png'; fi=firma(f)
        if os.path.exists(p): ant,fant=p,fi; continue
        if fi==fant: shutil.copy(ant,p); print('=',f,flush=True); continue
        ant,fant=p,fi
        if borr: sc.frame_set(f)
        e.cuadro(f/FPS); sc.render.filepath=os.path.abspath(p)[:-4]+'.tmp.png'; k=time.time(); bpy.ops.render.render(write_still=True); os.rename(os.path.abspath(p)[:-4]+'.tmp.png',p); print('R',nom,f,round(time.time()-k,1),flush=True)
