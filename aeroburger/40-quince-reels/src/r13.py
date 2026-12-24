"""13 · Encuentra los 5 aviones (todos existen de verdad en el local). 30 cps."""
from comun import *; fps(30); DUR=16.6; F=os.environ.get('FOTOS','')
@functools.lru_cache(1)
def pared():
    """foto de la pared a 4000 px; los nombres propios de los diplomas quedan borrosos; se alarga hacia arriba y abajo"""
    a=cv2.imread(F+'/195226.jpg')[...,::-1].copy()
    for x0,y0,x1,y1 in ((1780,1965,2300,2130),(1780,2110,2260,2210),(3660,1780,3960,2170)): a[y0:y1,x0:x1]=cv2.GaussianBlur(a[y0:y1,x0:x1],(0,0),16)
    f=a.astype(np.float32)/255; f=np.clip(f*1.18,0,1); f=f+(f*f*(3-2*f)-f)*.25; a=(f*255).astype(np.uint8); return a
@functools.lru_cache(1)
def larga():
    a=cv2.resize(pared(),(1080,810),interpolation=cv2.INTER_AREA); ab=a[705:808]; b=[a]; 
    for i in range(6): b.append(ab[::-1] if i%2==0 else ab)
    abajo=np.vstack(b); ar=np.repeat(a[:4],480,0)[:460].astype(np.float32); ar=cv2.GaussianBlur(ar,(0,0),12)*np.linspace(.25,1,460)[:,None,None]; q=np.vstack([ar.astype(np.uint8),abajo])
    q=q[:1920] if len(q)>=1920 else np.vstack([q,np.repeat(q[-1:],1920-len(q),0)]); return q
Y0=460; E4=.675   # foto 1600 -> pantalla
def biplano(c,t,t0,a=1.):
    P=[]
    def ala(x0,y0,x1,y1,g): p=skia.Path(); ang=math.degrees(math.atan2(y1-y0,x1-x0)); L=math.hypot(x1-x0,y1-y0); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0,-g,L,g),g,g)); m=skia.Matrix(); m.postRotate(ang); m.postTranslate(x0,y0); p.transform(m); P.append(p)
    ala(25,214,1576,294,30); ala(38,512,1550,545,18)
    for x,y0,y1 in ((468,262,500),(1226,285,522)): p=skia.Path(); p.addRect(skia.Rect.MakeLTRB(x-14,y0,x+14,y1)); P.append(p)
    p=skia.Path(); p.moveTo(690,470); p.cubicTo(640,540,730,590,780,555); p.lineTo(1020,300+60); p.moveTo(1015,325); p.lineTo(1165,325); p.cubicTo(1210,240,1120,190,1075,235); p.lineTo(1005,315); P.append(p)
    p=skia.Path(); p.addCircle(937,385,92); P.append(p); 
    for x,y in ((478,665),(1188,672)): p=skia.Path(); p.addCircle(x,y,72); P.append(p)
    c.save(); c.translate(0,Y0); c.scale(E4,E4)
    for i,p in enumerate(P):
        k=eo(t0+i*.10,t0+i*.10+.5,t,3)
        if k<=0: continue
        m=skia.PathMeasure(p,False); q=skia.Path()
        while True:
            m.getSegment(0,m.getLength()*k,q,True)
            if not m.nextContour(): break
        c.drawPath(q,pint((255,60,150),.8*a,16,20)); c.drawPath(q,pint((255,255,255),a,0,7))
    c.restore()
CO=[2.75,5.0,7.35,11.25,14.0]                                    # cuándo se encuentra cada uno
@functools.lru_cache(1)
def combo():
    a=cv2.imread(AB+'/33-dinamicas/assets/avion.jpg')[...,::-1]; a=cv2.resize(a,(1080,1349),interpolation=cv2.INTER_AREA); f=cv2.GaussianBlur(a[:571][::-1],(0,0),22).astype(np.float32); k=np.linspace(.35,1,571)[:,None,None]; q=np.vstack([(f*k).astype(np.uint8),a]); m=np.clip((np.arange(1920)-571)/60,0,1)[:,None,None]; g=cv2.GaussianBlur(q,(0,0),16); q=np.where((np.arange(1920)[:,None,None]<631),(q*m+g*(1-m)).astype(np.uint8),q); q=color(q,1.04,1.03,1.05); return q if S==1 else cv2.resize(q,(TW,TH),interpolation=cv2.INTER_AREA)
def contador(c,t):
    n=sum(t>=x for x in CO); k=max([math.exp(-7*(t-x))*(t>=x) for x in CO]+[0]); c.save(); c.translate(540,250 if not 3.45<=t<5.95 else 1250); c.scale(1+.22*k,1+.22*k); rr(c,-150,-50,300,100,50,(255,255,255) if k<.25 else VER,.97,.4,26); texto(c,f'{n} de 5',-22,17,'Bold',50,(16,16,18)); emo(c,'2708-fe0f',94,0,52); c.restore()
def reloj(c,t,t0,n=3,y=1430):
    """cuenta 3-2-1 con anillo"""
    if not t0<=t<t0+n: return
    u=t-t0; q=math.ceil(n-u); f=u%1; q=int(q); c.drawCircle(540,y,74,pint((0,0,0),.45)); p=skia.Path(); p.addArc(skia.Rect.MakeLTRB(540-74,y-74,540+74,y+74),-90,360*(1-u/n)); c.drawPath(p,pint((255,255,255),1,0,9)); texto(c,str(q),540,y+29,'Bold',84,a=1.)
def cuadro(i):
    t=i/30
    if t<3.45: im=color(plano('mural_dia')(min(t,3.4)),1.10,1.12,1.10)
    elif t<5.95: im=color(plano('mural_noche')((t-3.45)*1.0),1.18,1.10,1.02)
    elif t<8.6: a=pared(); x=int(20+60*eio(5.95,8.6,t,2)); im=cv2.resize(a[80:2980,x:x+1631],(TW,TH),interpolation=cv2.INTER_AREA)
    elif t<12.35: im=larga() if S==1 else cv2.resize(larga(),(TW,TH),interpolation=cv2.INTER_AREA)
    else: im=combo()
    im=vineta(im,.34); q,s,c=lienzo(im); degradado(c,0,520,.62,0); degradado(c,1120,1920,0,.72)
    if t<3.45: titular(c,t,['Hay 5 aviones',('escondidos aquí',(255,255,255))],420,-.4,3.3,98); titular(c,t,[('Casi nadie ve el 4.º',AMA)],1430,1.55,3.3,70); marca(c,*M1,t,CO[0],AMA,ry=120,rot=0)
    elif t<5.95: titular(c,t,['Hay otro en','el mismo mural'],1400,3.55,5.8,84); marca(c,*M2,t,CO[1],AMA)
    elif t<8.6: titular(c,t,['¿Y el tercero?'],420,6.05,7.3,92); titular(c,t,[('Fácil: el afiche',AMA)],420,7.35,8.45,86); marca(c,*M3,t,CO[2],AMA,ry=425,rot=0,g=10)
    elif t<12.35:
        titular(c,t,['El 4.º está aquí…'],420,8.7,11.1,92); titular(c,t,['¿Lo ves?'],1290,9.0,11.1,72); reloj(c,t,8.95+.6,1.65,1460) if 0 else reloj(c,t,8.2+.0,3.0,1480) if t>=8.6 else None
        biplano(c,t,CO[3]); titular(c,t,[('¡El estante ES un avión!',AMA)],1300,CO[3]+.25,12.3,84)
    else:
        titular(c,t,['El 5.º te lo comes'],420,12.45,14.15,96); 
        for k,(n,x,y) in enumerate((('Airbus 380',300,560),('Boeing 737',780,560),('F 16',240,668),('ATR 45',540,668),('Learjet 45',850,668))): pastilla(c,t,n,x,y,12.85+k*.14,None,40)
        titular(c,t,['¿Cuántos viste sin ayuda?'],392,14.4,None,78); titular(c,t,[('Comenta el número',AMA)],470,14.65,None,60,'SemiBold'); emo(c,'1f447',850,450,56,eo(14.9,15.3,t),0,1+.08*math.sin(t*7))
    contador(c,t); return grano(q[...,:3],i,3.)
M1=(590,1128,250); M2=(560,325,150); M3=(410,1268,325)
