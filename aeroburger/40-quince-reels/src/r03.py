"""3 · Tablero de salidas: cinco vuelos y solo sale uno. 24 cps."""
from t3d import *; fps(24); DUR=16.5
def cuadro(i):
    t=i/24; q,s,c=lienzo(color(escena('e03_tablero',i),1.05,1.04,1.04)); degradado(c,0,330,.35,0)
    titular(c,t,['5 vuelos. Solo sale 1'],270,-.35,11.0,92)
    titular(c,t,[('El sábado sales tú',AMA)],270,11.25,None,96); ubica(c,t,13.5,'VUELO',424,930)
    return grano(q[...,:3].copy(),i,2.2)
