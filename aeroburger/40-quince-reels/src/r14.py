"""14 · Cinco interruptores: cada uno prende una parte real del local; el último (con tapa roja) es la comida. 30 cps."""
from servida import *; fps(30); DUR=16.6
J=json.load(open(AX+'x/panel.json')); TI=[2.35,4.45,6.55,8.65]; TT,T5=11.0,12.15      # interruptores 1-4, tapa y quinto
PLN=['letrero_noche','terraza_noche','barra','lampara','antojo']; GR=[(1.25,1.1,1.05),(1.12,1.05,1.05),(1.05,1.05,1.0),(1.12,1.05,1.0),(1.42,1.02,1.02)]
SY=1000/1920                                               # el panel empieza en y=1000
@functools.lru_cache(20)
def panel(k):
    a=cv2.imread(AX+f'x/panel{k:02d}.png',-1); a=cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA); 
    return a if S==1 else cv2.resize(a,(TW,TH),interpolation=cv2.INTER_AREA)
@functools.lru_cache(1)
def cortes(): return [0]+[int(round(x*S)) for x in J['cortes']]+[TW]
def paso(t,t0,a,b,d=.17): u=clamp((t-t0)/d); return a+int(round((b-a)*u))
def tablero(t):
    """arma el panel: cada columna sale del paso que le toca"""
    X=cortes(); o=np.empty_like(panel(0)); k5=0 if t<TT else paso(t,TT,6,11,.30) if t<T5 else paso(t,T5,12,16)
    for i in range(5): k=paso(t,TI[i],0,5) if i<4 else k5; o[:,X[i]:X[i+1]]=panel(k)[:,X[i]:X[i+1]]
    return o
def luzz(t,t0):
    """parpadeo al encender"""
    u=t-t0
    if u<0: return 0
    for a,b,v in ((0,.05,.75),(.05,.11,.05),(.11,.16,.9),(.16,.22,.25)): 
        if a<=u<b: return v
    return 1.
def escena(t):
    n=sum(t>=x for x in TI)+(t>=T5); 
    if n==0: j,t0=0,TI[0]
    else: j=n-1; t0=(TI+[T5])[j]
    prox=(TI+[T5,99])[n]; cl=plano(PLN[j]) if j<4 else None; L={'letrero_noche':2.2,'terraza_noche':2.6,'barra':2.0,'lampara':2.9,'antojo':2.05}[PLN[j]]
    d=max(.1,(prox if prox<90 else DUR)-t0); u=clamp((t-t0)/d); im=color(cl(.05+(L-.1)*u),*GR[j]) if j<4 else servida(t-T5,'combo','gente',TW,TH,ty=.55,base=.685,ancho=.97,vel=.3); l=luzz(t,t0) if n else 0
    if t>prox-.07: l*=.12
    return np.clip(im*(.035+.965*l)+np.array([3,4,8])*(1-l),0,255).astype(np.uint8),l,n
BAJA=236; SUBE=[0,250,330,420,400]                          # el panel va más abajo; cada plano se sube para que se vea lo importante
def cuadro(i):
    t=i/30; im,l,n=escena(t); full=ss(T5+.9,T5+1.7,t); k=eio(T5+.85,T5+1.75,t); dy=int((BAJA+(1000-BAJA)*k)*S); o=int(SUBE[max(0,n-1)]*S*(1-k)); im=np.vstack([im[o:],im[-1:].repeat(o,0)]) if o else im
    P=tablero(t); y0=0; q=np.empty((TH,TW,4),np.uint8); q[...,:3]=im; q[...,3]=255
    if dy<TH:
        g=P[:TH-dy] if dy else P; ma=(g[...,3:]/255.).astype(np.float32); amb=.80+.20*l; q[dy:,:,:3]=(q[dy:,:,:3]*(1-ma)+g[...,:3]*ma*amb).astype(np.uint8)
    q=np.ascontiguousarray(q); s=skia.Surface(q,colorType=skia.kRGBA_8888_ColorType); c=s.getCanvas(); c.scale(S,S); degradado(c,0,460,.45,0); degradado(c,780,1236,0,.62*max(0,1-6*k)*(t<T5+.8))
    if t<TI[0]+.0: titular(c,t,['5 interruptores.',('El último es el mejor',AMA)],420,-.35,TI[0]-.12,88)
    NOM=['Prende el letrero','Prende la terraza','Prende la barra','Prende la lámpara']
    for k in range(4):
        b=(TI+[TT-.0])[k+1]; 
        if TI[k]<=t<b: titular(c,t,[NOM[k]],1070,TI[k]+.05,b-.15,76); texto(c,f'{k+1} de 5',540,1138,'SemiBold',44,AMA,eo(TI[k]+.1,TI[k]+.4,t)*(1-ss(b-.2,b,t)),sombra=.5)
    if TI[3]+1.55<t<T5: pass
    if TT<=t<T5: titular(c,t,['¿Y este?'],1110,TT+.05,T5-.12,110)
    if t>=T5: 
        if full>0: degradado(c,1100,1920,0,.8*full)
        titular(c,t,[('Prende el antojo',AMA)],300,T5+1.45,None,100); cierre(c,t,T5+1.75,'LUZ',y=1420)
    return grano(q[...,:3].copy(),i,3.)
