"""Recorta los platos de las fotos originales (IS-Net + borde fino) y los guarda sin fondo. Uso: python recortes.py carpeta_salida isnet.onnx [nombre...]"""
import sys,os,cv2,numpy as np,openvino as ov
R=os.path.dirname(os.path.abspath(__file__))+'/../..'; out,mod=sys.argv[1:3]
F={'patacones':('26-reel-producido/fotos/patacones.jpg',(480,1060,2460,3040)),'chuzo':('26-reel-producido/fotos/chuzo.jpg',(280,200,2080,2010)),'chuzo2':('26-reel-producido/fotos/chuzo.jpg',(420,1900,2440,3890)),'torre':('26-reel-producido/fotos/torre_1.jpg',(740,900,2320,2500)),
 'gavilan':('IG/img/F4_gavilan_2.jpg',(0,0,1080,1350)),'gavilanb':('IG/img/F4_gavilan_1.jpg',(0,0,1080,1350)),'jugos':('32-afiches-emojis/fotos/bebidas.jpg',(0,0,1732,2000)),}
c=ov.Core().compile_model(mod,'CPU',{'INFERENCE_NUM_THREADS':4})
for k in sys.argv[3:] or F:
    f,(x0,y0,x1,y1)=F[k]; im=cv2.imread(os.path.join(R,f)); im=im[y0:y1,x0:x1]; h,w=im.shape[:2]
    x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1].astype('f4')/255-.5
    m=c(x.transpose(2,0,1)[None])[0][0,0]; m=(m-m.min())/(np.ptp(m)+1e-6); m=cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)
    cv2.imwrite(f'{out}/{k}.png',np.dstack([im,(m*255).astype('u1')])); print(k,w,h)
