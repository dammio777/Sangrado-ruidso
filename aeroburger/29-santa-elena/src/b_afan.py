"""Video B · «Sin afán». Material real a velocidad real; una palabra por plano, metida dentro de la escena (detrás de árboles, cables, letrero)."""
from base import *
from sigue import PL
OUT=os.environ.get('OUT',AQUI+'/../salida'); SG=json.load(open(AQUI+'/../datos/seguimiento.json'))
# clave, dura, palabra, x, y, tam, hora, modo de oclusión, color
PLANOS=[('b1',2.75,'Sube.',716,430,268,'4:41 p. m.','cielo',.9,dict(exp=1.10,con=1.18,sat=1.22,cal=.35,som=(.0,.02,.03))),
        ('b3',1.80,'Llega.',540,1190,300,'4:42 p. m.','cielo',1.,dict(exp=1.38,con=1.14,sat=1.15,cal=.45,som=(.0,.015,.03))),
        ('b2',1.95,'Respira.',540,560,262,'','cielo',.36,dict(exp=1.22,con=1.16,sat=1.18,cal=.35,som=(.0,.015,.03))),
        ('b6',3.0,'Come.',540,560,300,'','',.38,dict(exp=1.0,con=1.10,sat=.97,cal=-.08)),
        ('b5',2.5,'Mira.',540,470,310,'7:17 p. m.','noche',.42,dict(exp=1.2,con=1.08,sat=1.05,cal=.12)),
        ('b4',4.55,'Quédate.',540,560,216,'','',.30,dict(exp=1.12,con=1.10,sat=.98,cal=-.05))]
CO=[]; _t=0
for p in PLANOS: CO.append((_t,_t+p[1])); _t+=p[1]
DUR=_t; N=int(round(DUR*FPS)); CL={p[0]:Clip(PL[p[0]][0],PL[p[0]][1]) for p in PLANOS}
def mascara(im,modo,tope=120):
    """1 = se ve la palabra (está detrás de lo que tapa)"""
    h,w=im.shape[:2]; q=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_AREA) if w!=1080 else im; f=q.astype(np.float32)/255; l=f@np.array([.25,.6,.15],np.float32)
    if modo=='cielo':
        s=f.max(2)-f.min(2); a=np.clip((l-.36)/.12,0,1)*np.clip((.20-s)/.06,0,1); b=(cv2.GaussianBlur(a,(0,0),3)>.6).astype(np.uint8); n,lb,st,_=cv2.connectedComponentsWithStats(b[::4,::4]); ar=[(st[k,4],k) for k in range(1,n) if st[k,1]<tope]; ok=np.isin(lb,[k for v,k in ar if v>900]).astype(np.uint8); ok=cv2.dilate(cv2.resize(ok,(1080,1920),interpolation=cv2.INTER_NEAREST),np.ones((13,13),np.uint8)); m=a*ok
    elif modo=='verde':
        g=f[...,1]-np.maximum(f[...,2],f[...,0]*.96); m=1-np.clip((g-.035)/.05,0,1); osc=np.clip((l-.10)/.08,0,1); m=np.minimum(m,cv2.GaussianBlur(m,(0,0),2))*np.clip(osc+.0,0,1)
    elif modo=='noche': m=1-np.clip((l-.16)/.12,0,1); m=np.minimum(m,1)
    else: return None
    m=cv2.GaussianBlur(m.astype(np.float32),(0,0),.8); return cv2.resize(m,(w,h),interpolation=cv2.INTER_LINEAR) if w!=1080 else m
def capa(w,h,fn):
    a=np.zeros((h,w,4),np.uint8); s=skia.Surface(a,colorType=skia.kRGBA_8888_ColorType); c=s.getCanvas(); c.scale(w/W,h/H); fn(c); return a
def cuadro(i):
    t=i/FPS; k=next((j for j,(a,b) in enumerate(CO) if a<=t<b-1e-6),len(CO)-1); cl,d,pal,x,y,sz,hora,modo,mov,col=PLANOS[k]; u=t-CO[k][0]; j=int(round(u*FPS)); im=CL[cl](u); M=np.array(SG[cl][min(j,len(SG[cl])-1)]); base=color(im,**col); w,h=im.shape[1],im.shape[0]
    m=mascara(im,modo,120 if k==0 else 330); v0=M@[x,y-sz*.36,1]; v0=v0/v0[2]; e=math.hypot(M[0,0],M[1,0]); an=math.atan2(M[1,0],M[0,0])
    X,Y=x+(v0[0]-x)*mov,y-sz*.36+(v0[1]-(y-sz*.36))*mov; e=1+(e-1)*mov; an_=ancho(pal,'Bold',sz,-.045); e=min(e,(W-96)/an_); mi=an_*e/2+48; X=clamp(X,mi,W-mi) if k!=0 else min(X,W-40-an_*e/2); Y=max(Y,250); en=eo(.02,.55,u,4); fin=ss(d-.12,d,u) if k==len(PLANOS)-1 else 0
    def dib(c):
        c.save(); c.translate(X,Y+(1-en)*70); c.rotate(math.degrees(an)*mov); c.scale(e,e); texto(c,pal,0,sz*.36,'Bold',sz,a=min(1,en*1.3),tr=-.045,blur=(1-en)*16); c.restore()
    L=capa(w,h,dib); a=L[...,3].astype(np.float32)/255
    if m is not None: a=a*(m*.97)
    if modo=='cielo': base=(base.astype(np.float32)*(1-m[...,None]*np.array([.40,.31,.20],np.float32))).astype(np.uint8)
    # la palabra toma un poco de la luz del plano
    f=base.astype(np.float32); luz=f[...,:].mean(2); f+=(255*np.array([1,.99,.965],np.float32)-f)*(a*(.95))[...,None]; q,s,c=lienzo(f.clip(0,255).astype(np.uint8))
    degradado(c,1250,1920,0,.55)
    if hora: palabras(c,hora,540,1500,.18,u,'Medium',50,.07,.5,sombra=.5,tr=-.005)
    if k==0 and u<9: palabras(c,'Santa Elena, Antioquia',540,1566,.30,u,'Medium',40,.06,.5,sombra=.5,tr=-.005)
    if k==len(PLANOS)-1: palabras(c,'Santa Elena se disfruta sin afán.',540,1440,.75,u,'SemiBold',54,.09,.5,sombra=.55); palabras(c,'Comenta «montaña»',540,1546,1.9,u,'SemiBold',64,.08,.5,sombra=.55); palabras(c,'y te mandamos la ubicación',540,1604,2.15,u,'Medium',40,.05,.5,sombra=.6,tr=-.01)
    return grano(q[...,:3],i,4.)
if __name__=='__main__':
    if sys.argv[1:2]==['hoja']: hoja('b_afan','cuadro',[float(x) for x in sys.argv[3:]],sys.argv[2],6)
    else: rinde('b_afan','cuadro',N,OUT+'/b_mudo.mp4')
