"""Video C · «Escondido en Santa Elena». Detalles reales del local con etiquetas pegadas a los objetos y el avión escondido en la repisa."""
from base import *
from sigue import PL
OUT=os.environ.get('OUT',AQUI+'/../salida'); SG=json.load(open(AQUI+'/../datos/seguimiento.json')); BC=AB+'/25-biblioteca-hd/clips/'; DUR=17.9; N=int(DUR*FPS)
DIAL=[('',0.0,2.83,['Parce… ¿ese es','un overol de piloto?']),('',2.83,4.82,['Y el casco, ahí al lado.']),('',4.82,6.0,['¿Y esa luna?']),('',6.0,9.76,['Espera que veas la pared:','una hélice, instrumentos de vuelo…']),('',9.76,12.28,['¿Y esto sí es una','hamburguesería?']),('',12.28,14.88,['En plena montaña,','en Santa Elena.'])]
try: DIAL=[tuple(x) for x in json.load(open(AQUI+'/../datos/c_dialogo.json'))]
except FileNotFoundError: pass
lamp=Clip(PL['c1'][0],0); luna=Clip(BC+'luna.mp4',0); mural=Clip(PL['c5'][0],PL['c5'][1]); mesa=Clip(BC+'mesa_airbus.mp4',.75); sale=Clip(BC+'llegada_letrero.mp4',3.95); sala=Clip(BC+'noche_letrero_recorrido.mp4',9.0)
T1,T2,T3,T4,T5,T6=4.82,6.0,9.76,11.1,13.5,14.88
def ap(M,x,y): v=np.array(M)@[x,y,1]; return v[0]/v[2],v[1]/v[2]
def dialogo(c,t):
    for q,a,b,ls in DIAL:
        if a-.02<=t<b:
            y=1500-33*(len(ls)-1); n=0; tot=sum(len(l.split()) for l in ls); pp=(b-a-.45)/tot*.85
            for k,l in enumerate(ls): palabras(c,l,540,y+k*72,a+.03+n*pp,t,'SemiBold',58,pp,.4,sombra=.6,fin=b-.24,halo=22); n+=len(l.split())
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
def muro(t):
    u=t-T2; z=eio(.35,1.45,u,3); e=1.42*(1-z)+.545*z+.012*max(0,u-1.4); cx=(820+90*u)*(1-z)+1000*z; cy=(560)*(1-z)+(690-60)*z; w,h=int(W*S),int(H*S); s=e*S; M=np.float32([[s,0,w/2-(cx+60)*s],[0,s,h*.47-(cy+1400)*s]]); im=cv2.warpAffine(pared(),M,(w,h),flags=cv2.INTER_AREA if s<.8 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); return im,lambda x,y:((x-cx)*e+W/2,(y-cy)*e+H*.47),e
def cuadro(i):
    t=i/FPS; f=None
    if t<T1: im=color(lamp(t),1.18,1.08,1.05,-.04)
    elif t<T2: im=color(luna(t-T1),1.02,1.12,.95,.05)
    elif t<T3: im,f,e=muro(t); im=color(im,.98,1.10,1.02,-.03)
    elif t<T4: im=color(mural(t-T3),1.08,1.10,1.02,.05)
    elif t<T5: im=color(mesa(t-T4),1.0,1.10,.97,-.08)
    elif t<T6: im=color(sale(t-T5),1.28,1.12,1.12,.42,som=(0,.015,.03))
    else: im=color(sala(t-T6),1.12,1.10,.98,-.05)
    q,s,c=lienzo(im); degradado(c,1100,1920,0,.66); degradado(c,0,560,.42 if t<T1 or t>=T2 else .15,0)
    if t<T1:
        M=SG['c1'][min(i,len(SG['c1'])-1)]; x,y=ap(M,905,470); etiqueta(c,x,y,-10,-0+330,'Overol de piloto',eo(.45,1.0,t,3),ss(2.3,2.6,t)) if x>-50 else 0
        # el casco se ve entre 2.0 y 3.5 s: posición en el cuadro de 3.0 s = (390,960)
        A=np.array(SG['c1'][min(i,len(SG['c1'])-1)])@np.linalg.inv(np.array(SG['c1'][90])); x,y=ap(A,390,930); etiqueta(c,x,y,40,-250,'Casco',eo(2.55,2.95,t,3),ss(3.45,3.7,t)) if -60<x<1140 else 0
        palabras(c,'Escondido en',540,235,-.35,t,'Medium',56,.05,sombra=.5,fin=2.5); palabras(c,'Santa Elena',540,352,-.25,t,'Bold',132,.06,tr=-.04,sombra=.45,fin=2.55)
    if T2<=t<T3:
        k=skia.Paint(Style=skia.Paint.kStroke_Style,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join,AntiAlias=True,Color=0xFFFFFFFF); X,Y=f(0,0); c.save(); c.translate(X,Y); c.scale(e,e); bo=int(t*8)
        for a,d,p in AVI:
            r=eo(a,a+d,t,2.2)
            if r<=0: continue
            L=skia.PathMeasure(p,False).getLength(); ef=skia.PathEffect.MakeCompose(skia.DiscretePathEffect.Make(26,2.2,bo),skia.DashPathEffect.Make([L*r,L*2],0)) if r<1 else skia.DiscretePathEffect.Make(26,2.2,bo)
            g=skia.Paint(k); g.setStrokeWidth(22/e*.55); g.setAlphaf(.34); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,12)); g.setPathEffect(ef); c.drawPath(p,g); k.setStrokeWidth(5.4/e); k.setPathEffect(ef); c.drawPath(p,k)
        c.restore(); palabras(c,'¿Ya viste el avión?',540,330,8.3,t,'Bold',88,.08,tr=-.035,sombra=.5)
        x,y=f(1172,480); etiqueta(c,x,y,60,-300,'Hélice',eo(6.55,6.9,t,3),ss(7.2,7.45,t))
    if T3<=t<T4:
        # coordenadas tomadas en el cuadro 19 del plano (nítido)
        M=np.array(SG['c5'][min(int(round((t-T3)*FPS)),len(SG['c5'])-1)])@np.linalg.inv(np.array(SG['c5'][19])); pt=[]
        for k in range(7): u=(k/6)**1.6; pt+=[(k,330-318*u,1225+655*u),(k,382-4*u,1225+470*u)]
        for k,x,y in pt:
            x,y=ap(M,x,y); o=clamp(((t-T3-.2)*11-k)/1.2)*(.75+.25*math.sin(t*22+k)); r=3+k*1.1; c.drawCircle(x,y,r*3.4,skia.Paint(Color=skia.Color4f(1,.80,.42,.75*o),AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,r*2))); c.drawCircle(x,y,r,skia.Paint(Color=skia.Color4f(1,.97,.86,o),AntiAlias=True))
        for x,y in ((292,1000),(484,1042),(384,1066)):
            x,y=ap(M,x,y); o=ss(T3+.3,T3+.55,t); c.drawCircle(x,y,30,skia.Paint(Color=skia.Color4f(1,1,1,.7*o),AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,17))); c.drawCircle(x,y,6,skia.Paint(Color=skia.Color4f(1,1,1,o),AntiAlias=True))
    if t>=T6-.05: palabras(c,'Comenta',540,1370,T6+.1,t,'Medium',54,.05,sombra=.55); palabras(c,'«piloto»',540,1492,T6+.22,t,'SemiBold',138,.05,sombra=.45,tr=-.035); palabras(c,'y te mandamos la ubicación',540,1562,T6+.7,t,'Medium',42,.06,sombra=.55)
    else: dialogo(c,t)
    return grano(q[...,:3],i,4.)
if __name__=='__main__':
    if sys.argv[1:2]==['hoja']: hoja('c_escondido','cuadro',[float(x) for x in sys.argv[3:]],sys.argv[2],6)
    else: rinde('c_escondido','cuadro',N,OUT+'/c_mudo.mp4')
