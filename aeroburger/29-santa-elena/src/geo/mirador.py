"""Vista fija desde el filo de Santa Elena hacia el occidente: profundidad, luz y luces de la ciudad (posiciones reales de edificios) para el afiche."""
import numpy as np,cv2,math,numba as nb,pickle,shapely,sys
H=np.load('dem13.npy').astype(np.float32); h,w=H.shape; W_,S_,E_,N_=-75.95,6.02,-75.44,6.45; MPP=math.cos(math.radians(6.24))*40075016.686/(256*2**13)
my=lambda la:np.log(np.tan(np.pi/4+np.radians(la)/2)); y0,y1=my(N_),my(S_); xy=lambda lo,la:((lo-W_)/(E_-W_)*w*MPP,(my(la)-y0)/(y1-y0)*h*MPP)
Hs=cv2.GaussianBlur(H,(0,0),1.5); gy,gx=np.gradient(Hs*1.35,MPP); n=1/np.sqrt(gx**2+gy**2+1)
def lam(az,el): a,e=math.radians(az),math.radians(el); return np.clip((-gx*math.sin(a)*math.cos(e)+gy*math.cos(a)*math.cos(e)+math.sin(e))*n,0,1.4).astype(np.float32)
L=np.dstack([lam(200,24),lam(300,24),n.astype(np.float32)])
@nb.njit(fastmath=True)
def b(a,x,y):
    i=int(x);j=int(y);u=x-i;v=y-j; return (a[j,i]*(1-u)+a[j,i+1]*u)*(1-v)+(a[j+1,i]*(1-u)+a[j+1,i+1]*u)*v
@nb.njit(parallel=True,fastmath=True)
def rend(H,L,cx,cy,cz,yaw,f,hor,Wd,Hd,mpp,vex):
    D=np.full((Hd,Wd),1e9,np.float32); O=np.zeros((Hd,Wd,3),np.float32); hh,ww=H.shape
    for c in nb.prange(Wd):
        a=yaw+math.atan((c+.5-Wd/2)/f); dx=math.sin(a);dy=-math.cos(a); ca=math.cos(a-yaw); s=250.; row=Hd-1; pr=1e9
        while s<46000 and row>=0:
            X=(cx+dx*s)/mpp;Y=(cy+dy*s)/mpp
            if X<1 or Y<1 or X>ww-3 or Y>hh-3: break
            z=(b(H,X,Y)-s*s/2/7.4e6-cz)*vex; r=hor-z/(s*ca)*f
            if r<row+1:
                r0=max(int(math.ceil(r)),0)
                for q in range(r0,row+1): D[q,c]=s; O[q,c,0]=b(L[:,:,0],X,Y);O[q,c,1]=b(L[:,:,1],X,Y);O[q,c,2]=b(L[:,:,2],X,Y)
                row=min(row,r0-1)
            s+=max(3.,s*.0016)
    return D,O
lo,la,z,yaw,vf=[float(v) for v in sys.argv[1:6]] if len(sys.argv)>5 else (-75.531,6.238,2640,275,50)
Wd,Hd=2160,3840; f=Hd/2/math.tan(math.radians(vf)/2); hor=Hd*.44; cx,cy=xy(lo,la); yw=math.radians(yaw); VEX=1.35
D_,O=rend(Hs,np.ascontiguousarray(L),cx,cy,z,yw,f,hor,Wd,Hd,MPP,VEX)
G,bh,nf=pickle.load(open('bld.pkl','rb')); c=shapely.centroid(shapely.from_wkb(G)); X,Y=xy(shapely.get_x(c),shapely.get_y(c)); zz=Hs[np.clip((Y/MPP).astype(int),0,h-1),np.clip((X/MPP).astype(int),0,w-1)]
dx,dy=X-cx,Y-cy; fw=dx*math.sin(yw)-dy*math.cos(yw); rt=dx*math.cos(yw)+dy*math.sin(yw); d=np.hypot(dx,dy); u=Wd/2+rt/fw*f; v=hor-(zz+12-d*d/2/7.4e6-z)*VEX/fw*f; ok=(fw>400)&(u>2)&(u<Wd-3)&(v>2)&(v<Hd-3); u,v,d=u[ok],v[ok],d[ok]; vis=D_[v.astype(int),u.astype(int)]>d*.93; P=np.c_[u,v,d][vis]
np.savez_compressed('mirador.npz',D=D_.astype(np.float32),O=(np.clip(O/1.4,0,1)*255).astype(np.uint8),P=P.astype(np.float32),hor=hor); print('luces',len(P),'suelo',Hs[int(cy/MPP),int(cx/MPP)])
g=np.where(D_>1e8,235,np.clip(O[...,1]*150,0,220)*np.exp(-D_/60000)+(1-np.exp(-D_/26000))*200).astype(np.uint8); g=cv2.cvtColor(g,cv2.COLOR_GRAY2BGR)
for a,b_,_ in P[::3]: cv2.circle(g,(int(a),int(b_)),3,(0,160,255),-1)
cv2.imwrite('mirador.jpg',cv2.resize(g,(540,960),interpolation=cv2.INTER_AREA))
