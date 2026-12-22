import numpy as np,openvino as ov,time
from PIL import Image
a=np.load('raw.npy').astype(np.float32)
# deshaze: percentil 1 por banda en bloques, suavizado
from scipy.ndimage import gaussian_filter,zoom
h,w,_=a.shape; B=124
out=np.empty_like(a)
for c in range(3):
    q=np.array([[np.percentile(a[y:y+B,x:x+B,c],1.5) for x in range(0,w,B)] for y in range(0,h,B)]); q=gaussian_filter(q,1.2)
    q=zoom(q,(h/q.shape[0],w/q.shape[1]),order=1)[:h,:w]; out[...,c]=a[...,c]-q*.92
out=np.clip(out,0,None); wb=[np.percentile(out[...,c],99.3) for c in range(3)]; print(wb)
out=np.clip(out/np.array(wb)*235,0,255)/255
out=out**.78
np.save('dh.npy',(out*255).astype(np.uint8)); Image.fromarray((out*255).astype(np.uint8)).save('dh.jpg',quality=88)
core=ov.Core(); net=core.read_model('../sr/srvgg_mix06.onnx'); T=512; P=16; net.reshape([1,3,T+2*P,T+2*P])
s=core.compile_model(net,'CPU',{'INFERENCE_PRECISION_HINT':'bf16','PERFORMANCE_HINT':'LATENCY'})
H,W=(h+T-1)//T*T,(w+T-1)//T*T; pad=np.pad(out,((P,H-h+P),(P,W-w+P),(0,0)),mode='reflect'); R=np.empty((H*4,W*4,3),np.uint8); t=time.time()
for y in range(0,H,T):
    for x in range(0,W,T):
        r=s(pad[y:y+T+2*P,x:x+T+2*P].transpose(2,0,1)[None])[0][0].transpose(1,2,0)[P*4:-P*4,P*4:-P*4]
        R[y*4:(y+T)*4,x*4:(x+T)*4]=(np.clip(r,0,1)*255+.5).astype(np.uint8)
R=R[:h*4,:w*4]; np.save('sr.npy',R); print(R.shape,time.time()-t)
Image.fromarray(R[2600:3600,6200:7700]).save('sr_crop.png')
