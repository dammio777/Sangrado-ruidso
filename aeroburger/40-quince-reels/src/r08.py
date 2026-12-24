"""8 · Adivina la hamburguesa: el muro de cubos se va volteando. 24 cps."""
from t3d import *; import json; fps(24); DUR=16.; PC=json.load(open(AX+'x/cubos.json'))
@functools.lru_cache(1)
def limpia():
    """la foto real con los bordes de arriba y abajo fundidos"""
    a=cv2.imread(AX+'t/burger.jpg')[...,::-1]; a=color(a,1.06,1.05,1.03); h,w=a.shape[:2]; k=np.zeros((h,w,4),np.uint8); y=np.linspace(0,1,h)[:,None]; al=np.clip(y/.14,0,1)*np.clip((1-y)/.14,0,1); al=al*al*(3-2*al); k[...,:3]=(a*al[...,None]).astype(np.uint8); k[...,3]=(al*255*np.ones((h,w))).astype(np.uint8); return skia.Image.fromarray(k.copy(),colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
def cuadro(i):
    t=i/24; q,s,c=lienzo(color(escena('e08_cubos',i),1.10,1.04,1.02)); p=PC[min(i,383)]; f=ss(13.75,14.15,t)
    if f>0: # la foto limpia crece desde el muro
        k=eio(13.75,14.6,t,3); w=905+(1250-905)*k; pon(c,limpia(),540,960,w,f)
    titular(c,t,['¿Qué plato es?'],320,-.35,12.85,124); titular(c,t,['Si lo sabes antes del 30 %,','eres de la casa'],402,.45,5.6,50,'Medium')
    titular(c,t,['Ojo, que ya casi…'],408,5.8,9.4,52,'Medium'); titular(c,t,['Última oportunidad'],408,9.6,12.8,52,'Medium')
    a=1-ss(12.95,13.2,t)
    if a>0: n=int(round(p*100)); rr(c,140,1512,800,20,10,(255,255,255),.20*a); rr(c,140,1512,max(20,800*p),20,10,VER if n<=30 else (AMA if n<75 else MAG),a); c.drawRect(skia.Rect.MakeXYWH(140+240-2,1500,4,44),pint((255,255,255),.8*a)); texto(c,f'{n} %',540,1486,'Bold',84,(255,255,255),a,'c',-.02,0,.5,20)
    titular(c,t,[('Airbus 380',AMA)],310,13.1,None,130); titular(c,t,['doble carne, cheddar y tocineta'],388,13.3,None,54,'Medium')
    tarjeta(c,t,14.3,'¿A qué % lo supiste?','Comenta el número',1500,860,176,e='1f447',sz=66)
    return grano(q[...,:3].copy(),i,2.)
