"""Texturas dibujadas con skia (entorno .v): tableros de puntos, letras del tablero de vuelos, etiquetas."""
import skia,cv2,numpy as np,os
A=os.path.dirname(os.path.abspath(__file__))+'/../assets/'; FD='/usr/share/fonts/opentype/inter/InterDisplay-%s.otf'
os.makedirs(A+'t',exist_ok=True)
def F(w,s): f=skia.Font(skia.Typeface.MakeFromFile(FD%w if '/' not in w else w),s); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f
def L(w,h,c=0xFF000000): s=skia.Surface(w,h); s.getCanvas().clear(c); return s,s.getCanvas()
def G(s,n): cv2.imwrite(A+f't/{n}.png',cv2.cvtColor(s.toarray(colorType=skia.kRGBA_8888_ColorType),cv2.COLOR_RGBA2BGRA))
def centro(c,t,x,y,f,col,sp=0):
    an=sum(f.measureText(q)+sp for q in t)-sp; m=f.getMetrics(); x-=an/2; y=y+m.fCapHeight/2
    for q in t: c.drawString(q,x,y,f,skia.Paint(Color=col,AntiAlias=True)); x+=f.measureText(q)+sp
    return an
def puntos(t,n,w=112,h=26,p=12,col=(255,120,40),tam=21,peso='Bold'):
    """letrero de luces de puntos"""
    s,c=L(w,h); f=F(peso,tam)
    while f.measureText(t)>w-6: tam-=.5; f=F(peso,tam)
    centro(c,t,w/2,h/2,f,0xFFFFFFFF); g=s.toarray(colorType=skia.kRGBA_8888_ColorType)[...,0].astype('f4')/255; g=np.clip((g-.28)/.35,0,1); o=np.zeros((h*p,w*p,3),'f4'); yy,xx=np.mgrid[:p,:p]; d=np.clip((p*.40-np.hypot(xx-p/2+.5,yy-p/2+.5))/1.2,0,1)
    k=np.kron(g,np.ones((p,p)))*np.tile(d,(h,w)); b=np.tile(d,(h,w))*.045; o=(k+b)[...,None]*np.array(col[::-1],'f4'); cv2.imwrite(A+f't/{n}.png',o.clip(0,255).astype('u1'))
if __name__=='__main__':
    for i,(t,c) in enumerate([('INTENTO 1/3',(255,170,60)),('¡UY!',(255,60,60)),('INTENTO 2/3',(255,170,60)),('¡NOOO!',(255,60,60)),('EL ÚLTIMO…',(255,225,90)),('¡GAVILÁN!',(90,255,150))]): puntos(t,f'garra{i}',col=c)
    for i,k in enumerate([48,36,27,19,12,6,1]): puntos(f'{k} KG',f'kg{i}',100,34,12,(255,50,45) if k>23 else (255,190,60) if k>1 else (80,255,140),30)
    puntos('MÁX 23',f'kg7',100,34,12,(255,50,45),27)
