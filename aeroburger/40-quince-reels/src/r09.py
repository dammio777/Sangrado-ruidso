"""9 · 3 razones para subir este sábado: el número es una ventana que se abre hasta llenar la pantalla. Video real del local. 30 cps."""
from servida import *; from t3d import tarjeta,INK; fps(30); DUR=17.2
R=[(2.45,'1',MAG,'La hamburguesa','con cheddar, lechuga y tocineta'),(6.55,'2',(16,120,86),'La terraza','al aire libre, con luces prendidas'),(9.28,'3',(92,36,160),'Los aviones','comes mirando la pista')]; FIN=13.38
@functools.lru_cache(4)
def glifo(n,sz=1150):
    f=skia.Font(skia.Typeface.MakeFromFile(FD%'Black'),sz); p=f.getPath(f.textToGlyphs(n)[0]); b=p.computeTightBounds(); m=skia.Matrix(); m.setTranslate(-b.centerX(),-b.centerY()); p.transform(m); return p
PIV={'1':(70,60),'2':(60,-60),'3':(170,-150)}               # punto macizo del número por donde se entra
def mano(t):
    """la hamburguesa en la mano, con el salón de fondo"""
    b=servida(t,None,'gente',TW,TH,ty=1.0,vel=.4); b=(b*.80).astype(np.uint8); q,s,c=lienzo(b); u=eo(0,.8,t,3); im=pieza('mano',1500); w=1420; h=w*im.height()/im.width(); y=1925-h+(1-u)*260+8*math.sin(t*1.6); degradado(c,1200,1920,0,.35); c.save(); c.rotate(1.2*math.sin(t*1.1),540,1700); c.drawImageRect(im,skia.Rect.MakeXYWH(540-w*.505,y+14,w,h),MIP); c.restore(); return q[...,:3].copy()
def fondo(t):
    if t<R[0][0]: return color(plano('mural_dia')(.2+t*.8),1.42,1.04,1.10)
    if t<R[1][0]: return mano(t-R[0][0])
    if t<R[2][0]: return color(plano('terraza_noche')(.05+(t-R[1][0])*.78),1.16,1.06,1.05)
    if t<FIN: return color(plano('mural_noche')(.05+(t-R[2][0])*.9),1.08,1.04,1.04)
    return color(plano('letrero_noche')(.05+(t-FIN)*.5),1.18,1.08,1.05)
def cuadro(i):
    t=i/30; j=-1
    for k,(a,*_) in enumerate(R):
        if a-.28<=t<a+1.05: j=k
    f=fondo(t if j<0 or t>=R[j][0] else t); q,s,c=lienzo(f)
    if j<0 or t<R[j][0]: degradado(c,0,560,.55,0)
    if t<2.5: titular(c,t,['3 razones para',('subir este sábado',AMA)],260,-.35,R[0][0]-.3,104)
    for k,(a,n,col,x,y) in enumerate(R):
        b=(R[k+1][0] if k<2 else FIN)-.30
        if a+.55<t<b+.4: degradado(c,0,560,.55*ss(a+.6,a+.9,t),0); degradado(c,1180,1920,0,.5*ss(a+.6,a+.9,t)) if k!=0 else None
        titular(c,t,[f'{n}. {x}'],280,a+.72,b,112); titular(c,t,[y],362,a+.92,b,54,'SemiBold')
    if j>=0:
        a,n,col,x,y=R[j]; sub_=eo(a-.28,a,t,3); u=t-a; H0=1920*(1-sub_); p=skia.Path(); p.addRect(skia.Rect.MakeLTRB(-20,H0,1100,1940))
        if u>=0: # el número se abre
            e=spring(a,t,2.0,7)*(1+26*ei(a+.48,a+1.0,t,3.2)); px,py=PIV[n]; w=ei(a+.40,a+.62,t,2); m=skia.Matrix(); m.setTranslate(540-px*w*1.0,960-py*w); m.preTranslate(px,py); m.preScale(e,e); m.preTranslate(-px*1.0,-py*1.0); g=skia.Path(glifo(n)); g.transform(m); p.addPath(g); p.setFillType(skia.PathFillType.kEvenOdd)
        c.drawPath(p,pint(col))
        if u<.6: titular(c,t,['Razón'],330,a-.12,a+.42,110)
    if t>=FIN: titular(c,t,['Y tu perro',('también entra',AMA)],1130,FIN+.25,None,104); tarjeta(c,t,FIN+1.5,'Comenta «SÁBADO»','y te mandamos la ubicación',1430,860,e='1f4cd')
    return grano(q[...,:3].copy(),i,2.4)
