"""Prepara las fotos de la carta: plato completo, nítido y con su luz. Uso: python src/fondos.py … y luego python src/fotos.py"""
import cv2,numpy as np,os
from concurrent.futures import ThreadPoolExecutor
A=os.path.dirname(os.path.abspath(__file__))+'/../../'; O=A+'38-carta-digital/assets/platos/'; TORRE=A+'26-reel-producido/fotos/torre_1.jpg'
# nombre: (foto, recorte x0,y0,x1,y1 en fracción, ganancia R,G,B, gamma de luces medias, saturación)
F={'airbus':(A+'38-carta-digital/assets/fuente/airbus.jpg',(0,0,1,1),(1.02,1,1),.92,1.04),   # fondos.py
 'aerosanduche':(A+'07-aerosanduche/assets/combo_close_sr.png',(0,.03,1,.90),(1.03,1.05,.97),.80,1.0),   # se queda con su luz morada
 'torre':(TORRE,(.14,.13,.90,.70),(1.02,1.01,.98),.84,1.08),
 'gavilan':(A+'38-carta-digital/assets/fuente/gavilan.jpg',(0,.05,1,1),(1.03,1.02,.97),.90,1.06),   # fondos.py
 'jugos':(A+'32-afiches-emojis/fotos/bebidas.jpg',(0,.03,1,1),(1.06,1.04,.90),.84,1.06)}
def f(n):
    p,(a,b,c,d),g,y,s=F[n]; i=cv2.imread(p); assert i is not None,p; H,W=i.shape[:2]; i=i[int(b*H):int(d*H),int(a*W):int(c*W)]
    k=1100/i.shape[1]; i=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC).astype('f4')/255
    i=np.clip(i*np.array(g[::-1],'f4'),0,1); l=i.max(2,keepdims=True); m=np.power(np.maximum(l,1e-4),y); i=i*(m/np.maximum(l,1e-4)); q=i.mean(2,keepdims=True); i=np.clip(q+(i-q)*s,0,1)
    i=np.clip(i+(i-cv2.GaussianBlur(i,(0,0),1.1))*.35,0,1); cv2.imwrite(O+n+'.webp',(i*255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,84]); return n,i.shape[:2],os.path.getsize(O+n+'.webp')//1024
if __name__=='__main__':
    for r in ThreadPoolExecutor(4).map(f,F): print(*r)
