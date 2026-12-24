"""3 · Tablero de salidas con las hamburguesas de la carta y su precio; al final todo el tablero voltea y arma la foto. 24 cps."""
from t3d import *; fps(24); DUR=16.9
def cuadro(i):
    t=i/24; q,s,c=lienzo(color(escena('e03_tablero',min(i,395)),1.05,1.04,1.04)); degradado(c,0,330,.35,0)
    titular(c,t,['Aquí los vuelos se comen'],270,-.35,4.6,84); titular(c,t,['Nueve hamburguesas'],236,4.85,8.4,84); titular(c,t,['precio de cada una, sola'],300,5.05,8.4,46,'Medium')
    titular(c,t,[('Escríbela en los comentarios',AMA)],270,8.95,12.1,70)
    titular(c,t,[('Tu mesa ya está lista',AMA)],250,13.1,None,88); ubica(c,t,13.9,'VUELO',406,930)
    return grano(q[...,:3].copy(),i,2.2)
