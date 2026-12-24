"""1 · Aterriza la Airbus 380: la hamburguesa con alas entra por la pista (la mesa de madera), toca, frena y queda servida."""
from base import *
import random
DUR=16.; N=14; MUEVE=[]; AJ=dict(um=.05); OBT=.35
AN=4.5; TOCA,PARA,GUARDA,CAE=3.35,5.7,6.15,6.95
rg=random.Random(4)
def ruta(t):
    """y, z de la base de la hamburguesa (con tren abajo queda a .95), cabeceo"""
    u=q01(t/PARA); y=30*(1-u)**1.75
    if t<TOCA: v=t/TOCA; z=.95+9.6*(1-v)**1.55
    else: z=.95+.42*abs(sin((t-TOCA)*7.2))*exp(-3.6*(t-TOCA))
    if t>GUARDA: z=.95-.32*s5(GUARDA,GUARDA+.4,t); 
    if t>CAE-.28: z=mix(.63,0,ei(CAE-.28,CAE,t,2))
    if t>CAE: z=.16*abs(sin((t-CAE)*9.5))*exp(-7*(t-CAE))
    return y,z
def ala(s,ma,mm):
    """media ala vista de frente: raíz gruesa, punta fina, un poco hacia arriba"""
    P=[]; F=[]
    K=[(0,.0,.30,1.5),(1.6,.10,.22,1.25),(4.0,.36,.13,.85),(6.6,.78,.05,.45),(7.0,1.12,.03,.32)]
    for x,z,g,c in K: P+=[(s*x,-c*.45,z),(s*x,0,z+g),(s*x,c*.8,z+g*.35),(s*x,c*.8,z-g*.25),(s*x,0,z-g*.8)]
    for k in range(len(K)-1):
        for j in range(5): a,b=k*5+j,k*5+(j+1)%5; F.append((a,b,b+5,a+5) if s<0 else (a,a+5,b+5,b))
    F.append(tuple(range(len(P)-5,len(P)))); me=bpy.data.meshes.new('ala'); me.from_pydata(P,[],F); me.update(); o=suave(obj(me,ma)); bisel(o,.03,3,R(50)); r=vacio(); hijo(o,r)
    # motor
    for x,z,g in ((2.35,-.42,.52),(4.55,-.02,.38)):
        m=torno([(0,-.55*g),(.16*g,-.5*g),(.2*g,-.2*g),(.86*g,-.25*g),(.98*g,-.62*g),(1.06*g,-.6*g),(1.12*g,-.3*g),(1.08*g,.8*g),(.8*g,1.5*g),(0,1.5*g)],ma,48,nom='motor'); m.rotation_euler=(-pi/2,0,0); m.location=(s*x,-.75,z); hijo(m,r)
        an=torno([(.96*g,0),(1.04*g,-.06*g),(1.13*g,0),(1.06*g,.10*g),(.96*g,.06*g)],mm,48); an.rotation_euler=(-pi/2,0,0); an.location=(s*x,-.75-.60*g,z); hijo(an,r)
        fo=cil((s*x,-.75-.18*g,z),(s*x,-.75-.10*g,z),.9*g,NEG,40,bis=0); hijo(fo,r)
        for k in range(14): a=k*2*pi/14; q=caja((s*x+.52*g*cos(a),-.75-.24*g,z+.52*g*sin(a)),(.70*g,.03,.13*g),mm,0,(R(25),-a,0)); hijo(q,r)
        pi_=cil((s*x,-.2,z+.3*g),(s*x,.2,z+g*1.15),.10,ma,16); hijo(pi_,r)
    pu=esfera(.13,emision((1,.06,.05) if s<0 else (.05,1,.25),26),(s*7.0,-.2,1.15)); hijo(pu,r); return r,pu
def arma():
    global AV,HB,AL,TR,FARO,PIS,CAM,NEG,FL
    NEG=mat((.015,.015,.02),.5); ma=mat((.82,.83,.86),.22,.15,Coat_Weight=.7,Coat_Roughness=.08); mm=metal((.75,.75,.78),.18,.1)
    # pista: la madera real de la mesa, repetida hacia el fondo
    mw=mat((1,1,1),.38,n='pista',Coat_Weight=.25,Coat_Roughness=.32); w=Nodo(mw); tc=w.n('ShaderNodeTexCoord'); mp=w.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.105,.079,1); mp.inputs['Rotation'].default_value=(0,0,0); mp.inputs['Location'].default_value=(.5,.18,0); w.l(tc.outputs['Object'],mp.inputs[0]); i=w.img(AS+'mesa_recta.jpg',mp.outputs[0],'MIRROR'); hs=w.n('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.82; hs.inputs['Value'].default_value=1.15; w.l(i.outputs[0],hs.inputs['Color']); w.l(hs.outputs[0],w.p.inputs['Base Color'])
    caja((0,44,-.25),(9.4,116,.5),mw,.06)
    pi_=mat((.93,.91,.86),.55)
    for k in range(16): plano(.34,2.6,pi_,(0,6.5+k*6,.006))
    for s in (-1,1):
        for k in range(4): plano(.42,4.4,pi_,(s*(1.35+.85*k),13.5,.006))
        plano(.12,110,pi_,(s*4.35,46,.006))
    plano(260,260,mat((.012,.02,.016),.9,ruido=.4,var=.5),(0,90,-.5))
    # luces de borde: cada una con su material para que corran hacia la cámara
    PIS=[]; ba=mat((.05,.05,.06),.4)
    for s in (-1,1):
        for k in range(19):
            e=emision((1,.74,.36),6); o=esfera(.13,e,(s*4.95,-1.5+k*3.6,.22),20); cil((s*4.95,-1.5+k*3.6,-.3),(s*4.95,-1.5+k*3.6,.14),.10,ba,16); PIS.append((k,e.node_tree.nodes['Emission'] if 'Emission' in e.node_tree.nodes else next(n for n in e.node_tree.nodes if n.type=='EMISSION'))); o.visible_shadow=False
            if k<5: punto((s*4.75,-1.5+k*3.6,.5),26,(1,.70,.34),.15)
    for x in np.linspace(-4.2,4.2,9): esfera(.10,emision((.10,1,.30),14),(x,70,.2),12)
    # montañas y cielo
    for d,h,c,se in ((120,13,(.030,.030,.075),1),(105,8,(.016,.018,.045),7)):
        r=random.Random(se); X=np.linspace(-90,90,70); f=[r.uniform(0,6.28) for _ in range(5)]; Z=[h*(.62+.26*sin(x*.045+f[0])+.16*sin(x*.11+f[1])+.07*sin(x*.31+f[2])+.03*sin(x*.9+f[3])) for x in X]; me=bpy.data.meshes.new('mo'); me.from_pydata([(x,d,-2) for x in X]+[(x,d,z) for x,z in zip(X,Z)],[],[(k,k+1,k+71,k+70) for k in range(69)]); obj(me,emision(c,1.))
        if se==7:
            for _ in range(70): x=r.uniform(-60,60); z=h*(.62+.26*sin(x*.045+f[0])+.16*sin(x*.11+f[1]))*r.uniform(.12,.75); esfera(r.uniform(.05,.12),emision((1,r.uniform(.55,.85),.35),r.uniform(3,9)),(x,d-1,z),8)
    mc=bpy.data.materials.new('cielo'); mc.use_nodes=True; w=Nodo(mc); w.t.nodes.remove(w.p); tc=w.n('ShaderNodeTexCoord'); sp=w.n('ShaderNodeSeparateXYZ'); w.l(tc.outputs['UV'],sp.inputs[0]); rp=w.rampa(sp.outputs[1],[(.0,(.55,.16,.20)),(.16,(.34,.08,.26)),(.38,(.085,.035,.20)),(.8,(.018,.018,.07))]); e=w.n('ShaderNodeEmission'); w.l(rp,e.inputs[0]); w.l(e.outputs[0],w.o.inputs[0]); plano(240,80,mc,(0,130,38),(pi/2,0,0))
    for _ in range(150): z=rg.uniform(18,70); esfera(rg.uniform(.05,.13),emision((.9,.92,1),rg.uniform(2,8)),(rg.uniform(-60,60),126,z),6)
    # el avión: la foto real de la Airbus en el centro
    AV=vacio(); HB=foto(R35+'hamburguesa.png',AN,(0,0,0),1.0); hijo(HB,AV); AL=[]
    for s in (-1,1): r,p=ala(s,ma,mm); r.location=(s*1.55,.35,1.75); hijo(r,AV); AL.append((s,r,p))
    col=vacio((0,.9,3.1)); me=bpy.data.meshes.new('cola'); me.from_pydata([(-.09,0,0),(.09,0,0),(.05,.9,2.6),(-.05,.9,2.6),(-.09,1.9,0),(.09,1.9,0),(.05,1.7,2.6),(-.05,1.7,2.6)],[],[(0,1,2,3),(5,4,7,6),(1,5,6,2),(4,0,3,7),(3,2,6,7)]); o=obj(me,mat((.68,.02,.16),.25,Coat_Weight=.8)); hijo(o,col); hijo(col,AV); AL.append((0,col,None))
    TR=vacio(); hijo(TR,AV); go=mat((.02,.02,.022),.7)
    for x in (-1.25,1.25):
        hijo(cil((x,.25,.45),(x,.25,-.6),.075,mm,20),TR)
        for dx in (-.17,.17): c=cil((x+dx-.11,.25,-.62),(x+dx+.11,.25,-.62),.33,go,40); hijo(c,TR); hijo(cil((x+dx-.12,.25,-.62),(x+dx+.12,.25,-.62),.15,mm,24),TR)
    FARO=[]
    for x in (-1.75,1.75): f=esfera(.17,emision((1,.96,.86),60),(x,-.35,1.55),20); hijo(f,AV); f.visible_shadow=False; FARO.append(f)
    global LZ; LZ=[luz((x,-1.0,1.6),.3,1,(x*1.2,-14,-1),(1,.95,.85)) for x in (-1.75,1.75)]
    for l in LZ: hijo(l,AV)
    # sombra de la hamburguesa y luz de estudio cálida para la madera cuando se queda servida
    global SO; SO=caja((0,.05,.45),(3.1,.7,.9),NEG,.3); fantasma(SO); hijo(SO,AV)
    global KEY; KEY=luz((-5,-9,9),4,900,(0,0,1),(1,.84,.62)); luz((6,-8,5),3,260,(0,0,1),(.75,.45,1)); luz((0,8,10),7,700,(0,1,0),(.60,.42,1)); mundo((.16,.12,.30),.55)
    CAM=camara((0,-15.2,2.55),(0,0,2.62),46); MUEVE.extend([AV,CAM]+[r for _,r,_ in AL]+[TR])
def cuadro(t):
    y,z=ruta(max(0,t)); g=max(0,1-t/TOCA); AV.location=(.55*sin(t*1.9)*g,y,z); AV.rotation_euler=(R(5)*g,R(5.5)*sin(t*2.3+.6)*g,0)
    c=1-s5(GUARDA,GUARDA+.62,t); c=max(.0001,c)
    for s,r,p in AL: r.scale=(c,c,c) if s==0 else (c,.4+.6*c,.4+.6*c); r.hide_render=c<.02
    for s,r,p in AL:
        for h in r.children_recursive: h.hide_render=c<.02
        if p: p.hide_render=c<.02 or (t*1.7+(.3 if s>0 else 0))%1>.55
    k=1-s5(GUARDA+.1,GUARDA+.5,t); TR.scale=(1,1,max(.0001,k)); TR.location=(0,0,.35*(1-k))
    for h in TR.children_recursive: h.hide_render=k<.05
    f=1-s5(PARA-.4,GUARDA,t)
    for h in FARO: h.scale=(max(.001,f),)*3; h.hide_render=f<.02
    for l in LZ: l.data.energy=170*f
    KEY.data.energy=mix(260,1300,s5(PARA-.6,CAE,t))
    s=.05*exp(-5*(t-TOCA))*sin((t-TOCA)*46) if t>TOCA else 0; s+=.07*exp(-6*(t-CAE))*sin((t-CAE)*50) if t>CAE else 0; CAM.location=(0,-15.2,2.55+s)
    for k,e in PIS: e.inputs[1].default_value=(3+26*max(0,1-abs(((t*1.55-(18-k)/19)%1)-.5)*5)) if t<CAE else 9
def estado(t): return [round(t*FPS)] if t<8.3 else [0]
