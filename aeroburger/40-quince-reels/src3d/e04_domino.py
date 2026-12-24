"""4 · El dominó de la semana. Las fichas caen hacia la cámara, que retrocede delante de la caída. La última prende las luces y destapa las papas."""
from base import *
DUR=15.; N=12; MUEVE=[]; AJ=dict(um=.06)
T=['LUNES','7:00 A.M.','EL TRANCÓN','MARTES','REUNIÓN','MIÉRCOLES','¿YA ES\nVIERNES?','JUEVES','CASI…','VIERNES','SÁBADO']
W_,H_,E_=2.05,2.9,.42; PASO=1.92; n=len(T)
xs=[.62*sin(i*.62) for i in range(n)]; ys=[-i*PASO for i in range(n)]
def giro(i): a=max(0,i-1); b=min(n-1,i+1); return atan2(xs[b]-xs[a],-(ys[b]-ys[a]))
G=[giro(i)*.9 for i in range(n)]
A1=asin(min(.99,(PASO-E_)/H_))*1.0        # ángulo al tocar la siguiente
AF=R(62)                                  # reposo sobre la siguiente
# tiempos en que empieza a caer cada una: despacio al principio, se frena antes del sábado
TI=[1.55]
for i in range(1,n): TI.append(TI[-1]+1.24*[.62,.55,.52,.50,.50,.52,.55,.60,.74,1.15][i-1])
TB=TI[-1]+.95                             # el sábado toca el botón
def libre(i,t):
    a=TI[i]; d=(TI[i+1]-a) if i<n-1 else .95; x=(t-a)/d
    if x<=0: return 0.
    if i==n-1:
        if x<1: return R(83.5)*(.12*x+.88*x**2.6)
        e=(x-1)*d; return R(83.5)-R(5)*exp(-7*e)*abs(sin(13*e))
    return min(R(88),A1*(.3*x+.7*x**2.3))
def angulos(t):
    """cada ficha se apoya en la siguiente: nunca la atraviesa"""
    r=[0.]*n; r[-1]=libre(n-1,t)
    for i in range(n-2,-1,-1): f=r[i+1]; r[i]=min(libre(i,t),f+asin(max(-1,min(1,(PASO*cos(f)-E_)/H_))))
    return r
YB=ys[-1]
def arma():
    global D,CAM,CAMP,PLATO,PF,PS,BOT,BOM,LF,LC,LP,TX,CART
    ne=mat((.90,.86,.74),.28,Coat_Weight=.6,Coat_Roughness=.1); bl=mat((.015,.014,.016),.4); bb=mat((.95,.93,.90),.4); am=emision((1.,.72,.20),2.2); me=metal((.86,.86,.88),.10,.12)
    plano(60,70,madera(.105,.0,(.5,.56),.95,.34,.9,'mesa_recta.jpg'),(0,-12,0))
    D=[]
    for i,s in enumerate(T):
        p=vacio((xs[i],ys[i],0)); o=caja((0,0,0),(W_,E_,H_),ne if i<n-1 else mat((.62,.02,.30),.2,Coat_Weight=.8),.07); o.data.transform(M.Translation((0,E_/2,H_/2))); hijo(o,p)   # gira por el borde de adelante
        bl_=bl if i<n-1 else bb; k=max(len(x) for x in s.split('\n')); tam=min(.62,1.72/(k*.60)); t=texto(s,tam,bl_,(0,-.012,H_*.80),(pi/2,0,0),'ExtraBold',.012,.003); hijo(t,p)
        r=cil((-.80,-.01,H_*.60),(.80,-.01,H_*.60),.018,bl_,12,bis=0); hijo(r,p)
        for q in range(min(6,i+1) if i<n-1 else 6): x=-.55+(q%3)*.55; z=H_*(.42 if q<3 else .20); c=cil((x,-.02,z),(x,.02,z),.125,bl_,24,bis=.01); hijo(c,p)
        D.append(p)
    # botón grande y campana de plato
    BOT=cil((xs[-1],YB-H_-.02,0),(xs[-1],YB-H_-.02,.30),.62,mat((.85,.02,.02),.2,emi=(1,.02,.02),ef=.5,Coat_Weight=.8),64,bis=.09); torno([(0,0),(.86,0),(.86,.10),(.80,.16),(.66,.16),(.66,.0)],me,64,(xs[-1],YB-H_-.02,0))
    PLATO=V((-.0,YB-H_-3.0,0))
    CAMP=torno([(1.42,.0),(1.50,.0),(1.50,.05),(1.42,.09)]+[(1.40*cos(a),.09+1.95*sin(a)) for a in np.linspace(.03,pi/2-.02,26)]+[(0,2.04)],me,128); k=esfera(.17,me,(0,0,2.24)); hijo(k,CAMP); k=cil((0,0,2.0),(0,0,2.12),.07,me,24); hijo(k,CAMP)
    PF=foto(R36+'papas.webp',1.36,(PLATO.x,PLATO.y,.01),1.0); PS=fantasma(cil((PLATO.x,PLATO.y+.2,0),(PLATO.x,PLATO.y+.2,1.1),.45,mat((.4,.3,.2)),40))
    # guirnaldas que se prenden al final
    BOM=mat((.4,.3,.2),.2,n='bom',emi=(1.,.60,.24),ef=0); ca=mat((.02,.02,.02),.6)
    for q,(ya,z0) in enumerate(((3.5,7.4),(7.,7.6),(10.5,7.8),(13.5,8.2))):
        P=[(-8+16*u,ya+1.2*sin(u*3),z0-1.15*4*u*(1-u)*.55) for u in np.linspace(0,1,14)]; tubo(P,.025,ca)
        for u in np.linspace(.04,.96,13): esfera(.13,BOM,(-8+16*u,ya+1.2*sin(u*3),z0-1.15*4*u*(1-u)*.55-.17),16)
    CART=mat_foto(AB+'06-nuevo/assets/n_intro_terraza.jpg',.05,False,'EXTEND'); f=plano(34,60.4,CART,(0,17,5.0),(pi/2,0,0)); f.visible_shadow=False
    LF=luz((-7,-6,9),4,900,(0,-8,1),(.72,.84,1.)); LC=luz((6,-16,7),4,300,(0,-16,.5),(.8,.88,1)); LP=luz((0,-13,7),7,0,(0,-15,0),(1.,.62,.30),14)
    mundo((.50,.60,.74),.5); CAM=camara((0,-9,4.6),(0,0,1),42,2.6); MUEVE.extend(D+[CAMP,CAM,PF,BOT])
def luzfin(t):
    d=t-TB-.05
    if d<0: return 0.
    return 1. if d>.42 else (.8 if d<.06 else .05 if d<.14 else .9 if d<.20 else .15 if d<.27 else .6+.4*(d-.27)/.15)
def frente(t):
    """por dónde va la caída (en fichas)"""
    for i in range(n-1):
        if t<TI[i+1]: return max(0,i+(t-TI[i])/(TI[i+1]-TI[i])) if t>TI[i] else 0.
    return n-1+0.
def cuadro(t):
    an=angulos(t)
    for i,p in enumerate(D): p.rotation_euler=(an[i],0,G[i])
    f=sum(frente(max(0,t-.45+.9*k/8)) for k in range(9))/9; u=s5(TB-.9,TB+.5,t)
    y=-f*PASO; x=np.interp(f,range(n),xs); L0=V((x*.35,y-12.6,7.4)); A0=V((x*.6,y-2.6,1.0)); L1=V((0,PLATO.y-7.6,2.9)); A1_=V((0,PLATO.y+1.5,1.75))
    CAM.location=L0.lerp(L1,u); apunta(CAM,A0.lerp(A1_,u)); CAM.data.dof.focus_distance=mix((V((x,y-2.6,1.6))-L0).length,(PLATO+V((0,0,1))-CAM.location).length,u)
    v=luzfin(t); BOM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=26*v; CART.node_tree.nodes['luzfoto'].inputs[1].default_value=.05+1.35*v; LP.data.energy=1500*v; LF.location=(-6,CAM.location.y+6.5,8.5); LC.location=(6.5,CAM.location.y+3,7); LF.data.energy=1050*(1-.62*v); LC.data.energy=520*(1-.45*v); sc.world.node_tree.nodes['Background'].inputs[1].default_value=mix(.5,.22,v)
    BOT.location.z=.15-.13*ss(TB-.05,TB+.02,t); a=eo(TB+.75,TB+1.55,t,3); CAMP.location=(PLATO.x+a*1.0,PLATO.y+.2*a,8.2*a**1.5); CAMP.rotation_euler=(R(-30)*a,R(24)*a,0)
    b=res(TB+1.1,t,1.7,5.); PF.scale=(1+.68*b,)*3
