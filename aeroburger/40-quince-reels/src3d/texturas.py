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
    # letras del tablero de vuelos: 16 columnas x 12 filas (4 colores)
    AB_=" ABCDEFGHIJKLMNÑOPQRSTUVWXYZ0123456789!¡:.ÁÉÓ"; tw,th=256,330; s,c=L(16*tw,12*th,0xFF17181B); f=F('SemiBold',300)
    for q,col in enumerate((0xFFF4F1E8,0xFFFF4B3E,0xFFFFB81C,0xFF35E07F)):
        for i,k in enumerate(AB_): x,y=(i%16)*tw,(q*3+i//16)*th; centro(c,k,x+tw/2,y+th/2,f if f.measureText(k)<tw-14 else F('SemiBold',300*(tw-14)/f.measureText(k)),col)
    G(s,'letras')
    s,c=L(2200,300,0xFFFFC21A); centro(c,'SALIDAS',1240,150,F('ExtraBold',210),0xFF111111,6); c.save(); c.translate(330,150); c.rotate(45); c.scale(8.2,8.2); p=skia.Path(); [p.moveTo(*q) if i==0 else p.lineTo(*q) for i,q in enumerate([(0,-15),(1.9,-12),(2,-4),(14,5),(14,8),(2,4),(1.6,11),(5,14),(5,16),(0,14.6),(-5,16),(-5,14),(-1.6,11),(-2,4),(-14,8),(-14,5),(-2,-4),(-1.9,-12)])]; p.close(); c.drawPath(p,skia.Paint(Color=0xFF111111,AntiAlias=True)); c.restore(); G(s,'salidas')
    # foto del tablero y foto de los cubos
    a=cv2.imread(A+'../../33-dinamicas/assets/avion.jpg'); cv2.imwrite(A+'t/avion.jpg',a[150:150+1636],[cv2.IMWRITE_JPEG_QUALITY,95])
    a=cv2.imread(A+'../../07-aerosanduche/assets/combo_close_sr.png'); cv2.imwrite(A+'t/sanduche.jpg',a[:,170:2010],[cv2.IMWRITE_JPEG_QUALITY,95])
    # nota de los marcianos
    s,c=L(1200,900,0xFFFFF6DC); rg=np.random.default_rng(1); [c.drawLine(70,y,1130,y,skia.Paint(Color=0x305090C0,StrokeWidth=3)) for y in range(210,880,105)]; centro(c,'Perdón, había hambre.',600,170,F('Bold',98),0xFF1B1B1B); centro(c,'10/10',600,470,F('ExtraBold',330),0xFFD21F2B); centro(c,'Volvemos el sábado.',600,740,F('Bold',98),0xFF1B1B1B); G(s,'nota')
