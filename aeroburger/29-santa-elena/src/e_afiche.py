"""Video E · Afiche de viaje vivo. Montañas y luces reales vistas desde Santa Elena; bucle perfecto de 15 s."""
from base import *
OUT=os.environ.get('OUT',AQUI+'/../salida'); DUR=15.; N=int(DUR*FPS); LOGO=AB+'/28-contenido-natural/logo.png'
hexa=lambda s:np.array([int(s[i:i+2],16) for i in (0,2,4)],np.float32)
# claves: alba, tarde dorada, atardecer, noche
CL=[('alba',0.0,dict(c0='7FAFBC',c1='CFE0D6',c2='FBE7C8',far='A9C4C2',mid='6FA095',near='357A60',som=.26,luz='FFF4DC',piso='2C5F47',piso2='1D4636')),
    ('tarde',5.0,dict(c0='4E93A8',c1='F3C98B',c2='FFB765',far='C99C76',mid='87905F',near='3E7350',som=.34,luz='FFE0A0',piso='35603F',piso2='234A33')),
    ('ocaso',7.6,dict(c0='34406F',c1='C2617A',c2='FF9A5C',far='9C5C73',mid='62496F',near='33375A',som=.32,luz='FFB37A',piso='23324A',piso2='182339')),
    ('noche',9.6,dict(c0='081127',c1='132347',c2='2C4470',far='22365F',mid='182849',near='0F1B34',som=.26,luz='6E8FC9',piso='0E1B2C',piso2='091320')),
    ('noche2',12.9,None),('alba2',15.0,None)]
def pal(t):
    ks=[(a,b,c) for a,b,c in CL]; ks[4]=('n',ks[4][1],ks[3][2]); ks[5]=('a',ks[5][1],ks[0][2])
    for (n,a,p),(m,b,q) in zip(ks,ks[1:]):
        if a<=t<=b: k=ss(a,b,t); return {x:(hexa(p[x])*(1-k)+hexa(q[x])*k if isinstance(p[x],str) else p[x]*(1-k)+q[x]*k) for x in p}
noche=lambda t:ss(7.9,9.4,t)*(1-ss(13.0,14.3,t))
_z=None
def datos():
    global _z
    if _z is None:
        d=np.load(AQUI+'/../datos/e_mirador.npz'); D=d['D']; O=d['O'].astype(np.float32)/255; NB=9; b=np.clip(np.log(np.clip(D,900,45000)/900)/np.log(50)*NB,0,NB-1e-3); b=np.round(cv2.GaussianBlur(b.astype(np.float32),(0,0),2)).astype(np.uint8).clip(0,NB-1)
        l=cv2.GaussianBlur(O[...,1]*.75+O[...,0]*.25,(0,0),3.2); th=[np.percentile(l[D<1e8],p) for p in (22,55,84)]; tn=sum((l>x).astype(np.uint8) for x in th); tn=cv2.medianBlur(tn,9); ix=(b*4+tn).astype(np.uint8); ix[D>1e8]=NB*4
        P=d['P']; r=np.random.default_rng(5); P=P[np.argsort(r.random(len(P)))]; cielo=np.argmax(D<1e8,axis=0); _z=dict(ix=ix,b=b,D=D,P=P,NB=NB,cielo=cielo,r=r.random((len(P),3)))
    return _z
def ruido(seed,w=2160,h=700,sx=170,sy=26):
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32)
    for k,a in ((1,1.),(2.2,.55),(5,.28)):
        n=r.standard_normal((h,w)).astype(np.float32); x=max(2,sx/k); y=max(2,sy/k); q=int(4*x); n=np.hstack([n[:,-q:],n,n[:,:q]]); n=cv2.GaussianBlur(n,(0,0),sigmaX=x,sigmaY=y)[:,q:-q]; o+=n/n.std()*a
    return o/o.std()
_f=None
def fondo(t):
    z=datos(); p=pal(t); NB=z['NB']; lut=np.zeros((256,3),np.float32)
    for b in range(NB):
        q=b/(NB-1); c=p['near']*(1-q)*(1-q)+p['mid']*2*q*(1-q)+p['far']*q*q
        for k in range(4): 
            m=(k-1.4)/1.6; lut[b*4+k]=c*(1+p['som']*m*(1-.55*q)) if m<0 else c+(p['luz']-c)*p['som']*1.5*m*(1-.45*q)
    im=lut[z['ix']]; w,h=2160,3840; y=np.linspace(0,1,1700); hz=.44*h
    g=np.where((np.arange(h)/hz<.5)[:,None],p['c0']+(p['c1']-p['c0'])*np.clip(np.arange(h)/hz*2,0,1)[:,None],p['c1']+(p['c2']-p['c1'])*np.clip(np.arange(h)/hz*2-1,0,1)[:,None]); 
    cie=z['ix']==NB*4; sky=np.repeat(g[:1760,None,:].astype(np.float32),w,1)
    # sol y luna: discos planos con halo escalonado
    X=np.arange(w)[None,:]; Y=np.arange(1760)[:,None]
    def disco(cx,cy,r,col,a,halo):
        nonlocal sky
        if a<=0: return
        d=np.sqrt((X-cx)**2+(Y-cy)**2); 
        for rr_,aa in ((3.1,.10),(2.2,.13),(1.5,.18)): sky+=((col-sky)*(np.clip(r*rr_-d+1,0,1)*aa*a*halo)[...,None])
        sky+=(col-sky)*(np.clip(r-d+.5,0,1)*a)[...,None]
    s=t/8.3; disco(1420-330*s,1180+610*s**1.35,150,hexa('FFF3D6')*(1-ss(3.4,6.4,t))+hexa('FF6E3E')*ss(3.4,6.4,t),1-ss(8.0,8.6,t),1.)
    u=clamp((t-8.6)/4.6); disco(1500,1640-440*eo(8.6,12.2,t,2),165,hexa('F4E6CF'),ss(8.7,9.6,t)*(1-ss(13.0,14.2,t)),.75)
    disco(1420,1180,150,hexa('FFF3D6'),ss(14.0,15.,t),1.)
    e=noche(t)
    im[:1760][cie[:1760]]=sky[cie[:1760]]
    im=im.clip(0,255).astype(np.uint8); return im
_n=None
def cuadro(i):
    global _n
    t=i/FPS; z=datos(); p=pal(t); im=fondo(t); e=noche(t); w,h=2160,3840
    if _n is None: _n=[ruido(k) for k in (1,2,3)]
    f=im.astype(np.float32)
    # neblina: bancos entre planos, se corren en bucle (vueltas enteras)
    fc=(p['c2']*.55+np.array([255,250,240],np.float32)*.45)*(1-e*.62)
    for k,(yc,al,bmin,v,dn) in enumerate(((2060,300,5,1,1.),(2440,360,3,-1,1.15),(2900,420,1,1,1.2))):
        den=dn*(1-.80*ss(2.6,5.4,t)+.80*ss(12.9,15,t)); y0,y1=yc-al,yc+al; n=np.roll(_n[k][:2*al if 2*al<700 else 700],int(round(v*t/DUR*w)),1); n=n if n.shape[0]==2*al else cv2.resize(n,(w,2*al))
        yy=(np.arange(2*al)-al)/al; m=np.clip((n*.42+.45-np.abs(yy)[:,None]**1.7*1.25)*1.9,0,1); m=(np.floor(m*4+.5)/4*.6+m*.4)*.80*den; m=np.where(z['b'][y0:y1]>=bmin,m,m*.0); m[z['ix'][y0:y1]==z['NB']*4]*=.6; m=cv2.GaussianBlur(m.astype(np.float32),(0,0),2.2); f[y0:y1]+=(fc-f[y0:y1])*np.clip(m,0,1)[...,None]
    im=f.clip(0,255).astype(np.uint8); W2=int(W*S); H2=int(H*S)
    if W2!=w: im=cv2.resize(im,(W2,H2),interpolation=cv2.INTER_AREA)
    q,s,c=lienzo(im); C=lambda v,a=1.:skia.Color4f(*(np.clip(v,0,255)/255).tolist(),a)
    # estrellas
    if e>0:
        r=np.random.default_rng(8)
        for _ in range(120):
            x,y,m,o=r.random()*W,r.random()**1.4*760,r.random(),r.random()*6.28
            if y*2<z['cielo'][min(2159,int(x*2))]-20: c.drawCircle(x,y,.8+m*1.5,skia.Paint(Color=skia.Color4f(1,.97,.9,e*(.35+.5*m)*(.75+.25*math.sin(o+2*math.pi*t/DUR*(4+int(m*5))))),AntiAlias=True))
        P=z['P']; R=z['r']; pa=[skia.Paint(Color=skia.Color4f(*cc,1),AntiAlias=True) for cc in ((1,.80,.46),(1,.90,.70),(1,.66,.34))]
        for j in range(0,min(len(P),6500)):
            k=clamp((e-R[j,0]*.6)/.4) 
            if k<=0: continue
            d=P[j,2]; a=k*(.55+.45*R[j,1])*clamp(14000/d,.5,1)*(.86+.14*math.sin(R[j,2]*6.28+2*math.pi*t/DUR*(6+int(R[j,0]*7)))); pt=pa[int(R[j,2]*3)]; pt.setAlphaf(a); c.drawCircle(P[j,0]/2,P[j,1]/2,clamp(8200/d,1.0,2.1),pt)
    avion(c,t,e); primer_plano(c,t,p,e,C); textos(c,t,e)
    return grano(q[...,:3],i%N,5.2)
def silueta():
    b=skia.Path(); b.moveTo(-62,0); b.cubicTo(-60,-7,-46,-9,-20,-9); b.lineTo(36,-9); b.cubicTo(54,-9,66,-3,68,1); b.cubicTo(66,6,52,8,36,8); b.lineTo(-30,7); b.cubicTo(-48,6,-60,4,-62,0); b.close()
    b.moveTo(-60,-3); b.lineTo(-74,-32); b.lineTo(-62,-32); b.lineTo(-40,-6); b.close(); b.moveTo(14,2); b.lineTo(-24,34); b.lineTo(-36,34); b.lineTo(-12,2); b.close(); b.moveTo(10,-6); b.lineTo(-10,-22); b.lineTo(-18,-22); b.lineTo(-8,-6); b.close(); b.moveTo(-50,1); b.lineTo(-68,14); b.lineTo(-76,14); b.lineTo(-62,0); b.close(); return b
AV=None
def avion(c,t,e):
    global AV
    if AV is None: AV=silueta()
    for a,b,x0,y0,x1,y1,k in ((-1.2,4.4,-120,690,1220,430,.9),(9.5,13.4,1200,655,-130,520,.62)):
        for tt in (t,t-DUR):
            u=(tt-a)/(b-a)
            if 0<u<1:
                x=x0+(x1-x0)*u; y=y0+(y1-y0)*u-40*math.sin(u*math.pi); g=math.degrees(math.atan2(y1-y0-40*math.pi*math.cos(u*math.pi),x1-x0)); d=1 if x1>x0 else -1
                L=300*k; c.save(); c.translate(x,y); c.rotate(g if d>0 else g+180); c.scale(k*d,k); 
                c.drawRect(skia.Rect.MakeLTRB(-L/k-70,-3,-78,0),skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(-L/k-70,0),skia.Point(-78,0)],[0x00FFFFFF,skia.Color4f(1,1,1,.75*(1-e*.6)).toColor()]))); c.drawRect(skia.Rect.MakeLTRB(-L/k-70,5,-78,8),skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(-L/k-70,0),skia.Point(-78,0)],[0x00FFFFFF,skia.Color4f(1,1,1,.55*(1-e*.6)).toColor()])))
                cc=.98-.55*e; c.drawPath(AV,skia.Paint(Color=skia.Color4f(cc,cc,cc+.05*e,1),AntiAlias=True))
                if e>0:
                    for w_ in range(-16,48,9): c.drawCircle(w_,-2,1.7,skia.Paint(Color=skia.Color4f(1,.88,.6,e),AntiAlias=True))
                    if (t*1.0)%1<.14: c.drawCircle(-30,34,5,skia.Paint(Color=skia.Color4f(1,.35,.3,e),AntiAlias=True)); c.drawCircle(-30,34,16,skia.Paint(Color=skia.Color4f(1,.3,.25,.35*e),AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,8)))
                c.restore()
def pino(c,x,y,h,cols,sw,seed):
    r=np.random.default_rng(seed); n=9; c.save(); c.translate(x,y); c.rotate(sw); c.drawRect(skia.Rect.MakeXYWH(-h*.014,-h*.2,h*.028,h*.22),skia.Paint(Color=cols[2],AntiAlias=True))
    L=[];R=[]
    for k in range(n):
        u=k/(n-1); yy=-h*(.12+.82*u); w=h*.205*(1-u)**.86+h*.008; j=1+.22*(r.random()-.5); L+=[(-w*j,yy+h*.035),(-w*.42,yy-h*.022)]; R+=[(w*(2-j),yy+h*.035),(w*.42,yy-h*.022)]
    p=skia.Path(); p.moveTo(0,-h); [p.lineTo(*q) for q in reversed(L)]; [p.lineTo(*q) for q in R]; p.close(); c.drawPath(p,skia.Paint(Color=cols[0],AntiAlias=True))
    p=skia.Path(); p.moveTo(0,-h); p.lineTo(0,-h*.09); [p.lineTo(*q) for q in R]; p.close(); c.drawPath(p,skia.Paint(Color=cols[1],AntiAlias=True)); c.restore()
def primer_plano(c,t,p,e,C):
    tau=2*math.pi*t/DUR; P1,P2=p['piso'],p['piso2']; mix=lambda a,b,k:a*(1-k)+b*k
    v=skia.Path(); v.moveTo(0,1395); v.cubicTo(220,1330,420,1420,640,1400); v.cubicTo(820,1384,960,1330,W,1345); v.lineTo(W,H); v.lineTo(0,H); v.close(); c.drawPath(v,skia.Paint(Color=C(mix(P1,p['near'],.45)),AntiAlias=True))
    for k,(x,h_) in enumerate(((560,120),(612,150),(655,110),(705,135),(752,100),(500,105))): pino(c,x,1412,h_,[C(mix(P1,p['near'],.25)),C(mix(P1,p['near'],.6)),C(P2)],.5*math.sin(tau*3+k),30+k)
    cabana(c,t,p,e,C,mix)
    for k,(x,y,h_) in enumerate(((-10,1660,640),(92,1690,520),(1092,1660,600),(196,1700,360),(1034,1705,380))): pino(c,x,y,h_,[C(P2),C(mix(P2,P1,.55)),C(P2*.7)],.55*math.sin(tau*2+k*1.3),k)
    v=skia.Path(); v.moveTo(0,1610); v.cubicTo(260,1560,520,1680,760,1640); v.cubicTo(900,1616,1000,1590,W,1600); v.lineTo(W,H); v.lineTo(0,H); v.close(); c.drawPath(v,skia.Paint(Color=C(P2),AntiAlias=True))
    flores(c,t,p,e,C,mix)
def cabana(c,t,p,e,C,mix):
    amb=lambda s:mix(hexa(s),mix(hexa(s)*.20,hexa('101C38'),.5),e*.92); x,y=690,1560; pt=lambda col,a=1.:skia.Paint(Color=C(col,a),AntiAlias=True)
    if e>0: c.drawCircle(x-50,y-60,330,skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(x-50,y-60),330,[skia.Color4f(1,.62,.25,.55*e).toColor(),skia.Color4f(1,.5,.2,0).toColor()])))
    # terraza (izquierda) y casa (derecha)
    c.drawRect(skia.Rect.MakeLTRB(x-250,y,x+260,y+90),pt(amb('5A4A34')*.9))
    c.drawRect(skia.Rect.MakeLTRB(x+20,y-128,x+235,y+6),pt(mix(amb('C89A62'),hexa('A8692F'),e*.5)))
    for k in range(1,7): c.drawLine(x+20,y-128+k*19,x+235,y-128+k*19,skia.Paint(Color=C(amb('9C7443'),.6),StrokeWidth=1.6))
    te=skia.Path(); te.moveTo(x-6,y-122); te.lineTo(x+36,y-192); te.lineTo(x+222,y-192); te.lineTo(x+262,y-122); te.close(); c.drawPath(te,pt(amb('B9583A')))
    for k in range(9): c.drawLine(x+40+k*22,y-190,x+18+k*27,y-124,skia.Paint(Color=C(amb('93432C')),StrokeWidth=2.4,AntiAlias=True))
    lz=hexa('FFC871')
    c.drawRect(skia.Rect.MakeLTRB(x+122,y-92,x+206,y-34),pt(mix(amb('4F6D70'),lz,e))); c.drawRect(skia.Rect.MakeLTRB(x+162,y-92,x+166,y-34),pt(amb('6B4A2A'))); c.drawRect(skia.Rect.MakeLTRB(x+122,y-65,x+206,y-61),pt(amb('6B4A2A')))
    c.drawRect(skia.Rect.MakeLTRB(x+46,y-98,x+96,y+4),pt(mix(amb('6E4322'),hexa('E9964A'),e*.55)))
    for xx in (x-240,x-118,x+4): c.drawRect(skia.Rect.MakeLTRB(xx-4,y-120,xx+4,y+4),pt(amb('7C6238')))
    te=skia.Path(); te.moveTo(x-268,y-112); te.lineTo(x-224,y-150); te.lineTo(x+20,y-150); te.lineTo(x+20,y-112); te.close(); c.drawPath(te,pt(amb('4A4038')))
    for xx in (x-205,x-92): # mesas de carrete
        c.drawOval(skia.Rect.MakeXYWH(xx,y-40,78,14),pt(mix(amb('A06A3A'),hexa('D98B45'),e*.6))); c.drawRect(skia.Rect.MakeXYWH(xx+27,y-34,24,30),pt(amb('7A4E2A'))); c.drawOval(skia.Rect.MakeXYWH(xx+10,y-10,58,12),pt(amb('7A4E2A')))
        c.drawRoundRect(skia.Rect.MakeXYWH(xx-20,y-52,9,54),3,3,pt(amb('3A2E26'))); c.drawRoundRect(skia.Rect.MakeXYWH(xx-20,y-22,24,7),3,3,pt(amb('3A2E26'))); c.drawRoundRect(skia.Rect.MakeXYWH(xx+89,y-52,9,54),3,3,pt(amb('3A2E26'))); c.drawRoundRect(skia.Rect.MakeXYWH(xx+74,y-22,24,7),3,3,pt(amb('3A2E26')))
    a=skia.Path(); a.moveTo(x-268,y-108); [a.quadTo(x-268+44*k+22,y-88+3*math.sin(2*math.pi*t/DUR*5+k),x-268+44*(k+1),y-108) for k in range(12)]; c.drawPath(a,skia.Paint(Color=C(amb('2B2622')),Style=skia.Paint.kStroke_Style,StrokeWidth=2,AntiAlias=True))
    for k in range(12):
        bx=x-268+44*k+22; by=y-94+1.5*math.sin(2*math.pi*t/DUR*5+k); on=clamp((e*13-k)); c.drawCircle(bx,by,4.2,pt(mix(amb('E8DDC4'),hexa('FFE2A0'),on)))
        if on>0: c.drawCircle(bx,by,17,skia.Paint(Color=skia.Color4f(1,.72,.34,.55*on),AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,8)))
    # letrero redondo con el logo real
    lx,ly,r=x-328,y-190,74; c.drawRect(skia.Rect.MakeLTRB(lx-5,ly+r-4,lx+5,y+60),pt(amb('2A2A2A'))); on=ss(8.7,9.1,t)*(1-ss(13.2,13.8,t)); fl=on*(1 if t>9.35 or t>13 else (.35 if int(t*22)%3==0 else 1))
    if fl>0: c.drawCircle(lx,ly,r*1.5,skia.Paint(Color=skia.Color4f(1,.86,.62,.42*fl),AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,34)))
    c.drawCircle(lx,ly,r+5,pt(amb('1B1B1B'))); c.save(); q=skia.Path(); q.addCircle(lx,ly,r); c.clipPath(q,skia.ClipOp.kIntersect,True); pon(c,imagen(LOGO),lx,ly,r*2.06,1-.55*e*(1-fl)); c.restore()
def flores(c,t,p,e,C,mix):
    r=np.random.default_rng(21); tau=2*math.pi*t/DUR; ng=max(e*.88,.34*ss(5.6,7.8,t)*(1-ss(13.6,14.8,t))); os_=lambda s,k=1.:mix(hexa(s),mix(hexa(s)*.26,hexa('16244A'),.45),ng)*k; F=[]
    for k in range(46):
        x=-20+k*24.5+r.random()*22; d=abs(x-540)/540; y=1905-d**1.5*150-r.random()*120*(.45+d); F.append((y,x,int(r.integers(0,5)),.72+.5*r.random()+.22*d,k))
    for y,x,ty,s,k in sorted(F):
        sw=2.6*math.sin(tau*3+x*.011); c.save(); c.translate(x,H+20); c.rotate(sw); c.translate(-x,-(H+20)); g=skia.Paint(Color=C(os_('3E7A4B',.9)),StrokeWidth=5*s,Style=skia.Paint.kStroke_Style,AntiAlias=True); c.drawLine(x,y,x,H+30,g)
        for a in (-1,1):
            h=skia.Path(); h.moveTo(x,y+70*s); h.quadTo(x+a*46*s,y+34*s,x+a*62*s,y+70*s); h.quadTo(x+a*30*s,y+84*s,x,y+74*s); h.close(); c.drawPath(h,skia.Paint(Color=C(os_('4C8C55' if a>0 else '2F6B43')),AntiAlias=True))
        if ty in(0,3): # hortensia
            b=('6F8FD8','A7BEF0','4C68B4') if ty==0 else ('D977A6','F4B3CF','AD4E80'); c.drawCircle(x,y,40*s,skia.Paint(Color=C(os_(b[2])),AntiAlias=True)); q=np.random.default_rng(k)
            for m in range(26):
                an=q.random()*6.28; ra=math.sqrt(q.random())*36*s; X,Y=x+ra*math.cos(an),y+ra*math.sin(an)*.9; col=C(os_(b[1] if Y<y-4 else b[0])); 
                for w_ in range(4): c.drawCircle(X+5*s*math.cos(w_*1.571+an),Y+5*s*math.sin(w_*1.571+an),4.9*s,skia.Paint(Color=col,AntiAlias=True))
        elif ty==1: # girasol
            for m in range(14): c.save(); c.translate(x,y); c.rotate(m*360/14); c.drawOval(skia.Rect.MakeLTRB(-8*s,-44*s,8*s,-12*s),skia.Paint(Color=C(os_('F6B62E' if m%2 else 'FFD257')),AntiAlias=True)); c.restore()
            c.drawCircle(x,y,17*s,skia.Paint(Color=C(os_('6A3D1E')),AntiAlias=True)); c.drawCircle(x-3*s,y-3*s,9*s,skia.Paint(Color=C(os_('8C5529')),AntiAlias=True))
        elif ty==2: # agapanto
            for m in range(17): an=math.radians(-205+m*230/16); X,Y=x+40*s*math.cos(an),y+40*s*math.sin(an); c.drawLine(x,y+6*s,X,Y,skia.Paint(Color=C(os_('5D8F63')),StrokeWidth=2.4*s,AntiAlias=True)); c.drawCircle(X,Y,8.2*s,skia.Paint(Color=C(os_('8E7BE0' if m%2 else 'B7A8F5')),AntiAlias=True))
        else: # rosa / clavel
            for ra,co in ((30,'C93A3F'),(22,'E4575A'),(13,'F58A83'),(6,'C93A3F')): c.drawCircle(x,y,ra*s,skia.Paint(Color=C(os_(co)),AntiAlias=True))
        c.restore()
    degradado(c,1560,1920,0,.30+.25*e)
def textos(c,t,e):
    texto(c,'Santa Elena',540,322,'Bold',172,tr=-.04,sombra=.22,halo=40)
    for tx,a,b in (('De mañana, neblina.',-9,4.1),('De tarde, montaña.',4.5,8.1),('De noche, Aero Burger.',8.6,10.75)):
        if a<=t<b+.3: palabras(c,tx,540,412,a,t,'Medium',56,.10,.6,sombra=.3,fin=b)
    if t>14.1: palabras(c,'De mañana, neblina.',540,412,14.15,t,'Medium',56,.10,.6,sombra=.3)
    if 10.9<=t<13.9: palabras(c,'Comenta «luna»',540,424,11.0,t,'SemiBold',84,.08,sombra=.45,fin=13.5,tr=-.03); palabras(c,'y te mandamos la ubicación',540,490,11.25,t,'Medium',44,.05,sombra=.45,fin=13.5)
if __name__=='__main__':
    if sys.argv[1:2]==['hoja']: hoja('e_afiche','cuadro',[float(x) for x in sys.argv[3:]],sys.argv[2],5,432)
    else: rinde('e_afiche','cuadro',N,OUT+'/e_mudo.mp4')
