"""10 · Visita inesperada: una cámara de seguridad graba quién se llevó la Torre. 24 cps."""
from t3d import *; fps(24); DUR=16.
def cuadro(i):
    t=i/24; im=color(escena('e10_ovni',i),1.16,1.03,.96); h=im.shape[0]
    if 2.2<=t<2.55 or 12.2<=t<12.5: # la señal se va por un instante
        r=np.random.default_rng(i); im=im.copy()
        for _ in range(5): y=int(r.uniform(0,.9)*h); d=int(r.uniform(-.06,.06)*TW); im[y:y+int(.05*h)]=np.roll(im[y:y+int(.05*h)],d,1)
    q,s,c=lienzo(im); degradado(c,0,460,.55,0); degradado(c,1300,1920,0,.55)
    for y in range(0,1920,6): c.drawRect(skia.Rect.MakeXYWH(0,y,1080,2),pint((0,0,0),.10))
    if t%1<.6: c.drawCircle(84,232,14,pint((255,48,48)))
    texto(c,'REC',112,247,'SemiBold',40,(255,255,255),.95,'l',.04); texto(c,'CÁMARA 2 · TERRAZA',996,247,'SemiBold',36,(255,255,255),.85,'r',.03); w=int(t*24); texto(c,f'22:47:{13+int(t):02d}:{w%24:02d}',996,294,'Medium',34,(255,255,255),.7,'r',.03)
    titular(c,t,['Dejé mi comida sola','10 segundos'],400,-.35,3.4,92)
    pastilla(c,t,'¿Y eso?',540,1480,2.95,4.4,60,e='1f633'); pastilla(c,t,'¡Oiga! ¡Mi Torre!',540,1480,6.55,8.3,62,MAG,(255,255,255),e='1f631'); pastilla(c,t,'Y la probaron…',540,1480,8.75,10.35,58,e='1f924')
    titular(c,t,['Al menos','dejaron nota'],392,12.75,None,92); ubica(c,t,14.0,'OVNI',1488)
    return grano(q[...,:3].copy(),i,6.)
