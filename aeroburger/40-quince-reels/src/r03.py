"""3 · Tablero de salidas: cinco vuelos y solo sale uno. 24 cps. El arranque se alarga 38 cuadros (letras girando + pausa) para que quepa la voz."""
from t3d import *; fps(24); P=38/24; DUR=16.5+P
def cuadro(i):
    t=i/24; k=i if i<8 else 8+(i-8)%8 if i<32 else i-24 if i<64 else 40 if i<78 else i-38
    q,s,c=lienzo(color(escena('e03_tablero',min(k,395)),1.05,1.04,1.04)); degradado(c,0,330,.35,0)
    titular(c,t,['5 vuelos. Solo sale 1'],270,-.35,11.0+P,92); titular(c,t,[('El sábado sales tú',AMA)],270,11.25+P,None,96); ubica(c,t,13.5+P,'VUELO',424,930)
    return grano(q[...,:3].copy(),i,2.2)
