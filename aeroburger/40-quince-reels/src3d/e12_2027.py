"""10 · 2026 → 2027: cuenta atrás, el 6 gira y queda 7, la hamburguesa cae y ocupa el lugar del 0. Al final queda sola en la mesa."""
from base import *
import random
DUR=16.; N=16; MUEVE=[]; AJ=dict(um=.05); OBT=.35
GIRA,CAE,SALE,BAJA=3.45,4.15,10.0,10.75; AL=2.72; X=1.32
rg=random.Random(8)
def fondo_local(z=5.2,d=9,w=17,f=.62):
    """el salón real, desenfocado, detrás de la mesa"""
    p=plano(w,w*16/9*.62,mat_foto(AS+'x/salon_borroso.jpg',f,False,'EXTEND'),(0,d,z),(pi/2,0,0)); p.visible_shadow=False; return p
def arma():
    global D,HB,CONF,CAM,FU,CER
    oro=mat((1.0,.62,.16),.20,1,Coat_Weight=.5,Coat_Roughness=.05); bl=mat((.93,.92,.90),.25,Coat_Weight=.6); mg=mat((.72,.02,.20),.25,Coat_Weight=.7)
    caja((0,-2.6,-.25),(16,20.6,.5),madera(.16,0,(.5,.3),.9,.34,.85,'mesa_recta.jpg'),.05); fondo_local()
    D={}
    for n,t,x,z,m in (('a','2',-X,1,oro),('b','0',X,1,oro),('c','2',-X,0,oro),('d6','6',X,0,oro),('d7','7',X,0,mg)):
        o=texto(t,3.62,m,(0,0,0),(pi/2,0,0),'Black',.34,.05); e=vacio((x,0,z*AL+AL/2+.02)); hijo(o,e); D[n]=(e,o,z)
        bpy.context.view_layer.update(); bb=[V(q) for q in o.bound_box]; o.location=(-(min(q.x for q in bb)+max(q.x for q in bb))/2,0,-(min(q.y for q in bb)+max(q.y for q in bb))/2)
    HB=foto(R35+'hamburguesa.png',2.95,(X,-.1,AL),1.); global SO; SO=caja((0,.1,.42),(.62,.16,.7),mat((.02,.02,.02),.5),.1); fantasma(SO)
    # confeti
    CO=[mat(c,.35,Coat_Weight=.4) for c in ((1,.68,.12),(.85,.04,.25),(.95,.95,.92),(.10,.62,.36),(.10,.42,.9))]; CONF=[]
    for k in range(150):
        o=plano(rg.uniform(.07,.13),rg.uniform(.11,.2),CO[k%5]); a=rg.uniform(0,2*pi); v=rg.uniform(1.4,5.2); CONF.append((o,(X*.6+rg.uniform(-.4,.4),rg.uniform(-.6,.8),AL+rg.uniform(.2,1.4)),(v*cos(a)*.85,-abs(v*sin(a))*.5+rg.uniform(-.2,1.1),rg.uniform(3.6,8.6)),(rg.uniform(2,9),rg.uniform(2,9),rg.uniform(1,6)),rg.uniform(1.0,2.0),rg.uniform(0,6.28)))
    luz((-5,-7,8),4,820,(0,0,2.4),(1,.86,.66)); luz((5.5,-6,5),2.6,330,(0,0,2.5),(1,.55,.75)); luz((0,5,8.5),6,650,(0,0,2.5),(1,.72,.45)); luz((0,-9,2.2),5,120,(0,0,2.4),(1,.95,.9)); mundo((.30,.22,.20),.55)
    CAM=camara((0,-17.0,5.0),(0,0,2.35),56); MUEVE.extend([e for e,_,_ in D.values()]+[HB,CAM])
def cuadro(t):
    b=[]                                                      # latido de la cuenta atrás
    lat=.035*exp(-9*((t-.05)%.68)) if t<GIRA else 0
    for n,(e,o,z) in D.items():
        x=-X if n in 'ac' else X; y0=0; zz=z*AL+AL/2+.02; r=0; s=1+lat; vis=True
        if n=='d6': r=pi*s5(GIRA,GIRA+.30,t); vis=t<GIRA+.15
        if n=='d7': r=-pi*(1-s5(GIRA,GIRA+.30,t)) ; vis=t>=GIRA+.15; s*=1+.10*exp(-6*max(0,t-GIRA-.3))*sin(max(0,t-GIRA-.3)*22)
        if n=='b':                                          # la hamburguesa lo saca volando
            u=max(0,t-CAE+.04); e.location=(x+6.4*u,y0+1.5*u,zz+3.2*u-9*u*u); e.rotation_euler=(1.5*u,5.2*u,0); vis=u<1.2; s=1
        else:
            if t>CAE: k=t-CAE; zz+= (.10 if z==0 else .16)*abs(sin(k*11))*exp(-6.5*k)
            u=max(0,t-SALE-{'a':0,'c':.10,'d6':.0,'d7':.05}[n]); dx=(-1 if x<0 else 1); e.location=(x+dx*(9*u*u+1.4*u),y0,zz+.5*sin(min(pi,u*6))); e.rotation_euler=(0,dx*1.4*u,r); vis=vis and u<1.3
        e.scale=(s,s,s); o.hide_render=not vis
    # hamburguesa
    if t<CAE: k=ei(CAE-.55,CAE,t,2); z=mix(9.5,AL,k); HB.scale=(1,1,1)
    else: k=t-CAE; z=AL+.34*abs(sin(k*8.6))*exp(-4.8*k); q=.10*exp(-9*k)*cos(k*30); HB.scale=(1+q,1,1-q)
    x=X; e=1.
    if t>SALE: u=s5(SALE+.15,BAJA,t); x=mix(X,0,u); z=mix(AL,0,ei(SALE+.25,BAJA,t,2))+.9*sin(pi*q01((t-SALE)/(BAJA-SALE)))*(1 if t<BAJA else 0); e=mix(1,1.52,u); HB.scale=(e,e,e)
    if t>BAJA: k=t-BAJA; z=.20*abs(sin(k*9))*exp(-6*k); q=.05*exp(-8*k)*cos(k*28); HB.scale=(e*(1+q),e,e*(1-q))
    HB.location=(x,-.1,z); HB.rotation_euler=(pi/2,.10*sin(t*3)*(1-q01((t-CAE)*4)) if t<CAE+.3 else 0,0); HB.hide_render=t<CAE-.56
    w=2.95*e; SO.location=(x,.12,z+w*.40); SO.scale=(w*1.15,3,w*1.05); SO.hide_render=HB.hide_render
    for o,p,v,g,vi,f in CONF:
        u=t-CAE; o.hide_render=u<0
        if u<0: continue
        d=(1-exp(-1.15*u))/1.15; zc=p[2]+v[2]*d-vi*1.25*max(0,u-d*.9)*1.0-.25*u*u*0
        fl=zc<.03; zc=max(.02,zc); o.location=(p[0]+v[0]*d+.18*sin(u*2.2+f)*(0 if fl else 1),p[1]+v[1]*d,zc); o.rotation_euler=(0,0,f) if fl else (g[0]*u+f,g[1]*u,g[2]*u); o['s']=fl
    s=.09*exp(-6*(t-CAE))*sin((t-CAE)*50) if t>CAE else 0; s+=.06*exp(-6*(t-BAJA))*sin((t-BAJA)*50) if t>BAJA else 0; CAM.location=(0,-17.0,5.0+s)
def estado(t): return [round(t*FPS)] if (t<8.6 or SALE-.1<t<12.4) else [-1 if t<SALE else -2]
