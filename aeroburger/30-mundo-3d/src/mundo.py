"""Santa Elena en miniatura sobre la mesa de Aero Burger. Uso: python mundo.py salida.png t ancho muestras   (t en segundos)
   TMP3 = carpeta con texturas y terreno (texturas.py, terreno.py)."""
import sys,time; from piezas import *; from terreno import en,carretera,R,TMP,ss
T=lambda n:TMP+'/'+n; M={}; t0=time.time(); ter=dict(np.load(T('terreno.npz'))); alt=lambda x,y:en(ter['h'],x,y); FPS=30; DUR=7.0
def materiales():
    M['corteza']=simple('corteza',(.10,.062,.038),.9,ruido=14,var=.45,bump=.6); M['aguja']=hoja_mat('aguja',(.016,.062,.020),(.070,.145,.030),.34,.45); M['hoja']=hoja_mat('hoja',(.035,.095,.018),(.10,.17,.03),.40); M['pasto']=hoja_mat('pasto',(.045,.12,.015),(.20,.24,.05),.45,.55); M['hojaf']=hoja_mat('hojaf',(.025,.095,.022),(.05,.15,.03),.30,.38)
    for n,a,b in (('azul',(.10,.17,.62),(.24,.30,.80)),('rosa',(.72,.10,.30),(.86,.28,.45)),('lila',(.33,.13,.60),(.52,.28,.74)),('blanca',(.78,.78,.66),(.86,.84,.78)),('roja',(.60,.03,.03),(.78,.10,.05))): M['f_'+n]=hoja_mat('f_'+n,a,b,.35,.55)
    M['girasol']=hoja_mat('girasol',(.85,.36,.01),(.92,.52,.02),.4); M['centro']=simple('centro',(.045,.018,.006),.9)
    # tierra, corte y base
    m=Mat('suelo'); u=m.n('ShaderNodeUVMap'); a=m.img(T('suelo.png'),u.outputs[0]); h=m.img(T('suelo_h.png'),u.outputs[0],cs='Non-Color'); m.pon(base=a.outputs[0],rug=.86,spec=.3).relieve(h.outputs[0],.55,.05); M['suelo']=m.m
    m=Mat('corte'); z=m.n('ShaderNodeSeparateXYZ'); m.l(m.coord(),z.inputs[0]); n=m.ruido(.55,5); n2=m.ruido(4.5,8,.68); zz=m.mat('ADD',z.outputs[2],m.mat('MULTIPLY',m.mat('SUBTRACT',n,.5),1.9)); f=m.mat('DIVIDE',m.mat('ADD',zz,6.),9.); c=m.rampa(f,[(0,(.34,.30,.26)),(.16,(.44,.38,.31)),(.20,(.46,.21,.075)),(.42,(.58,.29,.11)),(.47,(.30,.14,.055)),(.62,(.20,.10,.045)),(.80,(.10,.056,.030)),(1,(.07,.042,.024))]); c=m.mez(m.mat('MULTIPLY',n2,.75),c,(.02,.012,.008),'MULTIPLY'); m.pon(base=c,rug=.95).relieve(n2,.95,.55); M['corte']=m.m
    m=Mat('nogal'); n=m.ruido(1.,8,.6,m.coord('Object',(.35,.35,3.2)),1.2); m.pon(base=m.rampa(n,[(.3,(.050,.022,.010)),(.7,(.145,.066,.028))]),rug=.38,capa=.6,caparug=.14).relieve(n,.12,.05); M['nogal']=m.m
    m=Mat('bronce'); u=m.n('ShaderNodeUVMap'); a=m.img(T('placa.png'),u.outputs[0]); m.pon(base=m.mez(a.outputs[0],(.060,.034,.018),(.95,.72,.36)),metal=m.mat('MULTIPLY_ADD',a.outputs[0],-.7,1.),rug=.38,emi=(1.,.66,.28),emif=m.mat('MULTIPLY',a.outputs[0],.55)).relieve(a.outputs[0],.6,.05); M['bronce']=m.m
    m=Mat('mesa'); u=m.n('ShaderNodeUVMap'); a=m.img(T('mesa.jpg'),u.outputs[0],'MIRROR'); b=m.n('ShaderNodeRGBToBW'); m.l(a.outputs[0],b.inputs[0]); h=m.n('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value=.527; h.inputs['Value'].default_value=.52; h.inputs['Saturation'].default_value=.93; m.l(a.outputs[0],h.inputs['Color']); m.pon(base=h.outputs[0],rug=.42,capa=.55,caparug=.11).relieve(b.outputs[0],.35,.35); M['mesa']=m.m
    # figuritas
    for n_,c_,g_ in (('piel',(.45,.24,.14),.5),('piel2',(.23,.115,.065),.5),('camisa_bl',(.72,.70,.64),.8),('pant_osc',(.035,.04,.055),.8),('pelo',(.018,.012,.009),.6),('cuero',(.09,.045,.02),.6),('sombrero',(.66,.55,.36),.8),('cam1',(.50,.05,.04),.8),('cam2',(.05,.16,.34),.8),('cam3',(.62,.40,.06),.8),('cam4',(.06,.22,.12),.8),('jean',(.06,.10,.20),.85),('perro',(.58,.36,.15),.75),('perro2',(.035,.028,.025),.7)): M[n_]=simple(n_,c_,g_)
    # local
    def tablas(n,c1,c2,paso,rug=.6,eje=2):
        m=Mat(n); s=m.n('ShaderNodeSeparateXYZ'); m.l(m.coord(),s.inputs[0]); f=m.mat('FRACT',m.mat('DIVIDE',s.outputs[eje],paso)); g=m.mat('MINIMUM',m.mat('MULTIPLY',f,9.),1.); r=m.ruido(3,6,.6,m.coord('Object',(.6,.6,7.) if eje==2 else (7.,.6,.6))); c=m.rampa(r,[(.3,c1),(.72,c2)]); m.pon(base=m.mez(m.mat('MULTIPLY_ADD',g,-.75,.75),c,(.03,.016,.008)),rug=rug).relieve(g,.8,.03); return m.m
    M['pared']=tablas('pared',(.34,.185,.026),(.47,.285,.050),.145); M['teja']=simple('teja',(.30,.098,.032),.82,ruido=2.2,var=.42,bump=.3); M['guadua']=simple('guadua',(.52,.35,.13),.42,ruido=2.4,var=.35); M['viga']=simple('viga',(.21,.095,.036),.7,ruido=5,var=.4); M['lamina']=simple('lamina',(.115,.030,.017),.45,ruido=3,var=.3); M['negro']=simple('negro',(.018,.019,.021),.55,ruido=6,var=.4); M['tronco']=simple('tronco',(.020,.021,.023),.62,ruido=7,var=.5,bump=.4); M['toldo']=simple('toldo',(.030,.030,.034),.75); M['metalg']=simple('metalg',(.55,.56,.57),.32,1.,ruido=5,var=.2); M['carrete']=simple('carrete',(.44,.20,.060),.36,ruido=6,var=.4,capa=.4); M['silla']=simple('silla',(.035,.035,.04),.45); M['matera']=simple('matera',(.075,.045,.028),.9,ruido=12,var=.4,bump=.5)
    m=Mat('mural'); u=m.n('ShaderNodeUVMap'); a=m.img(T('mural.png'),u.outputs[0]); m.pon(base=a.outputs[0],rug=.5); M['mural']=m.m
    m=Mat('vidrio'); m.pon(base=(.9,.55,.22),rug=.12,emi=(1.,.50,.16),emif=2.4); M['vidrio']=m.m
    m=Mat('bombillo'); m.pon(base=(1,.7,.4),rug=.2,emi=(1.,.52,.19),emif=26.); m.m.cycles.emission_sampling='NONE'; M['bombillo']=m.m
    m=Mat('aviso'); u=m.n('ShaderNodeUVMap'); a=m.img(T('aviso.png'),u.outputs[0],cs='Non-Color'); m.pon(base=m.mez(a.outputs[0],(.012,.012,.014),(.85,.85,.83)),rug=.35,emi=(1.,.95,.86),emif=m.mat('MULTIPLY',a.outputs[0],3.2)); M['aviso']=m.m
    m=Mat('fuselaje'); u=m.n('ShaderNodeUVMap'); a=m.img(T('fuselaje.png'),u.outputs[0]); m.pon(base=a.outputs[0],rug=.26,capa=.6,caparug=.06); M['fuselaje']=m.m; m=Mat('chiva'); u=m.n('ShaderNodeUVMap'); a=m.img(T('chiva.png'),u.outputs[0]); m.pon(base=a.outputs[0],rug=.32,capa=.5,caparug=.1); M['chiva']=m.m; M['ch_rojo']=simple('ch_rojo',(.33,.010,.008),.3,capa=.5); M['ch_techo']=simple('ch_techo',(.40,.23,.022),.45,ruido=3,var=.2); M['llanta']=simple('llanta',(.02,.02,.02),.85); M['parabrisas']=simple('parabrisas',(.10,.12,.13),.06,capa=1.); m=Mat('faro'); m.pon(base=(1,.9,.7),emi=(1.,.78,.45),emif=14.); M['faro']=m.m; M['ala']=simple('ala',(.62,.63,.65),.30,.25,capa=.3); M['motor']=simple('motor',(.72,.72,.73),.22,.1,capa=.5); M['oscuro']=simple('oscuro',(.02,.02,.022),.4,.4); M['cola']=simple('cola',(.018,.019,.023),.28,capa=.7)
def aviso_y_cerca(c,luz):
    J=Junta(); x,y=-3.6,-2.6; z=float(alt(x,y)); J.add(*tubo([[x,y,z-.3],[x,y,z+6.7]],.065,12),0); J.add(*tubo([[x,y,z+6.35],[x+1.5,y,z+6.35]],.045,8),0); J.add(*tubo([[x,y,z+4.2],[x+1.5,y,z+4.2]],.045,8),0); cx,cz=x+1.5,z+5.28; Rr=1.36
    V,F=torno([(0,-.17),(Rr-.03,-.17),(Rr,-.14),(Rr,.14),(Rr-.03,.17),(0,.17)],72,'y'); J.add(V+[cx,y,cz],F,0)
    g=np.linspace(0,2*np.pi,73)[:-1]
    for sg in (-1,1): V=np.concatenate([[[cx,y+sg*.178,cz]],np.stack([cx+np.cos(g)*(Rr-.06),np.full(72,y+sg*.178),cz+np.sin(g)*(Rr-.06)],1)]); U=np.concatenate([[[.5,.5]],np.stack([.5-sg*np.cos(g)*.5,.5+np.sin(g)*.5],1)]); k=np.arange(72); J.add(V,np.stack([np.zeros(72,int),1+k,1+(k+1)%72][::1 if sg<0 else -1],1),1,U)
    o=J.obj('aviso',[M['negro'],M['aviso']],False,c); luz.append(((cx,y-1.1,cz+.1),(1,.93,.82),26,.35,'aviso'))
    J=Junta(); r=np.random.default_rng(2)
    for i in range(78): x=-1.9+i*.150; yy=-1.95+.05*math.sin(i*.35)+r.normal(0,.012); z=float(alt(x,yy)); h=r.uniform(.98,1.16); J.add(*tubo([[x,yy,z-.2],[x+r.normal(0,.01),yy,z+h*.5],[x+r.normal(0,.015),yy,z+h]],[.074,.071,.068],9),0)
    J.obj('cerca',[M['tronco']],True,c)
def casa(c,luz):
    z=1.2; J=Junta(); m=['pared','teja','viga','vidrio','negro','metalg','guadua','lamina','bombillo','mural','carrete','silla','matera','hojaf','toldo']; I={k:i for i,k in enumerate(m)}; x0,x1,y0,y1,hp=-.8,9.2,6.6,12.2,2.75
    # muros con vanos de puerta y ventanas al frente
    J.add(*caja(x0,x1,y0+.12,y1,z-.3,z+hp),I['pared']); ym=(y0+y1)/2; zc=z+hp; ht=1.75
    J.add([[x0,y0+.12,zc],[x0,y1,zc],[x0,ym,zc+ht-.15],[x1,y0+.12,zc],[x1,y1,zc],[x1,ym,zc+ht-.15]],[[0,2,1],[3,4,5]],I['pared'])
    pl=(ht)/(ym-y0); al=.75; tejas(x0-.45,x1+.45,y0-al,zc-al*pl+.10,ym,zc+ht+.05,J,I['teja']); tejas(x0-.45,x1+.45,y1+al,zc-al*pl+.10,ym,zc+ht+.05,J,I['teja'])
    V,F=tubo([[x0-.5,ym,zc+ht+.08],[x1+.5,ym,zc+ht+.08]],.13,10); J.add(V,F,I['teja'])
    for k in range(17): x=x0-.35+k*(x1-x0+.7)/16; J.add(*tubo([[x,y0-al+.04,zc-al*pl+.0],[x,y0+.4,zc+.30]],.045,6),I['viga'])
    def ventana(xa,xb,za,zb,y):
        J.add(*caja(xa,xb,y-.02,y+.10,za,zb),I['vidrio']); w=.055
        for a in (xa,(xa+xb)/2,xb): J.add(*caja(a-w/2,a+w/2,y-.07,y+.05,za,zb),I['viga'])
        for a in (za,(za+zb)/2,zb): J.add(*caja(xa-w,xb+w,y-.075,y+.05,a-w/2,a+w/2),I['viga'])
        J.add(*caja(xa-.12,xb+.12,y-.20,y+.02,za-.10,za-.04),I['viga'])
    ventana(.25,1.65,z+1.0,z+2.15,y0+.12); ventana(6.7,8.4,z+1.0,z+2.15,y0+.12); J.add(*caja(3.1,4.15,y0+.04,y0+.14,z,z+2.2),I['viga']); J.add(*caja(3.2,4.05,y0+.0,y0+.10,z+.05,z+2.1),I['vidrio']); [J.add(*caja(3.2,4.05,y0-.03,y0+.08,z+q,z+q+.10),I['viga']) for q in (.05,1.05,2.0)]
    # chimenea de lámina
    P=[[x0+.05,8.2,z+1.9],[x0-.55,8.2,z+2.05],[x0-.72,8.2,z+2.5],[x0-.72,8.2,z+5.3]]; J.add(*tubo(P,.17,16),I['metalg']); V,F=torno([(.30,5.30),(.02,5.62)],16); J.add(V+[x0-.72,8.2,z],F,I['metalg']); [J.add(*tubo([[x0-.72,8.2,z+q],[x0-.72,8.2,z+q+.05]],.185,16),I['metalg']) for q in (2.9,3.8,4.7)]
    # terraza de guadua: cubierta de lámina ondulada, postes, guirnaldas, mesas de carrete
    tx0,tx1,ty0,ty1=-.9,9.3,-1.2,6.2; za,zb=z+2.72,z+3.35; n=190; xs=np.linspace(tx0-.35,tx1+.35,n); w=.028*np.sin(xs*2*np.pi/.19); V=np.concatenate([np.stack([xs,np.full(n,ty0-.45),za+w-.05],1),np.stack([xs,np.full(n,ty1),zb+w],1)]); i=np.arange(n-1); F=np.stack([i,i+1,n+i+1,n+i],1); J.add(V,F,I['lamina']); J.add(V-[0,0,.015],F[:,::-1],I['lamina'])
    for x in np.linspace(tx0,tx1,5):
        J.add(*tubo([[x,ty0,z-.2],[x,ty0,za-.02]],.085,12),I['guadua']); [J.add(*tubo([[x,ty0,z+q],[x,ty0,z+q+.035]],.094,12),I['guadua']) for q in (.45,.95,1.5,2.1)]; J.add(*tubo([[x,ty0-.4,za-.10],[x,ty1,zb-.10]],.06,10),I['guadua'])
    J.add(*tubo([[tx0-.3,ty0,za-.06],[tx1+.3,ty0,za-.06]],.075,10),I['guadua']); J.add(*tubo([[tx0-.3,2.6,(za+zb)/2-.08],[tx1+.3,2.6,(za+zb)/2-.08]],.06,10),I['guadua'])
    xp=np.linspace(tx0,tx1,5)
    for a,b in zip(xp[:-1],xp[1:]): bombillos((a,ty0-.12,za-.16),(b,ty0-.12,za-.16),5,.17,J,I['negro'],I['bombillo'])
    for yy,zz in ((1.2,3.0),(3.8,3.2)):
        for a,b in zip(xp[:-1],xp[1:]): bombillos((a,yy,z+zz-.18),(b,yy,z+zz-.18),4,.14,J,I['negro'],I['bombillo'])
    for x,y in ((1.4,.9),(4.2,1.3),(7.3,.8),(2.6,4.0),(6.2,4.1)): luz.append(((x,y,z+2.25),(1,.56,.24),17,.10,'bombillos'))
    for k,(x,y) in enumerate(((1.3,.9),(4.3,1.2),(7.5,.9),(2.7,4.2),(6.1,4.2))):
        mesa_carrete(J,x,y,z,I['carrete'],I['negro']); [silla(J,x+1.02*math.cos(a),y+1.02*math.sin(a),z,a-math.pi/2,I['silla'],I['negro']) for a in (np.array([.4,2.2,3.9,5.3])+k*.7)[:3+k%2]]
        for q in range(2): V,F=torno([(.0,0),(.045,0),(.05,.13),(.043,.13),(.04,.01)],12); J.add(V+[x+.2*math.cos(k+q*2.5),y+.2*math.sin(k+q*2.5),z+.737],F,I['vidrio'] if q==0 else I['metalg'])
    # mural al frente, extremo derecho
    a,b=7.0,9.15; V=np.array([[a,ty0+.02,z+.35],[b,ty0+.02,z+.35],[b,ty0+.02,z+2.5],[a,ty0+.02,z+2.5]]); J.add(V,[[0,1,2,3]],I['mural'],[[0,0],[1,0],[1,1],[0,1]]); J.add(*caja(a-.06,b+.06,ty0+.03,ty0+.09,z+.29,z+2.56),I['viga'])
    for k,x in enumerate((.35,2.9,5.5)): colgante(J,x+.6,ty0-.30,za-.12,I['matera'],I['hojaf'],20+k,.40)
    # carpa negra con guirnaldas
    cx0,cx1,cy0,cy1=-12.2,-4.4,1.6,9.0; zt=z+2.55; mx,my=(cx0+cx1)/2,(cy0+cy1)/2; g=np.linspace(0,1,13); N=13; V=[];
    for v in g:
        for u in g: d=max(abs(2*u-1),abs(2*v-1)); V.append([cx0+(cx1-cx0)*u,cy0+(cy1-cy0)*v,zt+1.75*(1-d)**1.35-.05*math.sin(u*np.pi*4)**2*d])
    V=np.array(V); q=np.arange(N*N).reshape(N,N); F=np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],-1).reshape(-1,4); J.add(V,F,I['toldo']); J.add(V-[0,0,.03],F[:,::-1],I['toldo'])
    es=[(cx0,cy0),(cx1,cy0),(cx1,cy1),(cx0,cy1)]
    for k in range(4):
        a,b=es[k],es[(k+1)%4]; J.add(*tubo([[*a,float(alt(*a))-.2],[*a,zt+.02]],.055,10),I['negro']); J.add(*tubo([[*a,zt-.02],[*b,zt-.02]],.045,8),I['negro']); n=26; s=np.linspace(0,1,n); P=np.stack([a[0]+(b[0]-a[0])*s,a[1]+(b[1]-a[1])*s,np.full(n,zt)],1); Q=P.copy(); Q[:,2]-=.30+.05*np.abs(np.sin(s*np.pi*8)); i=np.arange(n-1); J.add(np.concatenate([P,Q]),np.stack([i,i+1,n+i+1,n+i],1),I['toldo'])
        p,q_=((a[0]+b[0])/2,(a[1]+b[1])/2),zt-.34; bombillos((*a,zt-.36),(*p,zt-.36),7,.09,J,I['negro'],I['bombillo']); bombillos((*p,zt-.36),(*b,zt-.36),7,.09,J,I['negro'],I['bombillo'])
    for a in es: bombillos((*a,zt-.05),(mx,my,zt+1.35),8,-.02,J,I['negro'],I['bombillo'])
    for dx,dy in ((-2,-1.8),(2,-1.8),(-2,1.8),(2,1.8)): luz.append(((mx+dx,my+dy,zt-.05),(1,.60,.28),24,.12,'bombillos'))
    for k,(x,y) in enumerate(((-10.4,3.3),(-6.4,3.2),(-8.3,5.6),(-10.4,7.4),(-6.2,7.3))):
        zz=float(alt(x,y)); mesa_carrete(J,x,y,zz,I['carrete'],I['negro'],.70); [silla(J,x+1.15*math.cos(a),y+1.15*math.sin(a),zz,a-math.pi/2,I['silla'],I['negro']) for a in np.array([.2,1.9,3.4,4.9])+k*.5]
    # guirnaldas de la casa a la carpa
    bombillos((x0,6.0,z+3.0),(cx1,cy1-.6,zt+.0),9,.35,J,I['negro'],I['bombillo']); bombillos((tx0,ty0,za-.1),(cx1,cy0,zt-.1),8,.35,J,I['negro'],I['bombillo'])
    J.obj('local',[M[k] for k in m],False,c); luz.append(((5,6.0,z+1.5),(1,.55,.22),14,.2,'bombillos'))
def isla(c):
    nr,na=300,900; r=R*np.sqrt(np.linspace(0,1,nr)); g=np.linspace(0,2*np.pi,na,endpoint=False); X=np.outer(r,np.cos(g)); Y=np.outer(r,np.sin(g)); Z=alt(X.ravel(),Y.ravel()).reshape(X.shape); bo=ss(R-1.3,R,np.hypot(X,Y)); Z=Z-bo**2*.35; V=np.stack([X,Y,Z],-1).reshape(-1,3); U=np.stack([(X+40)/80,(Y+40)/80],-1).reshape(-1,2); i=np.arange(na); j=(i+1)%na
    F=np.concatenate([np.stack([k*na+i,(k+1)*na+i,(k+1)*na+j,k*na+j],1) for k in range(nr-1)]); malla('isla',V,F,[M['suelo']],uv=U,c=c)
    # corte de tierra
    n=70; zt=Z[-1]; s=np.linspace(0,1,n); rr=np.random.default_rng(8); q=cv_ruido(n,na,rr); P=[]
    for k in range(n): zz=zt+(-5.2-zt)*s[k]; rad=R+.02-.30*math.sin(s[k]*np.pi)+q[k]*.34*min(1,s[k]*7)*min(1,(1-s[k])*9+.25); P.append(np.stack([rad*np.cos(g),rad*np.sin(g),zz],1))
    V=np.concatenate(P); F=np.concatenate([np.stack([k*na+i,(k+1)*na+i,(k+1)*na+j,k*na+j],1) for k in range(n-1)]); malla('corte',V,F,[M['corte']],c=c)
    V,F=torno([(0,-5.05),(36.2,-5.05),(36.75,-5.25),(36.95,-5.6),(36.95,-8.6),(37.35,-8.75),(37.5,-9.0),(37.35,-9.25),(0,-9.25)],256); malla('base',V,F,[M['nogal']],c=c)
    b=np.linspace(-.44,.44,41); ra=37.03; V=np.concatenate([np.stack([ra*np.sin(b),-ra*np.cos(b),np.full(41,z)],1) for z in (-8.45,-5.80)]); U=np.concatenate([np.stack([np.linspace(0,1,41),np.full(41,v)],1) for v in (0,1)]); i=np.arange(40); malla('placa',V,np.stack([i,i+1,41+i+1,41+i],1),[M['bronce']],uv=U,c=c)
    V,F=torno([(0,-9.25),(216,-9.25),(219,-9.6),(220,-10.8),(220,-22),(0,-22)],300); V=np.asarray(V); E=3000/142; U=np.stack([(1525+V[:,0]*E)/3000,1-(1695-V[:,1]*E)/4000],1); malla('mesa',V,F,[M['mesa']],uv=U,c=c)
def cv_ruido(n,na,rr):
    import cv2
    o=np.zeros((n,na),np.float32)
    for sx,sy,a in ((40,14,.9),(12,5,.6),(4,2.2,.4)): k=rr.standard_normal((n,na*2)).astype(np.float32); k=cv2.GaussianBlur(k,(0,0),sigmaX=sx,sigmaY=sy)[:,na//2:na//2+na]; w=np.minimum(1,np.minimum(np.arange(na),np.arange(na)[::-1])/40); o+=a*k/k.std()*w
    return o
def bosque(c,oc):
    pin=col('pinos',True); [pino(f'pino{i}',h,[M['corteza'],M['aguja']],pin,30+i,a) for i,(h,a) in enumerate(((10,.275),(11.5,.25),(8.5,.30),(9.5,.26),(7,.32)))]; fr=col('frondosos',True); [frondoso(f'fron{i}',6.2,[M['corteza'],M['hoja']],fr,50+i) for i in range(3)]
    r=np.random.default_rng(12); P=[];E=[]; n=0
    def libre(x,y,m=3.3): return np.hypot(x,y)<R-1.1 and en(ter['dist'],x,y)>m and en(ter['campo'],x,y)<.05 and not(-14.2<x<11.2 and -7.5<y<14.6)
    while n<9000:
        n+=1; a=r.uniform(0,6.283); q=R*math.sqrt(r.random()); x,y=q*math.cos(a),q*math.sin(a)
        if not libre(x,y): continue
        p=float(ss(8,17,y))*1.0+.10*float(ss(-10,0,y))+.30*float(ss(17,27,abs(x))*ss(-14,0,y)); p=max(p,.55*(math.hypot(x+27,y+14)<7),.22*(math.hypot(x+3,y+27)<5)) 
        if r.random()>p: continue
        d=1.55 if y>10 else 2.0
        if P and np.min(np.hypot(*(np.array(P)[:,:2]-[x,y]).T))<d*r.uniform(.8,1.35): continue
        P.append((x,y,float(alt(x,y))-.08)); E.append(r.uniform(.52,1.05)*(1. if y>8 else .78))
    P=np.array(P); E=np.array(E); f=(r.random(len(P))<.10)&(P[:,1]<22); instancias('bosque',P[~f],pin,E[~f],inc=.03,c=c); instancias('frondas',P[f],fr,E[f]*1.05,inc=.05,c=c); print('árboles',len(P))
    return P
def prado(c,cam_cerca):
    pa=col('pastos',True); [mata_pasto(f'mata{i}',[M['pasto']],pa,70+i,n=22+i*3,h=.17+.035*i) for i in range(6)]; r=np.random.default_rng(6); n=330000; a=r.uniform(0,6.283,n); q=R*np.sqrt(r.random(n)); x,y=q*np.cos(a),q*np.sin(a); d=en(ter['dist'],x,y); k=(q<R-.12)&(d>2.62)&(en(ter['grava'],x,y)<.35); den=np.clip(.55+.45*np.sin(x*.7)*np.sin(y*.6+1),.25,1); den=np.where(en(ter['campo'],x,y)>.3,.10,den); den=np.where((x>-12)&(x<-4.6)&(y>1.8)&(y<8.8),den*.55,den); k&=r.random(n)<den; x,y=x[k],y[k]
    instancias('prado',np.stack([x,y,alt(x,y)-.01],1),pa,r.uniform(.65,1.35,len(x)),inc=.12,tono=np.clip(.45+.3*np.sin(x*.35+1)*np.cos(y*.3)+r.normal(0,.18,len(x)),0,1),c=c); print('matas de pasto',len(x))
def flores(c):
    fc=col('flores',True); K=[]
    for i,n in enumerate(('azul','rosa','lila','blanca','roja')):
        for v in range(2): hortensia(f'f{i}{v}',[M['hojaf'],M['f_'+n]],fc,90+i*3+v,cab=5+v,h=.50 if n!='roja' else .42); 
    for v in range(2): girasol(f'g{v}',[M['hojaf'],M['girasol'],M['centro']],fc,120+v)
    r=np.random.default_rng(9); P=[];I=[];E=[]; orden=[0,5,1,3,2,5,4,0,3,1,2,5]
    for (cx,cy,ang,pas) in ((17,-19.5,.32,1.02),(-16,-23,-.38,1.02),(27.5,14,1.25,1.05)):
        ca,sa=math.cos(ang),math.sin(ang)
        for k,v in enumerate(np.arange(-14,14,pas)):
            for u in np.arange(-15,15,.56):
                uu=u+r.normal(0,.05); vv=v+r.normal(0,.05)+.35*math.sin(u*.25); x=cx+uu*ca-vv*sa; y=cy+uu*sa+vv*ca
                if en(ter['campo'],x,y)<.6 or math.hypot(x,y)>R-1.3 or r.random()<.10: continue
                q=orden[(k//1)%len(orden)]; P.append((x,y,float(alt(x,y))-.03)); I.append(q*2+r.integers(0,2)); E.append(r.uniform(.78,1.28)*(1.12 if q==5 else 1.))
    # matas sueltas junto a la cerca, la carpa y la vía
    for x,y,s in [(-1.9+i*.62,-2.45+r.normal(0,.08),.8) for i in range(19)]+[(r.uniform(-14,-4),r.uniform(-4.6,-.2),.75) for _ in range(26)]+[(r.uniform(-20,14),r.uniform(-14.2,-12.0),.8) for _ in range(34)]:
        if en(ter['dist'],x,y)<2.95: continue
        P.append((x,y,float(alt(x,y))-.03)); I.append(int(r.choice([0,1,2,3,4,5,6,7]))); E.append(s*r.uniform(.8,1.2))
    instancias('jardin',np.array(P),fc,np.array(E),inc=.08,idx=np.array(I),rotz=np.where(np.array(I)>=10,0.,r.uniform(0,6.28,len(I))),c=c); print('flores',len(P))
def fondo(c):
    """arriba, el cielo del atardecer; abajo, la terraza en penumbra con sus bombillos"""
    import cv2
    W,H=1100,1700; z=np.linspace(980,-380,H); K=[(-380,(.004,.002,.002)),(-120,(.016,.007,.005)),(-30,(.05,.018,.010)),(8,(.42,.13,.045)),(30,(1.30,.48,.13)),(75,(1.02,.36,.17)),(140,(.55,.20,.22)),(230,(.215,.115,.235)),(350,(.080,.075,.205)),(520,(.030,.042,.135)),(980,(.008,.012,.05))]; zz=[k[0] for k in K]; G=np.stack([np.interp(z,zz,[k[1][i] for k in K]) for i in range(3)],1)[:,None].repeat(W,1).astype(np.float32); G=cv2.GaussianBlur(G,(0,0),14)
    r=np.random.default_rng(21); n=np.zeros((H,W),np.float32)
    for sx,sy,a in ((150,20,1.),(60,9,.6),(24,4,.35)): q=cv2.GaussianBlur(r.standard_normal((H,W)).astype(np.float32),(0,0),sigmaX=sx,sigmaY=sy); n+=a*q/q.std()
    n=ss(.35,1.9,n/1.2)*ss(20,90,z)[:,None]*(1-ss(330,620,z))[:,None]; lu=np.stack([np.interp(z,[0,120,300,600],v) for v in ((1.5,1.05,.42,.10),(.52,.33,.17,.06),(.20,.20,.22,.12))],1)[:,None]; G=G*(1-n[...,None]*.62)+lu*n[...,None]*.62; x=np.linspace(-1,1,W); G*=(1.12-.30*ss(-.5,1,x))[None,:,None]
    cv2.imwrite(T('cielo.hdr'),G[:,:,::-1].astype(np.float32)); m=Mat('salon'); u=m.n('ShaderNodeUVMap'); i=m.img(T('cielo.hdr'),u.outputs[0],cs='Linear Rec.709'); e=m.n('ShaderNodeEmission'); e.name='cielo'; m.l(i.outputs[0],e.inputs[0]).l(e.outputs[0],m.out.inputs[0]); m.m.cycles.emission_sampling='NONE'; y=600; w=1000; o=malla('salon',[[-w,y,-380],[w,y,-380],[w,y,980],[-w,y,980]],[[0,1,2,3]],[m.m],uv=[[0,0],[1,0],[1,1],[0,1]],c=c); o.visible_shadow=False
    m=Mat('luzlejos'); m.pon(base=(0,0,0),emi=(1.,.47,.15),emif=16.); m.m.cycles.emission_sampling='NONE'; mv=Mat('luzvioleta'); mv.pon(base=(0,0,0),emi=(.45,.14,1.),emif=8.); mv.m.cycles.emission_sampling='NONE'; J=Junta(); r=np.random.default_rng(3); V0,F0=esfera(2.6,10,6)
    for k in range(150): z_=r.uniform(-190,-30); J.add(V0*r.uniform(.6,1.3)+[r.uniform(-230,230),r.uniform(300,520),z_],F0,0 if r.random()<.86 else 1)
    o=J.obj('lucesfondo',[m.m,mv.m],True,c); o.visible_shadow=False
def gente(c):
    N=['piel','piel2','camisa_bl','pant_osc','pelo','cuero','cam1','cam2','cam3','cam4','jean','perro','perro2']; I={k:i for i,k in enumerate(N)}; J=Junta(); r=np.random.default_rng(31); C=[2,6,7,8,9]
    def pone(x,y,a,s,zz=None,b=.6): persona(J,x,y,float(alt(x,y)) if zz is None else zz,a,dict(piel=int(r.integers(0,2)),camisa=int(r.choice(C)),pantalon=I['jean'] if r.random()<.6 else I['pant_osc'],pelo=I['pelo'] if r.random()<.7 else I['cuero'],zapato=I['cuero']),s,r,b,r.random()<.5)
    for k,(x,y) in enumerate(((1.3,.9),(4.3,1.2),(7.5,.9),(2.7,4.2))):
        A=(np.array([.4,2.2,3.9,5.3])+k*.7)[:3+k%2]
        for a in A[:2+(k==1)]: pone(x+1.0*math.cos(a),y+1.0*math.sin(a),a-math.pi/2,True,1.2,.85)
    for k,(x,y) in enumerate(((-10.4,3.3),(-6.4,3.2),(-8.3,5.6))):
        zz=float(alt(x,y))
        for a in (np.array([.2,1.9,3.4,4.9])+k*.5)[:2+k%3]: pone(x+1.13*math.cos(a),y+1.13*math.sin(a),a-math.pi/2,True,zz,.85)
    pone(5.9,2.7,.4,False,1.2,.9); pone(-3.05,-.6,2.5,False); pone(-2.35,-.35,-2.3,False); perro(J,-3.35,-1.15,float(alt(-3.35,-1.15)),1.1,I['perro'],I['pelo']); perro(J,-7.6,1.1,float(alt(-7.6,1.1)),-.5,I['perro2'],I['pelo'])
    J.obj('gente',[M[k] for k in N],True,c); silletero(c,M,-6.1,-5.45,float(alt(-6.1,-5.45))+.02,math.radians(70))
def niebla():
    """neblina por altura metida en cada material: así respeta el desenfoque y no agrega ruido"""
    g=bpy.data.node_groups.new('niebla','ShaderNodeTree'); g.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader'); g.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader'); q=Mat.__new__(Mat); q.t=g; N=q.n; i=N('NodeGroupInput'); o=N('NodeGroupOutput'); geo=N('ShaderNodeNewGeometry'); cd=N('ShaderNodeCameraData'); lp=N('ShaderNodeLightPath'); m=q.mat; D=cd.outputs['View Distance']; sp=N('ShaderNodeSeparateXYZ'); q.l(geo.outputs['Position'],sp.inputs[0]); si=N('ShaderNodeSeparateXYZ'); q.l(geo.outputs['Incoming'],si.inputs[0]); A=4.2
    b=m('DIVIDE',sp.outputs[2],A); a=m('DIVIDE',m('MULTIPLY_ADD',si.outputs[2],D,sp.outputs[2]),A); d=m('SUBTRACT',b,a); d=m('ADD',d,m('MULTIPLY',m('LESS_THAN',m('ABSOLUTE',d),.004),.01)); I_=m('DIVIDE',m('SUBTRACT',m('EXPONENT',m('MULTIPLY',a,-1.)),m('EXPONENT',m('MULTIPLY',b,-1.))),d)
    mp=N('ShaderNodeMapping'); q.l(geo.outputs['Position'],mp.inputs[0]); mp.inputs['Scale'].default_value=(.075,.075,.16); mp.name='viento'; n=q.ruido(1.,1.5,.5,mp.outputs[0]); n=m('MULTIPLY',m('MAXIMUM',m('SUBTRACT',n,.33),0.),3.6); den=N('ShaderNodeValue'); den.name='densidad'; den.outputs[0].default_value=.030; t=m('MULTIPLY',m('MULTIPLY',m('MAXIMUM',m('SUBTRACT',D,11.),0.),den.outputs[0]),m('MULTIPLY',I_,n)); f=m('MULTIPLY',m('SUBTRACT',1.,m('EXPONENT',m('MULTIPLY',t,-1.))),lp.outputs['Is Camera Ray'])
    dt=N('ShaderNodeVectorMath',operation='DOT_PRODUCT'); q.l(geo.outputs['Incoming'],dt.inputs[0]); dt.inputs[1].default_value=(.80,-.55,-.20); w=m('POWER',m('MAXIMUM',m('MULTIPLY_ADD',dt.outputs['Value'],.5,.5),0.),2.2); c=q.mez(w,(.20,.20,.34),(1.,.50,.22)); e=N('ShaderNodeEmission'); e.name='brillo'; q.l(c,e.inputs[0]); e.inputs[1].default_value=.75; x=N('ShaderNodeMixShader'); q.l(f,x.inputs[0]).l(i.outputs[0],x.inputs[1]).l(e.outputs[0],x.inputs[2]).l(x.outputs[0],o.inputs[0])
    for mt in bpy.data.materials:
        if mt.name in ('mesa','nogal','bronce','corte','salon','luzlejos','luzvioleta','aviso','bombillo') or not mt.node_tree: continue
        s=next((z for z in mt.node_tree.nodes if z.type=='OUTPUT_MATERIAL'),None)
        if not s or not s.inputs[0].links: continue
        k=s.inputs[0].links[0].from_socket; z=mt.node_tree.nodes.new('ShaderNodeGroup'); z.node_tree=g; mt.node_tree.links.new(k,z.inputs[0]); mt.node_tree.links.new(z.outputs[0],s.inputs[0])
def luces(luz,c):
    o=bpy.data.lights.new('sol','SPOT'); o.energy=1; o.spot_size=math.radians(35); o.spot_blend=.9; o.shadow_soft_size=6.5; s=bpy.data.objects.new('sol',o); c.objects.link(s); L=dict(sol=[s],bombillos=[],aviso=[],relleno=[])
    for p,co,e,r,g in luz: l=bpy.data.lights.new(g,'POINT'); l.color=co; l.energy=e; l['e']=e; l.shadow_soft_size=r; q=bpy.data.objects.new(g,l); q.location=p; c.objects.link(q); L[g].append(q)
    for p,t,e,co,sz in (((-60,-140,100),(0,0,0),42000,(1.,.76,.50),60),((120,70,120),(0,0,0),15000,(.50,.60,1.),70)): l=bpy.data.lights.new('relleno','AREA'); l.energy=e; l['e']=e; l.color=co; l.size=sz; q=bpy.data.objects.new('relleno',l); q.location=p; mira(q,t); c.objects.link(q); L['relleno'].append(q)
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; n=w.node_tree.nodes; b=n['Background']; b2=n.new('ShaderNodeBackground'); b2.name='Visto'; b2.inputs[0].default_value=(.010,.005,.004,1); lp=n.new('ShaderNodeLightPath'); mx=n.new('ShaderNodeMixShader'); k=w.node_tree.links; k.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); k.new(b.outputs[0],mx.inputs[1]); k.new(b2.outputs[0],mx.inputs[2]); k.new(mx.outputs[0],n['World Output'].inputs[0]); return L,b
def mira(o,p):
    from mathutils import Vector; d=Vector(p)-o.location; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('-Z','Y')
