"""1 · La bolita: la Torre de Control se esconde en un balde. ¿Dónde quedó? 24 cps."""
from t3d import *; fps(24); DUR=16.
def cuadro(i):
    t=i/24; q,s,c=lienzo(color(escena('e01_bolita',i),1.03,1.05,1.04)); degradado(c,1180,1920,0,.62); degradado(c,0,430,.42*ss(2.2,2.7,t),0)
    titular(c,t,['No le quites','el ojo a la Torre'],1395,-.3,2.45,104)
    for a,b,tx,e,f,co in ((2.55,4.55,'Fácil','1f60e',(255,255,255),INK),(4.62,6.5,'Rápido','1f440',AMA,INK),(6.56,9.2,'Imposible','1f635-200d-1f4ab',MAG,(255,255,255))): pastilla(c,t,tx,540,300,a,b,64,f,co,e)
    titular(c,t,['¿Dónde quedó?'],330,9.42,12.75,112)
    for a,x,y,tx in ((9.72,268,1375,'Izquierda'),(10.35,540,1375,'Centro'),(10.95,812,1375,'Derecha')): pastilla(c,t,tx,x,y,a,12.8,46)
    if 10.6<=t<12.9: k=eo(10.6,10.9,t)*(1-ss(12.75,12.9,t)); u=clamp((t-10.6)/2.2); rr(c,240,1476,600,16,8,(255,255,255),.28*k); rr(c,240,1476,max(16,600*(1-u)),16,8,AMA,k)
    titular(c,t,[('¡Ahí estaba!',AMA)],1370,13.2,14.5,124); titular(c,t,['¿Le atinaste?'],1340,14.55,None,84); cierre(c,t,14.7,'TORRE',y=1436,sz=78)
    return grano(q[...,:3].copy(),i,2.2)
