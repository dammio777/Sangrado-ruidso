"""4 · La Airbus 380 por capas: la foto real se separa en el aire, cada capa se presenta y todo vuelve a caer junto. 30 cps."""
from servida import *; from servida import _hb; from t3d import ubica,tarjeta,INK; fps(30); DUR=15.6
K=1551/1288                                                # las curvas se midieron en una vista de 1288 px de ancho
PAN=[(275,548),(380,572),(430,565),(560,568),(690,575),(790,552),(890,545),(960,520),(1000,495),(1006,465)]
Q1=[(290,560),(310,590),(330,630),(350,695),(400,710),(480,717),(520,702),(540,765),(575,752),(580,716),(640,712),(740,685),(830,672),(900,670),(1025,665),(1085,675),(1097,660),(1095,625),(1055,550),(1030,480),(1006,465)]
C1=[(150,690),(200,700),(240,740),(245,790),(270,850),(300,855),(370,875),(400,895),(480,915),(540,935),(600,935),(690,910),(770,890),(850,870),(890,850),(935,850),(960,850),(1025,820),(1030,780),(1065,750),(1120,752),(1185,690)]
Q2=[(270,850),(275,920),(290,940),(310,980),(400,982),(480,985),(560,997),(620,1002),(670,1022),(700,992),(740,1006),(800,1012),(850,1042),(905,1047),(920,1000),(925,930),(945,870),(935,850)]
DER=[(1006,465),(1030,480),(1055,550),(1095,625),(1097,640),(1185,600)]     # lo que se va arriba con el papel de la derecha
def _pol(P,h,w,k): m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.int32(np.array(P)*k)],255,cv2.LINE_AA); return m
@functools.lru_cache(1)
def capas():
    """5 capas con el mismo lienzo que el recorte: carne de abajo, cheddar+tocineta, carne de arriba, cheddar, pan con su papel"""
    c,al=_hb('doble',1100); h,w=al.shape[:2]; k=w/1288; IZ=[(275,548),(180,665),(150,690),(100,765),(-60,775)]
    m5=_pol([(-60,-60),(1400,-60),(1400,600)]+DER[::-1]+PAN[::-1][1:]+IZ[1:],h,w,k); m4=_pol(Q1+PAN[::-1],h,w,k); m4=np.where(m5>127,0,m4)
    techo=_pol([(-60,-60),(1400,-60),(1400,600),(1185,600),(1185,690)]+C1[::-1][1:]+IZ[2:],h,w,k); m2=_pol(Q2+C1[4:16][::-1],h,w,k)
    m3=np.where((m5>127)|(m4>127),0,techo); m2=np.where(techo>127,0,m2); m1=np.where((techo>127)|(m2>127),0,255); O=[]
    # la carne que tapaba el queso: se completa con su propia textura para que al separarse se vea la cara de arriba
    def cara(m,P,dy,os,sube):
        t=_pol(P,h,w,k); d=int(dy*k); g=np.roll(c/np.maximum(al,.004),-d,0); g=cv2.GaussianBlur(g,(0,0),.8)*os; y=np.arange(h)[:,None]; f=(t>127)&(m<128); return np.where(f,255,m).astype(np.uint8),g,f
    e1=[(258,870),(330,838),(520,822),(700,820),(860,828),(985,850),(1010,900),(960,1010),(800,1030),(560,1010),(300,1000)]
    e3=[(205,700),(300,640),(480,612),(700,604),(900,606),(1060,622),(1150,665),(1110,700),(900,720),(560,775),(330,735)]
    n1,g1,f1=cara(m1,e1,-150,.62,0); n3,g3,f3=cara(m3,e3,150,.62,0); C=c/np.maximum(al,.004)
    for m,g,f in ((n1,g1,f1),(m2,0,None),(n3,g3,f3),(m4,0,None),(m5,0,None)):
        q=C if f is None else np.where(f[...,None],g,C); a=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.0)[...,None]*al; q=np.dstack([np.clip(q,0,255),a*255]).astype(np.uint8)
        ys,xs=np.where(q[...,3]>90); O.append((skia.Image.fromarray(q.copy(),colorType=skia.kRGBA_8888_ColorType),(xs.min()/w,ys.min()/w,xs.max()/w,ys.max()/w)))
    return O
TX=[('Carne de 200 g','elige la que quieras'),('Cheddar y tocineta','derretido, como debe ser'),('Otra carne de 200 g','sí, dos'),('Más cheddar','porque uno no alcanza'),('Pan y a la mesa','envuelta para comer con la mano')]
ABRE=.42; T0=2.55; PA=1.32; JU=T0+5*PA+.12                 # se abre · primera capa · segundos por capa · se junta
SEP=[0,66,166,226,312]; W0=850; Y0=1530
def pos(i,t):
    u=spring(ABRE+.045*i,t,1.5,5.2) if t<JU else 1; s=SEP[i]*u
    if t>=JU: a=JU+.10*i; s=SEP[i]*(1-ei(a,a+.17,t,2)); 
    return s
def cuadro(i):
    t=i/30; gol=[JU+.10*k+.17 for k in range(1,5)]; dy=sum(temblor(t,g,5+3*k) for k,g in enumerate(gol)); im=servida(t,None,W=TW,H=TH,ty=.64,vel=.35); q,s,c=lienzo(im); degradado(c,0,560,.72,0); c.save(); c.translate(0,dy); O=capas()
    act=int((t-T0)//PA) if T0<=t<T0+5*PA else -1; fl=ss(ABRE,ABRE+.5,t)*(1-ss(JU-.1,JU+.2,t)); an=W0
    im0=O[0][0]; H0=an*im0.height()/im0.width(); sombra(c,540,Y0-H0*.03,an)
    fin=gol[-1]
    for k,(L,bb) in enumerate(O):
        z=pos(k,t)+fl*7*math.sin(t*2.1+k*1.1); on=k==act; f=eo(T0+k*PA,T0+k*PA+.30,t)*(1-ss(T0+(k+1)*PA-.16,T0+(k+1)*PA+.04,t)) if act>=0 or t<T0 else 0; ap=(ss(T0-.1,T0+.2,t)*(1-ss(T0+5*PA-.15,T0+5*PA+.1,t)))*(1-f)
        e=1+.075*f; cy=(bb[1]+bb[3])/2*an; c.save(); c.translate(540,Y0-H0-z+cy); c.rotate(fl*1.1*math.sin(t*1.5+k*1.7)); c.scale(e,e); p=skia.Paint(AntiAlias=True); 
        if ap>.01: v=1-.62*ap; p.setColorFilter(skia.ColorFilters.Matrix([v,0,0,0,0, 0,v,0,0,0, 0,0,v,0,0, 0,0,0,1,0]))
        c.drawImageRect(L,skia.Rect.MakeXYWH(-an/2,-cy,an,H0),MIP,p); c.restore()
    if t>fin: # la foto entera, sin cortes
        a=ss(fin,fin+.06,t); g=t-fin; ex=.055*math.exp(-7*g)*math.cos(g*26); apoya(c,'doble',540,Y0,an,0,0,1+ex,1-ex,a)
        r=np.random.default_rng(2)
        for j in range(46):                                # miguitas y gotas del golpe
            x=r.uniform(-1,1); vx=x*r.uniform(300,900); vy=r.uniform(300,1100); gx=540+x*330+vx*g; gy=Y0-200-vy*g+1500*g*g; b=clamp(1-g/.95)
            if b>0 and gy<Y0+60: c.drawCircle(gx,gy,r.uniform(3,8),pint([(255,186,40),(150,86,44),(120,190,60)][j%3],b))
    c.restore()
    titular(c,t,['Así se arma la',('Airbus 380',AMA)],250,-.35,T0-.22,98)
    if act>=0:
        a=T0+act*PA; b=a+PA-.16; titular(c,t,[(TX[act][0],AMA)],262,a,b,92); titular(c,t,[TX[act][1]],332,a+.12,b,48,'Medium'); 
    if t<JU:
        for k in range(5): f=clamp((t-T0-k*PA)/PA); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(540-205+84*k,372,74,9),4,4),pint((255,255,255),.28*ss(T0-.2,T0+.1,t)*(1-ss(JU-.15,JU,t)))); f>0 and c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(540-205+84*k,372,74*f,9),4,4),pint(AMA,ss(T0-.2,T0+.1,t)*(1-ss(JU-.15,JU,t))))
    titular(c,t,[('Airbus 380',AMA)],272,fin+.25,None,118); titular(c,t,['Doble carne, cheddar y tocineta'],350,fin+.45,None,52,'Medium'); precio(c,t,fin+.75,'$45.000',800,1500,84,-6)
    ubica(c,t,fin+2.0,'CAPAS',520,840)
    return grano(q[...,:3].copy(),i,2.2)
