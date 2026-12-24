"""7 · ¿En cuál maleta va la hamburguesa? Tres maletas en 3D y sus radiografías, alineadas al píxel. 30 cps."""
from comun import *; fps(30); DUR=16.6
E3=AB+'/35-escaner/assets/escaner.png'; AW=1230; CX,CY=540,985                 # ancho del cuadro de la maleta grande
@functools.lru_cache(12)
def img(p,w):
    a=cv2.imread(p,-1); a=cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA if a.shape[2]==4 else cv2.COLOR_BGR2RGBA); a=cv2.resize(a,(w,w*5//4),interpolation=cv2.INTER_AREA); return skia.Image.fromarray(a.copy(),colorType=skia.kRGBA_8888_ColorType)
fuera=lambda n,w=AW:img(AX+f'x/maleta{n}.png',w); dentro=lambda n,w=AW:img(E3 if n==3 else AX+f'x/rayos{n}.png',w)
@functools.lru_cache(1)
def fondo():
    y,x=np.mgrid[0:1920,0:1080].astype(np.float32); l=1-.16*(((x-540)/800)**2+((y-900)/1200)**2); a=np.array([233,238,243.])*l[...,None]
    # banda transportadora
    b=y>1590; a[b]=np.array([44,48,56.])*(1.1-.45*((y[b]-1590)/330))[:,None]; a[(y>1582)&(y<=1590)]=(210,215,222); a[(y>1590)&(y<1600)]=(24,26,31); return a.clip(0,255).astype(np.uint8)
# maleta: (n, entra, escanea desde, hasta, resultado, sale)
G=[(1,3.35,4.05,5.35,5.30,6.75),(2,6.75,7.35,8.75,8.70,10.55),(3,10.55,11.15,12.35,12.40,99)]
TE=[('Un balón','274c'),('Un sombrero','274c'),('¡La 3!','1f354')]
def sombra_piso(c,x,w,a): c.drawOval(skia.Rect.MakeXYWH(x-w/2,1572,w,44),pint((10,14,20),.45*a,18))
def cuadro(i):
    t=i/30; f=fondo(); 
    if S!=1: f=cv2.resize(f,(TW,TH),interpolation=cv2.INTER_AREA)
    q,s,c=lienzo(f)
    # rodillos de la banda en movimiento
    mov=sum(700*eio(g[1]-.05,g[1]+.65,t,2) for g in G); 
    for k in range(-1,16): x=(k*90-mov)%1440-90; c.drawLine(x,1600,x-40,1920,pint((255,255,255),.05,0,3))
    INK=(20,24,32)
    if t<3.9: # las tres juntas
        u=eio(3.3,3.85,t,3)
        for n,x in ((1,196),(2,540),(3,884)):
            e=spring(-.25+.10*n,t,2.0,7); w=486*(.6+.4*e); xx=x-900*u if n!=1 else x+(CX-x)*u; w=w if n!=1 else w+(AW-w)*u; y=1235+(CY-1235)*u if n==1 else 1235
            if n==1 and t>=3.85: continue
            sombra_piso(c,xx,220 if n!=1 else 220+390*u,1); pon(c,fuera(n,AW),xx,(1590-w*.4835-w*1.25/2+w*1.25/2) if 0 else 1586-w*(.5975-.0) if n!=1 else (1586-486*.5975)*(1-u)+CY0*u,w)
    for (n,a,b,d,r,z),(tx,e) in zip(G,TE):
        if not a+(.5 if n==1 else 0)<=t<z+.62: continue
        x=CX+(0 if n==1 else 1150*(1-eio(a,a+.62,t,3)))-(1150*eio(z,z+.62,t,3) if z<90 else 0); k=clamp((t-b)/(d-b)); 
        if n==2: k=(.62*eio(0,.5,k,2)+.38*eio(.62,1,k,2))
        yt,yb=CY0-AW*.625+AW*.20,CY0+AW*.625-0; yl=yt+(yb-yt)*k; X0=x-AW/2; sombra_piso(c,x,610,1)
        R_=skia.Rect.MakeXYWH(X0,CY0-AW*.625,AW,AW*1.25)
        if k>0: # radiografía (multiplica sobre el fondo)
            c.save(); c.clipRect(skia.Rect.MakeLTRB(X0,0,X0+AW,yl)); c.drawRect(skia.Rect.MakeLTRB(X0+150,yt-10,X0+AW-150,1590),pint((255,255,255),0)); p=skia.Paint(BlendMode=skia.BlendMode.kMultiply); c.drawImageRect(dentro(n),R_,MIP,p); c.restore()
        if k<1:
            c.save(); c.clipRect(skia.Rect.MakeLTRB(X0,yl if k>0 else 0,X0+AW,1920)); c.drawImageRect(fuera(n),R_,MIP,skia.Paint()); c.restore()
        if 0<k<1:
            c.drawRect(skia.Rect.MakeLTRB(70,yl-150,1010,yl),skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0,yl-150),skia.Point(0,yl)],[skia.Color4f(0,.75,.45,0).toColor(),skia.Color4f(0,.75,.45,.30).toColor()]))); c.drawLine(70,yl,1010,yl,pint((0,190,120),.9,16,20)); c.drawLine(70,yl,1010,yl,pint((230,255,240),1,0,6))
        if n<3 and r<=t: pastilla(c,t,tx,540,300,r,z-.05,78,(255,255,255),INK,e)
        if t<b+.1 and n>1: titular(c,t,[f'¿La {n}?'],330,a+.1,b+.35,120,col=INK,sombra=0)
        if n==1 and t<b+.6: titular(c,t,['¿La 1?'],330,a+.45,b+.45,120,col=INK,sombra=0)
        if n==2 and b+.62<t<r: titular(c,t,['Ese pan se ve raro…'],320,b+.65,r-.1,84,col=INK,sombra=0)
    if t<3.3: titular(c,t,['¿En cuál va','la hamburguesa?'],330,-.35,3.15,112,col=INK,sombra=0); u=clamp((t-.5)/2.7); rr(c,240,520,600,14,7,(200,206,214)); rr(c,240,520,max(14,600*(1-u)),14,7,MAG); texto(c,'Escoge una antes de que se acabe',540,592,'Medium',40,INK,.8*(1-ss(3.0,3.2,t)))
    if t>=G[2][4]:
        t0=G[2][4]; titular(c,t,[('¡La 3!',MAG)],300,t0,None,150,sombra=0); 
        for k in range(16):
            an=k*2.399; v=520+37*(k*7%11); u=t-t0; x=CX+math.cos(an)*v*(1-math.exp(-2.6*u)); y=930+math.sin(an)*v*.8*(1-math.exp(-2.6*u))+190*u*u; emo(c,'1f354',x,y,84,1-ss(1.0,1.5,u),(k*47%360)+90*u) if u<1.5 else None
        k=eo(13.75,14.2,t); rr(c,110,1376,860,200,44,(255,255,255),k,.35,34); titular(c,t,['¿Cuál escogiste?'],1462,13.85,None,72,col=INK,sombra=0); titular(c,t,[('Comenta 1, 2 o 3',MAG)],1538,14.1,None,60,col=MAG,sombra=0)
    return grano(q[...,:3].copy(),i,2.)
CY0=1590-AW*.5985
