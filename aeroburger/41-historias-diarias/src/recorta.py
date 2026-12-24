"""Recorta un plato de su foto (IS-Net a dos escalas + borde sin halo) y lo guarda en webp sin fondo.
Uso: python recorta.py isnet.onnx salida.webp foto [x0 y0 x1 y1] [--alto px]"""
import sys,cv2,numpy as np,openvino as ov
from PIL import Image
a=sys.argv[1:]; H=1500
if '--alto' in a: i=a.index('--alto'); H=int(a[i+1]); a=a[:i]
mod,out,f=a[:3]; im=cv2.imread(f); 
if len(a)>3: x0,y0,x1,y1=map(int,a[3:7]); im=im[y0:y1,x0:x1]
c=ov.Core().compile_model(mod,'CPU',{'INFERENCE_NUM_THREADS':2}); h,w=im.shape[:2]
def net(z):
    x=cv2.resize(z,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1].astype('f4')/255-.5
    m=c(x.transpose(2,0,1)[None])[0][0,0]; return (m-m.min())/(np.ptp(m)+1e-6)
m=cv2.resize(net(im),(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)
q=(cv2.flip(cv2.resize(net(cv2.flip(im,1)),(w,h),interpolation=cv2.INTER_CUBIC),1)).clip(0,1); m=(m+q)/2
n,l,s,_=cv2.connectedComponentsWithStats((m>.5).astype('u1')); k=1+np.argmax(s[1:,4]); g=cv2.dilate((l==k).astype('u1'),np.ones((9,9))); m=m*g
m=np.clip((m-.45)/.45,0,1); m=cv2.GaussianBlur(m,(0,0),max(1,w/1400))
fg=im.astype('f4'); s=(m>.92).astype('f4'); b=cv2.GaussianBlur(fg*s[...,None],(0,0),w/250); bw=cv2.GaussianBlur(s,(0,0),w/250)[...,None]+1e-4
fg=np.where((m>.92)[...,None],fg,b/bw).clip(0,255)
z=np.dstack([fg[...,::-1],m*255]).astype('u1'); ys,xs=np.where(m>.05); z=z[ys.min():ys.max()+1,xs.min():xs.max()+1]
p=Image.fromarray(z); 
if p.height>H: p=p.resize((round(p.width*H/p.height),H),Image.LANCZOS)
p.save(out,quality=90,method=6); print(out,p.size)
