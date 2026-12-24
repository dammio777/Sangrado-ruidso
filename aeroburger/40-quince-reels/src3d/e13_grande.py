"""5 · «Yo solo pedí una hamburguesita»: la mesa tiembla tres veces y cae la Airbus 380."""
from base import *
import random
DUR=15.; N=16; MUEVE=[]; AJ=dict(um=.05); OBT=.35
TEM=[2.15,3.05,3.85]; CAE=4.75; AN=5.3
def arma():
    global HB,PA,JU,CH,CAM,SO,SM,POL
    caja((0,-2.6,-.25),(17,20.6,.5),madera(.16,0,(.5,.3),.9,.34,.85,'mesa_recta.jpg'),.05); p=plano(17,17*16/9*.62,mat_foto(AS+'x/salon_borroso.jpg',.62,False,'EXTEND'),(0,9,5.2),(pi/2,0,0)); p.visible_shadow=False
    HB=foto(R35+'hamburguesa.png',AN,(0,-.2,14),1.); CH=foto(R34+'airbus.png',1.55,(0,-.5,0),1.); PA=foto(R36+'papas.webp',1.75,(-2.0,.9,0),1.); JU=foto(AS+'x/jugo.png',1.12,(2.05,.9,0),1.)
    ne=mat((.02,.02,.02),.5); SO=caja((0,0,0),(1,.2,1),ne,.1); fantasma(SO); SM=[]
    for w,h,l in ((1.2,.75,(0,-.35,.42)),(1.25,1.9,(-2.0,1.0,1.05)),(.72,1.6,(2.05,1.0,.9))): c=caja(l,(w,.3,h),ne,.1); fantasma(c); SM.append((c,l))
    luz((-5,-7,8),4,820,(0,0,1.6),(1,.86,.66)); luz((5.5,-6,5),2.6,300,(0,0,2),(1,.55,.75)); luz((0,5,8.5),6,650,(0,0,1.5),(1,.72,.45)); luz((0,-9,2.2),5,110,(0,0,2),(1,.95,.9)); mundo((.30,.22,.20),.55)
    # polvo de harina que sale por los lados cuando cae
    rg=random.Random(3); m=mat((.95,.90,.82),.9,emi=(1,.92,.8),ef=.25,Alpha=.5); POL=[]
    for k in range(0): o=esfera(1,m,(0,0,-5),8); o.visible_shadow=False; s=rg.choice((-1,1)); POL.append((o,s*rg.uniform(1.2,2.6),rg.uniform(-.6,.5),s*rg.uniform(2,7),rg.uniform(.8,3.4),rg.uniform(.02,.055)))
    CAM=camara((0,-17.0,5.0),(0,0,2.35),56); MUEVE.extend([HB,CH,PA,JU,CAM])
def salto(t,a,t0,w=13,d=6): k=t-t0; return a*abs(sin(k*w))*exp(-d*k) if k>0 else 0
def cuadro(t):
    g=[.06,.13,.22]; q=0; s=0
    for a,t0 in zip(g,TEM):
        q+=salto(t,a,t0); 
        if t>t0: s+=a*.34*exp(-6*(t-t0))*sin((t-t0)*52)
    if t>CAE: s+=.20*exp(-4.6*(t-CAE))*sin((t-CAE)*46)
    CAM.location=(0,-17.0,5.0+s)
    CH.location=(0,-.5,q*1.1); CH.rotation_euler=(pi/2,.05*sin(t*31)*min(1,q*8),0)
    k=max(0,t-CAE); CH.hide_render=t>CAE-.02
    big=salto(t,1.15,CAE,5.2,3.0); PA.location=(-2.0-.42*s5(0,.5,k),.9,q+big); PA.rotation_euler=(pi/2,-.16*sin(k*9)*exp(-3*k),0); JU.location=(2.05+.52*s5(0,.5,k),.9,q*.8+big*.7); JU.rotation_euler=(pi/2,.12*sin(k*10)*exp(-3*k),0)
    if t<CAE: z=mix(13,0,ei(CAE-.42,CAE,t,2)); HB.scale=(1,1,1)
    else: z=.42*abs(sin(k*7.6))*exp(-5*k); e=.11*exp(-8*k)*cos(k*27); HB.scale=(1+e,1,1-e)
    HB.location=(0,-.2,z); HB.hide_render=t<CAE-.43
    # la sombra crece antes de caer
    u=ss(CAE-1.0,CAE,t); SO.location=(0,.0,z*.35+AN*.42 if t>CAE-.4 else 9-3*u); SO.scale=(AN*.72*max(.05,u),3 if t>CAE-.4 else 2+8*u,AN*.78 if t>CAE-.4 else .2); SO.hide_render=t<CAE-1.0
    for (c,l),h in zip(SM,(q,q+big,q*.8+big*.7)): c.location=(l[0]+(0 if l[0]==0 else (-.42 if l[0]<0 else .52)*s5(0,.5,k)),l[1],l[2]+h)
    SM[0][0].hide_render=t>CAE
    for o,x,y,vx,vz,r in POL:
        o.hide_render=not 0<k<1.5; d=(1-exp(-2.6*k))/2.6; o.location=(x+vx*d,y,max(.03,.1+vz*d-1.6*k*k)); e=r*(1-.6*q01(k/1.5)); o.scale=(e,e,e)
def estado(t): return [round(t*FPS)] if t<7.3 else [-1]
