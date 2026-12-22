"""Video F · «Solo íbamos a dar una vuelta»: clips de día estabilizados, letra Bebas Neue amarillo pálido y cortes al golpe de la canción.
   Clips: OUT/v_1..4.mp4 (estabilizar.sh). La canción se pone aparte: no va en el repositorio."""
from base import *
OUT=os.environ.get('OUT',AQUI+'/../salida'); BB=AQUI+'/../fuentes/BebasNeue.ttf'; CL=AB+'/25-biblioteca-hd/clips/'; AM=(238,240,178); DUR=12.96; N=int(DUR*FPS)
T1,T2,T3,T4,T5=1.74,3.99,5.49,6.97,9.94   # golpes de la canción desde 1:12,598
ruta=Clip(OUT+'/v_1.mp4',.08); cerca=Clip(OUT+'/v_2.mp4',.22); letrero=Clip(OUT+'/v_3.mp4',.06); terraza=Clip(OUT+'/v_4.mp4',.08); mesa=Clip(CL+'mesa_airbus.mp4',2.12)
LIN=['SOLO ÍBAMOS','A DAR UNA','VUELTA POR','SANTA ELENA']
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
    if t<T1: im=verde(ruta(t),1.16,1.10,1.34,.10,.75)
    elif t<T2: im=verde(cerca(t-T1),1.06,1.10,1.26,.12,.45)
    elif t<T3: im=verde(letrero(t-T2),1.24,1.12,1.15,.05,.75)
    elif t<T4: im=verde(terraza(t-T3),1.20,1.08,1.30,.12,.65)
    elif t<T5: im=color(mesa(t-T4),1.18,1.08,1.0,-.10)
    else: im=color(mesa(min(t,T5+.5)-T4),1.18,1.08,1.0,-.10)
    q,s,c=lienzo(im)
    if t<T2:
        c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Color=skia.Color4f(0,0,0,.10)))
        for k,l in enumerate(LIN): letras(c,l,540,640+k*184,258,.02+k*.27,t)
    elif t<T5:
        y=1230 if t<T3 else 372; [degradado(c,*g) for g in (((880,1220,0,.26),(1220,1920,.26,0)) if t<T3 else ((0,620,.55,0),))]; letras(c,'(Y TERMINAMOS EN AERO BURGER)',540,y,98,T2+.02,t,.012,.22,-.012,(255,255,255),.004,sombra=.5)
    if t>=T5-.12:
        k=ss(T5-.12,T5+.28,t); c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Color=skia.Color4f(.02,.02,.02,.80*k)))
        camarita(c,540,800,74,spring(T5+.05,t,1.7,7),t,ss(T5+.75,T5+1.05,t)*(1-ss(T5+2.0,T5+2.35,t)))
        letras(c,'@AERO.BURGER',540,1020,112,T5+.30,t,.02,.25,.0,(255,255,255),0,sombra=0); letras(c,'COMENTA «VUELTA» Y TE MANDAMOS LA UBICACIÓN',540,1110,54,T5+.75,t,.008,.25,.012,AM,0,sombra=0)
    return grano(q[...,:3],i,3.4)
if __name__=='__main__':
    if sys.argv[1:2]==['hoja']: hoja('f_vuelta','cuadro',[float(x) for x in sys.argv[3:]],sys.argv[2],6)
    else: rinde('f_vuelta','cuadro',N,OUT+'/f_mudo.mp4')
