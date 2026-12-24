"""2 · La garra: tres intentos para sacar el Gavilán. 24 cps."""
from t3d import *; fps(24); DUR=16.
def cuadro(i):
    t=i/24; q,s,c=lienzo(color(escena('e02_garra',i),1.02,1.04,1.03)); degradado(c,1380,1920,0,.35)
    titular(c,t,['3 intentos para','sacar el Gavilán'],408,-.3,2.4,86)
    pastilla(c,t,'Casi…',540,395,2.62,3.5,60,e='1f62c'); pastilla(c,t,'Lo tiene, lo tiene…',540,395,4.7,6.15,56,e='1f440'); pastilla(c,t,'¡Se cayó!',540,395,6.3,7.45,60,MAG,(255,255,255),e='1f62d')
    pastilla(c,t,'Sin respirar…',540,395,8.3,10.4,56,e='1f910'); pastilla(c,t,'¿Sale o no sale?',540,395,10.6,12.95,56,AMA,e='1f440')
    titular(c,t,['En Aero Burger','sale a la primera'],400,13.75,None,86); ubica(c,t,14.35,'GAVILÁN',1475)
    return grano(q[...,:3].copy(),i,2.2)
