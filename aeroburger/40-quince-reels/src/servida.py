"""Hamburguesa servida en la mesa del local: madera real en perspectiva, salón real desenfocado y en movimiento detrás."""
from comun import *
HB={'doble':AB+'/35-escaner/assets/hamburguesa.png','ajonjoli':AB+'/34-tres-posts/assets/airbus.png','combo':AX+'combo.webp','torre':R36+'torre.webp','gavilan':R36+'gavilan.webp','papas':R36+'papas.webp','jugo':AX+'x/jugo.png','mano':AB+'/34-tres-posts/assets/mano.png'}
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
    x=np.linspace(0,1,W)[None,:,None]; brillo=exp*(1.03+.05*np.sin(t*1.9+3*x))
    if n is None: return np.clip(q*brillo,0,255).astype(np.uint8)
    c,al=_hb(n,int(W*ancho)); h,w=al.shape[:2]; x0=int(W*cx-w/2); y1=int(H*base); y0=y1-h
    # sombra: contacto oscuro y caída suave
    s=np.zeros((H,W),np.float32); cv2.ellipse(s,(int(W*cx),y1-int(h*.045)),(int(w*.40),int(h*.075)),0,0,360,1.,-1); s1=cv2.GaussianBlur(s,(0,0),W*.012); s2=cv2.GaussianBlur(s,(0,0),W*.05); q=q*(1-np.clip(.80*s1+.55*s2,0,.93))[...,None]
    X0,X1=max(0,x0),min(W,x0+w); Y0=max(0,y0); c=c[Y0-y0:,X0-x0:X1-x0]; al=al[Y0-y0:,X0-x0:X1-x0]; q[Y0:y1,X0:X1]=q[Y0:y1,X0:X1]*(1-al)+c*al
    return np.clip(q*brillo,0,255).astype(np.uint8)
@functools.lru_cache(24)
def pieza(n,an=1000):
    """recorte ya retocado como skia.Image"""
    c,al=_hb(n,an); return skia.Image.fromarray(np.dstack([np.clip(c/np.maximum(al,.004),0,255),al*255]).astype(np.uint8).copy(),colorType=skia.kRGBA_8888_ColorType)
def sombra(c,cx,y,w,a=1.,alto=.11):
    """sombra de contacto y caída suave de algo apoyado en y"""
    if a<=.01: return
    c.drawOval(skia.Rect.MakeXYWH(cx-w*.46,y-w*alto*.62,w*.92,w*alto*1.35),pint((10,2,0),.55*a,w*.055)); c.drawOval(skia.Rect.MakeXYWH(cx-w*.38,y-w*alto*.42,w*.76,w*alto*.72),pint((6,1,0),.72*a,w*.014))
def apoya(c,n,cx,y,w,z=0.,rot=0.,sx=1.,sy=1.,a=1.):
    """plato apoyado en (cx,y); z=altura en el aire; sx, sy = aplastado"""
    im=pieza(n); h=w*im.height()/im.width(); sombra(c,cx,y-h*.03,w*(1-.0004*z),a*max(0,1-z/900)); c.save(); c.translate(cx,y-z); c.rotate(rot); c.scale(sx,sy); c.drawImageRect(im,skia.Rect.MakeXYWH(-w/2,-h,w,h),MIP,skia.Paint(Alphaf=a,AntiAlias=True)); c.restore(); return h
def cae(t,t0,alto=1500,dur=.36,reb=70):
    """caída con rebote -> (altura, sx, sy)"""
    if t<t0-dur: return None
    if t<t0: return alto*(1-((t-t0+dur)/dur)**2),.97,1.04
    k=t-t0; e=.09*math.exp(-8*k)*math.cos(27*k); return reb*abs(math.sin(k*9))*math.exp(-5.5*k),1+e,1-e
def temblor(t,t0,a=16): k=t-t0; return a*math.exp(-6*k)*math.sin(k*50) if k>0 else 0
def precio(c,t,t0,tx,x,y,sz=70,rot=-6,fin=None,col=(24,16,8),fondo=AMA):
    """etiqueta de precio que cuelga y se mece"""
    k=spring(t0,t,2.2,7)*(1-ss(fin,fin+.2,t) if fin else 1)
    if k<=.01: return
    n=ancho(tx,'Black',sz,-.03); w=n+sz*1.55; h=sz*1.62; u=t-t0; c.save(); c.translate(x,y); c.rotate(rot+7*math.exp(-1.6*u)*math.sin(u*8)); c.scale(k,k)
    p=skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w/2,-h/2,w,h),h*.28,h*.28)); q=skia.Path(); q.addCircle(-w/2+sz*.42,0,sz*.13); p=skia.Op(p,q,skia.PathOp.kDifference_PathOp); c.save(); c.translate(0,14); c.drawPath(p,pint((0,0,0),.45,20)); c.restore(); c.drawPath(p,pint(fondo)); texto(c,tx,sz*.30,sz*.35,'Black',sz,col,1,'c',-.03); c.restore()
