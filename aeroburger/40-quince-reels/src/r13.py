"""13 · Del 1 al 10, ¿cuánta hambre tienes? Un reloj de avión sube de nivel y en la mesa va cayendo el plato de cada nivel. 30 cps."""
from servida import *; from t3d import tarjeta,INK; fps(30); DUR=16.
N=[(2.65,3,'papas','Unas papas y ya',400),(4.87,5,'torre','Torre de Control',610),(7.07,8,'combo','Hamburguesa con papas',730),(10.38,10,'doble','La Airbus 380',800)]; FIN=12.6; YB=1400
def nivel(t):
    """aguja: barrido de arranque y después salta de nivel con rebote"""
    if t<2.45: return 10*eo(.05,.75,t,3)*(1-eio(.95,2.0,t,3))
    v=0
    for k,(a,n,*_) in enumerate(N): p=N[k-1][1] if k else 0; v+=(n-p)*(spring(a-.12,t,1.5,5) if t>a-.12 else 0)
    if t>N[3][0]+.2: v+=.12*math.sin(t*47)*(1-ss(13.,14.,t))
    return v
A0,A1=150,390                                              # grados: de abajo-izquierda a abajo-derecha
def reloj(c,cx,cy,r,v,t):
    c.save(); c.translate(cx,cy); k=r/300; c.scale(k,k)
    c.save(); c.translate(0,18); c.drawCircle(0,0,318,pint((0,0,0),.55,36)); c.restore()
    sh=skia.GradientShader.MakeLinear([skia.Point(-300,-300),skia.Point(300,300)],[0xFFF2F2F5,0xFF77787F,0xFFD9DADF,0xFF4A4B52],[0,.45,.6,1]); c.drawCircle(0,0,320,skia.Paint(Shader=sh,AntiAlias=True)); c.drawCircle(0,0,294,pint((20,21,25))); 
    for a in range(45,360,90): x,y=307*math.cos(math.radians(a)),307*math.sin(math.radians(a)); c.drawCircle(x,y,8,pint((60,60,66))); c.drawLine(x-5,y-3,x+5,y+3,pint((190,190,196),1,0,2.4))
    sh=skia.GradientShader.MakeRadial(skia.Point(0,-60),360,[0xFF2B2D36,0xFF0C0D11]); c.drawCircle(0,0,286,skia.Paint(Shader=sh,AntiAlias=True)); R=skia.Rect.MakeLTRB(-236,-236,236,236)
    for a,b,col in ((0,4,VER),(4,7,AMA),(7,9,NAR),(9,10,ROJ)): d=(A1-A0)/10; p=pint(col,1,0,26); p.setStrokeCap(skia.Paint.kButt_Cap); c.drawArc(R,A0+a*d+.8,(b-a)*d-1.6,False,p)
    for n in range(0,101):
        g=math.radians(A0+(A1-A0)*n/100); g10=n%10==0; r0=200 if g10 else 212; c.drawLine(r0*math.cos(g),r0*math.sin(g),220*math.cos(g),220*math.sin(g),pint((240,240,244),1 if g10 else .5,0,6 if g10 else 2.5))
        if g10: texto(c,str(n//10),166*math.cos(g),166*math.sin(g)+16,'Bold',44,(245,245,248))
    texto(c,'HAMBRE',0,-62,'Bold',34,(200,202,210),.9,'c',.10); texto(c,str(int(clamp(round(v),0,10))),0,214,'Black',120,(255,255,255) if v<8.6 else (255,90,80),1,'c',-.04)
    g=A0+(A1-A0)*clamp(v,-.1,10.35)/10; c.save(); c.rotate(g); 
    for dx,co,al,bl in ((9,(0,0,0),.5,8),(0,(255,122,26),1,0)): p=skia.Path(); p.moveTo(-54,-9+dx); p.lineTo(212,-2.5+dx); p.lineTo(222,dx); p.lineTo(212,2.5+dx); p.lineTo(-54,9+dx); p.close(); c.drawPath(p,pint(co,al,bl))
    c.restore(); c.drawCircle(0,0,34,pint((40,41,48))); c.drawCircle(0,-2,26,pint((96,98,108)))
    p=skia.Path(); p.addOval(skia.Rect.MakeLTRB(-262,-276,262,60)); c.save(); c.clipPath(p,True); c.drawCircle(0,0,284,skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0,-280),skia.Point(0,60)],[0x3CFFFFFF,0x00FFFFFF]),AntiAlias=True)); c.restore(); c.restore()
def cuadro(i):
    t=i/30; gol=[a for a,*_ in N]; dy=sum(temblor(t,a,7+5*k) for k,a in enumerate(gol)); im=servida(t,None,'gente',TW,TH,ty=.61,vel=.35); al=ss(N[3][0],N[3][0]+.2,t)*(.5+.5*math.sin((t-N[3][0])*7.5))*(1-ss(12.3,13.2,t)); 
    if al>0: im=np.clip(im*(1-.16*al)+np.array([70,0,0])*al*.55,0,255).astype(np.uint8)
    q,s,c=lienzo(im); degradado(c,0,460,.6,0); k=sum(t>=a-.36 for a,*_ in N)-1; c.save(); c.translate(0,dy)
    if t<2.55: u=ei(2.2,2.5,t,2); apoya(c,'ajonjoli',540-u*1150,YB,660*(.9+.1*spring(-.2,t)),0,-8*u)
    for j,(a,n,d,tx,w) in enumerate(N):
        z=cae(t,a,1500,.34,60)
        if z is None: 
            if j==0 and t<a-.34: pass
            continue
        sal=N[j+1][0]-.42 if j<3 else 99; u=ei(sal,sal+.30,t,2)          # el anterior se va por la mesa
        if u<1: apoya(c,d,540-u*1150,YB,w,z[0],-8*u,z[1],z[2])
    c.restore(); g=eio(N[3][0]-.55,N[3][0]-.1,t,3); reloj(c,540,mix_(612,508,g),mix_(258,150,g),nivel(t),t)
    titular(c,t,['Del 1 al 10,',('¿cuánta hambre tienes?',AMA)],236,-.35,2.35,84)
    for j,(a,n,d,tx,w) in enumerate(N):
        f=N[j+1][0]-.45 if j<3 else FIN-.05; titular(c,t,[f'Nivel {n}'],232,a-.1,f,84); titular(c,t,[(tx,AMA)],316,a+.05,f,72)
    titular(c,t,['¿Y tú?'],300,FIN+.1,None,150,col=AMA); tarjeta(c,t,FIN+.7,'Comenta tu nivel','y te mandamos la ubicación',1500,860,e='1f4cd')
    return grano(q[...,:3].copy(),i,2.2)
mix_=lambda a,b,u:a+(b-a)*u
