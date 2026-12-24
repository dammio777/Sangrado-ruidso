"""10 · Cámara de seguridad: un ovni se lleva la Torre, la prueba y devuelve la coca vacía con una nota."""
from base import *
import random
DUR=16.; N=14; MUEVE=[]; AJ=dict(um=.06,transp=12)
rg=random.Random(4); Z0=-3.1
def arma():
    global TOR,FAN,VAC,NOT,OV,HAZ,FOCO,BOM,LB,LUCES,CAM,LG,TOR2
    ma=madera(.13,.3,(.5,.5),1.0,.36,.95,'mesa_recta.jpg'); ps=mat((.16,.20,.055),.9,ruido=3.5,var=.5,bump=.8); pi_=mat((.012,.030,.022),.9); mt=metal((.70,.72,.76),.20,.2); os_=mat((.03,.03,.035),.3,.6)
    plano(80,80,ps,(0,8,Z0)); cil((0,0,-.30),(0,0,0),2.75,mat((.27,.115,.04),.5,ruido=6,var=.35),96,bis=.05); cil((0,0,0),(0,0,.004),2.71,ma,96,bis=0); cil((0,0,Z0+.3),(0,0,-.3),1.15,mat((.30,.17,.08),.6,ruido=5,var=.3),48); cil((0,0,Z0),(0,0,Z0+.3),2.5,mat((.30,.17,.08),.6,ruido=5,var=.3),64)
    # pinos del fondo
    for i in range(26):
        x=-15+30*(i+.5)/26+rg.uniform(-.5,.5); y=rg.uniform(13,21); h=rg.uniform(6.5,11.5); w=h*.20
        for k in range(7):
            u=k/7; bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=18,radius1=w*(1-u)**.8*1.1+.15,radius2=.04,depth=h*.27)
            for v in bm.verts:
                if v.co.z<0: v.co.z-=rg.uniform(0,.35); v.co.x*=rg.uniform(.75,1.15); v.co.y*=rg.uniform(.75,1.15)
            me=bpy.data.meshes.new('pino'); bm.to_mesh(me); bm.free(); obj(me,pi_,(x,y,Z0+h*(.16+.80*u)))
    es=emision((.85,.90,1.),1.6)
    for i in range(70): esfera(rg.uniform(.018,.045),es,(rg.uniform(-14,14),30,rg.uniform(7,21)),8)
    # mesas del fondo y guirnaldas
    for x,y in ((-4.8,6.5),(4.6,7.5)): cil((x,y,Z0+1.5),(x,y,Z0+1.7),1.7,ma,48); cil((x,y,Z0),(x,y,Z0+1.5),.6,ma,32)
    BOM=mat((.10,.07,.045),.2,emi=(1.,.62,.26),ef=22); ca=mat((.015,.015,.015),.7); LB=[]
    for ya,z0,am in ((4.5,3.3,1.0),(8.5,3.9,1.1)):
        P=[(-9+18*u,ya,z0-am*4*u*(1-u)) for u in np.linspace(0,1,15)]; tubo(P,.03,ca)
        for u in np.linspace(.03,.97,15): x=-9+18*u; z=z0-am*4*u*(1-u); cil((x,ya,z-.02),(x,ya,z-.18),.05,ca,10,bis=0); esfera(.125,BOM,(x,ya,z-.28),16)
        LB.append(luz((0,ya-.4,z0-.9),9,0,(0,0,-1),(1.,.66,.34),.5))
    for x in (-6.6,6.6): cil((x,4.5,Z0),(x,4.5,3.2),.07,ca,16)
    # ovni
    OV=vacio((0,0,0)); d=torno([(0,-.34),(.75,-.34),(.80,-.30),(1.35,-.26),(2.35,-.05),(2.72,.05),(2.76,.10),(2.70,.15),(2.2,.24),(1.45,.42),(1.12,.50),(0,.50)],mt,128); hijo(d,OV)
    v=mat((.10,.42,.40),.06,n='cupula',Coat_Weight=1.,emi=(.10,.85,.70),ef=.35); c=torno([(1.10,.48)]+[(1.10*cos(a),.48+.92*sin(a)) for a in np.linspace(.05,pi/2-.01,20)]+[(0,1.40)],v,96); hijo(c,OV); hijo(torno([(1.05,.44),(1.22,.44),(1.22,.54),(1.05,.56)],os_,96),OV)
    LUCES=[]
    for i in range(16):
        a=2*pi*i/16; m=mat((.9,.9,.9),.2,emi=((1.,.30,.10),(.15,1.,.55),(.35,.55,1.))[i%3],ef=8); e=esfera(.15,m,(2.62*cos(a),2.62*sin(a),-.02),16); hijo(e,OV); LUCES.append(m)
    ab=emision((.55,1.,.80),9,'boca'); LG=ab; b=cil((0,0,-.40),(0,0,-.33),.72,ab,64,bis=0); hijo(b,OV)
    # haz de luz: cono que se desvanece hacia abajo y en los bordes
    m=bpy.data.materials.new('haz'); m.use_nodes=True; w=Nodo(m); w.t.nodes.remove(w.p); tc=w.n('ShaderNodeTexCoord'); sx=w.n('ShaderNodeSeparateXYZ'); w.l(tc.outputs['Generated'],sx.inputs[0]); lw=w.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; iv=w.n('ShaderNodeMath',operation='SUBTRACT'); iv.inputs[0].default_value=1; w.l(lw.outputs['Facing'],iv.inputs[1]); pw=w.n('ShaderNodeMath',operation='POWER'); w.l(iv.outputs[0],pw.inputs[0]); pw.inputs[1].default_value=1.6; mr=w.n('ShaderNodeMapRange'); w.l(sx.outputs[2],mr.inputs[0]); mr.inputs['To Min'].default_value=.18; mr.inputs['To Max'].default_value=.62; mu=w.n('ShaderNodeMath',operation='MULTIPLY'); w.l(pw.outputs[0],mu.inputs[0]); w.l(mr.outputs[0],mu.inputs[1]); fz=w.n('ShaderNodeMath',operation='MULTIPLY',name='fuerza'); w.l(mu.outputs[0],fz.inputs[0]); fz.inputs[1].default_value=0; e=w.n('ShaderNodeEmission'); e.inputs[0].default_value=(.40,1.,.72,1); w.l(fz.outputs[0],e.inputs[1]); tr=w.n('ShaderNodeBsdfTransparent'); ad=w.n('ShaderNodeAddShader'); w.l(tr.outputs[0],ad.inputs[0]); w.l(e.outputs[0],ad.inputs[1]); w.l(ad.outputs[0],w.o.inputs[0]); HAZ=fz
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=False,segments=96,radius1=1.75,radius2=.70,depth=4.95); me=bpy.data.meshes.new('haz'); bm.to_mesh(me); bm.free(); k=suave(obj(me,m,(0,0,-.36-2.475))); hijo(k,OV); k.visible_shadow=False; k.visible_diffuse=False; k.visible_glossy=False
    l=bpy.data.lights.new('foco','SPOT'); l.energy=0; l.color=(.45,1.,.72); l.spot_size=R(42); l.spot_blend=.35; l.shadow_soft_size=.35; FOCO=bpy.data.objects.new('foco',l); co.objects.link(FOCO); FOCO.location=(0,0,-.45); FOCO.parent=OV
    # platos
    TOR=foto(R36+'torre.webp',3.25,(0,-.3,0),1.,(R(76),0,0)); FAN=fantasma(torno([(0,.02),(.88,.02),(1.36,.85),(1.36,1.1),(0,1.8)],mat((.5,.5,.45)),48)); TOR2=TOR['h']
    es_=mat((.93,.92,.88),.16,Coat_Weight=.8); ng=mat((.012,.012,.012),.2,Coat_Weight=.8); VAC=vacio(); hijo(torno([(0,0),(.80,0),(.86,.05),(1.02,.30),(1.20,.80),(1.25,.98),(1.21,.98),(1.15,.80),(.97,.33),(.80,.10),(0,.08)],es_,96),VAC); hijo(torno([(1.19,.95),(1.29,.95),(1.31,.99),(1.29,1.04),(1.19,1.04)],ng,96),VAC)
    nm=mat((1,1,1),.8,n='nota'); w=Nodo(nm); i=w.img(AS+'t/nota.png'); w.l(i.outputs[0],w.p.inputs['Base Color']); w.l(i.outputs[0],w.p.inputs['Emission Color']); w.p.inputs['Emission Strength'].default_value=.22; NOT=plano(2.75,2.06,nm); s=NOT.modifiers.new('s','SOLIDIFY'); s.thickness=.015
    luz((-9,-8,10),6,430,(0,0,0),(.55,.70,1.)); luz((7,-9,6),4,190,(0,0,0),(1.,.80,.58)); luz((0,-7,1.2),3,22,(0,0,1),(1,.9,.8)); luz((-4,-3,12),5,520,(0,0,5),(.62,.78,1.)); mundo((.028,.048,.10),.9)
    CAM=camara((0,-14.2,6.7),(0,0,1.62),42,9.,(0,-.3,.8)); MUEVE.extend([TOR,OV,VAC,NOT])
def cuadro(t):
    # guirnaldas
    f=1.
    if .95<t<1.9: f=(1,.1,.9,.05,1,.25,.0,.8,.1,.6)[int((t-.95)/.95*10)]
    if t>=1.9: f=.03
    if t>12.75: d=t-12.75; f=.1 if d<.08 else .9 if d<.16 else .15 if d<.26 else 1.
    BOM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.02+22*f
    for l in LB: l.data.energy=330*f
    # ovni: baja, se queda, se va
    z=4.95+9*(1-(1-exp(-2.6*max(0,t-2.35))*cos(2*pi*.42*max(0,t-2.35))))
    if t<2.35: z=14
    x=.10*sin(t*1.7); g=.05*sin(t*1.3); ro=t*1.1
    if 8.35<t<10.2: k=sin((t-8.35)/1.85*pi); x+=.16*k*sin(t*21); z+=.10*k*sin(t*26); g+=.05*k*sin(t*19)
    if t>12.25: u=ei(12.25,12.85,t,2.6); z+=16*u; x+=6*u; g-=.5*u
    OV.location=(x,.1,z); OV.rotation_euler=(R(9)+g*.6,g,ro)
    for i,m in enumerate(LUCES): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.5+13*max(0,sin(t*(16 if 8.35<t<10.2 else 6)-i*2*pi/8))**3
    h=ss(4.15,4.35,t)*(1-ss(8.15,8.35,t))+ss(10.3,10.42,t)*(1-ss(11.75,11.95,t)); h*=.90+.10*sin(t*47); HAZ.inputs[1].default_value=.62*h; FOCO.data.energy=2600*h; LG.node_tree.nodes['Emission'].inputs[1].default_value=.6+9*h
    TOR.active_material.node_tree.nodes['luzfoto'].inputs[1].default_value=min(1.,.40+.60*max(f,.85*h)); TOR.active_material.node_tree.nodes['Mix'].inputs[7].default_value=(1-.22*h,1.,1-.10*h,1)
    # la Torre sube, se resbala, vuelve a subir
    a=0.
    if t>4.95: a=1.15*s5(4.95,5.75,t)
    if t>5.85: a=1.15*(1-ei(5.85,6.15,t,2))
    if t>6.45: a=5.1*ei(6.45,8.15,t,1.9)
    tm=.045*sin(t*61)*(ss(4.3,4.5,t)*(1-ss(4.9,5.0,t))+ss(6.15,6.2,t)*exp(-9*max(0,t-6.15))); fl=q01(a/.4); k=1-.62*ss(3.3,4.7,a)
    if t>8.15: TOR.location=(0,0,-60); FAN.location=(0,0,-60)
    else: TOR.location=(tm+.07*sin(t*3.1)*fl,-1.0+1.0*q01(a/4),a+abs(tm)*.5); TOR.rotation_euler=(R(76),R(8)*sin(t*2.6)*fl+tm*.8,0); TOR.scale=(k,k,k); FAN.location=(0,-.1,a+.02); FAN.scale=(k,k,k)
    # la coca vacía cae y queda bailando
    if t<10.55: VAC.location=(0,0,-60); VAC.rotation_euler=(0,0,0)
    else:
        d=t-10.55; c=.52; zz=4.6*(1-(d/c)**2) if d<c else .55*abs(sin((d-c)*6.2))*exp(-3.2*(d-c)); w=exp(-2.1*max(0,d-c)); VAC.scale=(1.18,)*3; VAC.location=(-.62*q01(d/c),.25*q01(d/c),max(0,zz)+.10*w*(d>=c)); VAC.rotation_euler=(R(14)*w*cos(d*17) if d>=c else R(20)*sin(d*6),R(14)*w*sin(d*17) if d>=c else R(12),d*2)
    # la nota baja planeando y queda recostada
    if t<11.05: NOT.location=(0,0,-60)
    else: u=eo(11.05,12.35,t,2.2); q=1-u; NOT.location=(1.2+.9*q*sin(t*7),-1.95-.2*q,.70+3.9*q); NOT.rotation_euler=(R(52)+R(35)*q*sin(t*8),R(18)*q*cos(t*7),R(-9)+.8*q*sin(t*5))
