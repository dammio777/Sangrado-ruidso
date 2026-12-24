"""8 · Adivina el plato: el muro de cubos se va volteando. 24 cps."""
from t3d import *; import json; fps(24); DUR=16.; PC=json.load(open(AX+'x/cubos.json'))
@functools.lru_cache(1)
def limpia(): return foto(AX+'t/sanduche.jpg')
def cuadro(i):
    t=i/24; q,s,c=lienzo(color(escena('e08_cubos',i),1.10,1.04,1.02)); p=PC[min(i,383)]; f=ss(13.75,14.15,t)
    if f>0: # la foto limpia crece desde el muro
        k=eio(13.75,14.6,t,3); w=905+(1210-905)*k; pon(c,limpia(),540,970,w,f); degradado(c,300,560,0 if k<.5 else 0,0)
        if k>.02: # borde de arriba y de abajo fundido
            y0,y1=970-w/2,970+w/2; degradado(c,y0-2,y0+190,.95*k,0,(34,6,48)); degradado(c,y1-230,y1+2,0,.95*k,(34,6,48)); 
    titular(c,t,['¿Qué plato es?'],320,-.35,12.85,124); titular(c,t,['Si lo sabes antes del 30 %,','eres de la casa'],402,.45,5.6,50,'Medium')
    titular(c,t,['Ojo, que ya casi…'],408,5.8,9.4,52,'Medium'); titular(c,t,['Última oportunidad'],408,9.6,12.8,52,'Medium')
    a=1-ss(12.95,13.2,t)
    if a>0: n=int(round(p*100)); rr(c,140,1512,800,20,10,(255,255,255),.20*a); rr(c,140,1512,max(20,800*p),20,10,VER if n<=30 else (AMA if n<75 else MAG),a); c.drawRect(skia.Rect.MakeXYWH(140+240-2,1500,4,44),pint((255,255,255),.8*a)); texto(c,f'{n} %',540,1486,'Bold',84,(255,255,255),a,'c',-.02,0,.5,20)
    titular(c,t,[('Sánduche de pollo',AMA),'con salsa de queso parmesano'],300,13.15,None,96) if 0 else (titular(c,t,[('Sánduche de pollo',AMA)],310,13.1,None,108),titular(c,t,['con salsa de queso parmesano'],384,13.3,None,52,'Medium'))
    tarjeta(c,t,14.3,'¿A qué % lo supiste?','Comenta el número',1500,860,176,e='1f447',sz=66)
    return grano(q[...,:3].copy(),i,2.)
