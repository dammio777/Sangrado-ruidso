"""11 · Aterriza la Airbus 380: la hamburguesa con alas entra por la pista de madera y queda servida. 24 cps."""
from servida import *; from t3d import *; fps(24); DUR=16.; TOCA,PARA,CAE=3.35,5.7,6.95
def cuadro(i):
    t=i/24; q,s,c=lienzo(color(escena('e11_aterriza',min(i,383)),1.03,1.03,1.02)); degradado(c,0,560,.35,0)
    sub(c,t,[(.05,1.75,'Torre, aquí Airbus 380.'),(2.35,.95,'Pedimos pista.')],1500,72); titular(c,t,[('Pista libre',AMA)],300,3.7,6.5,110)
    titular(c,t,[('¡Aterrizó!',AMA)],300,CAE+.05,9.0,150); titular(c,t,['La Airbus 380'],285,9.2,None,112); titular(c,t,['doble carne, cheddar y tocineta'],364,9.45,None,54,'SemiBold'); precio(c,t,10.0,'$45.000',838,640,78,7)
    tarjeta(c,t,12.3,'Comenta «PISTA»','y te mandamos la ubicación',1488,860,e='1f4cd')
    return grano(q[...,:3].copy(),i,2.2)
