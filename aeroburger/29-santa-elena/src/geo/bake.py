# Hornea color+luz a rejilla 3x del DEM. Coordenadas: px DEM (Mercator z14)
import numpy as np,cv2,math,time,rasterio
from rasterio.warp import transform
from affine import Affine
cv2.setNumThreads(4); t0=time.time()
H=np.load('dem.npy'); h,w=H.shape; K=3
W_,S_,E_,N_=-75.64,6.15,-75.42,6.33
R=np.load('sr.npy',mmap_mode='r'); tr=Affine(*np.load('raw_tr.npy')); crs=open('crs.txt').read()
mpp=math.cos(math.radians(6.24))*40075016.686/(256*2**14); print('m/px',mpp)
# mapeo grueso mercator->utm->px SR
gx,gy=np.meshgrid(np.linspace(0,w,65),np.linspace(0,h,65)); lon=W_+gx/w*(E_-W_)
my=lambda lat:np.log(np.tan(np.pi/4+np.radians(lat)/2)); y0,y1=my(N_),my(S_); lat=np.degrees(2*np.arctan(np.exp(y0+gy/h*(y1-y0)))-np.pi/2)
xs,ys=transform('EPSG:4326',crs,lon.ravel().tolist(),lat.ravel().tolist()); inv=~tr
c=np.array([inv*(a,b) for a,b in zip(xs,ys)])*4; MX=c[:,0].reshape(65,65).astype(np.float32);MY=c[:,1].reshape(65,65).astype(np.float32)
HH,WW=h*K,w*K
def up(m,y0,y1): # interpola malla gruesa a filas y0:y1
    qx=(np.arange(WW)/WW*64).astype(np.float32); qy=(np.arange(y0,y1)/HH*64).astype(np.float32)
    a,b=np.meshgrid(qx,qy); return cv2.remap(m,a,b,cv2.INTER_LINEAR)
T=np.empty((HH,WW,3),np.uint8)
for y in range(0,HH,512):
    e=min(HH,y+512); a,b=up(MX,y,e),up(MY,y,e); r0=max(0,int(b.min())-3); r1=min(R.shape[0],int(b.max())+4)
    T[y:e]=cv2.remap(np.asarray(R[r0:r1]),a,b-r0,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
print('tex',T.shape,time.time()-t0)
f=T.astype(np.float32)/255; lum=f@np.array([.3,.59,.11],np.float32); sat=f.max(2)-f.min(2)
green=np.clip((f[...,1]-np.maximum(f[...,0],f[...,2]))*14+.55,0,1)
dark=np.clip((.36-lum)*5,0,1); forest=cv2.GaussianBlur(np.clip(np.maximum(green*dark,dark*.8),0,1),(0,0),2.5)
rng=np.random.default_rng(4)
def noise(sig):
    n=rng.standard_normal((HH//2+1,WW//2+1)).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),sig/2) if sig>1 else n; n=cv2.resize(n,(WW,HH),interpolation=cv2.INTER_CUBIC); return n/n.std()
Hs=cv2.GaussianBlur(H,(0,0),2.8); H3=cv2.resize(Hs,(WW,HH),interpolation=cv2.INTER_CUBIC)
n1,n2=noise(1.3),noise(3)
import pickle,shapely
G,bh,nf=pickle.load(open('bld.pkl','rb')); G=shapely.from_wkb(G); B=np.zeros((HH,WW),np.float32); r0=np.random.default_rng(2)
ar=shapely.area(G)*110600*110000; lat_=lambda v:(np.log(np.tan(np.pi/4+np.radians(v)/2))-y0)/(y1-y0)*HH; lon_=lambda v:(v-W_)/(E_-W_)*WW
cen=shapely.centroid(G); cx_,cy_=shapely.get_x(cen),shapely.get_y(cen)
u=r0.random(len(G)); hgt=5+5*u+np.where(ar>140,4*u,0)
rur=(cx_>-75.545); pob=(cy_<6.232)&(cx_>-75.583)&(cx_<-75.548); tw=~rur&(ar>230)&(ar<1300)&(u>np.where(pob,.45,.80)); hgt=np.where(tw,np.where(pob,38,24)+r0.random(len(G))*38,hgt); hgt=np.where(ar>2500,9+u*6,hgt)
hgt=np.where(np.isfinite(bh)&(bh<130),bh,np.where(np.isfinite(nf)&(nf<40),nf*3,hgt))
hgt=np.where(rur,4+2*u,hgt)
for i in np.argsort(hgt):
    if hgt[i]<3: continue
    for p in (G[i].geoms if G[i].geom_type=='MultiPolygon' else [G[i]]):
        c=np.asarray(p.exterior.coords)[:,:2]; q=np.c_[lon_(c[:,0])-.5,lat_(c[:,1])-.5]; cv2.fillPoly(B,[np.round(q*16).astype(np.int32)],float(hgt[i]),lineType=cv2.LINE_8,shift=4)
print('edificios',time.time()-t0)
hgt=0;bm=(B>0).astype(np.float32); forest*=1-bm; edge=np.clip(cv2.dilate(B,np.ones((3,3)))-B,0,20)*(1-bm)
H3=H3+forest*(n1*1.9+n2*1.0+5)+B
az,el=math.radians(112),math.radians(27); L=np.array([math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)])
m=mpp/K; gy_,gx_=np.gradient(H3,m); nn=1/np.sqrt(gx_**2+gy_**2+1); lam=np.clip((-gx_*L[0]-gy_*L[1]+L[2])*nn,0,None)/L[2]
sky=.55+.45*nn; ao=np.clip(1+(H3-cv2.GaussianBlur(H3,(0,0),9))/38,.55,1.25)
del gx_,gy_,n1,n2
# sombras proyectadas a 1x
S=np.zeros_like(Hs); st=np.array([L[0],L[1]])/math.hypot(L[0],L[1]); tan=math.tan(el); sh=np.ones_like(Hs)
for k in range(1,130):
    d=k*1.6; M=np.float32([[1,0,-st[0]*d],[0,1,-st[1]*d]]); q=cv2.warpAffine(Hs,M,(w,h),borderMode=cv2.BORDER_REPLICATE); sh=np.minimum(sh,np.clip(1-(q-Hs-d*mpp*tan)/14,0,1))
sh=cv2.resize(cv2.GaussianBlur(sh,(0,0),1),(WW,HH))
alb=np.clip(f,0,1)**1.35; alb=alb*1.05+np.array([.020,.040,.016],np.float32)*(.35+green[...,None]) # levanta el bosque
g=alb.mean(2,keepdims=True); alb=g+(alb-g)*1.22; alb*=(1-.25*np.clip(edge/14,0,1))[...,None]*np.array([1.04,1.0,.93],np.float32)
sun=np.array([1.0,.84,.58],np.float32)*1.95; amb=np.array([.40,.50,.66],np.float32)*.62
out=alb*(sun*(np.clip(lam,0,1.9)*sh)[...,None]+amb*(sky*ao)[...,None]); print('lin',np.percentile(out,[1,50,99]))
out=np.clip(out/1.25,0,1)**(1/2.0)
np.save('col3.npy',(out*255).astype(np.uint8)); np.save('h3.npy',H3.astype(np.float32)); print(time.time()-t0)
cv2.imwrite('bake.jpg',cv2.resize((out*255).astype(np.uint8)[...,::-1],(1282,1055),interpolation=cv2.INTER_AREA))
