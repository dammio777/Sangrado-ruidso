"""Rescate de fotos nocturnas: recorte cerrado del original, detalle con Real-ESRGAN, balance de blancos y luz.
Uso: python fotos.py modelo.onnx  ->  ../fotos/{patacones,chuzo,bebidas}.jpg"""
import sys,os,cv2,numpy as np,openvino as ov
A=os.path.dirname(os.path.abspath(__file__))+'/..'; AB=A+'/..'; os.makedirs(A+'/fotos',exist_ok=True)
# archivo, recorte x0,y0,x1,y1 (ya girado), ganancias RGB en luz lineal, exposición, sombras, saturación
F={'patacones':(AB+'/26-reel-producido/fotos/patacones.jpg',(440,1010,2500,3070),(.80,1.03,2.10),1.22,.16,.86),
   'chuzo':(AB+'/26-reel-producido/fotos/chuzo.jpg',(290,170,2150,2030),(.88,1.02,1.42),1.18,.16,.92),
   'bebidas':(AB+'/06-nuevo/src_media/IMG_bebidas.jpg',(520,800,2252,2800),(1.0,1.02,1.0),1.75,.22,.98),
   # verticales 9:16 para «Una vuelta»
   'v_torre':(AB+'/26-reel-producido/fotos/torre_1.jpg',(589,300,2489,3678),(.84,1.02,1.70),1.18,.16,.88),
   'v_patacones':(AB+'/26-reel-producido/fotos/patacones.jpg',(470,560,2382,3959),(.80,1.03,2.10),1.22,.16,.86)}
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); gam=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-8)**(1/2.4)-.055)
net=ov.Core().read_model(sys.argv[1])
def sr(x):
    h,w=x.shape[:2]; net.reshape([1,3,h,w]); return ov.Core().compile_model(net,'CPU')(x.transpose(2,0,1)[None].astype('f4'))[0][0].transpose(1,2,0).clip(0,1)
for n,(p,(x0,y0,x1,y1),g,ex,so,sa) in F.items():
    if len(sys.argv)>2 and n not in sys.argv[2:]: continue
    im=cv2.imread(p)[...,::-1]; im=im[y0:y1,x0:x1].astype('f4')/255; h,w=im.shape[:2]
    b=cv2.resize(im,(w//2//8*8,h//2//8*8),interpolation=cv2.INTER_AREA); d=cv2.resize(sr(b),(w,h),interpolation=cv2.INTER_AREA); im=.72*d+.28*cv2.bilateralFilter(im,7,.06,5)   # detalle limpio + textura real
    x=lin(im)*np.array(g,'f4')*ex; m=x.max(2,keepdims=True); k=np.where(m>.62,.62+.38*(1-np.exp(-(m-.62)/.38)),m)/np.maximum(m,1e-6); x=x*k      # hombro: las luces no se queman
    y=gam(x).clip(0,1).astype('f4'); L=cv2.cvtColor(y,cv2.COLOR_RGB2LAB); l=L[...,0]/100
    l=l+so*(1-l)**3*np.minimum(l*4,1)                                                                   # abre sombras
    l=l+.32*(l-cv2.GaussianBlur(l,(0,0),w/45))*(1-np.abs(2*l-1)**3)+.55*(l-cv2.GaussianBlur(l,(0,0),1.6))  # volumen y nitidez
    c=np.hypot(L[...,1],L[...,2]); kc=sa*np.where(c>44,(44+(c-44)*.45)/np.maximum(c,1e-3),1)              # calma el naranja
    L[...,0]=l.clip(0,1)*100; L[...,1]*=kc; L[...,2]*=kc
    y=cv2.cvtColor(L,cv2.COLOR_LAB2RGB).clip(0,1); cv2.imwrite(f'{A}/fotos/{n}.jpg',(y[...,::-1]*255+.5).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,95]); print(n,w,h)
