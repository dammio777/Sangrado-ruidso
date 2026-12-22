"""Cámara del vuelo: Medellín (pista del Olaya) -> Santa Elena. Uso: python a_camara.py prueba|N0 N1 salida"""
import os,sys; GEO=os.environ['GEO']; D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D,D+'/geo']; os.chdir(GEO)
from vuelo import *; from scipy.interpolate import PchipInterpolator, CubicSpline
FPS=30; AERO=xy(-75.4923,6.2299)
#        t    lon      lat      z     mira lon  lat    cabeceo alabeo
K=[(-.5,-75.6015,6.2035,2290,-75.5835,6.2380,-.36, .00),
   ( 2.5,-75.5905,6.2190,2520,-75.5690,6.2520,-.34, .05),
   ( 5.2,-75.5700,6.2350,2830,-75.5250,6.2480,-.29, .20),
   ( 7.6,-75.5460,6.2405,3060,-75.4990,6.2360,-.25, .06),
   ( 9.8,-75.5230,6.2375,3200,-75.4923,6.2299,-.33,-.10),
   (11.4,-75.5055,6.2335,3010,-75.4923,6.2299,-.60,-.03)]
T=[k[0] for k in K]; P=np.array([xy(k[1],k[2])+(k[3],)+xy(k[4],k[5])+(k[6],k[7]) for k in K]); CS=CubicSpline(T,P)
def cam(t):
    x,y,z,lx,ly,p,r=CS(t); return x,y,z,math.atan2(lx-x,-(ly-y)),p,r
def nubes(t):
    """poca nube sobre la ciudad (el cruce dura medio segundo); más nube al llegar a la montaña"""
    u=min(max((t-3.0)/2.4,0),1); return 1.25+(.66-1.25)*u*u*(3-2*u)
def cuadro(i,W=1080,HT=1920,ss=1.0): t=i/FPS; return render(*cam(t),vf=60,W=W,HT=HT,ss=ss,cl=(2290,2600,nubes(t)),wind=t*26)
def proyecta(t,p,W=1080,HT=1920,vf=60):
    x,y,z,yaw,pi,ro=cam(t); f=HT/2/math.tan(math.radians(vf)/2); dx,dy,dz=p[0]-x,p[1]-y,p[2]-z; fw=dx*math.sin(yaw)-dy*math.cos(yaw); rt=dx*math.cos(yaw)+dy*math.sin(yaw)
    cp,sp=math.cos(pi),math.sin(pi); q=fw*cp+dz*sp; b=-fw*sp+dz*cp
    if q<50: return None
    a,b=rt/q,b/q; cr,sr=math.cos(ro),math.sin(ro); u,v=a*cr+b*sr,-a*sr+b*cr; return W/2+u*f,HT/2-v*f,math.hypot(math.hypot(dx,dy),dz)
LUG={'Medellín':(-75.5736,6.2475),'Parque Arví':(-75.5030,6.2806),'Santa Elena':(-75.4985,6.2105),'Aero Burger':(-75.4923,6.2299)}
if __name__=='__main__':
    if sys.argv[1]=='prueba':
        import time; R=[]
        for t in [0,1.5,3,4.5,6,7.5,9,10,11]:
            t0=time.time(); im=cuadro(int(t*30)); q=cv2.resize(im,(432,768),interpolation=cv2.INTER_AREA).copy()
            for n,(lo,la) in LUG.items():
                a=xy(lo,la); r=proyecta(t,a+(alt(*a),))
                if r and 0<r[0]<1080 and 0<r[1]<1920: cv2.circle(q,(int(r[0]*.4),int(r[1]*.4)),5,(255,0,0),-1); cv2.putText(q,n.encode('ascii','ignore').decode(),(int(r[0]*.4),int(r[1]*.4)),0,.6,(255,255,255),2)
            R.append(q); print(t,round(time.time()-t0,2),[round(float(v),2) for v in cam(t)],round(alt(*cam(t)[:2])),flush=True)
        while len(R)<10: R.append(R[-1]*0)
        cv2.imwrite('t2.jpg',np.vstack([np.hstack(R[:5]),np.hstack(R[5:])])[...,::-1])
    else:
        import base; a,b=int(sys.argv[1]),int(sys.argv[2]); s=float(os.environ.get('ESC','1')); w,h=int(1080*s),int(1920*s); e=base.salida(sys.argv[3],w,h,True)
        for i in range(a,b): e.stdin.write(cuadro(i,w,h).tobytes()); (i%30==0) and print(i,flush=True)
        e.stdin.close(); e.wait()
