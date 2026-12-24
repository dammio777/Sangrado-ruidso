"""6 · Rompa el vidrio: dos golpes que solo rajan y un tercero que lo vuelve añicos en cámara lenta."""
from base import *
DUR=14.5; N=12; MUEVE=[]; AJ=dict(um=.05,trans=1,transp=40)
T1,T2,T3=1.55,3.85,7.1
BW,F,D=6.7,.62,2.7; ZA,ZB_=3.05,-2.55           # hueco del vidrio: arriba y abajo
XI=BW/2-F; I=V((.35,0,.35))                        # punto del golpe
rng=np.random.default_rng(11)
def corta(pol,a,b):
    """deja el pedazo del polígono más cerca de a que de b"""
    m=(a+b)/2; d=b-a; r=[]; n=len(pol)
    for i in range(n):
        p,q=pol[i],pol[(i+1)%n]; u=(p-m)@d; v=(q-m)@d
        if u<=0: r.append(p)
        if u*v<0: r.append(p+(q-p)*u/(u-v))
    return r
def celdas():
    S=[]
    for r,k in ((.16,5),(.42,8),(.82,11),(1.35,14),(2.05,17),(2.9,19),(3.9,20)):
        g=rng.uniform(0,6.28)
        for i in range(k): a=g+2*pi*i/k+rng.normal(0,.16/(1+r*.2)); q=r*rng.uniform(.84,1.18); x,z=I.x+q*cos(a),I.z+q*sin(a); S.append((x,z))
    S=np.array([s for s in S if -XI+.05<s[0]<XI-.05 and ZB_+.05<s[1]<ZA-.05]); C=[]
    for i,s in enumerate(S):
        pol=[np.array(p,float) for p in ((-XI,ZB_),(XI,ZB_),(XI,ZA),(-XI,ZA))]
        for j in np.argsort(np.hypot(*(S-s).T))[1:28]:
            pol=corta(pol,s,S[j])
            if len(pol)<3: break
        if len(pol)>2: C.append((s,np.array(pol)))
    return C
def vidrio_mat():
    m=bpy.data.materials.new('vid'); m.use_nodes=True; w=Nodo(m); w.t.nodes.remove(w.p); a=w.n('ShaderNodeBsdfTransparent'); a.inputs[0].default_value=(.93,.985,.965,1); b=w.n('ShaderNodeBsdfGlossy'); b.inputs['Roughness'].default_value=.02; f=w.n('ShaderNodeFresnel'); g=w.n('ShaderNodeNewGeometry'); mr=w.n('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=1.45; mr.inputs['To Max'].default_value=1/1.45; w.l(g.outputs['Backfacing'],mr.inputs['Value']); w.l(mr.outputs[0],f.inputs[0]); x=w.n('ShaderNodeMixShader'); w.l(f.outputs[0],x.inputs[0]); w.l(a.outputs[0],x.inputs[1]); w.l(b.outputs[0],x.inputs[2]); w.l(x.outputs[0],w.o.inputs[0]); return m
def arma():
    global SH,VID,G1,G2,MZ,PV,EJ,CO,SO,CAM,VEL,C
    ro=mat((.60,.010,.012),.26,Coat_Weight=.6,Coat_Roughness=.06); ad=mat((.95,.86,.70),.75); bl=mat((.95,.93,.88),.45); me=metal((.80,.80,.82),.22,.2); ma=mat((.50,.25,.09),.42,ruido=9,var=.25); pa=mat((.115,.125,.14),.72,ruido=2.5,var=.18,bump=.35)
    plano(60,60,pa,(0,D+.12,0),(pi/2,0,0))
    top,bot=5.15,-4.35; zt,zb=(ZA+top)/2,(ZB_+bot)/2
    for x in (-1,1): caja((x*(BW/2-F/2),0,(top+bot)/2),(F,.55,top-bot),ro,.10)
    caja((0,.004,zt),(BW-.02,.55,top-ZA),ro,.10); caja((0,.004,zb),(BW-.02,.55,ZB_-bot),ro,.10)
    for x in (-1,1): caja((x*(BW/2-F+.03),D/2,(ZA+ZB_)/2),(.1,D,ZA-ZB_+.2),ad,0)
    for z in (ZA+.03,ZB_-.03): caja((0,D/2,z),(BW-F,D,.1),ad,0)
    caja((0,D,(ZA+ZB_)/2),(BW-F,.1,ZA-ZB_+.3),ad,0); c=caja((0,D/2+.25,(top+bot)/2),(BW-.12,D-.1,top-bot-.12),ro,.1); c.visible_camera=False
    texto('EN CASO DE HAMBRE',.62,bl,(0,-.285,zt+.02),(pi/2,0,0),'ExtraBold',.02,.006); texto('ROMPA EL VIDRIO',.62,bl,(0,-.285,zb+.02),(pi/2,0,0),'ExtraBold',.02,.006)
    for x in (-1,1):
        for z in (top-.32,bot+.32): c=cil((x*(BW/2-.32),-.33,z),(x*(BW/2-.32),-.24,z),.13,me,6)
    CO=foto(AS+'airbus.webp',4.45,(0,1.0,ZB_+.03),1.0)      # la Airbus; SO=fantasma(caja((0,1.35,ZB_+1.3),(3.9,1.1,2.5),mat((.4,.3,.2)),.4))
    luz((0,.6,ZA-.08),3.4,95,(0,1.2,-3),(1,.80,.55),.6)
    # vidrio entero, grietas y pedazos
    vm=vidrio_mat(); bo=mat((.70,.95,.88),.15,emi=(.72,1.,.92),ef=.55); gr=emision((.86,1.,.96),1.5)
    VID=caja((0,0,(ZA+ZB_)/2),(2*XI,.03,ZA-ZB_),vm,0); VID.visible_shadow=False; C=celdas(); SH=[]; VEL=[]; ed={}
    for s,p in C:
        k=len(p); c=p.mean(0); e=.022; Vv=[(*(q-c),0) for q in p]; Vv=[(x,-e,z) for x,z,_ in Vv]+[(x,e,z) for x,z,_ in Vv]; Fc=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)]; mm=bpy.data.meshes.new('sh'); mm.from_pydata(Vv,[],Fc); mm.materials.append(vm); mm.materials.append(bo)
        for i,f in enumerate(mm.polygons): f.material_index=0 if i<2 else 1
        o=obj(mm,None,(c[0],0,c[1])); o.visible_shadow=False; SH.append(o); d=np.array([c[0]-I.x,c[1]-I.z]); r=np.hypot(*d)+.12; u=d/r; f=1/(.55+r*.55); VEL.append((c,V((u[0]*(1.2+2.6*f)*rng.uniform(.7,1.3),-(1.2+7.*f)*rng.uniform(.45,1.25),u[1]*(1.0+2.2*f)*rng.uniform(.7,1.3)+1.1)),V(rng.normal(0,1,3)).normalized(),rng.uniform(2,9)*(.6+f),.05*r))
        for i in range(k):
            a,b=np.round(p[i],3),np.round(p[(i+1)%k],3)
            if abs(abs(a[0])-XI)<.01 and abs(abs(b[0])-XI)<.01 or (abs(a[1]-ZA)<.01 and abs(b[1]-ZA)<.01) or (abs(a[1]-ZB_)<.01 and abs(b[1]-ZB_)<.01): continue
            ed[tuple(sorted((tuple(a),tuple(b))))]=1
    def rayas(R0,R1):
        c=bpy.data.curves.new('g','CURVE'); c.dimensions='3D'; c.bevel_depth=.0125; c.bevel_resolution=1
        for a,b in ed:
            a,b=np.array(a),np.array(b); ra,rb=(np.hypot(q[0]-I.x,q[1]-I.z) for q in (a,b)); rad=abs(((b-a)/np.hypot(*(b-a)))@((a+b)/2-np.array([I.x,I.z]))/max(.05,np.hypot(*((a+b)/2-np.array([I.x,I.z])))))
            if min(ra,rb)>R1 or (max(ra,rb)>R1*.75 and rad<.75): continue
            m=(a+b)/2+rng.normal(0,.02,2); s=c.splines.new('POLY'); s.points.add(2)
            for q,(x,z) in zip(s.points,(a,m,b)): q.co=(x,-.03,z,1); q.radius=max(.35,1.25-np.hypot(x-I.x,z-I.z)*.28)
        o=obj(c,gr); o.visible_shadow=False; return o
    G1=rayas(0,.95); G2=rayas(0,2.5)
    # martillo: se arma en la pose del golpe y gira alrededor de la mano
    hd=V((.46,-.60,-.66)).normalized(); L=4.4; cc=I+V((0,-.62,0)); PV=cc+hd*L; EJ=hd.cross(V((0,1,0))).normalized(); MZ=vacio(PV); MZ.rotation_mode='QUATERNION'; q=lambda p:V(p)-PV
    P=[cil(q(cc+V((0,-.62,0))),q(cc+V((0,.60,0))),.34,me,48,bis=.06),cil(q(cc+V((0,.42,0))),q(cc+V((0,.61,0))),.40,me,48,bis=.05),cil(q(cc+V((0,-.62,0))),q(cc+V((0,-.44,0))),.40,me,48,bis=.05),cil(q(cc-hd*.42),q(cc+hd*(L-.0)),.155,ma,32,bis=.05),cil(q(cc+hd*(L-1.7)),q(cc+hd*(L+.1)),.19,mat((.05,.05,.055),.65),32,bis=.05)]
    for o in P: hijo(o,MZ)
    luz((-6.5,-9,8),4,1150,(0,0,.5),(1,.93,.86)); luz((7,-7,1),2.6,330,(0,0,0),(.62,.78,1)); luz((-3,-3,-8),3,120,(0,0,0),(1,.6,.4)); mundo((.40,.46,.56),.5)
    # las lámparas no se reflejan en el vidrio (si no, salen puntos blancos)
    cx=bpy.data.collections.new('sin_vidrio')
    for o in [VID]+SH: cx.objects.link(o)
    for k in cx.collection_objects: k.light_linking.link_state='EXCLUDE'
    for o in sc.objects:
        if o.type=='LIGHT': o.light_linking.receiver_collection=cx
    CAM=camara((0,-17.4,.9),(0,0,.42),49,4.5,(0,-.3,.4)); MUEVE.extend(SH+[MZ,CO,CAM])
K=[(0,-38,.0),(.55,-62,.0),(1.15,-72,0),(T1,0,0),(T1+.10,-9,0),(T1+.75,-40,0),(2.9,-66,0),(3.45,-76,0),(T2,0,0),(T2+.10,-8,0),(T2+.8,-34,0),(5.3,-52,0),(6.5,-92,0),(6.78,-95,0),(T3,0,0),(T3+.10,7,0),(T3+1.6,12,0),(T3+2.6,-30,1),(20,-60,1)]
def tau(t):
    """tiempo de los pedazos: arranca duro, frena en cámara lenta y se suelta"""
    d=max(0,t-T3); return .05*min(1,d/.05)+(.13*max(0,min(d,2.6)-.05))+max(0,d-2.6)*.13+ .5*max(0,d-2.2)**2*.62
def cuadro(t):
    for a,b in zip(K,K[1:]):
        if a[0]<=max(0,t)<=b[0]: # el desenfoque pide un cuadro antes del cero
            u=(max(0,t)-a[0])/(b[0]-a[0]); u=u**2.6 if b[1]==0 and a[1]<-50 else s5(0,1,u); g=mix(a[1],b[1],u); s=mix(a[2],b[2],u); break
    if 5.3<t<6.78: g+=.7*sin(t*31)*ss(5.6,6.6,t)
    MZ.rotation_quaternion=M.Rotation(R(g),4,EJ).to_quaternion(); en=1-eo(0,.55,t); MZ.location=PV+V((3.2,-2.5,-3.))*en+V((5,-4,-5))*s
    roto=t>=T3; VID.location=(0,0,(ZA+ZB_)/2) if not roto else (0,0,-60); G1.location=(0,0,0) if T1<=t<T2 else (0,0,-60); G2.location=(0,0,0) if T2<=t<T3 else (0,0,-60)
    x=tau(t)
    for o,(c,v,ax,w,r) in zip(SH,VEL):
        if not roto: o.location=(c[0],0,c[1]-60); o.rotation_euler=(0,0,0); continue
        e=max(0,x-r*.35); o.location=(c[0]+v.x*e,v.y*e,c[1]+v.z*e-4.9*e*e*1.25); o.rotation_euler=M.Rotation(w*e,3,ax).to_euler('XYZ',o.rotation_euler)
    u=s5(T3+1.95,T3+3.25,t); b=res(T3+2.9,t,1.6,5)-1 if t>T3+2.9 else 0; k=mix(1,1.13,u); CO.location=(mix(0,0,u),mix(1.0,-1.5,u),ZB_+.03+.42*u+.06*b*0); CO.scale=(k,k,k); sh=sum(.10*exp(-10*(t-a))*sin(70*(t-a)) for a in (T1,T2) if t>a)+(.17*exp(-7*(t-T3))*sin(62*(t-T3)) if t>T3 else 0); CAM.location=(sh*.5,-17.4,.9+sh); apunta(CAM,(sh*.3,0,.42+sh*.5))
def estado(t): return [t>=T1,t>=T2,t>=T3]

def zona(t):
    """el hueco del vidrio: lo único que cambia con otra comida"""
    cuadro(t); k=CO.scale[0]; x,y,z=CO.location; return [(sx*2.55*k,y,z+dz) for sx in (-1,1) for dz in (-.12,4.35*k)]
def luces(t): return estado(t)
