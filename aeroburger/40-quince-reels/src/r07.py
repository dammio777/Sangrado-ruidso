"""7 · ¿Qué comes con $35.000? Tres platos de la carta pasan como tarjetas: cuánto valen y cuánto te sobra. 30 cps."""
from servida import *; from t3d import tarjeta,INK; fps(30); DUR=16.2
P=[('Torre de Control','papas personales',27000,'torre',.88),('Sánduche de pollo','grande',28000,None,0),('CTA en combo','con papas y gaseosa',35000,'cta',0)]
TOPE=35000; P41=AB+'/41-historias-diarias/assets/p/'
T=[2.4,5.58,8.61,11.05]; CW,CH,FH=880,1060,800; CY=1010; COL=[(46,204,113),(255,122,26),(214,20,92)]
def mil(n): return '$'+f'{int(n):,}'.replace(',','.')
@functools.lru_cache(1)
def sand():
    a=cv2.imread(AB+'/06-nuevo/assets/n_sanduche.jpg')[...,::-1][20:20+982]; a=color(a,1.10,1.02,1.06); return skia.Image.fromarray(cv2.cvtColor(cv2.resize(a,(CW,FH),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2RGBA).copy(),colorType=skia.kRGBA_8888_ColorType)
@functools.lru_cache(3)
def fotoc(k):
    if P[k][3] is None: return sand()
    if P[k][3]=='cta': a=cv2.imread(P41+'f_cta.webp')[...,::-1][70:70+1364]; a=color(cv2.resize(a,(CW,FH),interpolation=cv2.INTER_AREA),1.06,1.02,1.04); return skia.Image.fromarray(cv2.cvtColor(a,cv2.COLOR_RGB2RGBA).copy(),colorType=skia.kRGBA_8888_ColorType)
    a=servida(1.2+k,P[k][3],'gente',CW,FH,ty=.60,base=.93,ancho=P[k][4]); a=color(a,1.12,1.0,1.03); return skia.Image.fromarray(cv2.cvtColor(a,cv2.COLOR_RGB2RGBA).copy(),colorType=skia.kRGBA_8888_ColorType)
def carta(c,k,t=0,cx=540,cy=CY,w=CW,rot=0,num=None,sello=0,som=.5,ap=1.):
    """tarjeta con foto, nombre, precio y lo que sobra"""
    n,s,p,_,_=P[k]; e=w/CW; c.save(); c.translate(cx,cy); c.rotate(rot); c.scale(e,e); x,y=-CW/2,-CH/2; r=skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,CW,CH),52,52); c.save(); c.translate(0,22); c.drawRRect(r,pint((0,0,0),som,40)); c.restore(); c.drawRRect(r,pint((255,252,246)))
    c.save(); c.clipRRect(r,True); c.drawImageRect(fotoc(k),skia.Rect.MakeXYWH(x,y,CW,FH),MIP); c.drawRect(skia.Rect.MakeXYWH(x,y+FH-4,CW,8),pint((255,252,246))); c.restore()
    texto(c,n,x+44,y+FH+96,'Bold',68,(24,18,20),1,'l',-.03); texto(c,s,x+44,y+FH+152,'Medium',44,(110,100,104),1,'l'); 
    if ap>0:
        q=eo(0,.55,ap*1.0); v=p*q; texto(c,mil(round(v/500)*500 if q<1 else p),x+44,y+FH+226,'Black',70,MAG,1,'l',-.03)
        so=TOPE-p; tx=f'Te sobran {mil(so)}' if so else 'Justo '+mil(TOPE)[1:]; z=spring(.55,ap,2.2,8)
        if z>.02: an=ancho(tx,'Bold',42); c.save(); c.translate(CW/2-44-an/2-28,y+FH+203); c.scale(z,z); rr(c,-an/2-30,-38,an+60,76,38,COL[k]); texto(c,tx,0,15,'Bold',42,(255,255,255)); c.restore()
    if num: rr(c,x+34,y+34,150,150,75,AMA,1,.35,18); texto(c,str(num),x+109,y+145,'Black',104,(24,16,8))
    if sello>.01: c.save(); c.translate(-CW/2+250,y+150); c.rotate(-14); c.scale(1.5-.5*sello,1.5-.5*sello); rr(c,-190,-70,380,140,24,(255,255,255),.92*sello); rr(c,-190,-70,380,140,24,VER,sello,0,0,10); texto(c,'¡SÍ!',0,36,'Black',104,VER,sello); c.restore()
    c.restore()
def cuadro(i):
    t=i/30; im=servida(t*.8,None,'gente',TW,TH,ty=.80,vel=.35); im=(im*.62).astype(np.uint8); q,s,c=lienzo(im); degradado(c,0,460,.55,0)
    if t<T[3]-.1:
        k=0 if t<T[1]-.35 else 1 if t<T[2]-.35 else 2
        for j in (k+1,k):                                   # la de atrás y la de adelante
            if j>2: continue
            fin=T[j+1]-.35; u=ei(fin,fin+.35,t,2.2) if j<2 else 0; 
            if j==k: ent=spring(T[k]-.35,t,1.6,6) if k else 1; w=CW*(.93+.07*ent); ap=clamp(t-(T[k] if k else .75)+.2,0,3); bal=1.2*math.sin(t*1.7); carta(c,k,t,540,CY+(1-ent)*-34,w,bal,None,eo(fin-.38,fin-.12,t) if k<2 else 0,.5,ap)
            else: carta(c,j,t,540,CY-34,CW*.93,-1.5*math.sin(t*1.7),None,0,.35,0)
        # la que sale volando
        if k>0:
            t0=T[k]-.35; u=t-t0
            if u<.42: carta(c,k-1,t,540+u*u*5200+u*900,CY-60*u,CW,1+34*u,None,1,.5,3)
        elif t>T[1]-.35: pass
    else:
        for j in range(3):
            z=spring(T[3]-.05+.16*j,t,1.6,6.5)
            if z<=.01: continue
            n,su,p,_,_=P[j]; y=430+325*j; x=60+(1-min(1.02,z))*1150; rr(c,x,y,960,300,46,(255,252,246),1,.45,30); c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,960,300),46,46),True); im=fotoc(j); c.drawImageRect(im,skia.Rect.MakeXYWH((CW-FH)/2,0,FH,FH),skia.Rect.MakeXYWH(x,y,330,300) if 0 else skia.Rect.MakeXYWH(x,y-15,330,330),MIP); c.restore()
            texto(c,n,x+372,y+92,'Bold',56,(24,18,20),1,'l',-.03); texto(c,su,x+372,y+146,'Medium',38,(110,100,104),1,'l'); texto(c,mil(p),x+372,y+242,'Black',80,MAG,1,'l',-.03); rr(c,x+960-150,y+300-146,116,116,58,AMA,1); texto(c,str(j+1),x+960-92,y+300-61,'Black',78,(24,16,8))
    titular(c,t,['¿Qué comes con'],236,-.35,T[3]-.2,82)
    if t<T[3]:                                                # el presupuesto rueda al empezar
        z=1+.10*math.exp(-6*max(0,t-.6))*math.sin(max(0,t-.6)*20); v=10000+(TOPE-10000)*eo(0,.62,t,3); c.save(); c.translate(540,350); c.scale(z,z); texto(c,mil(round(v/500)*500)+'?',0,20,'Black',138,AMA,1-ss(T[3]-.2,T[3],t),'c',-.04,0,.6,34); c.restore()
    titular(c,t,['¿1, 2 o 3?'],340,T[3]+.1,None,150,col=AMA); tarjeta(c,t,T[3]+1.7,'Comenta tu número','y te mandamos la ubicación',1506,860,e='1f4cd')
    if T[1]-.1<t<T[2]-.35: texto(c,'Foto de referencia',540,1588,'Medium',30,(255,255,255),.7)
    return grano(q[...,:3].copy(),i,2.2)
