# Recortes limpios para los 3 posts. uso: python recortes.py <carpeta de trabajo con out/rev/torre.png y torre_m.png>
import sys,os,cv2,numpy as np
S=sys.argv[1]; A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/'); V=A+'../../33-dinamicas/assets/'
lab=lambda i:cv2.cvtColor(i.astype(np.float32)/255,cv2.COLOR_BGR2LAB); bgr=lambda l:(np.clip(cv2.cvtColor(l.astype(np.float32),cv2.COLOR_LAB2BGR),0,1)*255+.5).astype(np.uint8)
G=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def limpia(im,a,e=7):  # el color del borde sale de adentro del plato: sin filo oscuro del fondo viejo
    c=(cv2.erode((a>.95).astype(np.uint8),np.ones((e,e),np.uint8))).astype(np.float32); w=G(c,5)[...,None]; q=G(im*c[...,None],5)/np.maximum(w,1e-4); k=np.where(w>1e-3,1-G(c,1.5)[...,None],0); return np.clip(im*(1-k)+q*k,0,255).astype(np.uint8)
def guarda(n,im,a): cv2.imwrite(A+n+'.png',np.dstack([im,(np.clip(a,0,1)*255).astype(np.uint8)]),[cv2.IMWRITE_PNG_COMPRESSION,9]); print(n,im.shape)
# --- airbus: sin la tira de papel que colgaba, carne con luz
x=cv2.imread(V+'airbus_fruta.png',-1); im,a=x[...,:3],x[...,3].astype(np.float32)/255; H,W=a.shape; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
fin=np.interp(xx[0],[1330,1375,1440,1500,1560,1610,1640,1690],[800,806,826,838,838,815,770,600]); fuera=(xx>1300+np.clip(yy-790,0,400)*.42)&(yy>fin[None]); lech=(xx<1440)&(yy>870)&(xx<1338+100*np.sqrt(np.clip((yy-868)/150,0,1)))
a=a*(1-G((fuera&~lech),1.4)); l=lab(im); c=G(np.clip((58-l[...,0])/34,0,1)*np.clip((l[...,1]-1)/7,0,1)*(yy>430),3); l[...,0]+=c*6; l[...,2]+=c*9; l[...,1]+=c*1.5; im=bgr(l); guarda('airbus',im,a)
# --- hoja: brillo menos plástico
h=cv2.imread(V+'hoja.png',-1); l=lab(h[...,:3]); L=l[...,0]; l[...,0]=np.where(L>52,52+(L-52)*.42,L); cv2.imwrite(A+'hoja.png',np.dstack([bgr(l),h[...,3]]))
# --- torre: la foto venía cortada a los lados; se completa el aro y el borde del plato
im=cv2.imread(S+'/out/rev/torre.png'); m=cv2.imread(S+'/out/rev/torre_m.png',0).astype(np.float32)/255; m=np.vstack([m,np.repeat(m[-1:],70,0)]); im=np.vstack([im,im[-1:].repeat(70,0)]); H,W=m.shape; P=240
X=np.r_[380:600,1060:1200]; Y=np.array([np.where(m[1500:1866,x]>.5)[0].max()+1500 for x in X]); k=Y<1860; cb=np.polyfit(X[k],Y[k],2); im[1790:,560:1100]=im[1790-(H-1790):1790,560:1100][::-1]  # despicado de abajo
yb=np.polyval(cb,np.arange(480,1160)); m[1770:]*=0; m[1770:,480:1160]=1; xs=np.arange(W); m0=cv2.imread(S+'/out/rev/torre_m.png',0).astype(np.float32)/255; m[1770:1866]=m0[1770:1866]; yb=np.minimum(yb,1905); z=np.clip((yb[None]-np.arange(1770,H)[:,None])/2+.5,0,1); m[1770:,480:1160]=z; m[:,:14]=m[:,14:15]; m[:,-14:]=m[:,-15:-14]; m[:300,900:]=0
g=cv2.cvtColor(im,6); pts=[]
for X in range(4,W-3,40):
    c=np.where(G(g,2)[1180:1560,X]<58)[0]
    if len(c)>25: pts.append((X,1180+(c.max()+np.median(c))/2))
A0,A1=np.mean(pts[:2],0),np.mean(pts[-2:],0); pts=pts+[(4,786),(1478,856)]*4; (cx,cy),(d1,d2),ang=cv2.fitEllipse(np.array(pts,np.float32)); print('aro',cx,cy,d1/2,d2/2,ang)
I=cv2.copyMakeBorder(im,0,0,P,P,cv2.BORDER_REFLECT_101).astype(np.float32); M=cv2.copyMakeBorder(m,0,0,P,P,cv2.BORDER_REPLICATE); yy,xx=np.mgrid[0:H,0:W+2*P].astype(np.float32); u,v=xx-P-cx,yy-cy; t=np.deg2rad(ang)
r1=(u*np.cos(t)+v*np.sin(t))/(d1/2); r2=(-u*np.sin(t)+v*np.cos(t))/(d2/2); r=np.hypot(r1,r2); gr=np.hypot(*np.gradient(r)[::-1]); d=(r-1)/np.maximum(gr,1e-6)
def frente(X): c=np.where((np.abs(xx[0]-P-X)<1))[0][0]; b=np.where(d[int(cy):,c]>0)[0][0]; return int(cy)+b
e0,e1=A0[1]-frente(A0[0]),A1[1]-frente(A1[0]); print('ajuste',e0,e1); sh=np.where(xx<P+W/2,e0,e1)*np.clip((v+40)/230,0,1); d=d-sh*.93  # distancia en px al centro del aro
gro=np.interp(v,[-420,-150,150,420],[9,18,30,36]); ext=np.clip(np.maximum((P+10-xx)/14,(xx-(P+W-10))/14),0,1); lad=np.maximum(P-xx,xx-P-W); lp=np.maximum(lad,0); I=cv2.remap(im.astype(np.float32),np.where(xx<P,lp*1.9,np.where(xx>=P+W,W-1-lp*1.9,xx-P)),yy+lp*.75,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)  # comida de la orilla sin que parezca espejo
com=I*(1-np.clip((d+gro+70)/110,0,1)[...,None]*.55); s=np.clip(1-np.abs(d)/gro,0,1); aro=np.array([26,24,20],np.float32)+(np.exp(-((d+gro*.35)/5)**2)*62+s*10)[...,None]*np.array([1.05,1,.95],np.float32)
cue=np.where((xx<P)[...,None],im[1400:1540,4:30].mean((0,1)),im[1400:1500,W-60:W-45].mean((0,1)))*(1-np.clip(lad/110,0,1)[...,None]*.26)*(1-np.clip(1-(d-gro)/26,0,1)[...,None]*.3); N=np.where((d<-gro)[...,None],com,np.where((d<gro)[...,None],aro,cue)); N=G(N,1.1)
I=I*(1-ext[...,None])+N*ext[...,None]; Me=np.clip((gro-d)/2+.5,0,1); base=np.where(xx<P,np.interp(yy,[1240,1330,1400,1460,1510,1560,1585],[-80,-74,-63,-48,-28,2,20]),-999)+P; cuer=((xx>base)&(yy>cy)&(yy<1583)&(xx<P+30)).astype(np.float32)
a=np.clip((M-.45)/.35,0,1); a=a*(1-ext)+np.maximum(Me,G(cuer,1.2))*ext; dere=(xx>P+W-14); a=np.where(dere&(d>-gro)&(v<-150),a*np.clip((v+188)/16,0,1),a); cos=G((np.abs(xx-P-6)<13)&(d>gro+6)&(yy<1590),3)[...,None]; I=I*(1-cos)+cv2.GaussianBlur(I,(0,0),sigmaX=16,sigmaY=2)*cos; tras=Me*(v<-60)*(np.abs(xx-P-W/2)>W/2-170); I=I*a[...,None]+np.where((tras>a)[...,None],aro,I)*(1-a[...,None]); a=np.maximum(a,tras); bx=np.s_[1500:1640,P-90:P+90]; a[bx]=np.clip((G(a[1440:1700,P-150:P+150],13)[60:200,60:240]-.5)*9+.5,0,1); a=G(cv2.erode(a,np.ones((5,5),np.uint8)),1.3)
l=lab(np.clip(I,0,255)); l[...,0]=np.clip(l[...,0]*1.03+1,0,100); l[...,1:]*=1.03; I=bgr(l); q=np.argwhere(a>.1); (y0,x0),(y1,x1)=q.min(0),q.max(0); I=limpia(I,a); guarda('torre',I[y0:y1,x0:x1],a[y0:y1,x0:x1])
# --- mano: fuera las manchas naranjas y negras del fondo viejo pegadas al papel
x=cv2.imread(V+'mano.png',-1); im,a=x[...,:3],x[...,3].astype(np.float32)/255; B,_,R=[G(c,1) for c in cv2.split(im)]; b=np.zeros_like(a,bool); b[385:455,560:700]=1; yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]
f=((a>.5)&~(b&((R>B+20)|(np.maximum(B,R)<95))&(yy<452-(xx-560)*.42))).astype(np.uint8); f=cv2.morphologyEx(f,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(7,7)))
z=G(((xx<820)&(yy>330)&(yy<1200)),6); a2=a*(1-z)+np.minimum(a,G(cv2.erode(f,np.ones((5,5),np.uint8)),1.4))*z; im=(limpia(im,a2,5)*z[...,None]+im*(1-z[...,None])).astype(np.uint8); guarda('mano',im,a2)
