"""Cierra los recortes de recortes.py (platos completos, sin huecos), corrige el blanco, sube sombras y guarda WebP con transparencia.
Uso: python acabado.py carpeta_de_recortes   (ahí también van aero2.png y gavilan2.png: las fotos chicas ampliadas con IA)"""
import sys,os,cv2,numpy as np
A=os.path.dirname(os.path.abspath(__file__))+'/../..'; T=sys.argv[1]; O4=A+'/36-en-caso-de-hambre/assets/'; O5=A+'/37-detector-de-mentiras/assets/'
rd=lambda f:cv2.imread(f'{T}/{f}.png',-1)
def pol(sh,P,s=1,o=(0,0)): m=np.zeros(sh[:2],'u1'); cv2.fillPoly(m,[np.round((np.array(P,'f4')-o)*s*16).astype(int)],255,cv2.LINE_AA,4); return m/255.
def eli(sh,cx,cy,rx,ry,g=0): m=np.zeros(sh[:2],'u1'); cv2.ellipse(m,(round(cx*16),round(cy*16)),(round(rx*16),round(ry*16)),g,0,360,255,-1,cv2.LINE_AA,4); return m/255.
def lev(a,l=.4,h=.75): return np.clip((a.astype('f4')/255-l)/(h-l),0,1)
def lleno(a): m=(a>.5).astype('u1'); c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); q=np.zeros_like(m); cv2.drawContours(q,[max(c,key=cv2.contourArea)],-1,1,-1); return cv2.GaussianBlur(cv2.erode(q,np.ones((5,5))).astype('f4'),(0,0),1.2)
def gr(a): k,l,s,_=cv2.connectedComponentsWithStats((a>.3).astype('u1')); return a*cv2.dilate((l==1+np.argmax(s[1:,4])).astype('f4'),np.ones((5,5)))
def fin(n,im,a,blanco=None,wb=.8,gam=.8,sat=1.1,des=(),o=O4,mx=1900,sh=.35,dora=0,azul=0):
    b=im[...,:3].astype('f4')/255
    if blanco: x,y,r=blanco; m=np.median(b[y-r:y+r,x-r:x+r].reshape(-1,3),0); b=b*(1+wb*(m.max()/m-1))
    b=b.clip(0,1)**gam; g=b.mean(2,keepdims=True); b=g+(b-g)*sat; b=(b+sh*(b-cv2.GaussianBlur(b,(0,0),2))).clip(0,1)
    if azul: g=b[...,1:2]; b=np.dstack([np.minimum(b[...,:1],g*(azul-.10*np.clip((.62-b.max(2,keepdims=True))/.2,0,1))),b[...,1:]])   # quita el tinte azul/morado de las luces del local
    if dora: L=cv2.GaussianBlur(b.max(2),(0,0),1.5)[...,None]; w=np.exp(-(L/.34)**2)*np.clip(b[...,2:3]-b[...,1:2]*.93+.06,0,.12)/.12; b=(b+dora*w*np.array([.045,.115,.215],'f4')).clip(0,1)   # lo negro de la parrilla pasa a dorado
    r=np.dstack([b*255,a*255]).round().clip(0,255).astype('u1'); ys,xs=np.where(a>.02); r=r[max(ys.min()-3,0):ys.max()+4,max(xs.min()-3,0):xs.max()+4]
    k=mx/max(r.shape[:2])
    if k<1: r=cv2.resize(r,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    cv2.imwrite(o+n+'.webp',r,[cv2.IMWRITE_WEBP_QUALITY,93]); print(n,r.shape[1],r.shape[0])
# --- en caso de hambre
h=rd('aero2')   # foto de estudio: de aquí sale la canasta de papas
B=[(606,268),(611,252),(619,237),(633,222),(652,210),(663,204),(660,185),(668,170),(680,152),(697,149),(703,151),(702,135),(710,125),(722,123),(735,121),(750,117),(762,120),(773,124),(780,116),(790,117),(796,130),(805,134),(815,150),(825,165),(832,163),(842,165),(848,140),(852,115),(865,95),(880,86),(897,87),(920,97),(940,114),(951,130),(958,150),(958,170),(966,171),(976,177),(992,190),(1008,200),(1025,196),(1045,191),(1060,188),(1071,197),(1077,215),(1078,245),(1074,275),(1069,300),(1071,330),(1078,355),(1083,385),(1083,410),(1079,428),(1078,445),(1077,470),(1072,500),(1060,540),(1046,600),(1031,650),(1015,695),(1005,712),(985,723),(950,733),(900,739),(860,742),(830,740),(800,733),(770,724),(745,711),(720,697),(705,684),(695,660),(684,620),(674,570),(662,515),(640,487),(622,455),(617,430),(619,405),(630,385),(643,374),(640,362),(627,342),(615,318),(607,292)]
a=pol(h.shape,B,2.5); f=h.astype('f4')/255; v=f.max(2); s=(v-f.min(2))/np.maximum(v,1e-3); fon=np.clip((v-.80)/.07,0,1)*np.clip((.17-s)/.05,0,1); fon[int(250*2.5):]=0; a=a*(1-cv2.GaussianBlur(fon,(0,0),1))
# la foto viene cortada por la derecha: el borde que falta se completa con el espejo del borde izquierdo
q=lambda v:round(v*2.5); N=q(1125); H=h.shape[0]; h2=np.zeros((H,N,3),'f4'); h2[:,:h.shape[1]]=h[...,:3]; a2=np.zeros((H,N),'f4'); a2[:,:h.shape[1]]=a; L=[(606,268),(611,252),(619,237),(633,222),(652,210),(720,200),(720,408),(690,394),(655,376),(640,362),(627,342),(615,318),(607,292)]
Mx=np.float32([[-1,0,q(605+1108)],[0,1,q(76)]]); e=cv2.warpAffine(h[...,:3].astype('f4'),Mx,(N,H)); ea=cv2.warpAffine(pol(h.shape,L,2.5).astype('f4'),Mx,(N,H)); X,Yy=np.meshgrid(np.arange(N)/2.5,np.arange(H)/2.5)
k=np.where(Yy>338,np.clip((1066-X)/12,0,1),1)*a2; k=cv2.GaussianBlur(k.astype('f4'),(0,0),1); h=h2*k[...,None]+e*(1-k[...,None]); a=np.maximum(k,ea*(X>1030)); fin('papas',h,cv2.GaussianBlur(gr(a).astype('f4'),(0,0),1),gam=.92,sat=1.06,sh=.15)
p=rd('patacones'); u=cv2.GaussianBlur(np.maximum(eli(p.shape,490,1020,285,260),eli(p.shape,917,1390,215,270)).astype('f4'),(0,0),22)[...,None]; p=p.astype('f4'); p[...,:3]*=1+u*np.array([-.27,.0,.13],'f4'); p=p.clip(0,255).astype('u1')   # la carne desmechada, de morada a dorada
a=np.maximum(lev(p[...,3]),eli(p.shape,996,988,868,868)); fin('patacones',p,gr(a),(1520,1290,20),.5,.70,1.1,azul=1.02)
v=rd('gavilanb2'); m=cv2.resize(rd('gavilanb')[...,3],v.shape[1::-1],interpolation=cv2.INTER_CUBIC); a=cv2.GaussianBlur(gr(lev(m,.62,.88)).astype('f4'),(0,0),1); fin('gavilan',v,a,None,0,.86,1.08,mx=2200,sh=.1)
# --- detector de mentiras
c=rd('chuzo2'); q=cv2.morphologyEx((c[...,3]>110).astype('u1')*255,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(61,61)))/255.; fin('chuzo',c,gr(np.maximum(lev(c[...,3]),lleno(q))),(1250,300,30),.85,.72,1.12,o=O5,dora=1.1,azul=1.03)
D=[(1240,70),(1262,59),(1480,60),(1640,68),(1760,78),(1900,100),(2060,130),(2200,165),(2300,190),(2318,200),(2330,225),(2338,330),(2345,450),(2346,590),(2342,740),(2330,880),(2310,1000),(2285,1110),(2262,1200),(2250,1235),(2235,1250),(2200,1262),(2080,1275),(1950,1284),(1800,1284),(1650,1278),(1500,1262),(1370,1235),(1270,1205),(1205,1180),(1188,1165),(1178,1130),(1165,1040),(1152,900),(1147,760),(1150,620),(1160,480),(1180,330),(1205,200),(1225,100)]
c=rd('chuzo'); a=np.maximum(pol(c.shape,D,1/.74,(1080,0)),pol(c.shape,[(1140,490),(1310,459),(1312,478),(1150,510)],1/.74,(1080,0))); fin('chuzo_b',c,a,(900,900,30),.85,.73,1.12,o=O5,dora=1.1,azul=1.03)
t=rd('torre'); a=eli(t.shape,792,796,731,717); k=lev(t[...,3],.6,.9); k[:1380]=0; k[:,900:]=0; fin('torre',t,gr(np.maximum(a,k)),(820,150,20),.45,.97,1.04,o=O5,sh=.12,azul=1.0)
F=[(205,555),(232,553),(250,562),(249,600),(236,660),(206,760),(172,870),(142,960),(128,988),(92,986),(56,970),(62,940),(88,860),(118,770),(150,680),(178,600),(190,565)]
s2=rd('papa4'); a=cv2.GaussianBlur(pol(s2.shape,F,4,(30,530)).astype('f4'),(0,0),9); a=((a-.5)/.16+.42).clip(0,1); fin('papa',s2,a,None,0,.86,1.05,o=O5,sh=.5)
j=rd('jugos'); a=lev(j[...,3]); u=cv2.morphologyEx((a>.4).astype('u1'),cv2.MORPH_OPEN,cv2.getStructuringElement(2,(75,75))); a*=cv2.GaussianBlur(cv2.dilate(u,np.ones((3,3))).astype('f4'),(0,0),1); fin('jugos',j,a,(560,520,25),.55,.84,1.12,o=O5)
v=rd('gavilan2'); f=v.astype('f4'); g=f.mean(2,keepdims=True); hs=cv2.cvtColor(v[...,:3],cv2.COLOR_BGR2HSV); k=((hs[...,0]>125)&(hs[...,0]<172)&(hs[...,1]>50)).astype('f4'); k[:,150:]*=0
k[200:1330,1150:1520]=np.maximum(k[200:1330,1150:1520],(np.arange(200,1330)[:,None]<1230)); u=((hs[...,0]>95)&(hs[...,0]<135)).astype('f4'); u[1400:]=0; k=np.maximum(k,u); k=cv2.GaussianBlur(k,(0,0),6)[...,None]; v=(f*(1-k)+np.minimum(g*1.05,235)*k).astype('u1')   # quita el morado del borde y las luces en el cubierto
m=cv2.resize(rd('gavilan')[...,3],v.shape[1::-1],interpolation=cv2.INTER_CUBIC); a=lev(m,.45,.75); q=np.where(a[70]>.5)[0]; q=q[q<900]; q0=np.where(a[4]>.5)[0]; q0=q0[q0<900]; cx,rr=q.mean(),np.ptp(q)/2+1; Yg,Xg=np.mgrid[:70,:900]; a[:70,:900]*=((Xg-cx)**2+(Yg-70)**2<rr**2).astype('f4')   # punta redonda del cubierto
ys=np.where(a[1200:2100,3]>.3)[0]+1200; yc=ys.mean() if len(ys) else 1600; yy=np.arange(a.shape[0]); xm=np.where(abs(yy-yc)<260,55*((yy-yc)/200.)**2,0)[:,None]; X=np.arange(a.shape[1])[None]; a=a*np.where(yy[:,None]>1150,np.minimum(np.clip(X-xm,0,1),np.clip(a.shape[1]-1-X-xm,0,1)),1); print('borde',yc,len(ys))
fin('gavilan',v,gr(a),None,0,.88,1.08,o=O5,mx=2700,sh=.1)
