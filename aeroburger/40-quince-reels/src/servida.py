"""Hamburguesa servida en la mesa del local: madera real en perspectiva, salón real desenfocado y en movimiento detrás."""
from comun import *
HB={'doble':AB+'/35-escaner/assets/hamburguesa.png','ajonjoli':AB+'/34-tres-posts/assets/airbus.png'}
@functools.lru_cache(4)
def _madera(W,H,ty):
    a=cv2.imread(AX+'mesa_recta.jpg'); h,w=a.shape[:2]; k=min(1,2400/w); a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); h,w=a.shape[:2]
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32([[-.16*W,ty],[1.16*W,ty],[2.1*W,H*1.12],[-1.1*W,H*1.12]])); m=cv2.warpPerspective(a,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)[...,::-1]; m=color(m,1.12,.95,.86,-.06,.03).astype(np.float32)
    y=np.arange(H)[:,None]; u=np.clip((y-ty)/(H-ty),0,1); f=cv2.GaussianBlur(m,(0,0),W/150); b=np.clip(1-u/.16,0,1)[...,None]+np.clip((u-.72)/.28,0,1)[...,None]*.8; b=np.clip(b,0,1); m=m*(1-b)+f*b
    x=np.arange(W)[None,:]; l=.30+.95*np.exp(-(((x-W*.5)/(W*.52))**2+((y-ty-(H-ty)*.26)/((H-ty)*.42))**2)); return m*l[...,None]
@functools.lru_cache(4)
def _hb(n,an):
    im=cv2.imread(HB[n],-1); ys,xs=np.where(im[...,3]>20); im=im[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.float32); a=im[...,3:]/255; p=cv2.resize(np.dstack([im[...,2::-1]*a,a*255]),(an,int(im.shape[0]*an/im.shape[1])),interpolation=cv2.INTER_AREA); al=p[...,3:]/255; c=p[...,:3]
    g=cv2.GaussianBlur(c,(0,0),1.3); c=np.clip(c+(c-g)*.45,0,255*al); h,w=al.shape[:2]; y=np.linspace(0,1,h)[:,None,None]; c=c*np.array([1.05,1.,.93])*(1.06-.16*np.clip((y-.72)/.28,0,1)); return c,al
def servida(t,n='doble',fondo='gente',W=1080,H=1920,ty=.56,base=.70,ancho=.86,cx=.5,vel=.45,exp=1.):
    """t: segundos dentro del plano. ty: borde lejano de la mesa. base: dónde se apoya. Todo en fracción del cuadro."""
    TY=int(H*ty); m=_madera(W,H,TY); b=plano(fondo)(min(.1+t*vel,2.8)); hh=int(b.shape[1]*H/W); b=b[:hh] if hh<=b.shape[0] else b[:,(b.shape[1]-int(b.shape[0]*W/H))//2:][:,:int(b.shape[0]*W/H)]
    k=W/6; b=cv2.resize(b,(int(k),int(k*H/W)),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(b,(0,0),k/62); b=cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)*.92; b=b+np.clip(b-150,0,255)*.9
    q=b; e=max(2,int(W*.006)); r=np.clip((np.arange(H)-TY+e)/(2*e),0,1)[:,None,None]; q=q*(1-r)+m*r
    c,al=_hb(n,int(W*ancho)); h,w=al.shape[:2]; x0=int(W*cx-w/2); y1=int(H*base); y0=y1-h
    # sombra: contacto oscuro y caída suave
    s=np.zeros((H,W),np.float32); cv2.ellipse(s,(int(W*cx),y1-int(h*.045)),(int(w*.40),int(h*.075)),0,0,360,1.,-1); s1=cv2.GaussianBlur(s,(0,0),W*.012); s2=cv2.GaussianBlur(s,(0,0),W*.05); q=q*(1-np.clip(.80*s1+.55*s2,0,.93))[...,None]
    X0,X1=max(0,x0),min(W,x0+w); Y0=max(0,y0); c=c[Y0-y0:,X0-x0:X1-x0]; al=al[Y0-y0:,X0-x0:X1-x0]; q[Y0:y1,X0:X1]=q[Y0:y1,X0:X1]*(1-al)+c*al
    x=np.linspace(0,1,W)[None,:,None]; return np.clip(q*exp*(1.03+.05*np.sin(t*1.9+3*x)),0,255).astype(np.uint8)
