"""Video D · «Un sábado en Santa Elena». Maqueta de papel con el relieve real; ruta por vías reales; fotos vivas.
   GEO=... python d_mapa.py fondo A B salida | hoja ... | (render final)"""
from base import *
OUT=os.environ.get('OUT',AQUI+'/../salida'); GEO=os.environ.get('GEO',''); DUR=19.9; N=int(DUR*FPS); CL=AB+'/25-biblioteca-hd/clips/'
DIAL=[('',0.0,2.2,['Oye, ¿y el sábado','qué hacemos?']),('',2.2,7.5,['Subamos a Santa Elena.','','Primero, Parque Arví:','caminata entre pinos y frío rico.']),('',7.5,8.55,['¿Y después?']),('',8.55,10.8,['Una finca silletera,','a ver las flores.']),('',10.8,12.45,['Ay, ¿y la comida?']),('',12.45,16.95,['Aero Burger.','','Una Airbus en la terraza,','con las lucecitas prendidas.'])]
try: DIAL=[tuple(x) for x in json.load(open(AQUI+'/../datos/d_dialogo.json'))]
except FileNotFoundError: pass
def camara():
    """claves de cámara: t, objetivo, distancia, rumbo, cabeceo"""
    import papel as P; from scipy.interpolate import PchipInterpolator as I
    AR=P.xy(-75.5030,6.2806); FI=tuple(P.RUTA[P.NF]); AE=tuple(P.RUTA[-1]); C=((AR[0]+AE[0])/2+250,(AR[1]+AE[1])/2+500); C2=((AR[0]+AE[0])/2+80,(AR[1]+AE[1])/2+620)
    K=[(0.0,C,8600,14,-52),(1.9,C,8000,8,-50),(3.6,AR,2500,-14,-38),(7.4,AR,2150,14,-37),(8.9,FI,2300,28,-40),(10.7,FI,2100,46,-39),(12.3,AE,2050,28,-38),(17.0,AE,1800,6,-37),(18.6,C2,11900,-3,-61),(20.2,C2,11600,-3,-61)]
    T=[k[0] for k in K]; f=[I(T,[v(k) for k in K]) for v in (lambda k:k[1][0],lambda k:k[1][1],lambda k:math.log(k[2]),lambda k:math.radians(k[3]),lambda k:math.radians(k[4]))]
    zt=I(T,[P.alt(*k[1]) for k in K]); sr=I([0,3.6,4.2,7.3,8.9,10.6,12.2,20.2],[0,0,.001,.06*P.RL[P.NF],P.RL[P.NF],P.RL[P.NF]+1,P.RL[-1],P.RL[-1]])
    def cam(t):
        X,Y,D,az,pi=[float(g(t)) for g in f]; D=math.exp(D); z=float(zt(t)); return (X-math.sin(az)*math.cos(pi)*D,Y+math.cos(az)*math.cos(pi)*D,z-math.sin(pi)*D,az,pi),D
    PT={'Parque Arví':AR,'Finca silletera':FI,'Aero Burger':AE}; return P,cam,lambda t:float(sr(t)),PT
def proy(c,p,z,vf=42):
    x,y,zz,az,pi=c; f=H/2/math.tan(math.radians(vf)/2); dx,dy,dz=p[0]-x,p[1]-y,z-zz; fw=dx*math.sin(az)-dy*math.cos(az); rt=dx*math.cos(az)+dy*math.sin(az); q=fw*math.cos(pi)+dz*math.sin(pi); b=-fw*math.sin(pi)+dz*math.cos(pi); return [round(W/2+rt/q*f,2),round(H/2-b/q*f,2)] if q>50 else None
def hacer_fondo(a,b,o):
    sys.path.insert(0,AQUI+'/geo'); os.chdir(GEO); P,cam,sr,PT=camara(); w,h=int(W*S),int(H*S); e=salida(o,w,h,True); r=[]
    for i in range(a,b):
        t=i/FPS; s=sr(t); P.pinta(s); c,D=cam(t); e.stdin.write(P.render(*c,W=w,HT=h,foco=D,dof=.85 if D<5000 else .30,niebla=1. if D<4000 else .25).tobytes())
        k=int(np.searchsorted(P.RL,s)); k=min(max(k,1),len(P.RUTA)-1); q=P.RUTA[k]; q0=P.RUTA[max(0,k-9)]; q1=P.RUTA[min(len(P.RUTA)-1,k+9)]; A=proy(c,q,P.alt(*q)+22); B0,B1=proy(c,q0,P.alt(*q)+22),proy(c,q1,P.alt(*q)+22)
        r.append(dict(pin={n:proy(c,p,P.alt(*p)) for n,p in PT.items()},av=A+[math.degrees(math.atan2(B1[1]-B0[1],B1[0]-B0[0]))] if A and B0 and B1 else None,D=D)); (i%30==0) and print(i,flush=True)
    e.stdin.close(); e.wait(); json.dump(r,open(AQUI+f'/../datos/d_pines_{a}.json','w'))
PIN=None
def pines():
    global PIN
    if PIN is None:
        import glob; PIN=[]; [PIN.extend(json.load(open(f))) for f in sorted(glob.glob(AQUI+'/../datos/d_pines_*.json'),key=lambda f:int(f.split('_')[-1][:-5]))]
    return PIN
fondo=Clip(OUT+'/d_fondo.mp4'); mesa=Clip(CL+'mesa_airbus.mp4',2.75); terr=Clip(CL+'noche_terraza.mp4',.9); AV=None
E_=lambda n:imagen(EMO+n+'.png')
def marcador(c,x,y,em,n,k,num=None,esc=1.,rot=None):
    """pin blanco con emoji de Apple, cae y rebota"""
    if k<=0: return
    r=62*esc; yy=y-r*1.62; c.save(); c.translate(x,y); c.scale(k,k); c.translate(-x,-y)
    c.drawOval(skia.Rect.MakeXYWH(x-r*.55,y-r*.14,r*1.1,r*.3),skia.Paint(Color=0x66332A18,AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,7)))
    p=skia.Path(); p.addCircle(x,yy,r); q=skia.Path(); q.moveTo(x-r*.42,yy+r*.86); q.lineTo(x,y); q.lineTo(x+r*.42,yy+r*.86); q.close(); u=skia.Op(p,q,skia.PathOp.kUnion_PathOp); c.drawPath(u,skia.Paint(Color=0x55241C10,AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,12))); c.drawPath(u,skia.Paint(Color=0xFFFFFFFF,AntiAlias=True))
    if em=='logo': c.save(); g=skia.Path(); g.addCircle(x,yy,r*.88); c.clipPath(g,skia.ClipOp.kIntersect,True); pon(c,imagen(AB+'/28-contenido-natural/logo.png'),x,yy,r*1.8); c.restore()
    else: pon(c,E_(em),x,yy,r*1.22)
    c.restore()
def foto(c,im,cx,cy,w,h,k,rot,sal=0.):
    """copia impresa con borde blanco; la imagen adentro se mueve"""
    if k<=0: return
    a=np.empty(im.shape[:2]+(4,),np.uint8); a[...,:3]=im; a[...,3]=255; g=skia.Image.fromarray(np.ascontiguousarray(a),colorType=skia.kRGBA_8888_ColorType); c.save(); c.translate(cx,cy+(1-k)*1100+sal); c.rotate(rot+(1-k)*14); b=20
    R=skia.Rect.MakeXYWH(-w/2-b,-h/2-b,w+2*b,h+2*b); c.drawRect(R.makeOffset(0,16),skia.Paint(Color=0x70201808,AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,26))); c.drawRect(R,skia.Paint(Color=0xFFFDFBF6,AntiAlias=True)); c.drawImageRect(g,skia.Rect.MakeXYWH(-w/2,-h/2,w,h),MIP,skia.Paint(AntiAlias=True)); c.restore()
def dialogo(c,t):
    for q,a,b,ls in DIAL:
        if a-.02<=t<b:
            # bloques separados por '' = se reemplazan
            bl=[[]]; [bl.append([]) if not l else bl[-1].append(l) for l in ls]; tot=sum(len(l.split()) for l in ls); u=(b-a-.35)/max(tot,1); n=0
            for j,B in enumerate(bl):
                nb=sum(len(l.split()) for l in B); t0=a+n*u; t1=a+(n+nb)*u+(.35 if j==len(bl)-1 else 0); y=1510-33*(len(B)-1); m=0
                if t0<=t<t1:
                    for k,l in enumerate(B): palabras(c,l,540,y+k*72,t0+.02+m*u*.85,t,'SemiBold',58,u*.85,.38,sombra=.45,fin=t1-.24,halo=20); m+=len(l.split())
                n+=nb
F1,F2,FS=14.0,15.55,17.05
def cuadro(i):
    global AV
    t=i/FPS; im=fondo(t); im=color(im,1.0,1.10,1.10,.03); q,s,c=lienzo(im); P=pines()[min(i,len(pines())-1)]; g=P['pin']
    degradado(c,0,640,.50*(1-ss(1.6,2.4,t))+.42*ss(17.4,18.2,t),0,(34,64,52)); degradado(c,1180,1920,0,.62*(1-ss(17.0,17.5,t))+.55*ss(17.6,18.2,t),(24,44,36))
    fin=ss(17.3,18.0,t); esc=1.0 if t<17.2 else 1-.22*fin
    # avioncito por la ruta
    if P['av'] and 7.0<t<12.7:
        from e_afiche import silueta
        a=ss(7.0,7.4,t)*(1-ss(12.3,12.6,t)); x,y,an=P['av']; pl=skia.Path(); pl.moveTo(46,0); pl.cubicTo(40,-7,26,-8,16,-8); pl.lineTo(-4,-50); pl.lineTo(-17,-50); pl.lineTo(-7,-8); pl.lineTo(-32,-7); pl.lineTo(-42,-21); pl.lineTo(-50,-21); pl.lineTo(-45,0); pl.lineTo(-50,21); pl.lineTo(-42,21); pl.lineTo(-32,7); pl.lineTo(-7,8); pl.lineTo(-17,50); pl.lineTo(-4,50); pl.lineTo(16,8); pl.cubicTo(26,8,40,7,46,0); pl.close()
        for dx,dy,co,bl in ((14,34,skia.Color4f(.12,.10,.05,.42*a),7),(0,0,skia.Color4f(1,1,1,a),0)):
            c.save(); c.translate(x+dx,y-26+dy); c.scale(1.15,.92); c.rotate(an); pa=skia.Paint(Color=co,AntiAlias=True); bl and pa.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,bl)); c.drawPath(pl,pa); c.restore()
    for n,em,a in (('Parque Arví','1f332',4.0),('Finca silletera','1f33b',8.75),('Aero Burger','logo',12.35)):
        if t<a or not g[n]: continue
        x,y=g[n]; k=spring(a,t,1.9,7)*(1. if t<17.0 or t>17.0 else 1); 
        if t>17 : k=1.
        marcador(c,x,y,em,n,k,esc=(1.05 if n!='Aero Burger' else 1.25)*esc)
        v=ss(a+.15,a+.4,t)*(1-ss({'Parque Arví':7.4,'Finca silletera':10.7,'Aero Burger':13.95}[n],{'Parque Arví':7.7,'Finca silletera':11.0,'Aero Burger':14.2}[n],t)); 
        if v>0: r=62*(1.05 if n!='Aero Burger' else 1.25); texto(c,n,x,y-r*2.62-26,'Bold',74,a=v,sombra=.5,halo=24,tr=-.03)
        if fin>0:
            m={'Parque Arví':'1','Finca silletera':'2','Aero Burger':'3'}[n]; r=62*esc*(1.05 if n!='Aero Burger' else 1.25); lado={'Parque Arví':'l','Finca silletera':'r','Aero Burger':'l'}[n]; ox=(r+18)*(1 if lado=='l' else -1); texto(c,n,x+ox,y-r*1.62+4,'Bold',52,a=fin,al=lado,sombra=.55,halo=20,tr=-.025); texto(c,{'1':'Caminar','2':'Ver flores','3':'Comer'}[m],x+ox,y-r*1.62+48,'Medium',36,a=fin*.95,al=lado,sombra=.55,halo=16,tr=0)
    if t>=F1:
        sa=ei(FS,FS+.45,t,2)*1700; foto(c,color(mesa(t-F1,720,900),1.0,1.08,.98,-.08),500,760,720,900,eo(F1,F1+.6,t,4),-3.2,sa)
        if t>=F2: foto(c,color(terr(t-F2,640,800),1.18,1.06,1.05,.12),610,850,640,800,eo(F2,F2+.6,t,4),3.6,sa)
    if t<2.2: palabras(c,'¿Qué hacemos',540,330,-.5,t,'Bold',118,.08,tr=-.035,sombra=.35,fin=1.9); palabras(c,'el sábado?',540,452,-.25,t,'Bold',118,.08,tr=-.035,sombra=.35,fin=1.9)
    elif t<17: dialogo(c,t)
    if t>17.35: palabras(c,'Un sábado',540,250,17.45,t,'Bold',118,.08,tr=-.035,sombra=.35); palabras(c,'en Santa Elena',540,368,17.6,t,'Bold',118,.08,tr=-.035,sombra=.35); palabras(c,'Guárdalo y mándaselo a tu parche',540,1640,18.1,t,'SemiBold',52,.07,sombra=.5)
    return grano(q[...,:3],i,3.2)
if __name__=='__main__':
    if sys.argv[1:2]==['fondo']: hacer_fondo(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
    elif sys.argv[1:2]==['hoja']: hoja('d_mapa','cuadro',[float(x) for x in sys.argv[3:]],sys.argv[2],6)
    else: rinde('d_mapa','cuadro',N,OUT+'/d_mudo.mp4')
