"""5 · Exceso de equipaje: qué dejar antes de volar al 2027. 24 cps. Los primeros 1,5 s de la escena se alargan (P) para que alcance la voz."""
from t3d import *; fps(24); P=1.75; DUR=16.+P
def cuadro(i):
    t=i/24; u=t-P; k=i%36 if u<0 else int(round(u*24)); k=min(k,383) if u>=0 else (int(round((t%1.5)*24)))
    q,s,c=lienzo(color(escena('e05_equipaje',k),1.0,1.05,1.05))
    tarjeta(c,t,.02 if t>.5 else -.6,'Su maleta para el 2027','lleva exceso de equipaje',1500,900,190,fin=3.3,e='1f9f3',sz=68,sz2=50)
    tarjeta(c,t,P+10.75,'Esto sí puede viajar',None,1490,800,130,fin=P+12.75,e='2705',sz=64,col1=INK); ubica(c,t,P+13.05,'MALETA',1478)
    return grano(q[...,:3].copy(),i,1.8)
