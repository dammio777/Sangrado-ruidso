"""6 · En caso de hambre, rompa el vidrio. 24 cps."""
from t3d import *; fps(24); DUR=14.5
def cuadro(i):
    t=i/24; q,s,c=lienzo(color(escena('e06_vidrio',i),1.02,1.05,1.05))
    pastilla(c,t,'Más duro',540,268,2.35,3.8,66,e='1f624'); pastilla(c,t,'¡Con ganas!',540,268,5.15,7.0,72,AMA,e='1f525'); pastilla(c,t,'¿La salvamos?',540,268,-.4,1.5,66,e='1f354')
    pastilla(c,t,'Emergencia superada',540,268,10.7,None,58,e='1f60b'); ubica(c,t,11.3,'HAMBRE',1490)
    return grano(q[...,:3].copy(),i,2.)
