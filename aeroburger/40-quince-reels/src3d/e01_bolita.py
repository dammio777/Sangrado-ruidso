"""1 · La bolita: tres baldecitos de papas boca abajo, la Torre de Control debajo de uno."""
from base import *
DUR=16.; N=10; MUEVE=[]
P=[V((-1.42,-.35,0)),V((1.42,-.35,0)),V((0,2.05,0))]     # 0 izquierda, 1 derecha, 2 fondo
# (inicio, duración, puesto a, puesto b, sentido)
C=[(2.55,.62,2,0,1),(3.30,.58,0,1,-1),(4.0,.52,1,2,1),(4.62,.46,2,0,-1),(5.16,.42,0,1,1),(5.66,.38,1,2,-1),(6.12,.36,0,2,1),(6.56,.33,0,1,-1),(6.97,.31,1,2,1),(7.36,.30,2,0,1),(7.74,.29,0,1,1),(8.11,.28,1,2,-1),(8.47,.27,0,1,-1),(8.82,.30,2,0,-1)]
def puestos(t):
    """posición de cada balde en t"""
    en=[0,1,2]; p=[P[i].copy() for i in range(3)]; inc=[0.]*3        # en[puesto]=balde
    for a,d,x,y,s in C:
        if t>=a+d: en[x],en[y]=en[y],en[x]; continue
        if t>a:
            u=s5(a,a+d,t); m=(P[x]+P[y])/2
            for q,k in ((x,0),(y,1)):
                r=P[q]-m; w=M.Rotation(s*pi*u,3,'Z')@r; per=V((-r.y,r.x,0)).normalized(); w=r.normalized()*w.dot(r.normalized())+per*w.dot(per)*.80; p[en[q]]=m+w; inc[en[q]]=s*sin(pi*u)*.10*(.62/d)**.5
        break
    r=[None]*3
    for q in range(3): r[en[q]]=p[en[q]] if any(a<t<a+d and q in (x,y) for a,d,x,y,s in C) else P[q]
    return r,inc,en
SUBE=12.9
def arma():
    global B,F,G,som
    me=metal((.80,.80,.82),.20,.30); al=metal((.62,.62,.64),.28); lg=None
    pl=plano(26,30,madera(.07,.0,(.50,.56),1.05,.36,.93),(0,4,0)); 
    B=[baldecito(me,al) for _ in range(3)]
    F=foto(R36+'torre.webp',1.52,(0,0,0),1.0); F.visible_glossy=True; G=fantasma(torno([(0,.02),(.6,.02),(.72,.35),(.74,.75),(.3,1.2),(0,1.25)],mat((.4,.4,.2)),48)); G.visible_diffuse=False
    # al fondo, la terraza de noche, muy desenfocada
    f=plano(17,30,mat_foto(AB+'06-nuevo/assets/n_intro_terraza.jpg',1.5,False,'EXTEND'),(0,17,-3.2),(pi/2,0,0)); f.visible_shadow=False
    luz((-7.5,-3.5,6.5),3.2,820,(0,.6,.6),(1,.86,.70)); luz((7,0,5),2.4,460,(0,.6,.6),(.86,.62,1)); luz((-2,10,5),5,300,(0,.6,.6),(1,.72,.45)); mundo((.26,.27,.32),.6)
    camara((0,-11.4,8.1),(0,.55,.95),52,1.5,(0,.1,1.0)); MUEVE.extend(B+[F,G])
def estado(t): return []
def cuadro(t):
    p,inc,en=puestos(t); torre=2                       # la Torre está con el balde 2 (el del fondo al empezar)
    alto=3.1*(1-s5(1.25,1.95,t)) if t<2.2 else 0; fin=s5(SUBE,SUBE+.55,t)
    for i,b in enumerate(B):
        z=alto if i==torre else 0; z+=3.6*fin if i==torre else 0; g=0
        b.location=(p[i].x,p[i].y,z); b.rotation_euler=(inc[i]*.6,inc[i],0)
        if i==torre and z>.02: b.rotation_euler=(R(-14)*min(1,z/2),0,0)
    x=p[torre]; sal=eo(SUBE+.35,SUBE+1.05,t,4); ent=1-s5(.75,1.2,t)
    k=1+1.25*max(sal,ent); loc=x.lerp(V((0,-2.6,.0)),max(sal,ent)*.86); zz=.02+1.1*max(sal,ent)
    vis=alto>.03 or fin>.001; F.location=(loc.x,loc.y,zz) if vis else (0,0,-9); F.scale=(k,k,k); F.rotation_euler=(R(90-26),0,0); G.location=(loc.x,loc.y+.35*k,zz) if vis else (0,0,-9); G.scale=(k,k,k)
