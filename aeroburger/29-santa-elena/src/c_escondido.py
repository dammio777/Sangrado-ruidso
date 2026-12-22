"""Video C · «Escondido en Santa Elena», versión comercial: planos quietos, sin zoom. Lugar -> Airbus -> terraza -> invitación."""
from base import *
from sigue import PL
OUT=os.environ.get('OUT',AQUI+'/../salida'); SG=json.load(open(AQUI+'/../datos/seguimiento.json')); BC=AB+'/25-biblioteca-hd/clips/'; DUR=18.4; N=int(DUR*FPS)
T1,T2,T3,T4,T5=2.22,4.42,6.52,10.66,13.84
lamp=Clip(PL['c1'][0],0); plato=Clip(BC+'mesa_airbus.mp4',2.3); airbus=Clip(BC+'mesa_airbus.mp4',3.9); letrero=Clip(BC+'noche_letrero_recorrido.mp4',0); terraza=Clip(BC+'noche_terraza.mp4',2.95)
_q={}
def quieto(cl,k,u=0.):
    """un solo cuadro sostenido (plano fijo de verdad)"""
    if k not in _q: _q[k]=cl(u).copy()
    return _q[k]
def respira(im,t,am=.10):
    """las luces del lugar titilan apenas: el plano fijo sigue vivo"""
    f=im.astype(np.float32); l=np.clip((f.max(2)-205)/50,0,1); h,w=l.shape; g=cv2.resize(cv2.GaussianBlur(cv2.resize(l,(w//8,h//8),interpolation=cv2.INTER_AREA),(0,0),9*S),(w,h)); k=am*(.55*math.sin(t*2.1)+.3*math.sin(t*5.3+1)+.15*math.sin(t*11.7)); return (f*(1+k*np.clip(g*2.2,0,1)[...,None])+np.array([60,42,20],np.float32)*(g*(k+am))[...,None]).clip(0,255).astype(np.uint8)
def ap(M,x,y): v=np.array(M)@[x,y,1]; return v[0]/v[2],v[1]/v[2]
def etiqueta(c,x,y,dx,dy,tx,k,sal=0.,sz=46):
    """punto + línea fina + pastilla blanca, pegada al objeto"""
    a=k*(1-sal)
    if a<=0: return
    X,Y=x+dx*eo(0,1,k,3),y+dy*eo(0,1,k,3); p=lambda al,w:skia.Paint(Color=skia.Color4f(1,1,1,al*(1-sal)),Style=skia.Paint.kStroke_Style,StrokeWidth=w,AntiAlias=True)
    c.drawCircle(x,y,9,skia.Paint(Color=skia.Color4f(1,1,1,1-sal),AntiAlias=True)); c.drawCircle(x,y,20+6*math.sin(k*6),p(.55,2.6)); c.drawLine(x,y,X,Y,p(.95,3)); b=ss(.45,1,k)*(1-sal)
    if b>0:
        an=ancho(tx,'SemiBold',sz); R=skia.Rect.MakeXYWH(X-an/2-30,Y-sz*.92,an+60,sz*1.72); c.drawRoundRect(R.makeOffset(0,8),sz,sz,skia.Paint(Color=skia.Color4f(0,0,0,.35*b),AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,14))); c.drawRoundRect(R,sz,sz,skia.Paint(Color=skia.Color4f(1,1,1,b),AntiAlias=True)); texto(c,tx,X,Y+sz*.30,'SemiBold',sz,(18,18,20),b)
def suave(ps,cerrado=True):
    p=skia.Path(); n=len(ps); g=lambda i:np.array(ps[i%n] if cerrado else ps[min(max(i,0),n-1)],float); p.moveTo(*ps[0])
    for i in range(n if cerrado else n-1): a,b,c_,d=g(i-1),g(i),g(i+1),g(i+2); p.cubicTo(*(b+(c_-b)*0+(c_-a)/7),*(c_-(d-b)/7),*c_)
    return p
AVI=[(6.95,.75,suave([(32,258),(120,234),(600,256),(1300,310),(1955,342),(1966,368),(1940,392),(1780,410),(1300,346),(600,322),(120,300)])),(7.35,.75,suave([(50,634),(110,618),(600,640),(1300,662),(1900,672),(1938,684),(1885,697),(1300,690),(600,672),(100,660)])),
     (7.75,.3,suave([(585,326),(585,480),(588,636)],0)),(7.85,.3,suave([(1545,378),(1534,520),(1524,650)],0)),(7.6,.75,suave([(1268,408),(1330,315),(1395,272),(1455,290),(1477,345),(1445,398),(1360,432),(1284,458),(1262,545),(1172,592),(1098,568),(1035,620),(975,680),(925,706),(872,682),(844,612),(890,566),(1000,545),(1066,520),(1062,470),(1090,400),(1172,370)])),
     (8.15,.45,suave([(532,832),(560,745),(630,738),(670,830),(640,920),(565,925)])),(8.3,.45,suave([(1400,840),(1430,760),(1520,756),(1565,838),(1535,920),(1440,922)])),(8.2,.2,suave([(588,672),(596,740)],0)),(8.3,.2,suave([(1440,692),(1468,758)],0))]
_p=None
def pared():
    global _p
    if _p is None:
        a=cv2.imread(AB+'/19-nuevos/assets/pared.jpg')[...,::-1].copy()
        for x0,y0,x1,y1 in ((880,975,1160,1052),(1835,865,1992,1085),(880,1055,1160,1105)): a[y0:y1,x0:x1]=cv2.GaussianBlur(a[y0:y1,x0:x1],(0,0),7) # nombres propios: fuera de foco
        b=cv2.copyMakeBorder(a,1400,1400,60,60,cv2.BORDER_REFLECT); f=cv2.resize(cv2.GaussianBlur(cv2.resize(b,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),6),(b.shape[1],b.shape[0])); y=np.arange(b.shape[0]); m=np.clip(np.maximum(1400-y,y-2900)/160,0,1)[:,None,None]; o=np.clip(np.maximum(1400-y,y-2900)/1500,0,1)[:,None,None]; _p=((b*(1-m)+f*m)*(1-.62*o)).astype(np.uint8)
    return _p
def muro():
    """pared completa, cámara fija"""
    e=.545; cx,cy=1000,640; w,h=int(W*S),int(H*S); s=e*S
    if 'muro' not in _q: _q['muro']=cv2.warpAffine(pared(),np.float32([[s,0,w/2-(cx+60)*s],[0,s,h*.47-(cy+1400)*s]]),(w,h),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
    return _q['muro'],lambda x,y:((x-cx)*e+W/2,(y-cy)*e+H*.47),e
def trazo(c,f,e,t,t0,v):
    k=skia.Paint(Style=skia.Paint.kStroke_Style,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join,AntiAlias=True,Color=0xFFFFFFFF); X,Y=f(0,0); c.save(); c.translate(X,Y); c.scale(e,e)
    for a,d,p in AVI:
        a=t0+(a-6.95)*v; r=eo(a,a+d*v,t,2.2)
        if r<=0: continue
        L=skia.PathMeasure(p,False).getLength(); ef=skia.PathEffect.MakeCompose(skia.DiscretePathEffect.Make(26,2.0,3),skia.DashPathEffect.Make([L*r,L*2],0)) if r<1 else skia.DiscretePathEffect.Make(26,2.0,3)
        g=skia.Paint(k); g.setStrokeWidth(22); g.setAlphaf(.34); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,12)); g.setPathEffect(ef); c.drawPath(p,g); k.setStrokeWidth(5.4/e); k.setPathEffect(ef); c.drawPath(p,k)
    c.restore()
# ingredientes: punto en la hamburguesa (cuadro final del plano, sostenido), etiqueta, desde cuándo
ING=[('Doble carne',(585,1072),(690,1318),7.90),('Doble cheddar',(446,1000),(262,752),8.72),('Tocineta',(832,1026),(868,752),9.62)]
def cuadro(i):
    t=i/FPS
    if t<T1: im,f,e=muro(); im=color(im,1.05,1.10,1.02,-.03)
    elif t<T2: im=color(plato(t-T1),1.16,1.08,.97,-.10)
    elif t<T3: im=color(letrero(t-T2) if t-T2<1.8 else quieto(letrero,'let',1.8),1.15,1.08,1.0,0)
    elif t<T4: im=color(airbus(t-T3) if t-T3<1.7 else quieto(airbus,'air',1.7),1.18,1.08,.98,-.10)
    elif t<T5: im=color(respira(quieto(terraza,'ter'),t),1.38,1.06,1.05,.10)
    else: im=color(respira(lamp(t-T5) if t-T5<1.7 else quieto(lamp,'lam',1.7),t,.13),1.30,1.06,1.02,-.05)
    q,s,c=lienzo(im); degradado(c,1100,1920,0,.62 if t<T5 else .74); degradado(c,0,560,.40,0)
    if t<T1:
        trazo(c,f,e,t,.10,.82); palabras(c,'Escondido en',540,262,-.45,t,'Medium',58,.05,sombra=.5); palabras(c,'Santa Elena',540,384,-.40,t,'Bold',136,.06,tr=-.04,sombra=.45)
    if T3<=t<T4:
        M=np.array(SG['c3'][min(int(round((t-T3)*FPS)),51)])@np.linalg.inv(np.array(SG['c3'][51])); palabras(c,'Airbus',540,360,T3+.45,t,'Bold',176,.05,tr=-.045,sombra=.4)
        for tx,p,d,a in ING: x,y=ap(M,*p); etiqueta(c,x,y,d[0]-p[0],d[1]-p[1],tx,eo(a,a+.45,t,3),0.,50)
    if T4<=t<T5:
        palabras(c,'Terraza al aire libre',540,330,T4+.12,t,'Bold',98,.09,tr=-.035,sombra=.45); k=spring(12.62,t,1.8,7) if t>12.62 else 0
        if k>0: palabras(c,'Petfriendly',500,444,12.55,t,'SemiBold',72,.05,tr=-.03,sombra=.45); c.save(); c.translate(500+ancho('Petfriendly','SemiBold',72,-.03)/2+62,420); c.scale(k,k); pon(c,imagen(EMO+'1f436.png'),0,0,84); c.restore()
    if t>=15.42:
        palabras(c,'Comenta',540,1330,15.46,t,'Medium',56,.05,sombra=.55); palabras(c,'«piloto»',540,1462,15.72,t,'SemiBold',150,.05,sombra=.45,tr=-.035); palabras(c,'y te mandamos la ubicación',540,1540,16.45,t,'Medium',46,.09,sombra=.55)
    else: dialogo(c,t,'c',1500)
    return grano(q[...,:3],i,3.6)
if __name__=='__main__':
    if sys.argv[1:2]==['hoja']: hoja('c_escondido','cuadro',[float(x) for x in sys.argv[3:]],sys.argv[2],6)
    else: rinde('c_escondido','cuadro',N,OUT+'/c_mudo.mp4')
