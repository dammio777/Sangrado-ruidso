"""4 · Dominó de la semana: del lunes al sábado cae solo. 24 cps."""
from t3d import *; fps(24); DUR=15.; TI=[1.55]
for d in (.62,.55,.52,.50,.50,.52,.55,.60,.74,1.15): TI.append(TI[-1]+1.24*d)
TB=TI[-1]+.95
def cuadro(i):
    t=i/24; q,s,c=lienzo(color(escena('e04_domino',i),1.04,1.04,1.04)); degradado(c,0,470,.72*(1-ss(TB,TB+.3,t)),0)
    titular(c,t,['Así se siente la semana','cuando ya tienes plan'],262,-.35,4.3,84); titular(c,t,['Aguanta, ya casi…'],280,4.55,TI[-2]+.1,88); titular(c,t,[('¡Es sábado!',AMA)],290,TI[-2]+.2,TB-.02,112)
    degradado(c,1300,1920,0,.75*ss(TB+1.2,TB+1.7,t)); degradado(c,0,470,.45*ss(TB+1,TB+1.5,t),0)
    titular(c,t,['El sábado sabe a Santa Elena'],272,TB+1.2,None,72); ubica(c,t,TB+1.9,'SÁBADO',404)
    return grano(q[...,:3].copy(),i,2.2)
