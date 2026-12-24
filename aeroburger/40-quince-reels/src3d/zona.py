"""Rehace solo la zona de la comida de una escena ya renderizada (la escena define zona(t): puntos que encierran lo que cambia).
Los cuadros cuya zona se ve igual se calculan una sola vez.
python zona.py e02_garra carpeta parte partes [plan]   -> <cuadro>.png recortado + <cuadro>.txt con x0 y0 x1 y1 (píxeles)"""
import sys,os,time,importlib,json; from base import *; from rueda import ajusta; from bpy_extras.object_utils import world_to_camera_view as wv
nom,out=sys.argv[1:3]; parte,partes=int(sys.argv[3]),int(sys.argv[4]); plan=len(sys.argv)>5; W,H,MG=1080,1920,26
e=importlib.import_module(nom); os.makedirs(out,exist_ok=True); e.arma(); T=round(e.DUR*FPS); ajusta(getattr(e,'N',20),100,**getattr(e,'AJ',{})); mv=e.MUEVE; r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=getattr(e,'OBT',.45); r.use_border=True; r.use_crop_to_border=True
def desc(o): return [o]+[x for c in o.children for x in desc(c)]
GR=[(o,[(m,[V(b) for b in m.bound_box]) for m in desc(o) if m.type=='MESH']) for o in mv]
def px(P):
    q=[wv(sc,sc.camera,V(v)) for v in P]; q=[v for v in q if v.z>.05]
    if not q: return 1e6,1e6,1e6,1e6      # detrás de la cámara
    X=[v.x*W for v in q]; Y=[(1-v.y)*H for v in q]; return min(X),min(Y),max(X),max(Y)
IG=getattr(e,'ignora',lambda t:[])      # piezas que se conservan del render viejo
DEN={}
def firma(f):
    """rectángulo de la zona y todo lo que se ve dentro de ella"""
    P=e.zona(f/FPS); e.cuadro(f/FPS); bpy.context.view_layer.update(); a=px(P); x0,y0,x1,y1=max(0,int(a[0])-MG),max(0,int(a[1])-MG),min(W,int(a[2])+MG),min(H,int(a[3])+MG); s=[x0,y0,x1,y1]+[round(float(x),3) for x in e.luces(f/FPS)]; dentro=[]
    for d in (-.5,0,.5):
        e.cuadro(f/FPS+d/FPS); bpy.context.view_layer.update(); s+=[round(x,3) for x in (*sc.camera.location,*sc.camera.rotation_euler)]
        for i,(o,ms) in enumerate(GR):
            if o in IG(f/FPS): continue
            for m,bb in ms:
                b=px([m.matrix_world@v for v in bb])
                if b[0]<x1+6 and b[2]>x0-6 and b[1]<y1+6 and b[3]>y0-6: s+=[i]+[round(x,3) for w in m.matrix_world for x in w]; dentro.append(o.name)
    DEN[f]=sorted(set(dentro)); return (x0,y0,x1,y1),json.dumps(s)
FI={f:firma(f) for f in range(T)}; pri={}
for f in range(T): pri.setdefault(FI[f][1],f)
U=sorted(pri.values()); json.dump({f:pri[FI[f][1]] for f in range(T)},open(out+'/mapa.json','w')); print('cuadros',T,'distintos',len(U),flush=True)
if plan:
    from collections import Counter
    c=Counter(n for f in U for n in DEN[f]); print(c.most_common(12)); print(U); [print(f,FI[f][0],DEN[f][:6]) for f in U[::25]]; sys.exit()
for f in range(-1,T+1):
    e.cuadro(f/FPS)
    for o in mv: o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=f); o.keyframe_insert('scale',frame=f)
for f in U[parte::partes]:
    p=os.path.abspath(f'{out}/{f:04d}.png')
    if os.path.exists(p): continue
    x0,y0,x1,y1=FI[f][0]; sc.frame_set(f); e.cuadro(f/FPS); r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=(x0+.01)/W,(x1+.01)/W,(H-y1+.01)/H,(H-y0+.01)/H
    r.filepath=p[:-4]+'.tmp.png'; k=time.time(); bpy.ops.render.render(write_still=True); i=bpy.data.images.load(r.filepath); w,h=i.size; bpy.data.images.remove(i); assert (w,h)==(x1-x0,y1-y0),(w,h,x0,y0,x1,y1); open(p[:-4]+'.txt','w').write(f'{x0} {y0} {x1} {y1}'); os.rename(r.filepath,p); print('R',nom,f,round(time.time()-k,1),flush=True)
print('fin',flush=True)
