"""Cuadros de las escenas 3D (tramos de 48 cuadros hechos por varias máquinas) para ponerles encima textos en 2D.
RENDERS=carpeta con <escena>_v1_<ini>_<fin>.mp4 ; PREVIA=carpeta con cuadros sueltos de prueba (se usa si falta el tramo)."""
from comun import *; import glob,re
INK=(18,18,22); _ab={}
VERS={'e02_garra':2,'e06_vidrio':2,'e03_tablero':2,'e08_cubos':2}                       # versión buena de cada escena (las demás, v1)
def _tramos(n): return sorted((int(a),int(b),p) for p in glob.glob(f'{R3}/{n}_v{VERS.get(n,1)}_*.mp4') for a,b in [re.findall(r'_(\d{4})_(\d{4})\.mp4$',p)[0]])
def escena(n,k):
    for a,b,p in _tramos(n):
        if a<=k<b:
            v=_ab.get(p)
            if v is None: _ab.clear(); v=_ab[p]=[cv2.VideoCapture(p),-1,None]
            j=k-a
            if j<v[1]: v[0].set(cv2.CAP_PROP_POS_FRAMES,0); v[1]=-1
            while v[1]<j: ok,f=v[0].read(); v[1]+=1; v[2]=f if ok else v[2]
            f=v[2]; break
    else:
        ps=sorted(glob.glob(os.environ.get('PREVIA','')+f'/{n}{VERS.get(n,"")}/*.png')); f=cv2.imread(min(ps,key=lambda p:abs(int(os.path.basename(p)[:4])-k)))
    f=f[...,::-1]; return f if f.shape[:2]==(TH,TW) else cv2.resize(f,(TW,TH),interpolation=cv2.INTER_AREA if f.shape[0]>TH else cv2.INTER_CUBIC)
def tarjeta(c,t,t0,l1,l2=None,y=1480,w=860,h=184,fin=None,e=None,sz=70,sz2=46,col1=MAG,col2=INK,fondo=(255,255,255)):
    """tarjeta blanca de vidrio con una o dos líneas: se lee sobre cualquier fondo"""
    k=eo(t0,t0+.45,t)*(1-(ss(fin,fin+.25,t) if fin else 0))
    if k<=.003: return
    c.save(); c.translate(540,y+(1-k)*46); rr(c,-w/2,-h/2,w,h,46,fondo,.96*k,.42,40); n=ancho(l1,'Bold',sz); ew=sz*1.05 if e else 0; X=-(n+(ew+16 if e else 0))/2; yb=(-14 if l2 else sz*.36)
    texto(c,l1,X,yb,'Bold',sz,col1,k,'l',-.022)
    if e: emo(c,e,X+n+16+ew/2,yb-sz*.34,ew,k)
    if l2: k2=eo(t0+.22,t0+.65,t)*k; texto(c,l2,0,yb+sz2*1.42,'Medium',sz2,col2,k2,'c',-.01)
    c.restore()
def ubica(c,t,t0,palabra,y=1480,w=860): tarjeta(c,t,t0,f'Comenta «{palabra}»','y te mandamos la ubicación',y,w,e='1f4cd')
