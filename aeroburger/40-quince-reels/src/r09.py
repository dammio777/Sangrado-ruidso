"""9 · El ascensor que sube a 2.590 metros. Puertas en 3D y planos reales detrás. 30 cps."""
from comun import *; fps(30); DUR=17.0
J=json.load(open(AX+'x/ascensor.json')); (HX0,HY0),(HX1,HY1)=J['hueco']; (PX0,PY0),(PX1,PY1)=J['pantalla']; BT=J['botones']; RB=J['r']
# (piso, abre, cierra, plano, desde, velocidad, altura, título, exp)
ST=[(2,3.05,5.15,'letrero_dia',.0,.95,1850,'¿Te bajas aquí?',1.02),(3,6.35,8.35,'barra',.0,.95,2140,'¿O aquí?',1.05),(4,9.5,11.35,'lampara',.0,1.2,2380,'¿Y aquí?',1.12),(5,12.55,99,'mesa',.0,.72,2590,'Aquí sí',1.0)]
AB_=.62; AP=1.0
@functools.lru_cache(4)
def cap(n):
    a=cv2.cvtColor(cv2.imread(AX+f'x/{n}.png',-1),cv2.COLOR_BGRA2RGBA); return a if S==1 else cv2.resize(a,(TW,TH),interpolation=cv2.INTER_AREA)
@functools.lru_cache(1)
def _mesa():
    """mesa llena vista desde arriba: platos reales recortados sobre la madera del local"""
    w,h=int(HX1-HX0),int(HY1-HY0)+10; a=cv2.imread(AX+'mesa_recta.jpg')[...,::-1]; k=min(a.shape[1]/w,a.shape[0]/h); a=a[:int(h*k),:int(w*k)]; a=color(cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA),1.20,.85,.74,-.10,.03); y,x=np.mgrid[0:h,0:w]; l=.9*np.exp(-(((x-w*.45)/620)**2+((y-h*.45)/760)**2))+.34; a=np.clip(a*l[...,None],0,255).astype(np.uint8); q=np.dstack([a,np.full((h,w),255,np.uint8)]).copy(); s=skia.Surface(q,colorType=skia.kRGBA_8888_ColorType); c=s.getCanvas()
    for f,cx,cy,an,rot in (('chuzo_b',216,430,420,-7),('torre',570,372,300,0),('patacones',500,742,412,6),('jugos',148,790,250,0)):
        im=cv2.imread(R37+f+'.webp',-1); im=cv2.resize(im,(an,int(an*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA); p=60; so=np.zeros((im.shape[0]+2*p,im.shape[1]+2*p,4),np.uint8); al=np.zeros(so.shape[:2],np.float32); al[p:-p,p:-p]=im[...,3]; so[...,3]=cv2.GaussianBlur(al,(0,0),17); r=lambda z:skia.Image.fromarray(cv2.cvtColor(z,cv2.COLOR_BGRA2RGBA).copy(),colorType=skia.kRGBA_8888_ColorType); pon(c,r(so),cx+12,cy+22,an+2*p,.85,rot); pon(c,r(im),cx,cy,an,1,rot)
    return q[...,:3].copy()
def mesa(t):
    """la luz de los bombillos se mueve apenas"""
    a=_mesa().astype(np.float32); h,w=a.shape[:2]; x=np.linspace(0,1,w)[None,:,None]; return np.clip(a*(1.06+.07*np.sin(t*1.7+3*x)),0,255).astype(np.uint8)
def abre(t):
    for p,a,b,*_ in ST:
        if a<=t<b+AB_: return eio(a,a+AB_+.15,t,2)*(1-eio(b,b+AB_,t,2)),p
    return 0.,0
def altura(t):
    P=[(0,1480)]; 
    for p,a,b,_,_,_,h,_,_ in ST: P+= [(a-.15,h),(b+AB_,h)]
    if t<1.0: return 1480
    P[0]=(1.0,1480)
    for (a,x),(b,y) in zip(P,P[1:]):
        if a<=t<b: return x+(y-x)*eio(a,b,t,2)
    return P[-1][1]
def piso(t):
    n=1
    for p,a,*_ in ST: n=p if t>=a-1.0 else n
    return n
SEG={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg'}
def digito(c,d,x,y,w,h,col):
    g=w*.19; G={'a':(0,0,w,0),'b':(w,0,w,h/2),'c':(w,h/2,w,h),'d':(0,h,w,h),'e':(0,h/2,0,h),'f':(0,0,0,h/2),'g':(0,h/2,w,h/2)}
    for k,(x0,y0,x1,y1) in G.items():
        on=k in SEG[d]; q=g*.62; dx,dy=(q,0) if y0==y1 else (0,q); p=pint(col,1. if on else .07,0,g); p.setStrokeCap(skia.Paint.kButt_Cap); c.drawLine(x+x0+dx,y+y0+dy,x+x1-dx,y+y1-dy,p)
def pantalla(c,t):
    h=int(round(altura(t))); w=(PX1-PX0); y=PY0+50; al=PY1-PY0-100; dw=58; x=PX0+148; c.save(); m=skia.Matrix(); m.setSkew(-.07,0); 
    for halo in (1,0):
        lay=pint((255,255,255)); 
        if halo: lay.setImageFilter(skia.ImageFilters.Blur(12,12)); lay.setAlphaf(.8)
        c.saveLayer(None,lay); xx=x
        for k,d in enumerate(str(h)): digito(c,d,xx,y,dw,al,(255,120,30)); xx+=dw+32; 
        c.drawCircle(x+dw+17,y+al,7,pint((255,120,30))); texto(c,'m',xx+4,y+al+4,'SemiBold',62,(255,120,30),1,'l'); 
        mv=abre(t)[0]<.02 and 1.0<t<12.5
        p=skia.Path(); cx=PX0+78; u=(t*1.6)%1 if mv else 0; a=1 if not mv else .35+.65*(1-u); cy=y+al/2-(14*u if mv else 0); p.moveTo(cx-30,cy+22); p.lineTo(cx,cy-24); p.lineTo(cx+30,cy+22); p.close(); c.drawPath(p,pint((255,120,30),a if t<12.4 else .15)); c.restore()
    c.restore()
def cuadro(i):
    t=i/30; k,p=abre(t); F=cap('asc_marco'); D=cap('asc_cerrado'); x0,x1,y0,y1=[int(round(v*S)) for v in (HX0,HX1,HY0-6,HY1+4)]; W_=x1-x0; Hh=y1-y0
    # temblor leve al moverse
    mv=1 if (1.0<t<ST[-1][1]-.2 and k<.01) else 0; f=np.empty((TH,TW,3),np.uint8); f[:]=D[...,:3]
    hue=D[y0:y1,x0:x1,:3].copy()
    if k>0:
        for q,a,b,n,d,v,h,ti,ex in ST:
            if q==p: im=color(plano(n)(d+(t-a)*v*.98,W_,Hh),ex,1.06,1.06) if n!='mesa' else cv2.resize(mesa(t),(W_,Hh),interpolation=cv2.INTER_AREA)
        m=int(W_/2*k); z=im.copy(); 
        # sombra interior junto al marco
        g=np.ones((Hh,W_),np.float32); s_=int(46*S); r=np.linspace(.45,1,s_); g[:s_]*=r[:,None]; g[:,:s_]*=r[None]; g[:,-s_:]*=r[::-1][None]; z=(z*g[...,None]).astype(np.uint8)
        mid=W_//2; L=hue[:,m:mid].copy(); Rr=hue[:,mid:W_-m].copy(); so=int(30*S); hue=z
        for w,x in ((L,0),(Rr,mid+m)):
            hue[:,x:x+w.shape[1]]=w
        # sombra de las puertas sobre la escena
        a,b=mid-m,mid+m; r=np.linspace(.35,1,so)
        if b-a>2*so: hue[:,a:a+so]=(hue[:,a:a+so]*r[None,:,None]).astype(np.uint8); hue[:,b-so:b]=(hue[:,b-so:b]*r[::-1][None,:,None]).astype(np.uint8)
    f[y0:y1,x0:x1]=hue; al=(F[...,3:]/255.).astype(np.float32); luz=1.+.0*mv
    if k>0: # el marco se tiñe con la luz de afuera
        tin=im.reshape(-1,3).mean(0)/255; fr=F[...,:3]*(1-.16*k)+F[...,:3]*tin*.55*k
    else: fr=F[...,:3]
    f=(f*(1-al)+fr*al).clip(0,255).astype(np.uint8)
    if mv: j=int(round(1.6*S*math.sin(t*41))); f=np.roll(f,j,0)
    f=(f*(.94+.03*math.sin(t*2)+(-.10 if mv and (t*7)%1<.06 else 0))).clip(0,255).astype(np.uint8)
    q,s,c=lienzo(vineta(f,.30)); pantalla(c,t); n=piso(t)
    for j,(x,y) in enumerate(BT):
        if j+1==n and t>.75: c.drawCircle(x,y,RB*1.12,pint((255,150,40),.9,12,9)); c.drawCircle(x,y,RB*1.02,pint((255,176,70),1,0,6)); c.drawCircle(x,y,RB*.9,pint((255,176,70))); texto(c,str(j+1),x,y+14,'Bold',40,(60,24,0))
    CYT=(HY0+HY1)/2
    if t<2.85: degradado(c,HY0+250,CYT,0,.0); titular(c,t,['Este ascensor','no va a la oficina'],840,-.35,2.7,84,sombra=.85); titular(c,t,[('Sube a 2.590 metros',AMA)],1050,1.45,2.7,62,sombra=.85)
    for _p,a,b,nn,d,v,h,ti,ex in ST[:3]:
        if a-.1<t<b+.5: titular(c,t,[ti],HY1-150,a+.42,b+.12,84,sombra=.9)
        if b+.35<t<b+1.3: titular(c,t,['No… sube más'],1060,b+.4,b+1.12,70,sombra=.9)
    if t>ST[3][1]+.3: titular(c,t,[('Aquí sí',AMA)],HY0+150,12.95,None,124,sombra=.9); cierre(c,t,14.0,'SUBO',y=1500,sz=70)
    return grano(q[...,:3].copy(),i,2.5)
