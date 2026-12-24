"""12 · 12 campanadas, 12 papas: un deseo para 2027 por cada papa. 30 cps. Publicar a más tardar el 30 de diciembre."""
from comun import *; fps(30); DUR=16.8
T0,PA=2.45,.94; TB=[T0+PA*k for k in range(12)]; CX,CY,RA,LP=540,1010,388,232
DE=[('Más sábados','2708-fe0f'),('Menos trancón','1f697'),('Mucha salud','1f4aa'),('Plata, harta plata','1f4b8'),('Dormir más','1f6cc'),('Un viaje bien lejos','1f6eb'),('Reírme hasta llorar','1f602'),('Gente bonita','2764-fe0f'),('Cero afán','1f33f'),('Que mi ex NO vuelva','1f64f'),('Contestar los mensajes','1f4ac'),('Volver a Santa Elena','1f3d4-fe0f')]
def _rgba(a): return skia.Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA).copy(),colorType=skia.kRGBA_8888_ColorType)
@functools.lru_cache(1)
def cosas():
    a=cv2.imread(R37+'papa.webp',-1); h,w=a.shape[:2]; d=int(math.hypot(h,w))+20; M=cv2.getRotationMatrix2D((w/2,h/2),17.2,1); M[:,2]+=((d-w)/2,(d-h)/2); a=cv2.warpAffine(a,M,(d,d),flags=cv2.INTER_CUBIC); ys,xs=np.where(a[...,3]>40); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; e=2*LP/a.shape[0]; a=cv2.resize(a,None,fx=e,fy=e,interpolation=cv2.INTER_AREA)
    b=cv2.imread(R37+'torre.webp',-1); b=cv2.resize(b,None,fx=.68,fy=.68,interpolation=cv2.INTER_AREA)
    def som(q,r): p=int(r*3); z=np.zeros((q.shape[0]+2*p,q.shape[1]+2*p,4),np.uint8); al=np.zeros(z.shape[:2],np.float32); al[p:-p,p:-p]=q[...,3]; z[...,3]=cv2.GaussianBlur(al,(0,0),r); return z,(q.shape[1]+2*p)/q.shape[1]
    s1,k1=som(a,14); s2,k2=som(b,30); return _rgba(a),_rgba(s1),k1,_rgba(b),_rgba(s2),k2,a.shape[1]/a.shape[0]
@functools.lru_cache(1)
def mesa():
    a=cv2.imread(AX+'mesa_recta.jpg')[...,::-1]; h,w=a.shape[:2]; k=min(w/1080,h/1920); cw,ch=int(1080*k),int(1920*k); a=a[(h-ch)//2:(h-ch)//2+ch,(w-cw)//2:(w-cw)//2+cw]; a=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_AREA if k>1 else cv2.INTER_LANCZOS4); a=color(a,1.22,.82,.70,-.10,.03); y,x=np.mgrid[0:1920,0:1080].astype(np.float32); l=.86*np.exp(-(((x-440)/900)**2+((y-900)/1000)**2))+.36; return np.clip(a*l[...,None],0,255).astype(np.uint8)
def papa(c,k,t,al=1.):
    im,so,ks,_,_,_,asp=cosas(); th=30*(k+1) if k<11 else 0; tb=TB[k]; u=clamp((t-tb)/.62); ent=spring(.12+.045*k,t,2.0,7.5)
    if ent<=.02: return
    r=RA; esc=1.; alt=0
    if 0<t-tb: # salta y cae en la torre
        v=eio(0,1,u,2); r=RA*(1-v)+40*v; alt=math.sin(math.pi*min(1,u*1.05)); esc=1+.55*alt-.35*ei(.7,1,u,2); al*=1-ss(.80,1,u)
    if t>13.75: e2=spring(13.75+.035*k,t,2.0,7.5); r,alt,esc,al,ent=RA,0,1.,1.,e2
    if al<=.01: return
    a=math.radians(th-90); x=CX+r*math.cos(a); y=CY+r*math.sin(a); w=LP*asp*esc*ent; pon(c,so,x+10+60*alt,y+16+90*alt,w*ks*(1+.2*alt),al*(.75-.4*alt),th); pon(c,im,x,y,w,al,th+360*0)
def cuadro(i):
    t=i/30; im=mesa(); 
    if S!=1: im=cv2.resize(im,(TW,TH),interpolation=cv2.INTER_AREA)
    q,s,c=lienzo(im); degradado(c,0,560,.72,0); degradado(c,1500,1920,0,.6); _,_,_,to,ts,kt,_=cosas(); n=sum(t>=x for x in TB); g=max([math.exp(-6.5*(t-x-.55))*(t>=x+.55) for x in TB]+[0])
    d=476*(1+.035*g)*(.9+.1*spring(0,t+.2,2,7)); pon(c,ts,CX+14,CY+34,d*kt,.85); pon(c,to,CX,CY,d)
    # aro que se va cerrando
    p=skia.Path(); p.addArc(skia.Rect.MakeLTRB(CX-258,CY-258,CX+258,CY+258),-90,360*clamp((t-T0)/(PA*12)));
    if t<13.7: c.drawPath(p,pint(AMA,.95,0,9)); c.drawPath(p,pint(AMA,.35,14,16))
    for k in list(range(n,12))+list(range(n)): papa(c,k,t)
    if t<T0+.05: titular(c,t,['¿Sin uvas?',('Con 12 papas también',AMA)],322,-.35,T0-.2,90); 
    for k,(tx,e) in enumerate(DE):
        a,b=TB[k],(TB[k+1] if k<11 else 13.7)
        if a<=t<b+.02:
            z=100
            while ancho(tx,'Bold',z)>900: z-=2
            texto(c,f'Deseo {k+1} de 12',540,226,'SemiBold',42,(255,255,255),.85,sombra=.5); titular(c,t,[tx],332,a-.10,b-.16 if k<11 else 13.45,z,paso=.03); emo(c,e,540,440,120,eo(a+.05,a+.3,t)*(1-ss(b-.14,b,t)),0,spring(a+.05,t,2.6,8))
    if t>13.7: titular(c,t,['¿Qué pides tú','para el 2027?'],296,13.75,None,104); titular(c,t,[('Comenta tu deseo',AMA)],1610 if 0 else 1545,14.4,None,72); emo(c,'1f942',875,1522,70,eo(14.8,15.2,t),8*math.sin(t*6),1)
    return grano(q[...,:3].copy(),i,2.5)
