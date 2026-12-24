"""Fotos que necesitan arreglo antes de la carta.
airbus: quita el fondo de afiche y pone el salón de verdad, desenfocado. gavilan: da aire a los lados para que la taza no toque el borde.
Uso: python src/fondos.py gavilan_noche_ampliado.png mascara_gavilan.png"""
import cv2,numpy as np,sys,os
A=os.path.dirname(os.path.abspath(__file__))+'/../'; F=A+'assets/fuente/'
def guia(I,p,r,e):
    b=lambda x: cv2.boxFilter(x,-1,(r,r)); mi,mp=b(I),b(p); a=(b(I*p)-mi*mp)/(b(I*I)-mi*mi+e); q=mp-a*mi; return np.clip(b(a)*I+b(q),0,1)
def airbus():
    i=cv2.imread(A+'../06-nuevo/assets/n_airbus_sr.png'); H,W=i.shape[:2]; k=.5; s=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); h,w=s.shape[:2]
    m=np.full((h,w),cv2.GC_PR_FGD,'u1'); hsv=cv2.cvtColor(s,cv2.COLOR_BGR2HSV); H_,S_,V_=cv2.split(hsv)
    nar=((H_>9)&(H_<22)&(S_>215)&(V_>150)).astype('u1'); osc=(V_<95).astype('u1')
    P=lambda l: np.array([(x*w,y*h) for x,y in l],'i4')
    zona=np.zeros((h,w),'u1'); cv2.fillPoly(zona,[P([(0,0),(1,0),(1,.20),(.74,.17),(.70,.14),(.33,.07),(.28,.08),(.15,.14),(.05,.27),(.15,.33),(.10,.44),(0,.55)])],1); cv2.fillPoly(zona,[P([(0,.86),(.10,.97),(.14,1),(0,1)])],1)
    seg=np.zeros((h,w),'u1'); cv2.fillPoly(seg,[P([(0,0),(.27,0),(.27,.06),(.12,.13),(.03,.24),(.03,.32),(.09,.36),(.06,.42),(0,.48)])],1); cv2.fillPoly(seg,[P([(.35,0),(1,0),(1,.12),(.86,.12),(.72,.09),(.36,.07)])],1); cv2.fillPoly(seg,[P([(0,.92),(.07,1),(0,1)])],1)
    m[zona>0]=cv2.GC_PR_BGD; m[(zona>0)&((nar>0)|(osc>0))]=cv2.GC_BGD; m[seg>0]=cv2.GC_BGD
    fg=np.zeros((h,w),'u1'); cv2.fillPoly(fg,[P([(.30,.12),(.62,.17),(.74,.17),(.95,.36),(.98,.98),(.25,.98),(.03,.72),(.16,.45),(.20,.33),(.10,.28)])],1); m[fg>0]=cv2.GC_FGD
    cv2.grabCut(s,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); a=((m==1)|(m==3)).astype('u1')
    n,l,st,_=cv2.connectedComponentsWithStats(a); a=(l==1+st[1:,4].argmax()).astype('u1'); n,l,st,_=cv2.connectedComponentsWithStats(1-a)
    for j in range(1,n):
        if st[j,4]<w*h*.004: a[l==j]=1
    borde=cv2.dilate(1-a,np.ones((25,25),'u1')); a[(borde>0)&(fg==0)&((nar>0)|((V_<120)&(H_>95)&(H_<135)))&(np.mgrid[:h,:w][0]<h*.5)&(np.mgrid[:h,:w][1]<w*.72)]=0; a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((3,3),'u1')); a=cv2.erode(a,np.ones((3,3),'u1')); a=cv2.resize(a.astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR); g=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype('f4')/255; a=guia(g,a,9,1e-4); a=np.clip((a-.25)/.6,0,1)
    Y,X=np.mgrid[:H,:W]; T=cv2.cvtColor(i,cv2.COLOR_BGR2HSV); az=T[...,2]<125; na=(T[...,1]>190)&(T[...,0]<26)
    for x,y,r,z in ((468,222,34,az),(1243,256,40,az),(286,678,46,na)): a=np.where(((X-x)**2+(Y-y)**2<r*r)&(cv2.dilate(z.astype('u1'),np.ones((5,5),'u1'))>0),0,a)   # motas del afiche
    a=cv2.GaussianBlur(a.astype('f4'),(0,0),.8)
    f=cv2.imread(F+'salon.jpg').astype('f4'); fh,fw=f.shape[:2]; f=f[:int(fw*.98)]; f=cv2.resize(f,(W,H)); f=cv2.GaussianBlur(f,(0,0),W*.013)*1.12
    mad=np.array([38,78,150],'f4'); y=np.clip((np.arange(H)/H-.42)/.16,0,1)[:,None,None]; f=f*(1-y)+cv2.GaussianBlur(np.random.default_rng(3).normal(0,10,(H,W,1)).astype('f4'),(41,3),0)[...,None]*y+mad*y
    # el borde del recorte pierde el azul y el naranja del afiche
    col=cv2.inpaint(cv2.resize(i,None,fx=k,fy=k),(cv2.resize(a,None,fx=k,fy=k)<.97).astype('u1'),5,cv2.INPAINT_TELEA); col=cv2.resize(col,(W,H)).astype('f4'); b=np.clip((.99-a)/.2,0,1)[...,None]; c=i*(1-b)+col*b
    o=c*a[...,None]+f*(1-a[...,None]); cv2.imwrite(F+'airbus.jpg',o.clip(0,255).astype('u1'),[1,93])
def gavilan(p,q):
    i=cv2.imread(p); H,W=i.shape[:2]; a=cv2.resize(cv2.imread(q,0),(W,H)).astype('f4')/255; X=int(W*.075); k=.2
    # fondo sin la taza: relleno suave donde estaba; el resto, la foto tal cual. Los lados salen en espejo, sin costura
    c=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); h,w=c.shape[:2]; m=(cv2.resize(cv2.dilate((a>.02).astype('u1'),np.ones((41,41),'u1')),(w,h))>0).astype('u1')
    r=cv2.GaussianBlur(cv2.inpaint(c,m,7,cv2.INPAINT_TELEA).astype('f4'),(0,0),7); r=cv2.resize(r,(W,H),interpolation=cv2.INTER_CUBIC)+np.random.default_rng(1).normal(0,1.5,(H,W,1)).astype('f4')
    mm=cv2.GaussianBlur(cv2.resize(m.astype('f4'),(W,H)),(0,0),14)[...,None]; mm=np.clip(mm*1.6,0,1); r=r*mm+i*(1-mm); r=cv2.copyMakeBorder(r,0,0,X,X,cv2.BORDER_REFLECT)
    x=np.arange(W,dtype='f4'); v=np.clip(np.minimum(x,W-1-x)/(W*.05),0,1)[None]; v=v*v*(3-2*v); t=np.maximum(v,a*np.clip(np.minimum(x,W-1-x)/5,0,1)[None])[...,None]; r[:,X:X+W]=i*t+r[:,X:X+W]*(1-t); cv2.imwrite(F+'gavilan.jpg',r.clip(0,255).astype('u1'),[1,93])
airbus(); gavilan(*sys.argv[1:3])
