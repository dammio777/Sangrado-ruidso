"""8 · Adivina el plato: el muro de cubos se va volteando. 24 cps."""
from t3d import *; import json; fps(24); DUR=16.; PC=json.load(open(AX+'x/cubos.json'))
@functools.lru_cache(1)
def limpia():
    """la foto real, con el magenta de la luz un poco más neutro para que la salsa y el pan se vean de verdad"""
    a=cv2.imread(AX+'t/sanduche.jpg')[...,::-1].astype(np.float32)/255; g=np.array([.92,1.21,.93],np.float32); m=a.max(2,keepdims=True)*.35+.65; b=np.clip(a*(1+(g-1)*1.0),0,1); b=b+(b*b*(3-2*b)-b)*.12
    h,w=b.shape[:2]; k=np.zeros((h,w,4),np.uint8); y=np.linspace(0,1,h)[:,None]; al=np.clip(y/.16,0,1)*np.clip((1-y)/.18,0,1); al=al*al*(3-2*al); k[...,:3]=(np.clip(b*1.06,0,1)*255*al[...,None]).astype(np.uint8); k[...,3]=(al*255*np.ones((h,w))).astype(np.uint8); return skia.Image.fromarray(k.copy(),colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType) if hasattr(skia,'kPremul_AlphaType') else None
def cuadro(i):
    t=i/24; q,s,c=lienzo(color(escena('e08_cubos',i),1.10,1.04,1.02)); p=PC[min(i,383)]; f=ss(13.75,14.15,t)
    if f>0: # la foto limpia crece desde el muro
        k=eio(13.75,14.6,t,3); w=905+(1250-905)*k; pon(c,limpia(),540,960,w,f)
    titular(c,t,['¿Qué plato es?'],320,-.35,12.85,124); titular(c,t,['Si lo sabes antes del 30 %,','eres de la casa'],402,.45,5.6,50,'Medium')
    titular(c,t,['Ojo, que ya casi…'],408,5.8,9.4,52,'Medium'); titular(c,t,['Última oportunidad'],408,9.6,12.8,52,'Medium')
    a=1-ss(12.95,13.2,t)
    if a>0: n=int(round(p*100)); rr(c,140,1512,800,20,10,(255,255,255),.20*a); rr(c,140,1512,max(20,800*p),20,10,VER if n<=30 else (AMA if n<75 else MAG),a); c.drawRect(skia.Rect.MakeXYWH(140+240-2,1500,4,44),pint((255,255,255),.8*a)); texto(c,f'{n} %',540,1486,'Bold',84,(255,255,255),a,'c',-.02,0,.5,20)
    titular(c,t,[('Sánduche de pollo',AMA),'con salsa de queso parmesano'],300,13.15,None,96) if 0 else (titular(c,t,[('Sánduche de pollo',AMA)],310,13.1,None,108),titular(c,t,['con salsa de queso parmesano'],384,13.3,None,52,'Medium'))
    tarjeta(c,t,14.3,'¿A qué % lo supiste?','Comenta el número',1500,860,176,e='1f447',sz=66)
    return grano(q[...,:3].copy(),i,2.)
