"""Maqueta de papel recortado: relieve real en capas de 20 m, sombras entre capas, vías reales. Render propio con la marcha de vuelo.py"""
import numpy as np,cv2,math,json,pickle,shapely,os
import vuelo as V
from vuelo import pano,xy,MPP,_my,_y0,_y1,W_,E_
K=3; X0,X1=xy(-75.548,6.23)[0],xy(-75.462,6.23)[0]; Y0,Y1=xy(-75.5,6.302)[1],xy(-75.5,6.186)[1]; PASO=20; VEX=1.9
H=np.load('dem.npy'); i0,i1,j0,j1=[int(v/MPP) for v in (X0,X1,Y0,Y1)]; X0,Y0=i0*MPP,j0*MPP
h=cv2.GaussianBlur(H,(0,0),7)[j0:j1,i0:i1]; h=cv2.resize(h,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC); hh,ww=h.shape; m=MPP/K
niv=np.floor(h/PASO); T=niv*PASO; BASE=2050.
Z=(np.maximum(T,BASE)-BASE)*VEX  # altura exagerada en m
hexa=lambda s:np.array([int(s[i:i+2],16) for i in (0,2,4)],np.float32)/255
pal=[(2100,'2E5A53'),(2250,'3F7565'),(2380,'6F9C79'),(2480,'9DBB8C'),(2560,'C9D3A6'),(2640,'E9DFBC'),(2760,'F8EEDB')]
def tinte(z):
    zs=[p[0] for p in pal]; cs=np.array([hexa(p[1]) for p in pal]); return np.dstack([np.interp(z,zs,cs[:,c]) for c in range(3)]).astype(np.float32)
C=tinte(T); r=np.random.default_rng(1); alt=((niv%2)*.018)[...,None]; C=C*(1-alt)
fib=cv2.GaussianBlur(r.standard_normal((hh,ww)).astype(np.float32),(0,0),1.0); fib/=fib.std(); fb2=cv2.GaussianBlur(r.standard_normal((hh,ww)).astype(np.float32),(0,0),14); fb2/=fb2.std()
# sombras entre capas (luz del noroccidente)
az,el=math.radians(318),math.radians(33); sx,sy=math.sin(az),-math.cos(az); sh=np.ones((hh,ww),np.float32)
for k in range(1,46):
    d=k*1.0; M=np.float32([[1,0,-sx*d],[0,1,-sy*d]]); q=cv2.warpAffine(Z.astype(np.float32),M,(ww,hh),borderMode=cv2.BORDER_REPLICATE); sh=np.minimum(sh,np.clip(1-(q-Z-d*m*math.tan(el))/9,0,1))
sh=cv2.GaussianBlur(sh.astype(np.float32),(0,0),1.3); ao=np.clip(1+(Z-cv2.GaussianBlur(Z.astype(np.float32),(0,0),7))/150,.72,1.12)
borde=cv2.dilate(niv.astype(np.float32),np.ones((3,3)))-niv; cant=cv2.GaussianBlur((niv-cv2.erode(niv.astype(np.float32),np.ones((3,3)))>0).astype(np.float32),(0,0),.7)
def vias():
    t=pickle.load(open('segment.pkl','rb')); L=[]
    for a in t:
        if a['subtype']!='road' or a['class'] not in('trunk','primary','secondary','tertiary','residential','unclassified'): continue
        c=np.array([p[:2] for p in shapely.from_wkb(a['geometry']).coords]); X,Y=xyv(c); X,Y=(X-X0)/m,(Y-Y0)/m
        if X.max()<0 or Y.max()<0 or X.min()>ww or Y.min()>hh: continue
        L.append((a['class'],np.c_[X,Y]))
    return L
def xyv(c): lat=np.log(np.tan(np.pi/4+np.radians(c[:,1])/2)); return (c[:,0]-W_)/(E_-W_)*V.ww/V.K*MPP,(lat-_y0)/(_y1-_y0)*V.hh/V.K*MPP
C+=cant[...,None]*.16*(1.0-C)
for cl,p in vias():
    if cl in('primary',): continue  # va por túnel
    g={'trunk':3,'secondary':4,'tertiary':3}.get(cl,1); q=[np.round(p*16).astype(np.int32)]
    lay=np.zeros((hh,ww),np.uint8) if 0 else None; col=(1.,.985,.94) if g>1 else (.985,.965,.91)
    if g>1: cv2.polylines(C,[q[0]+np.int32([12,20])],False,(.42,.47,.40),g+1,cv2.LINE_AA,4)
    cv2.polylines(C,q,False,col,g,cv2.LINE_AA,4)
luz=np.array([1.03,1.0,.95],np.float32)*(.55+.47*sh)[...,None]+np.array([.0,.015,.045],np.float32)*(1-sh)[...,None]
C=np.clip(C*luz*ao[...,None]*(1+.018*fib+.012*fb2)[...,None],0,1); COL=(C*255).astype(np.uint8)
hr=cv2.GaussianBlur(Z.astype(np.float32),(0,0),.6)
print('papel',COL.shape)
PH=V.pyr(np.ascontiguousarray(hr),5); PC=[a.copy() for a in V.pyr(np.ascontiguousarray(COL),5)]
R={k:np.c_[xyv(np.array(v))] for k,v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'rutas.json'))).items()}
def suave(p,paso=9.,sg=5):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; keep=np.r_[True,np.diff(d)>1e-6]; d,p=d[keep],p[keep]; s=np.arange(0,d[-1],paso); q=np.c_[np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1])]
    e=np.r_[np.repeat(q[:1],12,0),q,np.repeat(q[-1:],12,0)]; k=np.exp(-.5*(np.arange(-12,13)/sg)**2); k/=k.sum(); return np.c_[np.convolve(e[:,0],k,'valid'),np.convolve(e[:,1],k,'valid')]
RUTA=np.vstack([suave(R['arvi_finca']),suave(R['finca_aero'])]); NF=len(suave(R['arvi_finca'])); RL=np.r_[0,np.cumsum(np.hypot(*np.diff(RUTA,axis=0).T))]
def alt(x,y): i=int(np.clip((x-X0)/m,0,ww-1)); j=int(np.clip((y-Y0)/m,0,hh-1)); return float(hr[j,i])
_ult=0; _base=None
def pinta(s1,g=9,col=(226,78,52)):
    """pinta la ruta hasta la longitud s1 (m) sobre la textura y sus mipmaps"""
    global PC,_base,_ult
    if _base is None: _base=PC[0].copy()
    if abs(s1-_ult)<.5: return
    k=int(np.searchsorted(RL,s1)); PC[0][:]=_base if s1<_ult else PC[0]; a=0 if s1<_ult else max(0,int(np.searchsorted(RL,_ult))-2)
    if k-a>=1:
        q=((RUTA[a:k+1]-[X0,Y0])/m); p=np.round(q*16).astype(np.int32); cv2.polylines(PC[0],[p+np.int32([26,40])],False,(120,96,70),g+1,cv2.LINE_AA,4) if 0 else None; cv2.polylines(PC[0],[p],False,(255,250,238),g+5,cv2.LINE_AA,4); 
        a2=0 if s1<_ult else max(0,a-6); p=np.round(((RUTA[a2:k+1]-[X0,Y0])/m)*16).astype(np.int32); cv2.polylines(PC[0],[p],False,col,g,cv2.LINE_AA,4)
    for n in range(1,6): PC[n][:]=cv2.resize(PC[n-1],(PC[n].shape[1],PC[n].shape[0]),interpolation=cv2.INTER_AREA)
    _ult=s1
FON=np.array([244,234,214],np.float32)
def render(x,y,z,yaw,pitch,roll=0.,vf=42,W=1080,HT=1920,foco=None,dof=1.,niebla=1.):
    f=HT/2/math.tan(math.radians(vf)/2); u,v=np.meshgrid((np.arange(W)+.5-W/2)/f,(HT/2-np.arange(HT)-.5)/f); cr,sr=math.cos(roll),math.sin(roll); a,b=u*cr-v*sr,u*sr+v*cr; cp,sp=math.cos(pitch),math.sin(pitch)
    fw=cp-b*sp; zz=sp+b*cp; hd=np.hypot(a,fw); AZ=np.arctan2(a,fw).astype(np.float32); TN=(zz/hd).astype(np.float32); lo,hi=max(TN.min(),-7),TN.max(); A0,A1=AZ.min()-.002,AZ.max()+.002; daz=1/f*.8; NC=int((A1-A0)/daz)+2; dt=1/f*.8; NR=int((hi-lo)/dt)+2
    out=np.tile(FON,(NR,NC,1)).astype(np.float32); dep=np.zeros((NR,NC),np.float32); pano(out,dep,*PC,*PH,x-X0,y-Y0,z,yaw+A0,daz,lo,dt,m,max(20.,.09*(z-1300)),16000.,0.)
    D=np.where(dep>1e8,16000,dep); k=(1-np.exp(-np.maximum(D-1500,0)/9000))*niebla; k=np.where(dep>1e8,1.,k); out+=(FON-out)*np.clip(k,0,1)[...,None]
    mx=((AZ-A0)/daz).astype(np.float32); my=((NR-1)-(TN-lo)/dt).astype(np.float32); im=cv2.remap(out,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if dof>0: # miniatura
        d=cv2.remap(D.astype(np.float32),mx,my,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE); fo=foco or 2000; c=np.clip(np.abs(1/d-1/fo)*fo*1.5-.14,0,1.4)*dof; c=cv2.GaussianBlur(c.astype(np.float32),(0,0),9*W/1080); s=W/1080
        b1=cv2.GaussianBlur(im,(0,0),3.5*s); q=cv2.resize(im,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); b2=cv2.resize(cv2.GaussianBlur(q,(0,0),2.6*s),(W,HT)); k1=np.clip(c*2.2,0,1)[...,None]; k2=np.clip(c*1.6-.5,0,1)[...,None]; im=im+(b1-im)*k1; im=im+(b2-im)*k2
    return np.clip(im+.5,0,255).astype(np.uint8)
