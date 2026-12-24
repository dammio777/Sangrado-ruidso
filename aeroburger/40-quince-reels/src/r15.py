"""15 · Haz captura: tu vuelo de hoy. El pasabordo cambia 15 veces por segundo; lo que quede en la captura es tu plan. 30 cps."""
from comun import *; fps(30); DUR=15.5; TS=12.42      # TS: empieza a frenar (el último cae a los 13,54)
P41=AB+'/41-historias-diarias/assets/p/'
# solo fotos completas y buenas (sin recortes): nombre, foto, centro vertical y ancho del encuadre (0-1)
D=[('Airbus 380','f_airbus2',.47,1.),('CTA','f_cta',.50,1.),('Pilatus','f_pilatus',.52,1.),('Costillas','f_costillas',.56,.96),('Torre de Control','f_torre',.545,.98),('Hércules','f_herc2',.60,1.)]
CON=['Tu mejor amigo','Tu mamá','Tu crush','Tu ex 😳','El del grupo que nunca llega','Tu perro','Tu vecina','Tu jefe','Tu primo','Nadie: todo para ti']; PAGA=['Tú','La otra persona','El último en llegar','Quien lea esto','Tu mamá','Mitad y mitad','El de la idea','El más hambriento']
SIL=['Terraza','Barra','Al lado de la luna','Bajo los bombillos','Junto al biplano','Donde te vea el perro']; DIA=['Este sábado','Este domingo','El viernes','Este finde']
EMC={'Tu ex 😳':('Tu ex','1f631'),'Tu perro':('Tu perro','1f415'),'Tu crush':('Tu crush','1f60b')}
@functools.lru_cache(1)
def orden():
    r=np.random.default_rng(27); o=[]; u=-1
    for k in range(400):
        d=int(r.integers(len(D))); 
        while d==u: d=int(r.integers(len(D)))
        u=d; o.append((d,int(r.integers(len(CON))),int(r.integers(len(PAGA))),int(r.integers(len(SIL))),int(r.integers(len(DIA))),int(r.integers(1,28)),'ABCDEF'[int(r.integers(6))],int(r.integers(100,999))))
    o=[(d,co,0 if CON[co].startswith('Nadie') else pa,*z) for d,co,pa,*z in o]; o[180]=(0,CON.index('Tu mejor amigo'),PAGA.index('El último en llegar'),0,0,14,'A',380)      # el que queda al final: la Airbus
    return o
@functools.lru_cache(8)
def plato(k):
    n,f,cy,an=D[k]; im=cv2.imread(P41+f+'.webp')[...,::-1]; h,w=im.shape[:2]; a=int(w*an); b=int(a*528/920); x=(w-a)//2; y=int(min(max(0,cy*h-b/2),h-b)); im=color(cv2.resize(im[y:y+b,x:x+a],(1380,792),interpolation=cv2.INTER_AREA),1.05,1.02,1.03); return skia.Image.fromarray(cv2.cvtColor(im,cv2.COLOR_RGB2RGBA).copy(),colorType=skia.kRGBA_8888_ColorType)
@functools.lru_cache(1)
def cielo():
    """fondo: cielo de atardecer morado con nubes suaves"""
    y=np.linspace(0,1,1920)[:,None]; a,b,c_=np.array([44,18,74.]),np.array([176,40,110.]),np.array([255,150,84.]); f=np.where(y<.55,a+(b-a)*(y/.55),b+(c_-b)*((y-.55)/.45)); im=np.repeat(f[:,None,:],1080,1); r=np.random.default_rng(5); n=np.zeros((1920,1080),np.float32)
    for e,g in ((7,.5),(14,.28),(30,.15),(64,.07)): n+=g*cv2.resize(r.random((e*2,e)).astype(np.float32),(1080,1920),interpolation=cv2.INTER_CUBIC)
    n=cv2.GaussianBlur(n,(0,0),13); n=np.clip((n-.50)*3.2,0,1)[...,None]*np.linspace(.15,.75,1920)[:,None,None]; im=im*(1-n)+np.array([255,196,170.])*n; return np.clip(im,0,255).astype(np.uint8)
X0,Y0,AN,AL=80,500,920,1010
def fila(c,lab,val,x,y,an,e=None):
    texto(c,lab,x,y,'SemiBold',25,(130,120,140),1,'l',.04); z=44
    while ancho(val,'Bold',z)>an-(60 if e else 0): z-=1
    n=texto(c,val,x,y+52,'Bold',z,(24,18,34),1,'l',-.02)
    if e: emo(c,e,x+n+36,y+37,46)
def pase(c,o,k):
    d,co,pa,si,di,f,l,nv=o; x,y=X0,Y0; p=skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,AN,AL),44,44)); q=skia.Path(); [q.addCircle(xx,y+640,30) for xx in (x,x+AN)]; p=skia.Op(p,q,skia.PathOp.kDifference_PathOp)
    c.save(); c.translate(0,22); c.drawPath(p,pint((20,0,30),.45,40)); c.restore(); c.drawPath(p,pint((255,252,247)))
    c.save(); c.clipPath(p,True); c.drawRect(skia.Rect.MakeXYWH(x,y,AN,112),pint(MAG)); c.drawImageRect(plato(d),skia.Rect.MakeXYWH(x,y+112,AN,528),MIP); c.restore()
    texto(c,'TU PRÓXIMO VUELO',x+44,y+73,'Bold',44,(255,255,255),1,'l',.01); texto(c,f'AB {nv}',x+AN-104,y+72,'SemiBold',38,(255,255,255),.92,'r'); emo(c,'2708-fe0f',x+AN-64,y+57,50)
    pp=pint((190,176,196),1,0,4); pp.setPathEffect(skia.DashPathEffect.Make([14,12],0)); c.drawLine(x+44,y+640,x+AN-44,y+640,pp)
    z=66
    while ancho(D[d][0],'Bold',z)>AN-88: z-=1
    texto(c,D[d][0],x+44,y+728,'Bold',z,MAG,1,'l',-.025); v,e=EMC.get(CON[co],(CON[co],None))
    fila(c,'VAS CON',v,x+44,y+788,480,e); fila(c,'PAGA',PAGA[pa],x+560,y+788,330); fila(c,'TE SIENTAS',SIL[si],x+44,y+902,480); fila(c,'SALES',DIA[di],x+560,y+902,330)
def cuadro(i):
    t=i/30; im=cielo(); im=im if S==1 else cv2.resize(im,(TW,TH),interpolation=cv2.INTER_AREA); q,s,c=lienzo(im); degradado(c,0,520,.42,0); degradado(c,1500,1920,0,.5); o=orden()
    # velocidad: empieza lento (se entiende), corre, y al final frena
    if t<1.05: k=(t>=.28)+(t>=.67)
    elif t<TS: k=3+int((t-1.05)*15)
    else: k=3+173+min(4,int(2.2*(1-(1-clamp((t-TS)/1.6))**2)*2))
    esc=1+.012*math.exp(-30*(t%(1/15))) if 1<t<TS else 1; c.save(); c.translate(540,1005); c.scale(esc,esc); c.translate(-540,-1005); pase(c,o[k],k); c.restore()
    if t<12.72: titular(c,t,['Haz captura:','este es tu plan'],322,-.3,TS,100); 
    else: titular(c,t,['¿Qué te salió?'],322,12.77,None,104); titular(c,t,[('Mándaselo a quien te tocó',AMA)],422,13.02,None,66)
    if t<12.72: b=.5+.5*math.sin(t*6); emo(c,'1f4f8',540,1600,84,.9,0,1+.09*b); texto(c,'¡Ya!' if (t%1.5)<.75 else 'Captura',540+0,1700,'Bold',46,a=.95,sombra=.5)
    else: titular(c,t,['Aero Burger · Santa Elena'],1590,13.2,None,48,'SemiBold')
    return grano(q[...,:3].copy(),i,2.5)
