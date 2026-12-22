"""Terreno: relieve real alrededor de Aero Burger (3 km -> 80 m), carretera, explanada y máscaras. Guarda TMP/terreno.npz y TMP/suelo.png"""
import numpy as np, cv2, os; cv2.setNumThreads(3); from scipy.ndimage import map_coordinates; from scipy.spatial import cKDTree; from scipy.interpolate import CubicSpline
AQUI=os.path.dirname(os.path.abspath(__file__)); TMP=os.environ['TMP3']; LADO=80.; R=35.; Z0=1.2; r_=np.random.default_rng(4)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def ruido(n,sig,sem):
    k=np.random.default_rng(sem).standard_normal((max(8,int(n/sig*2)),)*2).astype(np.float32); k=cv2.GaussianBlur(k,(0,0),1); k=cv2.resize(k,(n,n),interpolation=cv2.INTER_CUBIC); return k/k.std()
CAR=np.array([(-44,-12.5),(-34,-11.2),(-22,-9.6),(-10,-8.6),(2,-8.2),(12,-7.4),(19,-3.2),(22,4),(19.5,11.5),(12,17),(2,19.5),(-8,21.5),(-15,26),(-17,33),(-18,42)],float)
def carretera(n=2400):
    d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(CAR,axis=0),axis=1))]); s=np.linspace(0,d[-1],n); return CubicSpline(d,CAR)(s),s
def hace(n=1400):
    g=(np.arange(n)+.5)/n*LADO-LADO/2; X,Y=np.meshgrid(g,g); d=np.load(AQUI+'/../datos/relieve.npz')['h']; k=256/LADO; h=map_coordinates(d,[128+Y*k,128-X*k],order=3,mode='nearest'); h=(h-2591)*.105; h=np.where(h<-1.,-1-2.6*np.tanh((-h-1)/5),h); h+=2.2*ss(10,34,Y)*(1-.3*ss(0,30,np.abs(X)))
    h+=ruido(n,60,1)*.16+ruido(n,18,2)*.045; q=np.sqrt(((X+.5)/13.5)**2+((Y-3.5)/10.)**2); w=1-ss(.85,1.45,q); h=h*(1-w)+Z0*w
    P,s=carretera(); hp=map_coordinates(cv2.GaussianBlur(h,(0,0),30),[(P[:,1]+LADO/2)/LADO*n-.5,(P[:,0]+LADO/2)/LADO*n-.5],order=1,mode='nearest'); hp=cv2.GaussianBlur(hp[None].astype(np.float32),(0,0),60)[0]; dist,ix=cKDTree(P).query(np.stack([X.ravel(),Y.ravel()],1),workers=4); dist=dist.reshape(n,n); ix=ix.reshape(n,n); wr=1-ss(2.6,5.4,dist); h=h*(1-wr)+(hp[ix]-.03)*wr
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; lado=np.sign((X-P[ix,0])*T[ix,1]-(Y-P[ix,1])*T[ix,0])*dist
    # campo silletero: surcos en la ladera derecha y al frente
    f1=1-ss(.86,1.02,np.sqrt(((X-17)/11.5)**2+((Y+19.5)/8.2)**2)); f2=1-ss(.86,1.02,np.sqrt(((X+16)/8.5)**2+((Y+23)/6.)**2))*1.; f3=1-ss(.86,1.02,np.sqrt(((X-27.5)/5.5)**2+((Y-14)/8)**2)); campo=np.maximum(np.maximum(f1,f2),f3)*(dist>3.6)*(np.hypot(X,Y)<R-1.0)
    sit=(1-ss(.70,.86,q)); return dict(h=h.astype(np.float32),dist=dist.astype(np.float32),lado=lado.astype(np.float32),s=s[ix].astype(np.float32),campo=campo.astype(np.float32),sitio=sit.astype(np.float32))
def en(M,x,y):
    n=M.shape[0]; x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); o=map_coordinates(M,[(y.ravel()+LADO/2)/LADO*n-.5,(x.ravel()+LADO/2)/LADO*n-.5],order=1,mode='nearest'); return o.reshape(x.shape) if x.shape else float(o[0])
def suelo(t,n=4096):
    A={k:cv2.resize(v,(n,n),interpolation=cv2.INTER_LINEAR) for k,v in t.items()}; g=(np.arange(n)+.5)/n*LADO-LADO/2; X,Y=np.meshgrid(g,g); mix=lambda a,b,w:a*(1-w[...,None])+np.array(b,np.float32)*w[...,None]
    a=ruido(n,150,11);b=ruido(n,34,12);c=ruido(n,7,13);f=np.random.default_rng(3).standard_normal((n,n)).astype(np.float32); f=cv2.GaussianBlur(f,(0,0),.8)*2.2
    C=np.ones((n,n,3),np.float32)*np.array([.095,.135,.030],np.float32); C=mix(C,(.17,.185,.05),np.clip(.5+.35*a+.2*b,0,1)); C=mix(C,(.20,.14,.07),np.clip(.55*(b*.6+c*.5)-.25,0,1)); C*=(1+.16*c+.10*f)[...,None]
    bos=ss(8,16,Y)*np.clip(.6+.3*a,0,1); C=mix(C,(.085,.055,.028),bos*.75); C=mix(C,(.085,.050,.030),A['campo']*.92); C*=(1+.05*c+.12*f)[...,None]
    # gravilla del local
    gr=((X>-1.6)&(X<9.6)&(Y>-1.5)&(Y<12.6)).astype(np.float32); gr=cv2.GaussianBlur(gr,(0,0),46)+.10*c+.24*b; gr=ss(.42,.60,gr)*((X>-4.)&(X<11.6)&(Y>-3.2)&(Y<14.4)); G=np.ones_like(C)*np.array([.33,.305,.27],np.float32)*(1+.20*c+.42*f)[...,None]; C=C*(1-gr[...,None])+G*gr[...,None]
    d=np.abs(A['lado']); an=2.45; ro=1-ss(an-.05,an+.05,d+.035*b); As=np.ones_like(C)*np.array([.050,.050,.053],np.float32)*(1+.10*a+.10*c+.30*f)[...,None]; C=C*(1-ro[...,None])+As*ro[...,None]
    des=np.clip(1.05-.35*np.abs(c)-.15*np.abs(b),.2,1); li=(1-ss(.045,.075,np.abs(d-2.22)))*des; C=mix(C,(.62,.62,.58),li); am=(1-ss(.05,.08,np.abs(A['lado'])))*((A['s']%2.6)<1.45)*des; C=mix(C,(.72,.44,.045),am)
    an2=((d>an)&(d<an+.75)&(A['lado']>0)*(Y<0)).astype(np.float32); C=mix(C,(.36,.34,.31),cv2.GaussianBlur(an2,(0,0),1.5)*np.clip(.92-.12*np.abs(c),0,1)*.9)
    C=np.clip(C,0,1); q=np.where(C<.0031308,C*12.92,1.055*C**(1/2.4)-.055); cv2.imwrite(TMP+'/suelo.png',(q[::-1,:,::-1]*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1]); alt=f*.5+c*.25; alt=alt*(1-ro*.55); alt=((alt-alt.min())/(alt.max()-alt.min())*255).astype(np.uint8); cv2.imwrite(TMP+'/suelo_h.png',alt[::-1],[cv2.IMWRITE_PNG_COMPRESSION,1]); return gr
if __name__=='__main__':
    t=hace(); gr=suelo(t); t['grava']=cv2.resize(gr,(1400,1400),interpolation=cv2.INTER_AREA); np.savez(TMP+'/terreno.npz',**t); print({k:(round(float(v.min()),2),round(float(v.max()),2)) for k,v in t.items()})
