"""10 · 2026 → 2027: cuenta atrás y la hamburguesa ocupa el lugar del 0. 24 cps."""
from t3d import *; fps(24); DUR=16.; GIRA,CAE,SALE,BAJA=3.45,4.15,10.0,10.75
def cuadro(i):
    t=i/24; q,s,c=lienzo(color(escena('e12_2027',min(i,383)),1.04,1.03,1.03)); degradado(c,0,520,.45,0)
    if t<GIRA:
        k=int((t+.03)/.68); u=t+.03-k*.68; n=5-k
        if n>0: z=1+.55*math.exp(-13*u); a=ss(0,.05,u)*(1-ss(.58,.68,u)); c.save(); c.translate(540,300); c.scale(z,z); texto(c,str(n),0,84,'Black',250,AMA,a,'c',-.03,0,.55,40); c.restore()
    if CAE<=t<CAE+.2: c.drawRect(skia.Rect.MakeXYWH(0,0,1080,1920),pint((255,240,215),.5*(1-ss(CAE,CAE+.2,t))))
    titular(c,t,['Tu primer antojo',('ya está listo',AMA)],250,CAE+.45,SALE-.15,104)
    titular(c,t,['¿Y el tuyo','cuál va a ser?'],290,BAJA+.35,None,104); tarjeta(c,t,BAJA+1.7,'Comenta «2027»','y te mandamos la ubicación',1488,860,e='1f4cd')
    return grano(q[...,:3].copy(),i,2.2)
