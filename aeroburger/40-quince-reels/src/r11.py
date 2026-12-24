"""11 · Chat «Ya voy saliendo». El reloj corre, el fondo pasa del día a la noche y nunca llega. 30 cps."""
from t3d import *; fps(30); DUR=17.2; F=os.environ.get('FOTOS','')
# (t, hora, quién, texto, emoji)   quién: y = nosotros (derecha), o = el que nunca llega
M=[(.10,'6:00','o','Ya voy saliendo','1f3c3'),(1.75,'6:20','y','¿Dónde vas?',None),(2.65,'6:21','o','Ya casi, en 5 llego','1f64f'),(4.35,'6:45','y','Llevas 45 minutos «en 5»','1f602'),(5.75,'6:46','o','Es que el trancón…','1f697'),(7.35,'7:05','y','Trancón ni qué nada, sigues en la casa','1f624'),(8.85,'7:06','o','Ya me estoy bañando','1f605'),(10.45,'7:20','y','Bueno, ya llegó la comida','1f449'),(11.35,'7:20','f','',None),(13.0,'7:21','o','¡¡NO EMPIECEN SIN MÍ!!','1f62d')]
H=[(0,360),(1.7,380),(4.3,405),(7.3,425),(10.4,440),(13.6,441)]
VE=(217,253,211); BL=(255,255,255); TX=(17,27,33); GR=(102,119,129)
def alto(m): return 560 if m[2]=='f' else (118 if ancho(m[3],'Regular',45)<640 else 176)
def partir(tx):
    if ancho(tx,'Regular',45)<640: return [tx]
    w=tx.split(); k=min(range(1,len(w)),key=lambda j:abs(ancho(' '.join(w[:j]),'Regular',45)-ancho(' '.join(w[j:]),'Regular',45))); return [' '.join(w[:k]),' '.join(w[k:])]
@functools.lru_cache(1)
def fotop():
    a=cv2.imread(F+'/195037.jpg')[...,::-1]; h,w=a.shape[:2]; return a
FO=[(0,'mural_dia',.72,1.32),(4.2,'terraza_noche',.62,1.25),(7.25,'barra',.62,1.12),(10.35,'gente',.62,1.18)]
def fondo(t):
    im=None
    for j,(t0,n,v,e) in enumerate(FO):
        if t<t0 or (j+1<len(FO) and t>=FO[j+1][0]+.35): continue
        b=color(plano(n)((t-t0)*v),e,1.05,1.05); k=ss(t0,t0+.35,t) if j else 1; im=b if im is None or k>=1 else (im*(1-k)+b*k).astype(np.uint8)
    return im
@functools.lru_cache(1)
def final():
    """un plato entero visto desde arriba; arriba y abajo sigue la madera, desenfocada"""
    a=fotop()[0:1935,150:2400]; a=cv2.resize(a,(1080,int(a.shape[0]*1080/a.shape[1])),interpolation=cv2.INTER_AREA); a=color(a,1.16,1.05,1.05); h=a.shape[0]; y0=430; q=np.zeros((1920,1080,3),np.uint8); q[y0:y0+h]=a
    up=cv2.GaussianBlur(a[:y0][::-1],(0,0),16).astype(np.float32); q[:y0]=(up*np.linspace(.35,.95,y0)[:,None,None]).astype(np.uint8); r=1920-y0-h; w=cv2.resize(fotop()[600:1700,2000:3000],(1080,r),interpolation=cv2.INTER_AREA); w=cv2.GaussianBlur(color(w,1.0,1.,1.),(0,0),22).astype(np.float32); q[y0+h:]=(w*np.linspace(.85,.35,r)[:,None,None]).astype(np.uint8)
    g=cv2.GaussianBlur(q,(0,0),14); y=np.arange(1920)[:,None,None]; m=np.exp(-((y-y0)/26.)**2)+np.exp(-((y-y0-h)/26.)**2); q=(q*(1-m)+g*m).astype(np.uint8); return q if S==1 else cv2.resize(q,(TW,TH),interpolation=cv2.INTER_AREA)
def burbuja(c,m,y,k,a):
    _,h,q,tx,e=m; yo=q in 'yf'; H_=alto(m); L=partir(tx) if tx else ['']; ew=62 if e else 0
    W_=620 if q=='f' else max(max(ancho(l,'Regular',45) for l in L)+ew+74, 74+ancho(L[-1],'Regular',45)+ew+118); x=1010-W_ if yo else 70
    c.save(); px=x+(W_ if yo else 0); c.translate(px,y+H_); c.scale(k,k); c.translate(-px,-y-H_)
    rr(c,x,y,W_,H_,34,VE if yo else BL,a,.30,18); p=skia.Path(); s=1 if yo else -1; bx=x+W_ if yo else x; p.moveTo(bx-s*30,y); p.lineTo(bx+s*22,y); p.lineTo(bx-s*4,y+36); p.close(); c.drawPath(p,pint(VE if yo else BL,a))
    if q=='f':
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x+12,y+12,W_-24,H_-24),26,26),True); im=foto(F+'/195037.jpg',*FOTO,ow=W_-24); c.drawImageRect(im,skia.Rect.MakeXYWH(x+12,y+12,W_-24,(W_-24)*im.height()/im.width()),MIP,pint((255,255,255),a)); c.restore(); texto(c,h,x+W_-76,y+H_-34,'Medium',28,(255,255,255),a,'r',sombra=.8,halo=8); chulos(c,x+W_-34,y+H_-34,a,0)
    else:
        for j,l in enumerate(L): n=texto(c,l,x+36,y+62+j*58,'Regular',45,TX,a,'l',-.01)
        if e: emo(c,e,x+36+n+40,y+62+(len(L)-1)*58-15,52,a)
        texto(c,h,x+W_-(66 if yo else 28),y+H_-22,'Regular',27,GR,a,'r'); 
        if yo: chulos(c,x+W_-24,y+H_-22,a,1)
    c.restore()
def chulos(c,x,y,a,azul):
    for d in (0,-11): p=skia.Path(); p.moveTo(x-24+d,y-9); p.lineTo(x-17+d,y-1); p.lineTo(x-2+d,y-19); c.drawPath(p,pint((83,189,235) if azul else (255,255,255),a,0,3.4))
def cuadro(i):
    t=i/30; im=fondo(t); im=(im*(1-.42*ss(-.2,.5,t))).astype(np.uint8); q,s,c=lienzo(im); degradado(c,0,560,.55,0); degradado(c,1300,1920,0,.6)
    # reloj grande: sigue corriendo
    mn=H[-1][1]
    for (a,x),(b,y) in zip(H,H[1:]):
        if a<=t<b: mn=x if t<b-.55 else x+(y-x)*eio(b-.55,b,t,2); break
    mn=int(round(mn)); g=1-ss(14.0,14.4,t); texto(c,f'{mn//60}:{mn%60:02d}',540,330,'Bold',150,a=g,tr=-.03,sombra=.4); 
    tarde=mn-360; col=(255,255,255) if tarde<20 else AMA if tarde<45 else (255,120,110)
    texto(c,'El amigo que «ya va saliendo»' if t<1.6 else f'{tarde} minutos tarde',540,398,'SemiBold',44,col,g,sombra=.5)
    # escribiendo…
    vis=[m for m in M if t>=m[0]]; tot=0; Y=[]
    for m in vis: k=eo(m[0],m[0]+.32,t); Y.append((m,k)); 
    base=1500; y=base
    for j,(m,k) in enumerate(reversed(Y)): y-=(alto(m)+22)*k; Y[len(Y)-1-j]=(m,k,y)
    c.save(); 
    for m,k,y in Y:
        a=min(1,k*1.5)*g*ss(430,520,y+30) 
        if a>.01: burbuja(c,m,y,.72+.28*k,a)
    prox=[m for m in M if m[2]=='o' and m[0]-.75<t<m[0]]
    if prox and t>.3:
        rr(c,70,base+4,150,74,34,BL,.95,.3,16)
        for d in range(3): c.drawCircle(112+d*33,base+41-7*max(0,math.sin((t*7-d*.8))),9,pint(GR,.9))
    c.restore()
    if t>14.0:
        o=ss(14.0,14.35,t); z=final()
        q[...,:3]=(q[...,:3]*(1-o)+z*o).astype(np.uint8); s2=skia.Surface(q,colorType=skia.kRGBA_8888_ColorType); c=s2.getCanvas(); c.scale(S,S); degradado(c,0,520,.45,0)
        titular(c,t,['Etiqueta al que siempre',('«ya va saliendo»',AMA)],305,14.15,None,86); ubica(c,t,14.9,'LLEGO',1490)
    return grano(q[...,:3].copy(),i,3.)
FOTO=(300,150,2350,2060); FX=110
