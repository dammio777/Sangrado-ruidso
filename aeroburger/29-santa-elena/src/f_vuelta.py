"""Video F · «Solo íbamos a dar una vuelta»: clips de día estabilizados, letra Bebas Neue amarillo pálido y cortes al golpe de la canción.
   Clips: OUT/v_1..4.mp4 (estabilizar.sh). La canción se pone aparte: no va en el repositorio."""
from base import *
OUT=os.environ.get('OUT',AQUI+'/../salida'); BB=AQUI+'/../fuentes/BebasNeue.ttf'; CL=AB+'/25-biblioteca-hd/clips/'; AM=(238,240,178); DUR=12.96; N=int(DUR*FPS)
T1,T2,T3,T4,T5,T6,T7=.995,3.24,4.74,5.49,6.23,6.97,9.94; TF=2.49   # golpes de la canción desde 1:12,598; TF: cambia la frase
ruta=Clip(OUT+'/v_1.mp4',.05); letrero=Clip(OUT+'/v_2.mp4',.36); mural=Clip(OUT+'/v_3.mp4',.0); carrete=Clip(CL+'dia_mesa_carrete.mp4',1.55); ventana=Clip(CL+'dia_ventana_salon.mp4',2.06); neon=Clip(CL+'salon_neon.mp4',2.26); mesa=Clip(CL+'mesa_airbus.mp4',2.12)
LIN=['SOLO ÍBAMOS','A DAR UNA VUELTA','POR SANTA ELENA']
def letras(c,t,x,y,sz,t0,ahora,paso=.022,dur=.34,tr=-.035,col=AM,grueso=.012,al='c',sombra=.30,a=1.,fin=None):
    """letra por letra, de izquierda a derecha, como el video de referencia; trazo leve para dar peso"""
    f,ids,pos,an=forma(t,BB,sz,tr); x0=x-(an/2 if al=='c' else an if al=='r' else 0); ex=1-ss(fin,fin+.22,ahora) if fin else 1
    for i,(g,p) in enumerate(zip(ids,pos)):
        k=eo(t0+i*paso,t0+i*paso+dur,ahora,2.4)*ex*a
        if k<=.004: continue
        b=skia.TextBlobBuilder(); b.allocRunPos(f,[g],[skia.Point(*p)]); bl=b.make()
        if sombra: c.drawTextBlob(bl,x0,y+4,skia.Paint(Color=skia.Color4f(0,0,0,sombra*k),AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,16)))
        q=skia.Paint(Color=skia.Color4f(col[0]/255,col[1]/255,col[2]/255,k),AntiAlias=True)
        if grueso: q.setStyle(skia.Paint.kStrokeAndFill_Style); q.setStrokeWidth(grueso*sz); q.setStrokeJoin(skia.Paint.kMiter_Join)
        c.drawTextBlob(bl,x0,y,q)
def camarita(c,x,y,r,k,t,g=0.):
    """ícono de Instagram en línea; g mezcla del blanco al degradado"""
    if k<=0: return
    c.save(); c.translate(x,y); c.scale(k,k); L=lambda cols:skia.GradientShader.MakeLinear([skia.Point(-r,r),skia.Point(r,-r)],cols); w=r*.2
    for sh,al in ((None,1.),(L([0xFFFEDA75,0xFFFA7E1E,0xFFD62976,0xFF962FBF,0xFF4F5BD5]),g)):
        if al<=0: continue
        p=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,Color=0xFFFFFFFF)
        if sh: p.setShader(sh)
        p.setAlphaf(al); c.drawRoundRect(skia.Rect.MakeLTRB(-r,-r,r,r),r*.56,r*.56,p); c.drawCircle(0,0,r*.47,p); p.setStyle(skia.Paint.kFill_Style); c.drawCircle(r*.56,-r*.56,r*.13,p)
    c.restore()
def verde(im,e,co=1.10,sa=1.22,ca=.10,cielo=0.):
    """color de día: verdes vivos, tono cálido y cielo con cuerpo"""
    f=color(im,e,co,sa,ca)
    if cielo:
        g=f.astype(np.float32); l=g.mean(2)/255; s=(g.max(2)-g.min(2))/255; m=np.clip((l-.50)/.3,0,1)*np.clip(1-s*3.2,0,1); m=cv2.GaussianBlur(m,(0,0),3*S)[...,None]*cielo; f=(g*(1-m*np.array([.34,.22,.10],np.float32))).clip(0,255).astype(np.uint8)
    return f
def cuadro(i):
    t=i/FPS
    if t<T1: im=verde(ruta(t),1.20,1.10,1.36,.10,.75)
    elif t<T2: im=verde(letrero(t-T1),1.30,1.12,1.15,.05,.60)
    elif t<T3: im=verde(mural(t-T2),1.16,1.08,1.28,.10,.45)
    elif t<T4: im=verde(carrete(t-T3),1.16,1.08,1.18,.08)
    elif t<T5: im=verde(ventana(t-T4),1.30,1.06,1.18,.08)
    elif t<T6: im=color(neon(t-T5),1.12,1.08,.94,0.)
    else: im=color(mesa(min(t,T7+.5)-T6),1.24,1.08,.84,-.17)
    q,s,c=lienzo(im); degradado(c,1080,1300,0,.42); degradado(c,1300,1920,.42,.30)   # la letra va siempre abajo: nunca tapa el letrero
    if t<TF:
        for k,l in enumerate(LIN): letras(c,l,540,1330+k*146,168,-.10+k*.22,t,.014,.24)
    elif t<T7: letras(c,'(Y TERMINAMOS',540,1360,150,TF,t,.012,.22,-.02,(255,255,255),.008,sombra=.5); letras(c,'EN AERO BURGER)',540,1494,150,TF+.14,t,.012,.22,-.02,(255,255,255),.008,sombra=.5)
    if t>=T7-.12:
        k=ss(T7-.12,T7+.28,t); c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Color=skia.Color4f(.02,.02,.02,.80*k)))
        camarita(c,540,800,74,spring(T7+.05,t,1.7,7),t,ss(T7+.75,T7+1.05,t)*(1-ss(T7+2.0,T7+2.35,t)))
        letras(c,'@AERO.BURGER',540,1020,112,T7+.30,t,.02,.25,.0,(255,255,255),0,sombra=0); letras(c,'COMENTA «VUELTA» Y TE MANDAMOS LA UBICACIÓN',540,1110,54,T7+.75,t,.008,.25,.012,AM,0,sombra=0)
    return grano(q[...,:3],i,3.4)
if __name__=='__main__':
    if sys.argv[1:2]==['hoja']: hoja('f_vuelta','cuadro',[float(x) for x in sys.argv[3:]],sys.argv[2],6)
    else: rinde('f_vuelta','cuadro',N,OUT+'/f_mudo.mp4')
