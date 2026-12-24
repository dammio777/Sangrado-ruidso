"""5 · «Yo solo pedí una hamburguesita»: la mesa tiembla tres veces y cae la Airbus 380. 24 cps."""
from servida import *; from t3d import *; fps(24); DUR=15.; CAE=4.75; TEM=[2.15,3.05,3.85]
def cuadro(i):
    t=i/24; q,s,c=lienzo(color(escena('e13_grande',min(i,359)),1.04,1.03,1.03)); degradado(c,0,640,.55,0)
    titular(c,t,['Yo solo pedí','una hamburguesita'],300,-.35,2.0,108)
    for k,(a,tx) in enumerate(zip(TEM,('¿Qué fue eso?','Otra vez…','¡Ahí viene!'))):
        f=(TEM+[CAE-.12])[k+1]-.24; dx=temblor(t,a,10+6*k); c.save(); c.translate(dx,abs(dx)*.4); titular(c,t,[(tx,AMA if k==2 else (255,255,255))],360,a+.02,f,96+16*k); c.restore()
    if t>=CAE:
        b=1-ss(CAE,CAE+.22,t); 
        if b>0: c.drawRect(skia.Rect.MakeXYWH(0,0,1080,1920),pint((255,240,215),.55*b))
        titular(c,t,[('Airbus 380',AMA)],290,CAE+.75,None,136); titular(c,t,['2 carnes de 200 g cada una'],374,CAE+1.05,8.9,56,'SemiBold'); titular(c,t,['cheddar, tocineta y salsa de ajo'],374,9.15,None,56,'SemiBold')
        precio(c,t,CAE+2.1,'$45.000',842,500,76,7)
        titular(c,t,['¿Te la acabas?'],1520,7.8,11.2,100); tarjeta(c,t,11.4,'Comenta «GRANDE»','y te mandamos la ubicación',1488,860,e='1f4cd')
    return grano(q[...,:3].copy(),i,2.2)
