"""5 · Exceso de equipaje: la maleta para 2027 pesa 48 kg y el límite es 23. Van saliendo pesas con lo que se queda en 2026."""
from base import *
DUR=16.; N=12; MUEVE=[]; AJ=dict(um=.06)
IT=[('ESTRÉS',12,1.7),('AFÁN',9,3.1),('LA DIETA',8,4.5),('EL EX',7,5.9),('EL GRUPO\nDEL TRABAJO',6,7.3),('«MAÑANA\nEMPIEZO»',5,8.7)]
KG=[48,36,27,19,12,6,1]
FIN=(R(4),R(-7),R(12),R(-3),R(9),R(-14)); SUE=[(-1.75,-3.1),(1.75,-3.1),(.02,-3.5),(1.98,-4.75),(-1.98,-4.7),(.02,-5.1)]
def pesa(t,kg,fe,cr):
    p=vacio(); e=.80+.028*kg; bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=4,radius1=1.0,radius2=.74,depth=1.25,matrix=M.Rotation(pi/4,4,'Z')); me=bpy.data.meshes.new('pesa'); bm.to_mesh(me); bm.free(); o=suave(obj(me,fe)); o.data.transform(M.Diagonal((1.18,.72,1,1))); bisel(o,.09,5); hijo(o,p)
    a=tubo([(.0+.26*cos(x),0,.80+.24*sin(x)) for x in np.linspace(-.6,pi+.6,14)],.075,fe); hijo(a,p); L=t.split('\n'); k=max(len(x) for x in L); inc=atan2(.72*.707*(1.-.74),1.25)
    x=texto(t,min(.46,1.56/(k*.62)),cr,(0,-.72*.707*.90-.012,.13 if len(L)<2 else .15),(pi/2-inc,0,0),'ExtraBold',.014,.004); hijo(x,p); x=texto(f'{kg} kg',.31,cr,(0,-.72*.707*.99-.004,-.36),(pi/2-inc,0,0),'SemiBold',.012,.003); hijo(x,p); p['e']=e; p.scale=(e,)*3; return p
XS=0.; ZB=.62          # piso de la maleta
def arma():
    global PZ,TAB,IM,MAL,MANO,SOM,CAM,LV,LR
    fe=metal((.20,.20,.215),.36,.25); cr=mat((.93,.86,.68),.5); me=metal((.80,.80,.82),.22,.2); go=mat((.03,.03,.033),.6); am=mat((1.,.70,.02),.35,emi=(1.,.66,.02),ef=.35); cas=mat((.015,.42,.42),.24,Coat_Weight=.6,ruido=7,var=.06); fo=mat((.78,.62,.42),.8,ruido=30,var=.12,bump=.2); cu=mat((.20,.075,.03),.45,ruido=12,var=.2)
    plano(40,40,mat((.62,.64,.66),.16,ruido=2.2,var=.05,Coat_Weight=.5),(0,0,0)); plano(40,24,mat((.72,.76,.79),.55),(0,6.5,8),(pi/2,0,0))
    for i in range(-3,4): caja((i*3.1,6.45,6),(.05,.06,14),mat((.35,.38,.40),.4),0)
    # aviso amarillo de aeropuerto
    caja((0,5.6,8.15),(7.0,.35,1.15),am,.06); t=texto('EXCESO DE EQUIPAJE',.60,mat((.02,.02,.02),.5),(0,5.40,8.15),(pi/2,0,0),'ExtraBold',.01,0)
    # tablero de la báscula
    IM=[bpy.data.images.load(os.path.abspath(AS+f't/kg{i}.png')) for i in range(8)]; tm=mat_foto(AS+'t/kg0.png',2.4,False,'EXTEND'); TAB=next(n for n in tm.node_tree.nodes if n.type=='TEX_IMAGE'); caja((0,4.4,6.15),(5.3,.5,1.95),mat((.05,.055,.06),.35),.12); plano(4.8,4.8*34/100,tm,(0,4.13,6.15),(pi/2,0,0)); [cil((x,4.6,0),(x,4.6,5.4),.11,me,24) for x in (-1.9,1.9)]
    # báscula
    caja((0,.2,.20),(6.0,4.4,.40),me,.10); caja((0,.2,.42),(5.6,4.0,.06),go,.03); [cil((-2.6,-1.55+i*.5,.47),(2.6,-1.55+i*.5,.47),.055,me,16,bis=0) for i in range(8)]
    # maleta abierta
    MAL=vacio((XS,0,ZB)); w,d,h,g=4.5,2.75,1.35,.13
    for x in (-1,1): hijo(caja((x*(w/2-g/2),0,h/2),(g,d,h),cas,.06),MAL)
    for y in (-1,1): hijo(caja((0,y*(d/2-g/2),h/2),(w,g,h),cas,.06),MAL)
    hijo(caja((0,0,.06),(w-.1,d-.1,.12),fo,.02),MAL)
    for x in (-1,1): hijo(caja((x*(w/2-g-.03),0,h/2),(.05,d-.3,h-.06),fo,.02),MAL); [hijo(caja((x*(w/2-.10),y*(d/2-.10),.14),(.34,.34,.34),cu,.10),MAL) for y in (-1,1)]
    for y in (-1,1): hijo(caja((0,y*(d/2-g-.03),h/2),(w-.3,.05,h-.06),fo,.02),MAL)
    hijo(caja((0,-d/2-.0,h-.02),(w+.04,.10,.10),me,.03),MAL)
    for x in (-1.35,1.35): hijo(caja((x,-d/2-.05,h-.22),(.42,.10,.30),me,.04),MAL); hijo(caja((x,-d/2-.03,h*.38),(.26,.05,h*.74),cu,.02),MAL)
    a=tubo([(-.62,-d/2-.02,h*.62),(-.60,-d/2-.28,h*.60),(0,-d/2-.34,h*.58),(.60,-d/2-.28,h*.60),(.62,-d/2-.02,h*.62)],.075,cu); hijo(a,MAL)
    T=vacio((0,d/2-.02,h)); hijo(T,MAL); T.rotation_euler=(R(14),0,0)      # tapa hacia atrás
    lh=2.9
    hijo(caja((0,.42,lh/2),(w,.12,lh),cas,.08),T); [hijo(caja((x*(w/2-g/2),.21,lh/2),(g,.46,lh),cas,.06),T) for x in (-1,1)]; hijo(caja((0,.21,lh-g/2),(w,.46,g),cas,.06),T); hijo(caja((0,.33,lh/2),(w-.2,.06,lh-.2),fo,.02),T)
    for s in (-1,1): c=caja((0,.27,lh/2),(.20,.03,3.9),cu,.01,(0,s*R(52),0)); hijo(c,T)
    c=caja((0,.24,lh/2),(.36,.06,.36),me,.04,(0,R(45),0)); hijo(c,T)
    PZ=[pesa(*i[:2],fe,cr) for i in IT]
    MANO=foto(R34+'mano.png',3.25,(0,.1,0),1.0); SOM=fantasma(esfera(.9,mat((.5,.4,.3)))); 
    luz((-6,-7,10),4,1050,(0,0,1.6),(1,.95,.88)); luz((7,-5,7),3,420,(0,0,1.6),(.80,.90,1)); luz((0,3,11),5,420,(0,5,6),(1,.98,.95)); LR=punto((0,3.4,4.6),0,(1,.05,.03),.5); mundo((.62,.68,.76),.55)
    CAM=camara((0,-16.5,7.9),(0,.2,3.05),50,5.6,(0,-.6,2)); MUEVE.extend(PZ+[MAL,MANO,CAM])
REP=[(-1.25,.35,.72,.2),(1.2,.30,.66,-.25),(.0,-.35,.62,.1),(-1.2,-.45,.55,-.35),(1.25,-.5,.52,.3),(.05,.65,.62,-.1)]     # cómo van metidas
def cuadro(t):
    golpe=0
    for i,(p,(n_,k,a)) in enumerate(zip(PZ,IT)):
        e=p['e']; x0,y0,z0,g0=REP[i]; z0+=ZB; d=t-a; sx,sy=SUE[i]; h=.625*e
        if d<0: p.location=(x0,y0,z0+.012*sin(t*22+i*2)*(1 if t<1.6 else .25)); p.rotation_euler=(R(-8)+.05*g0,g0*.8,g0*.6); p.scale=(e,)*3; continue
        up=s5(0,.42,d); x=mix(x0,0,up); y=mix(y0,-1.9,up); z=mix(z0,4.35,up)+.05*sin(d*5); s=mix(e,1.42*(.9+.1*e),up); rz=mix(g0*.6,0,up); ry=mix(g0*.8,0,up)
        if d>.98:
            q=q01((d-.98)/.44); x=mix(0,sx,q); y=mix(-1.9,sy,q); z=4.35+(h-4.35)*q**2.1+.35*sin(pi*q)*(1-q); s=mix(1.42*(.9+.1*e),e,q); ry=FIN[i]*3*q*(1-q)*2; rz=FIN[i]*2*q
            if q>=1: f=d-1.42; z=h+.16*abs(sin(f*9))*exp(-6*f); ry=R(5)*exp(-7*f)*sin(18*f); golpe=max(golpe,k/12*exp(-9*f))
        p.location=(x,y,z); p.rotation_euler=(R(-8)*(1-up),ry,rz); p.scale=(s,)*3
    MAL.scale=(1,1,1+.035*sin(max(0,0))); r=sum(1 for i in IT if t>i[2]+.2); al=[(res(i[2]+.12,t,3.,8)-1)*.05 for i in IT if t>i[2]+.12]; MAL.location=(0,0,ZB+(al[-1] if al else 0)*-1)
    CAM.location=(.05*golpe*sin(t*90),-16.5,7.9+.07*golpe*cos(t*75)); apunta(CAM,(.03*golpe*sin(t*80),.2,3.05))
    u=res(10.35,t,1.5,4.5); MANO.location=(.1,-.55-.35*u,ZB-3.4+3.95*u) if t>10.3 else (0,0,-9); MANO.scale=(1+.42*u,)*3; MANO.rotation_euler=(R(84),R(3)*sin((t-10.4)*2.0) if t>10.4 else 0,0); SOM.location=(0,.3,MANO.location.z+2.2)
    j=0 if r==0 else r; bl=int(t*3)%2 if t<1.5 else 0; TAB.image=IM[7 if (bl and r==0) else j]; LR.data.energy=0 if (r>=3 or bl) else 90
