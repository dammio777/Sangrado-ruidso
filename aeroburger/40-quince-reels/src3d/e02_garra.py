"""2 · La garra: máquina de premios con luz morada. Tres intentos para sacar la Airbus."""
from base import *
DUR=16.; N=12; MUEVE=[]; AJ=dict(um=.06)
X0=.55; YG=.1            # sitio de la Airbus
P41=AB+'41-historias-diarias/assets/p/'; GW=2.05; FIN=.60     # ancho de la Airbus; cuánto crece al salir hacia el que mira
def brazo(m,mp,pad):
    """uña de la garra: arranca en el eje, sale, baja y cierra hacia adentro"""
    p=vacio(); a=tubo([(0,0,0),(.28,0,.10),(.66,0,-.06),(.88,0,-.55),(.86,0,-1.05),(.66,0,-1.42),(.44,0,-1.60)],.062,m); hijo(a,p); u=esfera(.10,mp,(.43,0,-1.61)); hijo(u,p); j=cil((0,-.09,0),(0,.09,0),.10,m,24); hijo(j,p); return p
def arma():
    global HUB,CAB,CAR,A,G,GS,BOT,PAL,otros,FOCO,HE
    ro=mat((.50,.02,.30),.25,Coat_Weight=.6); osc=mat((.03,.025,.045),.35); cr=metal((.85,.85,.88),.12,.1); al=metal((.55,.55,.58),.3); gom=mat((.05,.05,.055),.6); mor=emision((.62,.10,1.),7); ros=emision((1.,.12,.55),7); cal=emision((1.,.62,.25),14)
    # gabinete
    for s in (-1,1):
        caja((s*3.35,-1.9,1.2),(.42,.5,11.5),ro,.10); caja((s*3.42,1.2,1.2),(.12,6.0,11.5),osc,.02); cil((s*3.05,-1.75,-2.15),(s*3.05,-1.75,5.1),.065,mor if s<0 else ros,20); cil((s*2.9,3.2,-2.1),(s*2.9,3.2,5.1),.06,ros if s<0 else mor,16)
    caja((0,-1.9,6.05),(7.1,.7,1.7),ro,.14); caja((0,3.9,1.5),(7.4,.2,9.),mat((.05,.03,.09),.18),.0); caja((0,1,5.3),(7,6,.12),osc,.0)
    global BU; BU=[emision((1.,.62,.25),14),emision((1.,.62,.25),4)]
    for i in range(13): esfera(.115,BU[i%2],(-3.0+i*.5,-2.32,5.42),20); esfera(.115,BU[(i+1)%2],(-3.0+i*.5,-2.32,6.72),20)
    # tablero de puntos que lleva la cuenta, y el logo real en la marquesina
    global TAB,IM; IM=[bpy.data.images.load(os.path.abspath(AS+f't/garra{i}.png')) for i in range(6)]; tm=mat_foto(AS+'t/garra0.png',2.6,False,'EXTEND'); TAB=next(n for n in tm.node_tree.nodes if n.type=='TEX_IMAGE'); caja((0,3.75,3.35),(4.75,.2,1.36),osc,.05); plano(4.5,4.5*26/112,tm,(0,3.63,3.35),(pi/2,0,0))
    lg=bpy.data.materials.new('logo'); lg.use_nodes=True; w=Nodo(lg); w.t.nodes.remove(w.p); i=w.img(AS+'logo_grande.png'); e=w.n('ShaderNodeEmission'); e.inputs[0].default_value=(1.,.9,.97,1); e.inputs[1].default_value=1.3; tr=w.n('ShaderNodeBsdfTransparent'); mx=w.n('ShaderNodeMixShader'); w.l(i.outputs[0],mx.inputs[0]); w.l(tr.outputs[0],mx.inputs[1]); w.l(e.outputs[0],mx.inputs[2]); w.l(mx.outputs[0],w.o.inputs[0]); plano(1.3,.78,lg,(0,-2.27,6.02),(pi/2,0,0))
    # piso: tabla del local y rampa
    p=plano(7,7,madera(.13,.0,(.5,.5),.95,.35),(0,1.0,-2.2)); 
    # tablero de mando
    t=caja((0,-2.75,-3.25),(7.1,1.9,1.5),ro,.12,(R(18),0,0)); BOT=vacio((1.45,-3.05,-2.42)); BOT.rotation_euler=(R(18),0,0); b=cil((0,0,0),(0,0,.34),.52,mat((.9,.02,.03),.2,emi=(1,.03,.03),ef=1.2,Coat_Weight=.8),64,bis=.09); hijo(b,BOT); k=cil((1.45,-3.0,-2.55),(1.45,-3.09,-2.30),.66,cr,64); 
    PAL=vacio((-1.5,-2.95,-2.5)); PAL.rotation_mode='XYZ'; c=cil((0,0,0),(0,0,1.05),.075,cr,24); hijo(c,PAL); c=esfera(.27,mat((.02,.02,.025),.12,Coat_Weight=1.),(0,0,1.2)); hijo(c,PAL); torno([(0,.0),(.42,0),(.40,.10),(.2,.2),(0,.2)],gom,48,(-1.5,-2.95,-2.52)); caja((0,-3.9,-5.0),(7.1,.5,3.4),ro,.12)
    # comida
    def som(x,y,r,h): o=fantasma(torno([(0,.02),(r*.72,.02),(r,h*.5),(r*.9,h),(0,h)],mat((.3,.3,.3)),40,(x,y,-2.2))); return o
    otros=[foto(R36+'torre.webp',2.25,(-1.72,.9,-2.2),.92),foto(R36+'papas.webp',1.55,(2.35,1.25,-2.2),.92),foto(P41+'boeing.webp',2.75,(-.70,2.7,-2.2),.80),foto(P41+'canelazo.webp',1.50,(1.72,2.85,-2.2),.80)]
    for x,y,r,h in ((-1.72,.9,1.05,1.2),(2.35,1.25,.7,1.2),(-.75,2.7,1.2,1.4),(1.75,2.85,.8,1.4)): som(x,y,r,h)
    G=foto(AS+'airbus.webp',GW,(X0,YG,-2.2),1.0); G.data.transform(M.Translation((0,-.88,0))); GS=som(X0,YG,1.12,1.2)      # gira por donde la agarra la garra
    GS.data.transform(M.Translation((0,0,-.88)))
    # carro, cable y garra
    caja((0,.2,5.05),(6.6,.16,.14),al,.02); CAR=caja((0,.1,4.88),(.95,.7,.36),osc,.06); CAB=cil((0,0,-1),(0,0,0),.035,al,16,bis=0); HUB=vacio(); h=torno([(0,.42),(.16,.42),(.20,.36),(.22,.18),(.40,.10),(.46,.0),(.44,-.14),(.26,-.22),(0,-.22)],cr,64); hijo(h,HUB); h=torno([(.225,.30),(.25,.28),(.25,.22),(.225,.20)],ros,48); hijo(h,HUB); A=[]
    for g in (200,320,90): q=vacio(); q.rotation_euler=(0,0,R(g)); hijo(q,HUB); q.location=(.30*cos(R(g)),.30*sin(R(g)),-.02); b=brazo(cr,gom,None); hijo(b,q); A.append(b)
    luz((0,-1.0,5.0),3.4,130,(0,.6,-2),(1,.86,.74),1.2); luz((-2.7,-1.2,1.5),1.2,70,(.6,.6,-1.4),(.66,.25,1),4); luz((2.7,-1.2,1.5),1.2,60,(.2,.6,-1.4),(1,.25,.6),4); luz((-3,-10,5),4,420,(0,-2.5,0),(1,.8,.72)); luz((5,-9,2),3,190,(0,-2.5,-1),(.8,.5,1)); mundo((.10,.07,.16),.5)
    camara((0,-17.2,2.6),(0,0,.95),49,5.6,(0,0,-1)); MUEVE.extend([HUB,CAB,CAR,G,GS,BOT,PAL]+A)
AB,CE=R(36),R(-18)          # abierta, cerrada; .56 = agarrando el tazón
# llaves: t, x del carro, z de la garra, apertura (0 cerrada, 1 abierta)
K=[(0,-1.6,2.55,1),(.35,-1.6,2.55,1),(1.05,X0-.62,2.55,1),(1.25,X0-.62,2.55,1),(2.05,X0-.62,.42,1),(2.3,X0-.62,.42,0),(2.45,X0-.62,.42,0),(3.25,X0-.62,2.55,0),
   (3.6,X0+.03,2.55,1),(3.85,X0+.03,2.55,1),(4.65,X0+.03,-.12,1),(4.95,X0+.03,-.12,.54),(5.1,X0+.03,-.12,.54),(6.15,X0+.03,1.65,.54),(6.3,X0+.03,1.75,.86),(6.75,X0+.03,2.55,.95),
   (7.6,X0+.03,2.55,1),(8.05,X0,2.55,1),(9.35,X0,-.16,1),(9.75,X0,-.16,.52),(9.95,X0,-.16,.52),(11.6,X0,2.0,.52),(12.6,X0,2.0,.52),(13.0,X0,2.0,.52),(13.15,X0,2.05,1),(16.1,X0,2.3,1)]
def llave(t,j):
    for a,b in zip(K,K[1:]):
        if a[0]<=t<=b[0]: return mix(a[j],b[j],s5(a[0],b[0],t))
    return K[-1][j]
HB=.88                     # altura de agarre sobre la base
def cuadro(t):
    x,z,ab=(llave(t,j) for j in (1,2,3)); v=(llave(min(16,t+.04),1)-llave(max(0,t-.12),1))/.16
    ba=-v*.05+ .035*sin(t*5.1)*exp(-.0*t)*(1 if t<13 else .6); gol=.05*exp(-9*max(0,t-6.2))*sin(40*(t-6.2)) if t>6.2 else 0
    if 10<t<13.05: ba+=.05*sin(t*4.4)*ss(10,10.6,t)
    top=4.7; L=top-(z+.42); hx=x+sin(ba)*L; hz=top-cos(ba)*L-.42; HUB.location=(hx,YG,hz); HUB.rotation_euler=(0,-ba+gol*.3,0 if t<7.6 else 0)
    CAR.location=(x,YG,4.88); CAB.location=(x,YG,top); CAB.rotation_euler=(0,-ba,0); CAB.scale=(1,1,L)
    for i,b in enumerate(A): b.rotation_euler=(0,-mix(CE,AB,ab)-(R(9)*ss(11.75,11.9,t) if i==0 else 0),0)
    # la Airbus
    pi_=-2.2+HB; gx,gz,gr=X0,pi_,0.; sc_=1.; gy=YG
    dz=-.16-pi_                       # distancia garra-borde cuando lo agarra
    if 5.05<t<6.22: gz=max(pi_,z+.12-1.46+.30); gx=hx; gr=-ba*2+R(5)*ss(5.4,6.2,t)
    z62=1.65+.12-1.46+.30
    if t>=6.22 and t<9.8:
        d=t-6.22; h0=llave(6.22,2)+.12-1.46+.30; g=17.; T1=sqrt(2*(h0-pi_)/g)
        if d<T1: gz=h0-g*d*d/2; gr=R(5)-R(26)*d/T1
        else:
            e=d-T1; v1=2.6; T2=2*v1/g; gz=pi_+max(0,v1*e-g*e*e/2) if e<T2 else pi_+max(0,1.1*(e-T2)-g*(e-T2)**2/2) if e<T2+.13 else pi_; gr=R(-21)*exp(-5*e)*cos(11*e)
    if t>=9.8: gz=max(pi_,z+.16-1.46+.30); gx=hx; gr=-ba*1.4+R(13)*ss(11.75,11.95,t)*(1+.25*sin(9*(t-11.9))*exp(-1.5*max(0,t-11.9)))
    if t>13.05:                       # se suelta y sale hacia el que mira
        d=t-13.05; u=s5(0,.62,d); g0=(hx,YG,2.0+.16-1.46+.30); gx=mix(g0[0],0,u); gy=mix(YG,-7.6,u); gz=mix(g0[2],1.16,u)-1.5*sin(pi*u)*.9; gr=R(13)*(1-u)+R(-8)*sin(pi*u); sc_=1+FIN*u; b=res(.55,d,2.2,6); gz+=.0 if d<.55 else .10*(b-1); gz+=.05*sin((d-.6)*2.2) if d>.6 else 0
    G.location=(gx,gy,gz); G.rotation_euler=(pi/2,-gr if False else gr,0); G.rotation_euler=Euler((pi/2,gr,0),'XYZ'); G.scale=(sc_,)*3; GS.location=(gx,gy+.4,gz) if t<13.05 else (0,0,-30); GS.rotation_euler=(0,gr,0)
    ap=max([exp(-((t-k)/.09)**2) for k in (1.22,3.82,8.0)]+[0]); BOT.location=(1.45,-3.05+.03*ap,-2.42-.13*ap); PAL.rotation_euler=(R(18),max(-.4,min(.4,v*.16))+(.10*sin(t*9) if 6.9<t<8 else 0),0)
    for m,v in zip(BU,(14,4) if int(t*4)%2 else (4,14)): m.node_tree.nodes['Emission'].inputs[1].default_value=v
    TAB.image=IM[0 if t<2.5 else 1 if t<3.55 else 2 if t<6.25 else 3 if t<7.5 else 4 if t<13.1 else 5]

def zona(t):
    """parte del cuadro que toca la comida (para rehacer solo eso): puntos del mundo que la encierran"""
    P=[(x,y,z) for x,y in ((-2.95,.9),(3.2,1.2),(-2.3,2.7),(2.7,2.85)) for z in (-2.42,-.15)]+[(-2.95,-1.55,-2.42),(3.2,-1.55,-2.42)]
    if t>13.05: P+=[(x,3.6,z) for x in (-2.5,2.5) for z in (2.55,4.15)]
    for d in (-.3/24,0,.3/24):
        cuadro(max(0,t+d)); k=M.LocRotScale(G.location,G.rotation_euler,G.scale); P+=[k@V((x,z,0)) for x in (-1.24,1.24) for z in (-.93,1.10)]
    return P
def luces(t): return [int(t*4)%2,sum(t>=k for k in (2.5,3.55,6.25,7.5,13.1))]      # bombillos y tablero: se reflejan en la mesa
def ignora(t): return [BOT,PAL] if t<13. else []      # botón y palanca: se quedan los del render viejo (junta.py no los toca)
