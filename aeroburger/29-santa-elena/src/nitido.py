"""Quita la vibración de un tramo a mano: cada cuadro movido se rehace con el cuadro nítido más cercano (flujo óptico),
se estabiliza y sale a media velocidad en 1080x1920.  uso: nitido.py video ini dur salida [ventana]"""
import cv2,sys,numpy as np,subprocess
from concurrent.futures import ThreadPoolExecutor
src,t0,dur,sal=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; V=int(sys.argv[5]) if len(sys.argv)>5 else 6
W,H=1296,2304; cv2.setNumThreads(2)
c=cv2.VideoCapture(src); fps=c.get(5); c.set(cv2.CAP_PROP_POS_FRAMES,max(0,int(round(t0*fps))-V)); F=[]
while len(F)<int(dur*fps)+2*V:
    ok,im=c.read()
    if not ok: break
    F.append(cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA))
n=len(F); m=int(dur*fps); i0=V if t0*fps>=V else 0
G=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in F]; N=np.array([cv2.Laplacian(g,cv2.CV_64F).var() for g in G]); P=[cv2.GaussianBlur(cv2.resize(g,(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),2.2) for g in G]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def rehace(i):
    js=[j for j in range(max(0,i-V),min(n,i+V+1))]; j=max(js,key=lambda j:N[j]*np.exp(-abs(i-j)/(V*.9)))
    if j==i or N[j]<1.25*N[i]: return F[i],i
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fl=d.calc(P[i],P[j],None); fl=cv2.resize(cv2.GaussianBlur(fl,(0,0),2),(W,H))*2
    w=cv2.remap(F[j],xx+fl[...,0],yy+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    e=np.abs(cv2.GaussianBlur(w,(0,0),7).astype(np.float32)-cv2.GaussianBlur(F[i],(0,0),7)).max(2); a=np.clip((e-9)/12,0,1); u,v=xx+fl[...,0],yy+fl[...,1]; a=np.maximum(a,cv2.dilate(((u<2)|(v<2)|(u>W-3)|(v>H-3)).astype(np.float32),np.ones((25,25),np.uint8))); a=cv2.GaussianBlur(a,(0,0),6)[...,None]   # donde no coincide, queda el original
    return (w*(1-a)+F[i]*a).astype(np.uint8),j
with ThreadPoolExecutor(3) as ex: R=list(ex.map(rehace,range(i0,min(n,i0+m))))
O=[r[0] for r in R]; M=[cv2.cvtColor(cv2.resize(o,(W//2,H//2),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for o in O]
# estabilización: traslación + giro + escala, suavizada
T=[np.zeros(4)]
for a,b in zip(M,M[1:]):
    p=cv2.goodFeaturesToTrack(a,500,.01,14); q,st,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(31,31),maxLevel=4); k=st[:,0]==1
    A,_=cv2.estimateAffinePartial2D(p[k],q[k],ransacReprojThreshold=2.5); s=np.hypot(A[0,0],A[1,0]); T.append(T[-1]+[A[0,2]*2,A[1,2]*2,np.arctan2(A[1,0],A[0,0]),np.log(s)])
T=np.array(T); x=np.linspace(-1,1,len(T)); D=np.stack([np.polyval(np.polyfit(x,T[:,k],2),x) for k in range(4)],1)-T
Z=1.0; e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','10','-preset','medium','-pix_fmt','yuv420p',sal],stdin=subprocess.PIPE)
def mat(d,z):
    s=np.exp(d[3])*z; co,si=np.cos(d[2])*s,np.sin(d[2])*s; A=np.array([[co,-si,0],[si,co,0]]); A[:,2]=[W/2+d[0]-(co*W/2-si*H/2),H/2+d[1]-(si*W/2+co*H/2)]; return A
def cubre(z):
    for d in D:
        I=cv2.invertAffineTransform(mat(d,z))
        for X,Y in ((0,0),(W,0),(0,H),(W,H)):
            u,v=I@[X,Y,1]
            if u<-1 or v<-1 or u>W+1 or v>H+1: return False
    return True
while not cubre(Z) and Z<1.25: Z+=.01
for o,d in zip(O,D):
    f=cv2.resize(cv2.warpAffine(o,mat(d,Z),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),(1080,1920),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(f,(0,0),1.1); e.stdin.write(cv2.addWeighted(f,1.45,b,-.45,0).tobytes())
e.stdin.close(); e.wait(); print(sal,len(O),'cuadros  zoom',round(Z,2),' nitidez antes',int(np.median(N[i0:i0+m])),'min',int(N[i0:i0+m].min()),'después',int(np.median([cv2.Laplacian(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),cv2.CV_64F).var() for o in O])),'min',int(min(cv2.Laplacian(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),cv2.CV_64F).var() for o in O)))
