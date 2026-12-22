"""Mural, placa, fuselaje, aviso y mesa. Se dibujan con skia (entorno .v)."""
import skia,cv2,numpy as np,os,math; T=os.environ['TMP3']; AB=os.path.normpath(os.path.dirname(os.path.abspath(__file__))+'/../..'); FD='/usr/share/fonts/opentype/inter/InterDisplay-%s.otf'
def F(w,s): f=skia.Font(skia.Typeface.MakeFromFile(FD%w),s); f.setSubpixel(True); return f
def L(w,h,c=0xFF000000): s=skia.Surface(w,h); s.getCanvas().clear(c); return s,s.getCanvas()
def G(s,n): cv2.imwrite(f'{T}/{n}.png',cv2.cvtColor(s.toarray(colorType=skia.kRGBA_8888_ColorType),cv2.COLOR_RGBA2BGRA))
def txt(c,t,x,y,f,col,sp=0):
    an=sum(f.measureText(q)+sp for q in t)-sp; x-=an/2
    for q in t: c.drawString(q,x,y,f,skia.Paint(Color=col,AntiAlias=True)); x+=f.measureText(q)+sp
# mural: atardecer, avión de frente, pista y torre
s,c=L(1024,1024); c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0,0),skia.Point(0,1024)],[0xFF8C7BB8,0xFFD9CFC4,0xFFF0E2BD,0xFFF2B65A],[0,.35,.72,1.]))); K=skia.Paint(Color=0xFF14131A,AntiAlias=True)
def av(x,y,e):
    c.save(); c.translate(x,y); c.scale(e,e); c.drawOval(skia.Rect.MakeLTRB(-26,-30,26,30),K); p=skia.Path(); p.moveTo(-20,4);p.lineTo(-250,-34);p.lineTo(-252,-46);p.lineTo(-248,-28);p.lineTo(-20,22);p.close(); c.drawPath(p,K); c.scale(-1,1); c.drawPath(p,K); c.scale(-1,1); c.drawRect(skia.Rect.MakeLTRB(-4,-110,4,-20),K); p=skia.Path(); p.moveTo(-70,-34);p.lineTo(0,-26);p.lineTo(70,-34);p.lineTo(0,-18);p.close(); c.drawPath(p,K); [c.drawCircle(q,16,17,K) for q in (-82,82)]; [c.drawRect(skia.Rect.MakeLTRB(q-3,20,q+3,52),K) for q in (-30,0,30)]; [c.drawCircle(q,54,7,K) for q in (-30,0,30)]; c.restore()
av(470,430,1.25); av(720,150,.30); p=skia.Path(); p.moveTo(455,600);p.lineTo(500,600);p.lineTo(640,1024);p.lineTo(300,1024);p.close(); c.drawPath(p,K)
for i in range(6): y=640+i*i*13; e=1+i*.7; c.drawRect(skia.Rect.MakeLTRB(477-3*e,y,477+3*e,y+16*e),skia.Paint(Color=0xFFF4DDA8,AntiAlias=True))
c.drawRect(skia.Rect.MakeLTRB(842,520,884,1024),K); p=skia.Path(); p.moveTo(800,430);p.lineTo(926,430);p.lineTo(900,524);p.lineTo(826,524);p.close(); c.drawPath(p,K); c.drawRect(skia.Rect.MakeLTRB(812,404,914,424),K); c.drawRect(skia.Rect.MakeLTRB(861,330,865,404),K); G(s,'mural')
# placa de bronce
s,c=L(3072,248,0xFF000000); txt(c,'SANTA ELENA',1536,188,F('SemiBold',178),0xFFFFFFFF,96); G(s,'placa')
# fuselaje: u = largo, v = vuelta (0 arriba, .25 lado, .5 abajo)
s,c=L(4096,1024,0xFFF6F5F1); c.drawRect(skia.Rect.MakeLTRB(0,400,4096,624),skia.Paint(Color=0xFFC9CBCD))
for lado in (0,1):
    c.save()
    if lado: c.translate(4096,1024); c.rotate(180)
    # lado izquierdo del avión: v=.25 -> y=256 desde arriba
    for i in range(34): x=700+i*68; c.drawRoundRect(skia.Rect.MakeLTRB(x,222,x+26,266),12,12,skia.Paint(Color=0xFF20242B,AntiAlias=True))
    c.restore()
for y0,fl in ((160,0),(864,1)):
    c.save(); c.translate(1500,y0)
    c.scale(1,-1) if fl else None; f=F('Bold',120); c.drawString('AERO BURGER',-430,10,f,skia.Paint(Color=0xFF111318,AntiAlias=True)); c.restore()
c.drawRect(skia.Rect.MakeLTRB(150,90,262,210),skia.Paint(Color=0xFF15181E)); c.drawRect(skia.Rect.MakeLTRB(150,814,262,934),skia.Paint(Color=0xFF15181E)); G(s,'fuselaje')
# aviso redondo, limpio y grande
g=cv2.imread(AB+'/28-contenido-natural/logo.png').max(2).astype(np.float32); g=cv2.resize(g,(2048,2048),interpolation=cv2.INTER_LANCZOS4); g=g+.7*(g-cv2.GaussianBlur(g,(0,0),7)); g=np.clip((g-20)/165,0,1)**1.1; yy,xx=np.mgrid[:2048,:2048]; g[np.hypot(xx-1024,yy-1024)>990]=0; cv2.imwrite(T+'/aviso.png',(g*255).astype(np.uint8))
# mesa real de carrete (foto cenital)
# ambiente: el salón de verdad, desenfocado, con bombillos realzados
v=cv2.VideoCapture(AB+'/25-biblioteca-hd/clips/noche_letrero_recorrido.mp4'); v.set(cv2.CAP_PROP_POS_MSEC,17500); _,a=v.read(); cv2.imwrite(T+'/salon.png',a)
# chiva: costado pintado a mano (franjas, rombos y soles)
def rombos(c,y,h,n,cols,w=2048):
    for i in range(n): x=(i+.5)*w/n; p=skia.Path(); p.moveTo(x-w/n/2,y+h/2);p.lineTo(x,y);p.lineTo(x+w/n/2,y+h/2);p.lineTo(x,y+h);p.close(); c.drawPath(p,skia.Paint(Color=cols[i%len(cols)],AntiAlias=True)); p2=skia.Path(); e=.5; p2.moveTo(x-w/n/2*e,y+h/2);p2.lineTo(x,y+h/2-h/2*e);p2.lineTo(x+w/n/2*e,y+h/2);p2.lineTo(x,y+h/2+h/2*e);p2.close(); c.drawPath(p2,skia.Paint(Color=cols[(i+2)%len(cols)],AntiAlias=True))
RO,AZ,AMA,VE,BL,NA=0xFF9E0F0F,0xFF123C8C,0xFFDDA60E,0xFF12703A,0xFFDDD5C0,0xFFD9640C
s,c=L(2048,512,RO); R_=lambda y0,y1,k:c.drawRect(skia.Rect.MakeLTRB(0,y0,2048,y1),skia.Paint(Color=k)); R_(0,26,AMA); R_(26,48,AZ); rombos(c,56,120,18,[AMA,BL,VE,NA]); R_(184,204,BL); R_(204,226,VE)
R_(226,392,AZ)
for i in range(7):
    x=(i+.5)*2048/7; c.drawCircle(x,309,66,skia.Paint(Color=AMA,AntiAlias=True))
    for k in range(16): a=k*math.pi/8; p=skia.Path(); p.moveTo(x+70*math.cos(a-.13),309+70*math.sin(a-.13));p.lineTo(x+98*math.cos(a),309+98*math.sin(a));p.lineTo(x+70*math.cos(a+.13),309+70*math.sin(a+.13));p.close(); c.drawPath(p,skia.Paint(Color=NA,AntiAlias=True))
    c.drawCircle(x,309,42,skia.Paint(Color=RO,AntiAlias=True)); c.drawCircle(x,309,20,skia.Paint(Color=BL,AntiAlias=True))
R_(392,412,BL); R_(412,430,AMA); rombos(c,434,70,30,[BL,AMA,VE]); G(s,'chiva')
