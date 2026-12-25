# Desenfoca el jardín de blender/fondo_jardin.py y le pone brillos de luz. Uso: python3 tools/fondo_cuento.py <fondo.png> <salida.jpg>
import cv2, numpy as np, sys
i=cv2.imread(sys.argv[1]).astype(np.float32)/255; i=cv2.resize(i,(1600,1000),interpolation=cv2.INTER_CUBIC).clip(0,1)**2.2; h,w=i.shape[:2]; r=np.random.default_rng(3)
def disco(R): y,x=np.mgrid[-R-1:R+2,-R-1:R+2]; k=np.clip(R+.5-np.hypot(x,y),0,1); return (k/k.sum()).astype(np.float32)
# cielo sin nubes fuertes (ahí van las letras): se toma el azul de cada fila
y1=int(.36*h); s=i[...,0]-i[...,2]; sk=np.array([i[y][np.argsort(s[y])[-w//8:]].mean(0) for y in range(y1)],np.float32); sk=cv2.GaussianBlur(sk[:,None],(1,81),0,borderType=cv2.BORDER_REPLICATE).reshape(y1,3); m=np.clip((y1-np.arange(y1))/70,0,1)[:,None,None].astype(np.float32)*.80; i[:y1]=i[:y1]*(1-m)+sk[:,None]*m
b=i*(1+3*np.clip(i.min(2,keepdims=True)-.55,0,1)); o=cv2.GaussianBlur(cv2.filter2D(b,-1,disco(17),borderType=cv2.BORDER_REFLECT),(0,0),2)
yy,xx=np.ogrid[:h,:w]
for _ in range(46): x,y=r.uniform(0,w),r.uniform(.50,.74)*h; R=int(r.uniform(9,21)); d=np.hypot(xx-x,yy-y); k=np.clip(R+.8-d,0,1)*(.55+.45*np.clip(d/R,0,1)**3); o+=k[...,None]*np.array((.25,.62,1.0),np.float32)*r.uniform(.12,.42)
g=np.linspace(1,0,h)[:,None,None]**2; o=o*(1-.10*g)+np.array((.80,.93,1.0))*.05*(1-g); o=o.clip(0,1)**(1/2.2); assert np.isfinite(o).all(); cv2.imwrite(sys.argv[2],(o*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,92])
