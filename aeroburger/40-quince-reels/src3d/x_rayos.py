"""Radiografías de las maletas 1 y 2 (señuelos). Reusa la maleta y las piezas de 35-escaner/src/rayosx.py.   python x_rayos.py 1|2 salida.png [ancho] [muestras]"""
import sys,os
Q=int(sys.argv[1]); sys.argv=['x']+sys.argv[2:]; A=os.path.dirname(os.path.abspath(__file__)); FUENTE=open(A+'/../../35-escaner/src/rayosx.py').read()
def tramo(a,b): i=FUENTE.index(a); return FUENTE[i:FUENTE.index(b,i)]
exec(FUENTE[:FUENTE.index('# ---------- hamburguesa')]); exec(tramo('def ropa','ropa(-1.5'))
def zapato(x,y,g,e=1.,esp=1):
    Q_=Matrix.Translation((x,y,.2))@Matrix.Rotation(R(g),4,'Z')@Matrix.Diagonal((e*esp,e,1,1)); n=len(co.objects)
    placa('plast',[(-1.55,-.62),(-1.5,-.80),(1.55,-.80),(1.72,-.62),(1.60,-.50),(-1.50,-.50)],1.0); placa('ropa',[(-1.5,-.5),(1.58,-.5),(1.55,-.22),(1.15,.02),(.45,.18),(-.12,.62),(-.28,.92),(-.62,.86),(-.95,.70),(-1.42,.92),(-1.58,.5)],.9)
    for i in range(5): cil('metal',.055,1.0,(-.10+.24*i,.52-.13*i,0)); tubo('metalf',[(-.10+.24*i,.52-.13*i,.5),(.02+.24*i,.70-.13*i,.3),(-.10+.24*i,.52-.13*i,-.5)],.03)
    caja('tela',(2.6,.12,.9),(0,-.42,0))
    for o in co.objects[n:]: o.matrix_world=Q_@o.matrix_basis
bpy.context.view_layer.update()
if Q==1:
    for a in ((-1.3,3.0,3.6,2.6,3,-.5,1),(1.7,-2.6,3.0,3.3,-5,-.5,2),(-1.6,-3.1,3.2,2.2,4,-.6,3),(1.7,3.2,2.9,2.2,5,-.3,6)): ropa(*a)
    bx,by=.15,.35                                            # balón
    esf('grano',(1.95,1.95,1.05),(bx,by,.05)); esf('tela',(1.99,1.99,1.1),(bx,by,.05))
    P=[(.72*cos(R(90+72*i)),.72*sin(R(90+72*i))) for i in range(5)]
    for i in range(5): a,b=P[i],P[(i+1)%5]; tubo('plast2',[(bx+a[0],by+a[1],.9),(bx+b[0],by+b[1],.9)],.05); u=(a[0]*1.95,a[1]*1.95); tubo('plast2',[(bx+a[0],by+a[1],.9),(bx+u[0],by+u[1],.6)],.05); g=R(90+72*i); v=[(bx+r*cos(g+d),by+r*sin(g+d),.55) for r,d in ((1.40,0),(1.62,.36),(1.94,.42))]; w_=[(bx+r*cos(g-d),by+r*sin(g-d),.55) for r,d in ((1.40,0),(1.62,.36),(1.94,.42))]; tubo('plast2',v,.045); tubo('plast2',w_,.045)
    cil('acero',.07,.3,(bx,by,1.0)); zapato(-1.35,-2.85,8); zapato(1.55,-3.35,-10,1.,-1)
    exec(tramo('hx,hy=-1.95','ax,ay,ar=').replace('hx,hy=-1.95,3.05','hx,hy=1.75,3.2')); placa('ropa',redondo(1.9,2.5,.1),.5,(-1.95,3.0,.3),(0,0,R(7))); placa('plast',redondo(2.0,2.6,.12),.08,(-1.95,3.0,.6),(0,0,R(7))); placa('metalf',redondo(.10,2.3,.04),.1,(-2.80,2.9,.6),(0,0,R(7)))
    exec(tramo('placa(\'cepillo\',redondo(.17','tubo(\'metalf\',[(-3.32'))
else:
    for a in ((-1.6,-2.9,3.3,2.9,-4,-.5,1),(1.6,-3.0,3.2,2.6,6,-.6,2),(1.7,3.1,3.0,2.7,-4,-.4,4),(-1.7,3.2,3.0,2.3,3,-.5,5)): ropa(*a)
    bx,by=0,.35                                              # sombrero: copa que parece un pan
    k=[(0,-.18),(2.55,-.10),(3.0,.10),(3.05,.02),(2.6,-.26),(0,-.34)]; torno('corteza',k,(bx,by-.55,0)); torno('ropa',[(0,-.15),(1.50,-.15),(1.62,.10),(1.55,.95),(1.30,1.30),(.7,1.42),(0,1.34)],(bx,by-.55,0)); torno('cepillo',[(1.60,-.12),(1.68,-.12),(1.70,.22),(1.63,.22)],(bx,by-.55,0)); torno('corteza',[(1.52,-.15),(1.62,-.15),(1.68,.10),(1.60,.98),(1.34,1.36),(.7,1.48),(0,1.40),(0,1.34),(.7,1.42),(1.30,1.30),(1.55,.95),(1.60,.10)],(bx,by-.55,0))
    exec(tramo('ax,ay,ar=','lx,ly=').replace('1.95,3.12','-1.75,3.05').replace('R(-38)','R(28)')); exec(tramo('lx,ly=','kx,ky=').replace('-1.85,-2.95','1.75,-1.85')); exec(tramo('gx,gy=','placa(\'cepillo\'').replace('2.35,-3.3','-2.35,-3.55'))
    cx,cy_=1.65,3.1                                          # cámara de fotos
    placa('plast2',redondo(2.3,1.45,.2),.8,(cx,cy_,.2)); placa('plast2',redondo(.8,.4,.1),.6,(cx,cy_+.82,.2)); [cil(m,r,h,(cx-.1,cy_-.02,.6)) for m,r,h in (('plast',.62,.9),('vidrio',.48,.5),('metalf',.40,.3),('vidrio',.25,.6))]; placa('metal',redondo(.42,.8,.08),.4,(cx+.82,cy_-.1,.2)); cil('acero',.12,.2,(cx+.75,cy_+.78,.3))
    tx,ty=.75,-3.45                                          # pocillo
    placa('plast2',redondo(1.25,1.35,.18),.10,(tx,ty,.4)); placa('vidrio',redondo(1.25,1.35,.18),1.2,(tx,ty,.2),inn=redondo(1.05,1.15,.12)); tubo('vidrio',[(tx+.62,ty+.35,.2),(tx+1.05,ty+.30,.2),(tx+1.05,ty-.30,.2),(tx+.62,ty-.35,.2)],.10)
exec(FUENTE[FUENTE.index('# ---------- cámara y salida'):])
