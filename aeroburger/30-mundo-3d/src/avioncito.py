"""El mismo avión, en miniatura, dando la vuelta sobre la hamburguesa real. Fondo transparente, luz igualada al plano real.
   python avioncito.py carpeta ancho muestras paso desfase [cuadro_ini cuadro_fin]    cuadro 0 = 8,50 s del video. LIENZO=1200: cuadro más ancho, para que no se corte al seguir la hamburguesa"""
import sys,cv2; from piezas import *; from ajustes import render,mira; T=lambda n:os.environ['TMP3']+'/'+n; FPS=30; T0=8.50; N=160
import os; sua=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
def pose(i):
    def p(t):
        r=12.4+34*(1-sua(t/1.75))**1.6; g=math.radians(62-88*t+ -6*t*t*0); f=(1-math.sin(g))/2  # f=1 al frente
        return np.array([r*math.cos(g)+1.0,r*math.sin(g),21.0-7.0*f+5*(1-sua(t/1.75))])
    t=i/FPS; a,b=p(t-.02),p(t+.02); v=(b-a)/np.linalg.norm(b-a); return p(t),(math.radians(-24*(sua(t/1.4))),math.asin(v[2])*1.,math.atan2(v[1],v[0])+math.pi)
def ambiente():
    h,w=128,256; u=(np.arange(w)+.5)/w; v=(np.arange(h)+.5)/h; U,V=np.meshgrid(u,v); el=(.5-V)*np.pi; az=(U-.5)*2*np.pi; D=np.stack([-np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)],-1); z=D[...,2]; s=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); C=np.ones((h,w,3),np.float32)*np.array([.30,.22,.19],np.float32)
    C+=s(.05,-.35,z)[...,None]*np.array([.62,.20,.03]); C*=(1-.45*s(.3,.9,z))[...,None]; q=s(.55,.9,D[...,1]/np.maximum(np.hypot(D[...,0],D[...,1]),1e-6))*s(.02,.12,z)*(1-s(.42,.6,z)); C+=q[...,None]*np.array([3.0,2.9,2.7]); l=s(.5,.95,-D[...,0])*s(-.1,.2,z)*(1-s(.5,.8,z)); C+=l[...,None]*np.array([.75,.16,.42]); k=s(.80,.97,D@np.array([.45,-.62,.64])); C+=k[...,None]*np.array([3.6,2.6,1.7]); cv2.imwrite(T('salon_env.hdr'),C[:,:,::-1].astype(np.float32))
if __name__=='__main__':
    o,W,M_,paso,des=sys.argv[1],*map(int,sys.argv[2:6]); a,b=(int(x) for x in sys.argv[6:8]) if len(sys.argv)>6 else (0,N); os.makedirs(o,exist_ok=True); limpia(); m=Mat('fuselaje'); u=m.n('ShaderNodeUVMap'); i=m.img(T('fuselaje.png'),u.outputs[0]); m.pon(base=i.outputs[0],rug=.26,capa=.6,caparug=.06); av=avion(bpy.context.scene.collection,[m.m,simple('ala',(.62,.63,.65),.30,.25,capa=.3),simple('motor',(.72,.72,.73),.22,.1,capa=.5),simple('oscuro',(.02,.02,.022),.4,.4),simple('cola',(.018,.019,.023),.28,capa=.7)])
    ambiente(); sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree; e=n.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(T('salon_env.hdr')); n.links.new(e.outputs[0],n.nodes['Background'].inputs[0]); n.nodes['Background'].inputs[1].default_value=.95
    c=bpy.data.cameras.new('c'); q=bpy.data.objects.new('c',c); sc.collection.objects.link(q); sc.camera=q; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=18/math.tan(math.radians(32.5)); q.location=(0,-40.4,14.7); mira(q,(0,-40.4+math.cos(math.radians(10.5)),14.7-math.sin(math.radians(10.5)))); c.shift_x=-.012
    render(sc,W,M_,.02); sc.render.resolution_x=int(os.environ.get('LIENZO',W)); sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.45; sc.view_settings.look='AgX - Base Contrast'; sc.render.threads=int(os.environ.get('HILOS',4)); av.rotation_mode="QUATERNION"; av.scale=(1.3,)*3
    from mathutils import Euler; ant=None
    for i in range(-1,N+1):
        p,r=pose(i); z=Euler(r).to_quaternion(); 
        if ant and z.dot(ant)<0: z.negate()
        ant=z.copy(); av.location=p; av.rotation_quaternion=z; av.keyframe_insert('location',frame=i+10); av.keyframe_insert('rotation_quaternion',frame=i+10)
    for i in range(a+des,b,paso):
        f=f'{o}/{i:04d}.png'
        if not os.path.exists(f): sc.frame_set(i+10); sc.render.filepath=f; bpy.ops.render.render(write_still=True); print('R',i,flush=True)
