"""Prepara las fotos de la carta: plato completo, luz pareja y sin tinte. Uso: python fotos.py [gavilan_ampliado.png]"""
import cv2,numpy as np,os,sys
from concurrent.futures import ThreadPoolExecutor
A=os.path.dirname(os.path.abspath(__file__))+'/../../'; O=A+'38-carta-digital/assets/platos/'; G=sys.argv[1] if len(sys.argv)>1 else A+'IG/img/F4_gavilan_1.jpg'
# nombre: (foto, recorte x0,y0,x1,y1 en fracción, ganancia R,G,B, gamma de luces medias, saturación)
F={'airbus':(A+'06-nuevo/assets/n_airbus_sr.png',(0,0,1,1),(1.02,1,1),.92,1.04),
 'cta':(A+'06-nuevo/assets/n_cta.jpg',(0,.02,1,.86),(1.02,1.02,.96),.86,1.16),
 'sanduche':(A+'06-nuevo/assets/n_sanduche.jpg',(0,0,1,.88),(1.03,1.02,.97),.84,1.06),
 'aerosanduche':(A+'07-aerosanduche/assets/combo_top_sr.png',(0,.14,1,1),(1.02,1.12,.80),.80,.94),
 'torre':(A+'26-reel-producido/fotos/torre_1.jpg',(.14,.13,.90,.70),(1.02,1.01,.98),.84,1.08),
 'gavilan':(G,(0,.12,1,.95),(1.06,1.01,.94),.90,1.08),
 'chuzo':(A+'32-afiches-emojis/fotos/chuzo.jpg',(0,0,1,1),(1.05,1.02,.92),.74,1.14),
 'patacones':(A+'32-afiches-emojis/fotos/patacones.jpg',(0,0,1,1),(1.04,1.02,.92),.78,1.08),
 'jugos':(A+'32-afiches-emojis/fotos/bebidas.jpg',(0,.03,1,1),(1.06,1.04,.90),.84,1.06)}
def f(n):
    p,(a,b,c,d),g,y,s=F[n]; i=cv2.imread(p); assert i is not None,p; H,W=i.shape[:2]; i=i[int(b*H):int(d*H),int(a*W):int(c*W)]
    k=1100/i.shape[1]; i=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC).astype('f4')/255
    i=np.clip(i*np.array(g[::-1],'f4'),0,1); l=i.max(2,keepdims=True); m=np.power(np.maximum(l,1e-4),y); i=i*(m/np.maximum(l,1e-4)); q=i.mean(2,keepdims=True); i=np.clip(q+(i-q)*s,0,1)
    if n=='patacones':   # la carne desmechada, de morada a dorada
        H,W=i.shape[:2]; yy,xx=np.mgrid[:H,:W].astype('f4'); u=np.zeros((H,W),'f4')
        for x,y0,rx,ry in ((.262,.555,.135,.125),(.487,.775,.115,.135)): u=np.maximum(u,(((xx/W-x)/rx)**2+((yy/H-y0)/ry)**2<1).astype('f4'))
        i=np.clip(i*(1+cv2.GaussianBlur(u,(0,0),14)[...,None]*np.array([-.24,.0,.13],'f4')),0,1)
    if n=='cta': b=cv2.GaussianBlur(i,(0,0),45); i=np.clip(i+(i-b)*.38-.045,0,1); i=np.clip(i*1.06,0,1)   # le quita el velo opaco
    i=np.clip(i+(i-cv2.GaussianBlur(i,(0,0),1.1))*.35,0,1); cv2.imwrite(O+n+'.webp',(i*255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,84]); return n,i.shape[:2],os.path.getsize(O+n+'.webp')//1024
if __name__=='__main__':
    for r in ThreadPoolExecutor(4).map(f,F): print(*r)
