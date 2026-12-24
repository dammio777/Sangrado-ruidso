"""11 · Chat «Ya voy saliendo». El reloj corre, el fondo pasa del día a la noche y nunca llega. 30 cps."""
from comun import *; fps(30); DUR=17.2; F=os.environ.get('FOTOS','')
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
def fondo(t):
    if t<4.2: im=color(plano('letrero_dia')(min(t*.6,2.6)),1.0,1.05,1.05)
    else: im=None
    if t>=3.8:
        b=color(plano('terraza_noche')(clamp((t-3.8)*.42,0,2.6)),1.05,1.05,1.05) if t<10.2 else color(plano('gente')(clamp((t-10.2)*.42,0,2.9)),1.05,1.05,1.05); im=b if im is None else (im*(1-ss(3.8,4.2,t))+b*ss(3.8,4.2,t)).astype(np.uint8)
    return im
def burbuja(c,m,y,k,a):
    _,h,q,tx,e=m; yo=q in 'yf'; H_=alto(m); L=partir(tx) if tx else ['']; ew=62 if e else 0
    W_=620 if q=='f' else max(max(ancho(l,'Regular',45) for l in L)+ew+74, 74+ancho(L[-1],'Regular',45)+ew+118); x=1010-W_ if yo else 70
    c.save(); px=x+(W_ if yo else 0); c.translate(px,y+H_); c.scale(k,k); c.translate(-px,-y-H_)
    rr(c,x,y,W_,H_,34,VE if yo else BL,a,.30,18); p=skia.Path(); s=1 if yo else -1; bx=x+W_ if yo else x; p.moveTo(bx-s*30,y); p.lineTo(bx+s*22,y); p.lineTo(bx-s*4,y+36); p.close(); c.drawPath(p,pint(VE if yo else BL,a))
    if q=='f':
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x+12,y+12,W_-24,H_-24),26,26),True); im=foto(F+'/195037.jpg',*FOTO,ow=W_-24); c.drawImageRect(im,skia.Rect.MakeXYWH(x+12,y+12,W_-24,(W_-24)*im.height()/im.width()),MIP,pint((255,255,255),a)); c.restore(); texto(c,h+' p. m.',x+W_-34,y+H_-34,'Medium',28,(255,255,255),a,'r',sombra=.8,halo=8); chulos(c,x+W_-34,y+H_-34,a,0)
    else:
        for j,l in enumerate(L): n=texto(c,l,x+36,y+62+j*58,'Regular',45,TX,a,'l',-.01)
        if e: emo(c,e,x+36+n+40,y+62+(len(L)-1)*58-15,52,a)
        texto(c,h,x+W_-(66 if yo else 28),y+H_-22,'Regular',27,GR,a,'r'); 
        if yo: chulos(c,x+W_-24,y+H_-22,a,1)
    c.restore()
def chulos(c,x,y,a,azul):
    for d in (0,-11): p=skia.Path(); p.moveTo(x-24+d,y-9); p.lineTo(x-17+d,y-1); p.lineTo(x-2+d,y-19); c.drawPath(p,pint((83,189,235) if azul else (255,255,255),a,0,3.4))
def cuadro(i):
    t=i/30; im=fondo(t); im=desenfoque(im,5*ss(0,.5,t)+3); im=(im*.62).astype(np.uint8); q,s,c=lienzo(im); degradado(c,0,560,.55,0); degradado(c,1300,1920,0,.6)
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
        o=ss(14.0,14.35,t); z=color(cv2.resize(cv2.resize(fotop(),(1440,1920),interpolation=cv2.INTER_AREA)[:,FX:FX+1080],(TW,TH),interpolation=cv2.INTER_AREA),1.22,1.04,1.05) if fotop().shape[0]>fotop().shape[1] else None
        q[...,:3]=(q[...,:3]*(1-o)+z*o).astype(np.uint8); s2=skia.Surface(q,colorType=skia.kRGBA_8888_ColorType); c=s2.getCanvas(); c.scale(S,S); degradado(c,0,640,.72,0); degradado(c,1150,1920,0,.75)
        titular(c,t,['Etiqueta al que siempre',('«ya va saliendo»',AMA)],330,14.15,None,82); cierre(c,t,14.9,'LLEGO',y=1400,sz=74)
    return grano(q[...,:3].copy(),i,3.)
FOTO=(300,150,2350,2060); FX=110
