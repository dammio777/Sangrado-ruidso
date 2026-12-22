"""Video A · «Vuelo a Santa Elena». Terreno, satélite y edificios reales + llegada real."""
from base import *
OUT=os.environ.get('OUT',AQUI+'/../salida'); CL=AB+'/25-biblioteca-hd/clips/'; DUR=18.9; N=int(DUR*FPS)
PIN=json.load(open(AQUI+'/../datos/a_pines.json')); fondo=Clip(OUT+'/a_fondo.mp4'); sale=Clip(CL+'llegada_letrero.mp4',3.95); terr=Clip(CL+'noche_terraza.mp4',.9); mesa=Clip(CL+'mesa_airbus.mp4',.75); letr=Clip(CL+'noche_letrero_recorrido.mp4',.2)
DIAL=[('Piloto',0.0,3.6,['Torre, aquí vuelo Aero Burger.','Salimos de Medellín.']),('Torre',3.6,7.6,['Copiado, capitán. Suba mil metros…','rumbo a Santa Elena.']),('Piloto',7.6,10.56,['Uy… ya se siente','el aire de montaña.']),('Torre',10.56,14.88,['Terraza lista, luces prendidas.','Autorizado para aterrizar.']),('Torre',14.88,18.85,['¿Y tú, subes?',''])]
try: DIAL=[tuple(x) for x in json.load(open(AQUI+'/../datos/a_dialogo.json'))]
except FileNotFoundError: pass
def rr(cx,cy,w,h,r): return skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx-w/2,cy-h/2,w,h),r,r)
def ventanilla(c,t):
    """cabina en penumbra; la persiana sube y la cámara sale por la ventana"""
    k=eio(1.55,2.75,t,3); e=1+k*k*3.4+k*.25; per=1-eio(-.12,.55,t,3); a=1-ss(2.45,2.8,t)
    if a<=0: return
    cx,cy=540,905; w,h,r=640,780,262; c.save(); c.translate(cx,cy); c.scale(e,e); c.translate(-cx,-cy)
    if per>0: # persiana
        c.save(); c.clipRRect(rr(cx,cy,w,h,r),skia.ClipOp.kIntersect,True); y=cy-h/2+h*per; c.drawRect(skia.Rect.MakeLTRB(cx-w/2,cy-h/2,cx+w/2,y),skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0,y-500),skia.Point(0,y)],[0xFF3A3935,0xFF6C6A62])))
        c.drawRRect(rr(cx,y-26,150,9,5),skia.Paint(Color=0x66000000,AntiAlias=True)); c.drawRect(skia.Rect.MakeLTRB(cx-w/2,y-3,cx+w/2,y),skia.Paint(Color=0x99FFF6E6,AntiAlias=True))
        c.drawRect(skia.Rect.MakeLTRB(cx-w/2,y,cx+w/2,y+70),skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0,y),skia.Point(0,y+70)],[0x66000000,0]))); c.restore()
    # pared
    ab=1-per; p=skia.Path(); p.setFillType(skia.PathFillType.kEvenOdd); p.addRect(skia.Rect.MakeLTRB(-1500,-1500,2600,3500)); p.addRRect(rr(cx,cy,w+150,h+150,r+75))
    c.drawPath(p,skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(cx,cy+40),1150,[skia.Color4f(.17+.05*ab,.18+.045*ab,.175+.03*ab,1).toColor(),0xFF0B0E0E]),AntiAlias=True))
    q=skia.Path(); q.setFillType(skia.PathFillType.kEvenOdd); q.addRRect(rr(cx,cy,w+150,h+150,r+75)); q.addRRect(rr(cx,cy,w,h,r))
    l=int(70+95*ab); c.drawPath(q,skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0,cy-h/2-75),skia.Point(0,cy+h/2+75)],[skia.Color(l//3,l//3,l//3+1),skia.Color(int(l*.75),int(l*.74),int(l*.70)),skia.Color(l,int(l*.97),int(l*.90))]),AntiAlias=True))
    for g,an,co in ((150,5,0x55000000),(146,2,0x33FFFFFF),(8,14,0x55000000),(0,3,0x55FFF4E0)): c.drawRRect(rr(cx,cy,w+g,h+g,r+g/2),skia.Paint(Color=co,Style=skia.Paint.kStroke_Style,StrokeWidth=an,AntiAlias=True))
    c.save(); c.clipRRect(rr(cx,cy,w,h,r),skia.ClipOp.kIntersect,True); c.drawRRect(rr(cx,cy,w+26,h+26,r+13),skia.Paint(Color=0x88000000,Style=skia.Paint.kStroke_Style,StrokeWidth=60,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,22)))
    rf=skia.Path(); rf.moveTo(cx-330,cy+120); rf.lineTo(cx+60,cy-460); rf.lineTo(cx+190,cy-460); rf.lineTo(cx-330,cy+330); rf.close(); c.drawPath(rf,skia.Paint(Color=skia.Color4f(1,1,1,.055*ab),AntiAlias=True)); c.restore(); c.restore()
def pin(c,n,sub,i,a,alto=190,sz=46):
    q=PIN[n][min(i,349)]
    if not q or a<=0: return
    x,y=q[0],q[1]
    if not(60<x<1020 and 150<y<1750): return
    L=alto*eo(0,1,a); al=min(1,a*1.6); p=skia.Paint(Color=skia.Color4f(1,1,1,.95*al),StrokeWidth=2.6,Style=skia.Paint.kStroke_Style,AntiAlias=True)
    sh=skia.Paint(Color=skia.Color4f(0,0,0,.35*al),StrokeWidth=7,Style=skia.Paint.kStroke_Style,AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,6)); c.drawLine(x,y,x,y-L,sh); c.drawLine(x,y,x,y-L,p); c.drawCircle(x,y,7,skia.Paint(Color=skia.Color4f(1,1,1,al),AntiAlias=True)); c.drawCircle(x,y,17,skia.Paint(Color=skia.Color4f(1,1,1,.5*al),Style=skia.Paint.kStroke_Style,StrokeWidth=2.4,AntiAlias=True))
    b=min(1,max(0,a*2-.7)); an=ancho(n,'SemiBold',sz); xx=clamp(x,an/2+50,W-50-an/2); texto(c,n,xx,y-L-(52 if sub else 20),'SemiBold',sz,a=b,sombra=.55,halo=18); sub and texto(c,sub,xx,y-L-14,'Medium',30,a=b*.9,sombra=.55,halo=14,tr=0)
def dialogo(c,t):
    for q,a,b,ls in DIAL:
        if a-.02<=t<b:
            y=1492; texto(c,q,540,y-74,'Medium',30,a=.72*eo(a,a+.3,t)*(1-ss(b-.25,b-.02,t)),sombra=.6,halo=14,tr=.01); n=0; tot=sum(len(l.split()) for l in ls); pp=(b-a-.55)/max(tot,1)*.86
            for k,l in enumerate(ls):
                if l: palabras(c,l,540,y+k*66,a+.05+n*pp,t,'SemiBold',52,pp,.42,sombra=.6,fin=b-.27,halo=22); n+=len(l.split())
def nube(c,k):
    if k>0: c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Color=skia.Color4f(.94,.95,.96,k)))
C1,C2,C3,C4=11.05,12.35,13.35,16.75
def cuadro(i):
    t=i/FPS
    if t<C1:
        k=eio(1.55,2.75,t,3); im=fondo(t); im=color(im,.93,1.32,1.10,.12); e=1.10-.10*k
        if e>1.001: h,w=im.shape[:2]; im=cv2.warpAffine(im,cv2.getRotationMatrix2D((w/2,h*.47),0,e),(w,h),flags=cv2.INTER_LINEAR)
        z=ei(10.35,C1,t,2); im=desenfoque(im,z*26*S); q,s,c=lienzo(im); nube(c,z**1.5)
        degradado(c,0,760,.55*ss(2.2,2.9,t),0,(22,58,98)); degradado(c,1120,1920,0,.70*ss(1.9,2.5,t),(8,20,26))
        pin(c,'Medellín','1.480 m',i,eo(1.0,1.9,t)*(1-ss(3.7,4.1,t)),170,40); 
        ventanilla(c,t)
        if t<2.4: palabras(c,'Próximo destino:',540,248,.12,t,'Medium',46,.06,fin=1.95,sombra=0); palabras(c,'Santa Elena',540,362,.24,t,'SemiBold',118,.09,fin=2.0,sombra=0,tr=-.03)
        m=1480+(2590-1480)*eio(3.7,10.2,t,1.6); a=ss(3.2,3.7,t)*(1-ss(10.3,10.7,t)); s_=f'{int(round(m/10)*10):,}'.replace(',','.'); n=ancho('0.000','Medium',150,-.035); texto(c,s_,540-34,330,'Medium',150,a=a,tr=-.035,sombra=.35); texto(c,'m',540+n/2-10,330,'Medium',64,a=a,al='l',sombra=.35); texto(c,'sobre el nivel del mar',540,392,'Medium',32,a=a*.92,sombra=.5,halo=16,tr=0)
        pin(c,'Aero Burger','Santa Elena',i,eo(8.0,8.9,t)*(1-ss(10.3,10.6,t)),130,52)
        s.flushAndSubmit() if hasattr(s,'flushAndSubmit') else None
    else:
        if t<C2: im=color(sale(t-C1),1.10,1.10,1.12,.35)
        elif t<C3: im=color(terr(t-C2),1.16,1.08,1.05,.12)
        elif t<C4: im=color(mesa(t-C3),1.0,1.10,.98,-.10)
        else: im=color(letr(t-C4),1.05,1.08,1.0,.0)
        q,s,c=lienzo(im); nube(c,1-ss(C1,C1+.5,t)); degradado(c,1050,1920,0,.62)
        if t>=15.75:
            f=C4 if t<C4 else None; y=1360; palabras(c,'Comenta',540,y,16.0,t,'Medium',54,.05,sombra=.5); palabras(c,'«subo»',540,y+122,16.12,t,'SemiBold',138,.05,sombra=.4,tr=-.035); palabras(c,'y te mandamos la ubicación',540,y+192,16.5,t,'Medium',42,.06,sombra=.5)
    if t<15.75: dialogo(c,t)
    return grano(q[...,:3],i,3.6)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='hoja': hoja('a_vuelo','cuadro',[float(x) for x in sys.argv[3:]],sys.argv[2],6)
    else: rinde('a_vuelo','cuadro',N,OUT+'/a_mudo.mp4')
