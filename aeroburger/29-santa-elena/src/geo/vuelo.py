"""Vuelo 3D sobre terreno real: marcha por columnas de azimut -> panorama (az, tan elev) -> perspectiva. Nubes volumétricas bajas."""
import numpy as np,cv2,math,numba as nb,json
K=3; MPP=9.498020456761417; C=np.load('col3.npy',mmap_mode='r'); H=np.load('h3.npy',mmap_mode='r')
C=np.ascontiguousarray(C); H=np.ascontiguousarray(H)
def pyr(a,n):
    o=[a]
    for _ in range(n): o.append(cv2.resize(o[-1],(o[-1].shape[1]//2,o[-1].shape[0]//2),interpolation=cv2.INTER_AREA))
    return o
PC,PH=pyr(C,5),pyr(H,5)
W_,S_,E_,N_=-75.64,6.15,-75.42,6.33
_my=lambda lat:math.log(math.tan(math.pi/4+math.radians(lat)/2)); _y0,_y1=_my(N_),_my(S_); hh,ww=H.shape
def xy(lon,lat): return (lon-W_)/(E_-W_)*ww/K*MPP,(_my(lat)-_y0)/(_y1-_y0)*hh/K*MPP   # metros, y hacia el sur
def alt(x,y): return float(H[int(y/MPP*K),int(x/MPP*K)])
SUN_AZ,SUN_EL=math.radians(112),math.radians(27)
@nb.njit(fastmath=True,inline='always')
def bil(a,x,y):
    h,w=a.shape; x=min(max(x,0.),w-1.001); y=min(max(y,0.),h-1.001); i=int(x);j=int(y);u=x-i;v=y-j
    return (a[j,i]*(1-u)+a[j,i+1]*u)*(1-v)+(a[j+1,i]*(1-u)+a[j+1,i+1]*u)*v
@nb.njit(parallel=True,fastmath=True)
def pano(out,dep,c0,c1,c2,c3,c4,c5,h0,h1,h2,h3,h4,h5,cx,cy,cz,az0,daz,t0,dt,m0,near,far,sun_az):
    NR,NC=out.shape[0],out.shape[1]
    for c in nb.prange(NC):
        a=az0+c*daz; dx=math.sin(a); dy=-math.cos(a); s=near; row=NR-1  # fila NR-1 = tan más bajo
        ps=s; pt=-1e9; pr=0.;pg=0.;pb=0.; first=True
        while s<far and row>=0:
            foot=s*daz*1.05; l=max(0.,math.log2(max(foot/m0,1e-6))); li=min(int(l+.35),5); m=m0*(1<<li)
            X=(cx+dx*s)/m-.5; Y=(cy+dy*s)/m-.5
            if li==0: hgt=bil(h0,X,Y); hh_,ww_=h0.shape
            elif li==1: hgt=bil(h1,X,Y); hh_,ww_=h1.shape
            elif li==2: hgt=bil(h2,X,Y); hh_,ww_=h2.shape
            elif li==3: hgt=bil(h3,X,Y); hh_,ww_=h3.shape
            elif li==4: hgt=bil(h4,X,Y); hh_,ww_=h4.shape
            else: hgt=bil(h5,X,Y); hh_,ww_=h5.shape
            if X<0 or Y<0 or X>ww_-1 or Y>hh_-1: break
            t=(hgt-cz)/s
            if t0+(NR-1-row)*dt<=t or first:
                i=int(X);j=int(Y);i=min(i,ww_-2);j=min(j,hh_-2);u=X-i;v=Y-j;w0=(1-u)*(1-v);w1=u*(1-v);w2=(1-u)*v;w3=u*v
                q=c0 if li==0 else c1 if li==1 else c2 if li==2 else c3 if li==3 else c4 if li==4 else c5
                r=q[j,i,0]*w0+q[j,i+1,0]*w1+q[j+1,i,0]*w2+q[j+1,i+1,0]*w3
                g=q[j,i,1]*w0+q[j,i+1,1]*w1+q[j+1,i,1]*w2+q[j+1,i+1,1]*w3
                b=q[j,i,2]*w0+q[j,i+1,2]*w1+q[j+1,i,2]*w2+q[j+1,i+1,2]*w3
                if first: pr,pg,pb,pt=r,g,b,t; first=False
                while row>=0:
                    tr=t0+(NR-1-row)*dt
                    if tr>t: break
                    f=0. if t<=pt else min(max((tr-pt)/(t-pt),0.),1.)
                    out[row,c,0]=pr+(r-pr)*f; out[row,c,1]=pg+(g-pg)*f; out[row,c,2]=pb+(b-pb)*f; dep[row,c]=ps+(s-ps)*f; row-=1
                pr,pg,pb,pt,ps=r,g,b,t,s
            s+=max(m0*.55,min(s*dt*2.2+s*daz*.55,60.))
        while row>=0: dep[row,c]=1e9; row-=1
rng=np.random.default_rng(11)
def _n3(n,oct):
    v=np.zeros((48,n,n),np.float32); amp=1
    for o in range(oct):
        g=rng.random((6*2**min(o,3),8*2**o,8*2**o)).astype(np.float32)
        def rs(a,ax,m):
            q=np.arange(m)/m*a.shape[ax]; i=q.astype(int); f=q-i; f=f*f*(3-2*f); sh=[1]*3; sh[ax]=m; f=f.reshape(sh).astype(np.float32); return np.take(a,i,ax)*(1-f)+np.take(a,(i+1)%a.shape[ax],ax)*f
        v+=rs(rs(rs(g,0,48),1,n),2,n)*amp; amp*=.52
    v-=v.mean(); return v/v.std()
N3=_n3(256,5)
@nb.njit(fastmath=True,inline='always')
def tri(N,x,y,z):
    d,n=N.shape[0],N.shape[1]; i=int(math.floor(x));j=int(math.floor(y));k=int(math.floor(z));u=x-i;v=y-j;w=z-k
    i0=i&(n-1);i1=(i+1)&(n-1);j0=j&(n-1);j1=(j+1)&(n-1);k0=k%d;k1=(k+1)%d
    a=(N[k0,j0,i0]*(1-u)+N[k0,j0,i1]*u)*(1-v)+(N[k0,j1,i0]*(1-u)+N[k0,j1,i1]*u)*v
    b=(N[k1,j0,i0]*(1-u)+N[k1,j0,i1]*u)*(1-v)+(N[k1,j1,i0]*(1-u)+N[k1,j1,i1]*u)*v
    return a*(1-w)+b*w
@nb.njit(fastmath=True,inline='always')
def dens(N,x,y,z,zb,zt,cov,wind):
    p=(z-zb)/(zt-zb)
    if p<=0 or p>=1: return 0.
    prof=min(p*4,1.)*(1-p)**.7
    n=tri(N,(x+wind)/38.,y/38.,z/30.)+.45*tri(N,(x+wind*1.4)/11.,y/11.,z/11.)
    big=tri(N,(x+wind)/160.+90,y/160.,3.)
    d=n*.75+big*.9-cov+ (prof-.75)*1.6
    return min(max(d,0.),1.6)
@nb.njit(parallel=True,fastmath=True)
def clouds(ca,dep,N,cx,cy,cz,az0,daz,t0,dt,zb,zt,cov,wind,far,sx,sy,sz,jit):
    NR,NC=ca.shape[0],ca.shape[1]
    for c in nb.prange(NC):
        a=az0+c*daz; dx=math.sin(a); dy=-math.cos(a)
        for r in range(NR):
            tn=t0+(NR-1-r)*dt; T=1.; lr=0.
            if abs(tn)<1e-4: tn=1e-4
            s0=(zb-cz)/tn; s1=(zt-cz)/tn
            if s0>s1: s0,s1=s1,s0
            s0=max(s0,0.); s1=min(min(s1,dep[r,c]),far)
            if s1<=s0: ca[r,c,0]=0;ca[r,c,1]=0;ca[r,c,2]=1e9; continue
            n=int(min(max((s1-s0)/70.,10),64)); st=(s1-s0)/n; s=s0+st*jit[r&63,c&63]; dl=math.sqrt(1+tn*tn)*st; md=0.;mw=0.
            for i in range(n):
                z=cz+tn*s; x=cx+dx*s; y=cy+dy*s; d=dens(N,x,y,z,zb,zt,cov,wind)
                if d>0:
                    fade=1-s/far; d*=fade*min(1.,s/250.)*.0105
                    q=0.
                    for k in range(1,4): q+=dens(N,x+sx*k*55,y+sy*k*55,z+sz*k*55,zb,zt,cov,wind)
                    li=.22+.78*math.exp(-q*.55); e=math.exp(-d*dl); w=T*(1-e); lr+=w*li; md+=w*s; mw+=w; T*=e
                    if T<.02: break
                s+=st
            ca[r,c,0]=1-T; ca[r,c,1]=lr; ca[r,c,2]=md/mw if mw>1e-5 else 1e9
JIT=rng.random((64,64)).astype(np.float32)
def sky(az,tn):
    e=np.arctan(tn); t=np.clip(e/.5,0,1)[...,None]; base=np.array([.93,.90,.86],np.float32)*(1-t)**2+np.array([.36,.56,.80],np.float32)*(1-(1-t)**2)
    ca=np.sin(e)*math.sin(SUN_EL)+np.cos(e)*math.cos(SUN_EL)*np.cos(az-SUN_AZ); g=np.clip(ca,0,1)
    return base+(np.array([1,.80,.52],np.float32)*(.42*g**8+.5*g**90+3*(g>.99985))[...,None]).astype(np.float32),g
def render(x,y,z,yaw,pitch,roll,vf=62,W=1080,HT=1920,ss=1.0,cl=(2050,2330,.55),wind=0.,haze=1.):
    f=HT/2/math.tan(math.radians(vf)/2); u,v=np.meshgrid((np.arange(W)+.5-W/2)/f,(HT/2-np.arange(HT)-.5)/f)
    cr,sr=math.cos(roll),math.sin(roll); a,b=u*cr-v*sr,u*sr+v*cr; cp,sp=math.cos(pitch),math.sin(pitch)
    fw=cp-b*sp; zz=sp+b*cp; hd=np.hypot(a,fw); AZ=np.arctan2(a,fw).astype(np.float32); TN=(zz/hd).astype(np.float32)
    lo,hi=max(TN.min(),-6),TN.max(); A0,A1=AZ.min()-.002,AZ.max()+.002; daz=1/f/ss*.95; NC=int((A1-A0)/daz)+2; dt=1/f/ss; NR=int((hi-lo)/dt)+2
    out=np.zeros((NR,NC,3),np.float32); dep=np.zeros((NR,NC),np.float32)
    pano(out,dep,*PC,*PH,x,y,z,yaw+A0,daz,lo,dt,MPP/K,20.,26000.,SUN_AZ)
    c=np.arange(NC)*daz+A0+yaw; t=lo+(NR-1-np.arange(NR))*dt; q=4; aa,tt=np.meshgrid(c[::q],t[::q]); sk,g=sky(aa.astype(np.float32),tt.astype(np.float32)); 
    sk=cv2.resize(sk.astype(np.float32),(NC,NR)); g=cv2.resize(g.astype(np.float32),(NC,NR))
    col=(out/255)**2.0*1.25; far=dep>1e8; D=np.where(far,30000,dep)
    zh=z+np.minimum(D,26000)*t[:,None]; hd_=np.clip((2900-np.minimum(zh,z))/1500,.25,1.3).astype(np.float32)
    fog=1-np.exp(-D/11500*haze*hd_); hz=np.array([.60,.69,.80],np.float32)*(1-g[...,None]**4*.75)+np.array([1.0,.83,.60],np.float32)*g[...,None]**4*.75
    col=np.where(far[...,None],sk,col*(1-fog[...,None])+hz*fog[...,None]).astype(np.float32)
    if cl:
        q=3; dd=dep[::q,::q].copy(); ca=np.zeros(dd.shape+(3,),np.float32)
        S=(math.sin(SUN_AZ)*math.cos(SUN_EL),-math.cos(SUN_AZ)*math.cos(SUN_EL),math.sin(SUN_EL))
        clouds(ca,dd,N3,x,y,z,yaw+A0,daz*q,lo+((NR-1)%q)*dt*0,dt*q,cl[0],cl[1],cl[2],wind,16000.,*S,JIT)
        ca[...,2]=np.minimum(ca[...,2],16000); al=cv2.GaussianBlur(ca,(0,0),1.1); al=cv2.resize(al,(NC,NR),interpolation=cv2.INTER_LINEAR)
        A=np.clip(al[...,:1],0,1); li=al[...,1:2]/np.maximum(A,1e-3); cc=np.array([.50,.60,.76],np.float32)*(1-li)+np.array([1.50,1.36,1.16],np.float32)*li
        cf=1-np.exp(-al[...,2:3]/15000); cc=cc*(1-cf)+hz*1.02*cf; col=col*(1-A)+cc*A
    mx=((AZ-A0)/daz).astype(np.float32); my=((NR-1)-(TN-lo)/dt).astype(np.float32); im=cv2.remap(col,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    im=np.clip(im,0,None); im=im*(1+im/2.2**2)/(1+im*.62)*1.18; im=np.clip(im,0,1)**(1/2.0)
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
