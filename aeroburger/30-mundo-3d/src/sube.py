"""Toma 3D a 4K: superresolución x4 sobre los cuadros de 720. python sube.py modelo.onnx carpeta_png carpeta_salida [cuadros...]   (reanudable)"""
import sys,os,glob,time,numpy as np,cv2,openvino as ov
m,a,b=sys.argv[1:4]; os.makedirs(b,exist_ok=True); fs=[f'{a}/{int(x):04d}.png' for x in sys.argv[4:]] or sorted(glob.glob(a+'/*.png')); co=ov.Core(); n=co.read_model(m); n.reshape([1,3,1280,720]); s=co.compile_model(n,'CPU',{'INFERENCE_PRECISION_HINT':'bf16'}); r=np.random.default_rng(1)
for f in fs:
    o=b+'/'+os.path.basename(f)[:-3]+'jpg'
    if os.path.exists(o): continue
    i=cv2.imread(f,cv2.IMREAD_UNCHANGED)[...,:3]; i=i.astype(np.float32)/(65535 if i.dtype==np.uint16 else 255); t=time.time(); q=s(i[...,::-1].transpose(2,0,1)[None].copy())[0][0].transpose(1,2,0)[...,::-1]; l=cv2.resize(i,(2160,3840),interpolation=cv2.INTER_CUBIC); q=cv2.resize(q,(2160,3840),interpolation=cv2.INTER_AREA); q=l+(q-l)*.72; q=np.clip(q,0,1)*255+r.triangular(-1,0,1,q.shape[:2])[...,None]; cv2.imwrite(o,q.round().clip(0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,96]); print(o,round(time.time()-t,1),flush=True)
