"""Piezas compartidas de los 15 reels: motor 2D de 29-santa-elena (skia), emojis de Apple, titulares, cierre y vidrio."""
import sys,os; _A=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_A,_A+'/../../29-santa-elena/src']
from base import *; import base as B
R40=os.path.normpath(_A+'/..'); AX=R40+'/assets/'; R36=AB+'/36-en-caso-de-hambre/assets/'; R37=AB+'/37-detector-de-mentiras/assets/'; PL=os.environ.get('PLANOS',''); R3=os.environ.get('RENDERS','')
def fps(n): B.FPS=n
TW,TH=int(W*S),int(H*S)
def emo(c,e,cx,cy,w,a=1.,rot=0,esc=1.): pon(c,imagen(AX+f'emo/{e}.png'),cx,cy,w,a,rot,esc)
MAG=(214,20,92); AMA=(255,196,30); VER=(46,204,113); NAR=(255,122,26); ROJ=(229,40,40)
def pint(col,a=1.,blur=0,grueso=0):
    p=skia.Paint(Color=skia.Color4f(col[0]/255,col[1]/255,col[2]/255,a),AntiAlias=True)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    if grueso: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(grueso); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
def rr(c,x,y,w,h,r,col,a=1.,sombra=0,blur=26,grueso=0):
    if a<=.003: return
    q=skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,w,h),r,r)
    if sombra: c.save(); c.translate(0,blur*.4); c.drawRRect(q,pint((0,0,0),sombra*a,blur)); c.restore()
    c.drawRRect(q,pint(col,a,0,grueso))
def titular(c,t,lineas,y,t0,fin=None,sz=92,w='Bold',alto=1.06,col=(255,255,255),sombra=.55,dl=.10,paso=.055,al='c',x=540,halo=34):
    """líneas que entran palabra por palabra; admite (texto,color)"""
    for i,l in enumerate(lineas):
        tx,co=l if isinstance(l,tuple) else (l,col); palabras(c,tx,x,y+i*sz*alto,t0+i*dl,t,w,sz,paso,.42,al,-.022,sombra,fin,1.,halo,.42,co)
def pastilla(c,t,tx,cx,y,t0,fin=None,sz=44,fondo=(255,255,255),col=(14,14,16),e=None,w='SemiBold',pad=34,a=1.):
    """cápsula con texto y emoji; entra con rebote"""
    k=spring(t0,t,2.4,8)*(1-ss(fin,fin+.22,t) if fin else 1)
    if k<=.01: return
    n=ancho(tx,w,sz); ew=sz*1.18 if e else 0; W_=n+pad*2+(ew+14 if e else 0); h=sz*1.95; c.save(); c.translate(cx,y); c.scale(k,k); rr(c,-W_/2,-h/2,W_,h,h/2,fondo,.97*a,.35,28)
    texto(c,tx,-W_/2+pad,sz*.355,w,sz,col,a,'l'); 
    if e: emo(c,e,W_/2-pad-ew/2,0,ew,a)
    c.restore()
def cierre(c,t,t0,palabra,sub='y te mandamos la ubicación',y=1300,e='1f4cd',col=(255,255,255),sz=78):
    """cierre: Comenta «X» …"""
    if t<t0: return
    palabras(c,f'Comenta «{palabra}»',540,y,t0,t,'Bold',sz,.07,.45,sombra=.6,halo=34,col=col,tr=-.022); k=eo(t0+.28,t0+.75,t); n=ancho(sub,'Medium',46); 
    texto(c,sub,540-29,y+74,'Medium',46,col,k,'c',-.01,(1-k)*8,.6,26); emo(c,e,540-29+n/2+44,y+58,52,k,0,.6+.4*spring(t0+.4,t))
def firma(c,t,t0,y=1500,w=250,a=1.):
    k=eo(t0,t0+.6,t)
    if k>.01: pon(c,imagen(AX+'logo_grande.png'),540,y,w,k*a)
def sub(c,t,tr,y=1500,sz=54,alto=1.2,col=(255,255,255),sombra=.7):
    """subtítulos: tr = [(inicio, duración, 'texto')]; cada palabra entra repartida según su largo; '|' separa líneas"""
    for i,(t0,d,tx) in enumerate(tr):
        fin=min(t0+d+.35,tr[i+1][0]-.02 if i+1<len(tr) else 1e9)
        if not t0-.05<=t<fin: continue
        ls=tx.split('|'); tot=sum(len(p)+1 for l in ls for p in l.split()); q=0; a=1-ss(fin-.14,fin,t)
        for k,l in enumerate(ls):
            ts=[]
            for p in l.split(): ts.append(t0-.04+d*q/tot); q+=len(p)+1
            palabras(c,l,540,y+(k-(len(ls)-1)/2)*sz*alto,0,t,'SemiBold',sz,ts,.26,sombra=sombra,halo=20,a=a,sub=.3,col=col)
@functools.lru_cache(16)
def foto(p,x=None,y=None,w=None,h=None,ow=1080):
    """recorte de una foto grande reducido con buena calidad -> skia.Image"""
    a=cv2.imread(p)[...,::-1]; a=a[int(y):int(y+h),int(x):int(x+w)] if w else a; e=ow/a.shape[1]; a=cv2.resize(a,(ow,int(round(a.shape[0]*e))),interpolation=cv2.INTER_AREA if e<1 else cv2.INTER_LANCZOS4); q=np.full(a.shape[:2]+(4,),255,np.uint8); q[...,:3]=a; return skia.Image.fromarray(q.copy(),colorType=skia.kRGBA_8888_ColorType)
@functools.lru_cache(16)
def plano(n): return Firme(PL+'/'+n+'.mp4')
class Firme(Clip):
    """si el cuadro pedido no se puede leer (final del archivo) deja el último bueno"""
    def __call__(s,t,ow=None,oh=None):
        try: s.b=super().__call__(t,ow,oh)
        except AttributeError: s.v=None; s.b=super().__call__(max(0,t-.15),ow,oh)
        return s.b
def vineta(im,k=.30):
    h,w=im.shape[:2]; y,x=np.ogrid[-1:1:h*1j,-1:1:w*1j]; m=(1-k*np.clip((x*x*.55+y*y*.75),0,1.4)**1.5)[...,None]; return np.clip(im*m,0,255).astype(np.uint8)
def marca(c,x,y,r,t,t0,col=(255,255,255),dur=.45,g=9,ry=None,rot=-8):
    """círculo a mano que se dibuja alrededor de algo"""
    k=eo(t0,t0+dur,t,3)
    if k<=0: return
    p=skia.Path(); p.addArc(skia.Rect.MakeLTRB(-r,-(ry or r),r,ry or r),-60,min(359.5,372*k)); c.save(); c.translate(x,y); c.rotate(rot); c.drawPath(p,pint((0,0,0),.45,14,g+4)); c.drawPath(p,pint(col,1,0,g)); c.restore()
