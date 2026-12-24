"""Recortes guiados: contornos.json trae, por plato, el contorno a mano (y huecos) y grabCut afina el borde.
Uso: python recorta_mano.py carpeta_fotos carpeta_salida [plato...]"""
import sys,os,json,cv2,numpy as np
from PIL import Image
J=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'contornos.json')))
rd=lambda q,f:np.array([[float(v)*f for v in p.split(',')] for p in q.split()])
def corta(im,q,hs,mg,f,suave):
    h,w=im.shape[:2]; k=1200/max(h,w); s=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); H,W=s.shape[:2]; P=np.zeros((H,W),'u1'); cv2.fillPoly(P,[(rd(q,f)*k).astype('i4')],1)
    for z in hs: cv2.fillPoly(P,[(rd(z,f)*k).astype('i4')],0)
    if suave: a=P.astype('f4')
    else:
        r=max(2,int(mg*k)); K=cv2.getStructuringElement(2,(2*r+1,2*r+1)); B=cv2.copyMakeBorder(P,r,r,r,r,cv2.BORDER_REPLICATE); d=cv2.erode(B,K)[r:-r,r:-r]; u=cv2.dilate(B,K)[r:-r,r:-r]
        m=np.full((H,W),cv2.GC_BGD,'u1'); m[u>0]=cv2.GC_PR_BGD; m[P>0]=cv2.GC_PR_FGD; m[d>0]=cv2.GC_FGD
        cv2.grabCut(s,m,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK); a=((m==1)|(m==3)).astype('u1'); n,l,st,_=cv2.connectedComponentsWithStats(a); a=(l==1+np.argmax(st[1:,4])).astype('u1')
        inv=1-a; n,l,st,_=cv2.connectedComponentsWithStats(inv); 
        for i in range(1,n):
            if st[i,4]<W*H*.004: a[l==i]=1
        a=a.astype('f4')
    a=cv2.medianBlur((a*255).astype('u1'),9 if not suave else 5).astype('f4')/255; a=cv2.resize(cv2.GaussianBlur(a,(0,0),2),(w,h),interpolation=cv2.INTER_CUBIC); a=np.clip((a-.5)/.35,0,1); a=cv2.GaussianBlur(a,(0,0),1.4)
    g=im.astype('f4'); c=(a>.95).astype('f4'); b=cv2.GaussianBlur(g*c[...,None],(0,0),9); bw=cv2.GaussianBlur(c,(0,0),9)[...,None]+1e-4; g=np.where((a>.95)[...,None],g,b/bw).clip(0,255)
    z=np.dstack([g[...,::-1],a*255]).astype('u1'); ys,xs=np.where(a>.05); return Image.fromarray(z[ys.min():ys.max()+1,xs.min():xs.max()+1])
for k in sys.argv[3:] or J:
    o=J[k]; im=cv2.imread(f"{sys.argv[1]}/{o['f']}.png"); p=corta(im,o['q'],o.get('h',[]),o.get('m',30),im.shape[1]/o.get('e',960),o.get('s'))
    if p.width>1800: p=p.resize((1800,round(p.height*1800/p.width)),Image.LANCZOS)
    p.save(f'{sys.argv[2]}/{k}.webp',quality=90,method=5); print(k,p.size,flush=True)
