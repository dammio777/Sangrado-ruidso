"""Piezas del mundo: pinos, pasto, flores, local (casa, terraza de guadua, carpa, cerca, letrero), mesas y avión. Unidades: metros reales."""
from base3d import *
def rot2(a): return np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
def pino(nombre,h,mats,c,sem,ancho=.21,dens=1.15):
    """conífera con agujas de verdad"""
    r=np.random.default_rng(sem); J=Junta(); z=np.linspace(0,h,16); bx=np.cumsum(r.normal(0,.018*h/10,16)); by=np.cumsum(r.normal(0,.018*h/10,16)); bx-=bx[0]; by-=by[0]; R=.018*h*(1-z/h)**.8+.012; R[0]*=1.5; J.add(*tubo(np.stack([bx,by,z],1),R,9),0)
    A=[];W=[];N=[]; zz=h*.10
    while zz<h*.985:
        u=zz/h; n=int(r.integers(5,8)); a0=r.uniform(0,6.28); L0=h*ancho*(1-u)**.82*(1.0+.12*math.sin(zz*3.1))+.10
        for k in range(n):
            a=a0+k*2*np.pi/n+r.normal(0,.18); L=L0*r.uniform(.72,1.12); el=(-.42+1.05*u)+r.normal(0,.07); m=max(3,int(L/.20)); s=np.linspace(0,1,m+1); cx=np.interp(zz,z,bx); cy=np.interp(zz,z,by); d=np.array([math.cos(a),math.sin(a)])
            hor=L*s*math.cos(el); ver=L*s*math.sin(el)-.10*L*np.sin(s*np.pi*.8)+.16*L*s**3; P=np.stack([cx+d[0]*hor,cy+d[1]*hor,zz+ver],1); J.add(*tubo(P,np.linspace(.022,.006,m+1)*h/10,4,False),0)
            q=max(3,int(L/.115*dens)); st=np.linspace(.16,1.,q); B=np.stack([np.interp(st,s,P[:,i]) for i in range(3)],1); lat=np.array([-d[1],d[0],0.])
            for sg in (-1,1):
                l=(.36*L*(1-st)**.65+.09)*r.uniform(.8,1.15,q); dr=np.array([d[0]*.72+sg*lat[0]*.72,d[1]*.72+sg*lat[1]*.72,-.10])[None]+r.normal(0,.10,(q,3)); A.append(B); W.append(dr/np.linalg.norm(dr,axis=1)[:,None]); N.append(l)
            A.append(P[-1:]); W.append(((P[-1]-P[-2])/np.linalg.norm(P[-1]-P[-2]))[None]); N.append(np.array([.16]))
        zz+=h*.030*r.uniform(.85,1.15)*(1-.35*u)
    A=np.concatenate(A);W=np.concatenate(W);N=np.concatenate(N); k=np.maximum(2,(N/.030*dens).astype(int)); ix=np.repeat(np.arange(len(A)),k); t=np.concatenate([np.linspace(0,1,x) for x in k]); B=A[ix]+W[ix]*(N[ix]*t)[:,None]; w=W[ix]; n=len(B)
    v=r.normal(0,1,(n,3)); v-=w*(v*w).sum(1)[:,None]; v/=np.linalg.norm(v,axis=1)[:,None]+1e-9; v[:,2]=np.abs(v[:,2])*.55+.12; g=w*.62+v*.78; g/=np.linalg.norm(g,axis=1)[:,None]; ln=r.uniform(.085,.135,n)*(1.05-.35*t)*(h/10)**.5; sd=np.cross(g,r.normal(0,1,(n,3))); sd/=np.linalg.norm(sd,axis=1)[:,None]+1e-9; ww=.0085*(h/10)**.3
    V=np.stack([B-sd*ww,B+sd*ww,B+g*ln[:,None]],1).reshape(-1,3); J.add(V,np.arange(3*n).reshape(-1,3),1); return J.obj(nombre,mats,False,c)
def frondoso(nombre,h,mats,c,sem):
    """árbol de hoja ancha: copa en nubes de hojas"""
    r=np.random.default_rng(sem); J=Junta(); J.add(*tubo([[0,0,0],[.05,.03,h*.25],[.1,-.05,h*.5],[.05,.1,h*.75]],[.17,.13,.10,.04],8),0); C=[];
    for k in range(9):
        a=r.uniform(0,6.28); rr=h*.24*math.sqrt(r.random()); zz=h*r.uniform(.45,.88); C.append((rr*math.cos(a),rr*math.sin(a),zz,h*r.uniform(.12,.2))); J.add(*tubo([[.05,0,h*.35],[C[-1][0]*.6,C[-1][1]*.6,(zz+h*.35)/2],C[-1][:3]],[.06,.04,.015],5),0)
    P=[]
    for x,y,z,q in C:
        n=2100; u=r.normal(0,1,(n,3)); u/=np.linalg.norm(u,axis=1)[:,None]; P.append(np.array([x,y,z])+u*q*(r.random(n)**.28)[:,None]*np.array([1,1,.78]))
    P=np.concatenate(P); n=len(P); a=r.normal(0,1,(n,3)); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(a,r.normal(0,1,(n,3))); b/=np.linalg.norm(b,axis=1)[:,None]; l=r.uniform(.07,.12,n)[:,None]; w=l*.42
    J.add(np.stack([P-a*l,P+b*w,P+a*l,P-b*w],1).reshape(-1,3),np.arange(4*n).reshape(-1,4),1); return J.obj(nombre,mats,False,c)
def mata_pasto(nombre,mats,c,sem,n=26,h=.26,rad=.13):
    r=np.random.default_rng(sem); J=Junta(); s=np.linspace(0,1,5)
    for i in range(n):
        a=r.uniform(0,6.28); d=np.array([math.cos(a),math.sin(a),0]); q=np.array([-d[1],d[0],0]); L=h*r.uniform(.55,1.25); cur=r.uniform(.15,.75); o=np.array([*(r.normal(0,rad,2)),-.02]); w=.0075*(1-s**1.6)+.0006
        P=o+np.outer(L*s*np.sqrt(1-(cur*s)**2*.6),[0,0,1])+np.outer(L*cur*s**2,d); V=np.stack([P-q*w[:,None],P+q*w[:,None]],1).reshape(-1,3); k=np.arange(4)*2; J.add(V,np.stack([k,k+1,k+3,k+2],1),0)
    return J.obj(nombre,mats,False,c)
def hortensia(nombre,mats,c,sem,cab=5,R=.17,h=.55,pet=70):
    """mata de hortensia: hojas anchas y cabezas de florecitas de cuatro pétalos"""
    r=np.random.default_rng(sem); J=Junta(); 
    for i in range(46):
        a=r.uniform(0,6.28); e=r.uniform(.1,.9); L=r.uniform(.16,.27); o=np.array([*(r.normal(0,.13,2)),r.uniform(.05,h*.8)]); d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)*.6]); q=np.array([-math.sin(a),math.cos(a),0]); J.add([o,o+d*L*.45+q*L*.30,o+d*L+[0,0,-.03],o+d*L*.45-q*L*.30],[[0,1,2,3]],0)
    for k in range(cab):
        a=k*2.4+r.normal(0,.3); C=np.array([math.cos(a)*.17*math.sqrt(k/cab+.05)*1.5,math.sin(a)*.17*math.sqrt(k/cab+.05)*1.5,h*r.uniform(.86,1.1)]); q=R*r.uniform(.72,1.05); J.add(*tubo([[C[0]*.3,C[1]*.3,0],C-[0,0,q*.4]],[.012,.009],5,False),0); i=np.arange(pet)+.5; ph=np.arccos(1-1.62*i/pet); th=np.pi*(1+5**.5)*i; u=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)*.86],1); u+=r.normal(0,.03,u.shape); P=C+u*q; nn=u/np.linalg.norm(u,axis=1)[:,None]; t=np.cross(nn,r.normal(0,1,nn.shape)); t/=np.linalg.norm(t,axis=1)[:,None]; b=np.cross(nn,t); s=q*.20
        for f in range(4):
            g=f*np.pi/2; e=t*math.cos(g)+b*math.sin(g); y=-t*math.sin(g)+b*math.cos(g); V=np.stack([P,P+e*s*.62+y*s*.42+nn*s*.16,P+e*s*1.12+nn*s*.05,P+e*s*.62-y*s*.42+nn*s*.16],1).reshape(-1,3); J.add(V,np.arange(4*pet).reshape(-1,4),1)
    return J.obj(nombre,mats,False,c)
def girasol(nombre,mats,c,sem,h=.95):
    r=np.random.default_rng(sem); J=Junta(); J.add(*tubo([[0,0,0],[.02,.01,h*.5],[0,-.05,h]],[.014,.012,.01],5,False),0)
    for i in range(9): a=r.uniform(0,6.28); z=r.uniform(.15,.8)*h; L=.24; d=np.array([math.cos(a),math.sin(a),.15]); q=np.array([-math.sin(a),math.cos(a),0]); o=np.array([0,0,z]); J.add([o,o+d*L*.5+q*L*.32,o+d*L+[0,0,-.05],o+d*L*.5-q*L*.32],[[0,1,2,3]],0)
    n=np.array([.12,-.80,.58]); n/=np.linalg.norm(n); u=np.cross(n,[0,0,1.]); u/=np.linalg.norm(u); w=np.cross(u,n); C=np.array([0,-.06,h]); g=np.linspace(0,6.283,15)[:-1]; J.add(np.concatenate([[C+n*.03],C+.075*(np.cos(g)[:,None]*u+np.sin(g)[:,None]*w)]),[[0,1+i,1+(i+1)%14] for i in range(14)],2)
    for ly in (0,1):
        for k in range(17): a=k*2*np.pi/17+ly*.18; e=math.cos(a)*u+math.sin(a)*w; y=-math.sin(a)*u+math.cos(a)*w; L=.17-.02*ly; o=C+e*.06; J.add([o,o+e*L*.5+y*.026+n*.02,o+e*L+n*(-.01+ly*.03),o+e*L*.5-y*.026+n*.02],[[0,1,2,3]],1)
    return J.obj(nombre,mats,False,c)
def bombillos(P0,P1,n,comba,J,mc,mb,r=.055,puntas=False):
    """guirnalda: cable en catenaria y bombillos colgando; devuelve centros"""
    s=np.linspace(0,1,24); P0=np.array(P0,float);P1=np.array(P1,float); C=P0+(P1-P0)*s[:,None]; C[:,2]-=comba*4*s*(1-s); J.add(*tubo(C,.011,5,False),mc); o=[]
    for k in range(n):
        q=(k+.5)/n; p=P0+(P1-P0)*q; p[2]-=comba*4*q*(1-q); J.add(*tubo([p,p-[0,0,.07]],.018,6),mc); V,F=torno([(0,-.085),(r*.62,-.07),(r,-.02),(r*.92,.025),(r*.5,.065),(0,.08)],10); J.add(V+p-[0,0,.13],F,mb); o.append(p-[0,0,.13])
    return o
def silla(J,x,y,z,a,m,ms):
    M=rot2(a); f=lambda V:np.column_stack([V[:,:2]@M.T+[x,y],V[:,2]+z])
    for sx in (-.2,.2):
        for sy in (-.2,.2): V,F=tubo([[sx*1.12,sy*1.12,0],[sx*.95,sy*.95,.45]],.016,6); J.add(f(V),F,ms)
    g=np.linspace(-1,1,9); u,v=np.meshgrid(g,g); V=np.stack([u*.23,v*.22,.45+.03*(u**2)+.02*v**2-.01],-1).reshape(-1,3); I=np.arange(81).reshape(9,9); F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4); J.add(f(V),F,m); V=np.stack([u*.22*(1-.12*(v+1)),.22+.05*(v+1)-.05*(1-u**2)*0+.045*u**2*-1,.47+(v+1)*.21],-1).reshape(-1,3); J.add(f(V),F,m); J.add(f(V+[0,.012,0]),F[:,::-1],m)
def mesa_carrete(J,x,y,z,mm,mo,r=.62):
    for zz in (.06,.70): V,F=torno([(0,-.035),(r-.02,-.035),(r,-.02),(r,.02),(r-.02,.035),(0,.035)],40); J.add(V+[x,y,z+zz],F,mm)
    V,F=torno([(.24,.06),(.24,.70)],20); J.add(V+[x,y,z],F,mm)
    for k in range(5): a=k*1.2566; V,F=torno([(0,0),(.03,0),(.03,.02),(0,.022)],8); J.add(V+[x+.36*math.cos(a),y+.36*math.sin(a),z+.735],F,mo)
def tejas(x0,x1,y0,z0,y1,z1,J,m,r=.115,paso=.21):
    """faldón de teja de barro: medias cañas traslapadas"""
    L=math.hypot(y1-y0,z1-z0); d=np.array([0,(y1-y0)/L,(z1-z0)/L]); nn=np.array([0,-d[2],d[1]]); nn=nn if nn[2]>0 else -nn; f=int(L/.36); n=int((x1-x0)/paso); g=np.linspace(0,np.pi,8); rr=np.random.default_rng(5)
    for i in range(n+1):
        for k in range(f):
            o=np.array([x0+i*paso,y0,z0])+d*k*.36+rr.normal(0,.006,3); a=o+nn*.030; b=o+d*.44+nn*.0; ra,rb=r,r*.80; S_=[]
            for p,q in ((a,ra),(b,rb),(b,rb-.014),(a,ra-.014)): S_.append(p+np.cos(g)[:,None]*[q,0,0]+np.sin(g)[:,None]*nn*q)
            V=np.concatenate(S_); i0=np.arange(7); F=np.concatenate([np.stack([s*8+i0,s*8+i0+1,((s+1)%4)*8+i0+1,((s+1)%4)*8+i0],1) for s in range(4)]); J.add(V,F,m)
        for k in range(f):
            o=np.array([x0+(i+.5)*paso,y0,z0])+d*k*.36; V=[]
            for p,q in ((o+nn*.012,r*.85),(o+d*.44-nn*.01,r)): V.append(p+np.cos(g)[:,None]*[q,0,0]-np.sin(g)[:,None]*nn*q*.55+nn*.03)
            i0=np.arange(7); J.add(np.concatenate(V),np.stack([i0,i0+1,8+i0+1,8+i0],1),m)
def colgante(J,x,y,z,mt,mh,sem,cad=.45):
    r=np.random.default_rng(sem); J.add(*tubo([[x,y,z],[x,y,z-cad]],.008,5,False),mt); V,F=torno([(0,-.17),(.10,-.15),(.17,-.05),(.18,0),(0,.0)],14); J.add(V+[x,y,z-cad-.02],F,mt)
    for k in range(34):
        a=r.uniform(0,6.28); L=r.uniform(.12,.85); q=r.uniform(.10,.19); n=int(L/.045)+3; s=np.linspace(0,1,n); P=np.stack([x+np.cos(a)*(q+.05*np.sin(s*3)),y+np.sin(a)*(q+.05*np.sin(s*3)),z-cad+.05*np.sin(np.minimum(s*4,3.14))-L*s**1.4],1); u=r.normal(0,1,(n,3)); u/=np.linalg.norm(u,axis=1)[:,None]; w=np.cross(u,[0,0,1.]); w/=np.linalg.norm(w,axis=1)[:,None]+1e-6; l=.034; P=P+r.normal(0,.018,P.shape); J.add(np.stack([P-u*l,P+w*l*.8,P+u*l,P-w*l*.8],1).reshape(-1,3),np.arange(4*n).reshape(-1,4),mh)
def ala(raiz,punta,cr,cp,esp=.12,n=14):
    """ala: perfil aerodinámico de la raíz a la punta. puntos = borde de ataque"""
    x=(1-np.cos(np.linspace(0,np.pi,n)))/2; yt=5*esp*(.2969*np.sqrt(x)-.126*x-.3516*x**2+.2843*x**3-.1036*x**4); up=np.stack([x,yt],1); dn=np.stack([x,-yt*.6],1)[::-1][1:-1]; p=np.concatenate([up,dn]); m=len(p); R=np.array(raiz,float); T=np.array(punta,float); K=7; V=[]
    for k in range(K):
        s=k/(K-1); o=R+(T-R)*s; ch=cr+(cp-cr)*s; V.append(np.stack([o[0]+p[:,0]*ch,np.full(m,o[1]),o[2]+p[:,1]*ch],1))
    V=np.concatenate(V); i=np.arange(m); j=(i+1)%m; F=np.concatenate([np.stack([k*m+i,k*m+j,(k+1)*m+j,(k+1)*m+i],1) for k in range(K-1)]); V=np.concatenate([V,V[-m:].mean(0)[None]]); q=len(V)-1; F=np.concatenate([F,np.stack([(K-1)*m+i,(K-1)*m+j,np.full(m,q),np.full(m,q)],1)]); return V,F
def avion(c,mats,nombre='avion'):
    """avión de pasajeros en miniatura, nariz hacia -x. mats: fuselaje, ala, motor, oscuro, cola"""
    J=Junta(); s=np.linspace(0,1,60); x=-4.3+8.6*s; r=.46*np.minimum(1,np.sqrt(np.clip(1-(1-np.clip(s/.13,0,1))**2,0,1)))*np.where(s>.66,1-.86*((s-.66)/.34)**1.55,1); zc=np.where(s>.66,.32*((s-.66)/.34)**1.3,0)-.06*(1-np.clip(s/.13,0,1))**2; g=np.linspace(0,2*np.pi,49); V=np.stack([np.repeat(x,49),np.outer(r,np.sin(g)).ravel(),(np.outer(r,np.cos(g))+zc[:,None]).ravel()],1); U=np.stack([np.repeat(s,49),np.tile(g/(2*np.pi),60)],1); i=np.arange(48); F=np.concatenate([np.stack([k*49+i,k*49+i+1,(k+1)*49+i+1,(k+1)*49+i],1) for k in range(59)]); J.add(V,F,0,U)
    for sg in (-1,1):
        J.add(*ala((-1.0,sg*.30,-.20),(1.55,sg*4.35,.22),1.95,.52),1); J.add(*ala((1.55,sg*4.33,.21),(2.05,sg*4.50,.78),.50,.24,.09),4); J.add(*ala((3.0,sg*.10,.26),(3.85,sg*1.55,.36),.95,.40),1)
        P=np.array([(.0,.30),(.23,.0),(.265,.10),(.275,.35),(.25,.75),(.19,1.05),(.17,1.08)]); V,F=torno(P[1:],28,'x'); o=np.array([-1.05,sg*1.45,-.50]); J.add(V+o,F,2); V,F=torno([(.225,.02),(.21,.22),(0,.22)],28,'x'); J.add(V+o,F,3); V,F=torno([(0,.10),(.05,.16),(.075,.22)],16,'x'); J.add(V+o,F,1); V,F=torno([(.17,1.06),(.10,1.22),(0,1.34)],20,'x'); J.add(V+o,F,3); J.add(*caja(o[0]+.25,o[0]+1.05,o[1]-.025,o[1]+.025,-.32,-.12),1)
    V,F=ala((2.55,0,.30),(3.95,1.65,0),1.55,.62,.10); V=np.column_stack([V[:,0],V[:,2],V[:,1]+.30]); V[:,1]-=.30; J.add(V,F[:,::-1],4)
    return quita_degeneradas(J.obj(nombre,mats,True,c))

def chiva(c,mats,nombre='chiva'):
    """bus escalera, frente hacia -x. mats: pintura, rojo, techo, metal, llanta, luz, madera, vidrio"""
    J=Junta(); hw=1.12; z0=.62; zc=1.38; zt=2.62; lar=(-1.9,4.1)
    for sg in (-1,1):
        y=sg*hw; V=np.array([[lar[0],y,z0],[lar[1],y,z0],[lar[1],y,zc],[lar[0],y,zc]]); J.add(V,[[0,1,2,3]] if sg<0 else [[3,2,1,0]],0,[[0,0],[1,0],[1,1],[0,1]]); J.add(*caja(lar[0],lar[1],y-.03,y+.03,z0-.04,z0+.02),3); J.add(*caja(lar[0],lar[1],y-.05,y+.05,zc-.02,zc+.05),1)
        for k in range(8): x=lar[0]+.05+k*(lar[1]-lar[0]-.1)/7; J.add(*caja(x-.045,x+.045,y-.045,y+.045,zc,zt),1)
        J.add([[lar[0],y,zt-.22],[lar[1],y,zt-.22],[lar[1],y,zt],[lar[0],y,zt]],[[0,1,2,3]] if sg<0 else [[3,2,1,0]],0,[[0,.80],[1,.80],[1,1],[0,1]])
    J.add(*caja(lar[1]-.03,lar[1]+.03,-hw,hw,z0,zt),1); J.add([[lar[1]+.04,-hw,z0],[lar[1]+.04,hw,z0],[lar[1]+.04,hw,zt-.9],[lar[1]+.04,-hw,zt-.9]],[[0,1,2,3]],0,[[0,0],[.36,0],[.36,1],[0,1]]); J.add(*caja(lar[0],lar[1],-hw,hw,z0-.02,z0+.05),6)
    for k in range(6): x=lar[0]+.7+k*.95; J.add(*caja(x,x+.42,-hw+.08,hw-.08,1.02,1.12),6); J.add(*caja(x+.36,x+.42,-hw+.08,hw-.08,1.02,1.62),6)
    J.add(*caja(lar[0]-.22,lar[1]+.12,-hw-.10,hw+.10,zt,zt+.10),2); J.add(*caja(lar[0]-.1,lar[1]-.4,-.05,.05,zt-.06,zt-.02),5)
    for sg in (-1,1): J.add(*tubo([[lar[0]+.2,sg*(hw-.02),zt+.36],[lar[1]-.1,sg*(hw-.02),zt+.36]],.022,6),3); [J.add(*tubo([[x,sg*(hw-.02),zt+.08],[x,sg*(hw-.02),zt+.36]],.018,6),3) for x in np.linspace(lar[0]+.2,lar[1]-.1,8)]
    r=np.random.default_rng(3)
    for k in range(5): x=lar[1]-.45-k*.42; y=r.uniform(-.55,.55); a,b,h=r.uniform(.2,.30),r.uniform(.2,.42),r.uniform(.2,.42); J.add(*caja(x-a,x+a,y-b,y+b,zt+.10,zt+.10+h),[6,1,6][k%3])
    # el techo va cargado de flores
    for i in range(7):
        for j in range(3):
            x=lar[0]+.45+i*.50+r.uniform(-.06,.06); y=(j-1)*.68+r.uniform(-.07,.07); q=8+int(r.integers(0,5)); V,F=esfera(.26,9,6); J.add(V*[1,1,.55]+[x,y,zt+.24],F,13)
            for k in range(20): g=r.uniform(0,6.283); e=math.acos(r.uniform(.12,1)); n=np.array([math.sin(e)*math.cos(g),math.sin(e)*math.sin(g),math.cos(e)]); flor(J,np.array([x,y,zt+.24])+n*[.29,.29,.24],n,.088 if q!=12 else .11,q,14 if q==12 else 12,r,8)
    # cabina y trompa
    J.add([[lar[0],-hw,zc-.05],[lar[0],hw,zc-.05],[lar[0]-.12,hw,zt-.06],[lar[0]-.12,-hw,zt-.06]],[[0,1,2,3]],7); J.add(*caja(lar[0]-.14,lar[0]+.02,-hw,hw,zt-.16,zt+.0),1); J.add(*caja(lar[0]-.13,lar[0]+.02,-.03,.03,zc,zt),1); J.add(*caja(lar[0]-.02,lar[0]+.05,-hw,hw,z0,zc),1)
    s=np.linspace(0,1,7); V=[]; g=np.linspace(0,np.pi,13)
    for q in s: x=lar[0]-1.65*q; w=.86-.20*q; h=.66-.12*q; V.append(np.stack([np.full(13,x),np.sign(np.cos(g))*np.abs(np.cos(g))**.55*w,z0+.05+np.sin(g)**.55*h],1))
    V=np.concatenate(V); i=np.arange(12); F=np.concatenate([np.stack([k*13+i,k*13+i+1,(k+1)*13+i+1,(k+1)*13+i],1) for k in range(6)]); J.add(V,F,1); J.add(np.concatenate([V[-13:],[[lar[0]-1.65,0,z0+.1]]]),[[k,k+1,13] for k in range(12)],3); J.add(*caja(lar[0]-1.86,lar[0]-1.70,-1.05,1.05,.46,.64),3)
    for sg in (-1,1):
        V,F=torno([(0,-.10),(.10,-.09),(.17,0),(.16,.03),(0,.05)],18,'x'); J.add(V+[lar[0]-1.62,sg*.72,1.0],F,3); V,F=torno([(0,-.005),(.145,-.005)],18,'x'); J.add(V+[lar[0]-1.725,sg*.72,1.0],F,5)
        for x in (lar[0]-1.02,2.75): V,F=torno([(.0,-.14),(.24,-.14),(.26,-.10),(.44,-.13),(.47,-.08),(.47,.08),(.44,.13),(.26,.10),(.24,.14),(0,.14)],28,'y'); J.add(V+[x,sg*.98,.47],F,4); V,F=torno([(0,-.16),(.20,-.15),(.22,-.10)],20,'y'); V=V*[1,-sg*-1 if sg>0 else 1,1]; J.add(V*[1,1,1]+[x,sg*.98+(.0 if sg<0 else 0),.47],F,3)
        # guardabarro
        g2=np.linspace(-.1,np.pi+.1,12); P=np.stack([lar[0]-1.02+np.cos(g2)*.62,np.full(12,sg*.98),.47+np.sin(g2)*.60],1); J.add(np.concatenate([P-[0,.17,0],P+[0,.17,0]]),[[k,k+1,13+k,12+k] for k in range(11)],1)
    return J.obj(nombre,mats,False,c)
def persona(J,x,y,z,a,m,sent=False,r=None,brazo=.5,pelo_largo=False):
    """figurita de maqueta. m: dict piel, camisa, pantalon, pelo, zapato (índices de material)"""
    r=r or np.random.default_rng(1); M=rot2(a); f=lambda V:np.column_stack([np.asarray(V)[:,:2]@M.T+[x,y],np.asarray(V)[:,2]+z]); ad=lambda VF,k:J.add(f(VF[0]),VF[1],k); h0=.47 if sent else .86
    for s in (-1,1):
        P=[[s*.09,0,h0],[s*.11,-.42,h0+.02],[s*.11,-.44,.06]] if sent else [[s*.09,0,h0],[s*.10,-.02+s*.10,.45],[s*.10,.03+s*.16,.06]]; ad(tubo(P,[.085,.070,.050],8),m['pantalon']); q=np.array(P[-1]); ad(caja(q[0]-.05,q[0]+.05,q[1]-.17,q[1]+.06,0,.08),m['zapato'])
        o=np.array([s*.20,0,h0+.50]); c=o+[s*.06,-.06-.16*brazo,-.27+.05*brazo]; w=c+[-s*.08,-.22*brazo-.02,-.02+.26*(brazo-.5)-.20*(1-brazo)]; ad(tubo([o,c],[.055,.046],8),m['camisa']); ad(tubo([c,w],[.040,.032],8),m['piel']); V,F=esfera(.045,8,6); ad((V+w,F),m['piel'])
    V,F=torno([(.13,-.04),(.165,.04),(.15,.22),(.19,.42),(.17,.53),(.07,.58),(0,.585)],14); V=V*[1,.66,1]+[0,0,h0]; ad((V,F),m['camisa']); ad(tubo([[0,0,h0+.55],[0,-.01,h0+.66]],.052,8),m['piel']); V,F=esfera(.112,14,10); ad((V*[.88,1,1.12]+[0,-.02,h0+.77],F),m['piel']); V,F=esfera(.122,14,10); k=V.copy()*[.92,1.02,1.08]; k[:,2]=np.maximum(k[:,2],-.02-.10*(k[:,1]>.0)-(.16*(k[:,1]>.02) if pelo_largo else 0)); k[:,1]=np.maximum(k[:,1],-.075); ad((k+[0,.005,h0+.80],F),m['pelo'])
    return f,h0
def flor(J,c,n,R,k,kc,r,pet=9):
    """flor de pétalos sueltos mirando hacia n"""
    n=np.asarray(n,float); n/=np.linalg.norm(n); u=np.cross(n,[.3,.2,1.]); u/=np.linalg.norm(u); w=np.cross(n,u); a0=r.uniform(0,6.28)
    for i in range(pet): a=a0+i*2*np.pi/pet; e=math.cos(a)*u+math.sin(a)*w; y=-math.sin(a)*u+math.cos(a)*w; L=R*r.uniform(.9,1.1); J.add([c+e*L*.15,c+e*L*.6+y*L*.27+n*L*.16,c+e*L+n*L*.04,c+e*L*.6-y*L*.27+n*L*.16],[[0,1,2,3]],k)
    V,F=esfera(R*.22,7,5); J.add(V+c+n*R*.06,F,kc)
def silletero(c,M,x,y,z,a):
    """silletero con su silleta redonda a la espalda"""
    N=['piel','camisa_bl','pant_osc','pelo','cuero','sombrero','viga','f_azul','f_rosa','f_blanca','girasol','f_roja','f_lila','centro','hojaf']; I={k:i for i,k in enumerate(N)}; J=Junta(); r=np.random.default_rng(7)
    f,h0=persona(J,0,0,0,0,dict(piel=0,camisa=1,pantalon=2,pelo=3,zapato=4),r=r,brazo=.25); V,F=torno([(.0,.13),(.07,.125),(.10,.10),(.115,.03),(.22,.0),(.23,.012),(.12,.045)],20); J.add(V+[0,-.01,h0+.84],F,I['sombrero']); V,F=torno([(.118,.03),(.112,.065)],20); J.add(V*[1.02,1.02,1]+[0,-.01,h0+.84],F,I['pelo'])
    J.add(*caja(-.25,.25,.14,.20,h0-.10,h0+.95),I['viga']); C=np.array([0,.24,h0+.62]); n=np.array([0,1,.10]); n/=np.linalg.norm(n); u=np.array([1.,0,0]); w=np.cross(n,u); V,F=torno([(0,0),(.80,0),(.80,.05),(0,.05)],36,'y'); J.add(V+[C[0],C[1]-.05,C[2]],F,I['hojaf'])
    J.add(C+n*.07,np.zeros((0,3),int),0) if False else None
    for R,k,q,e in ((0,1,'girasol',.17),(.21,7,'f_roja',.10),(.37,13,'f_blanca',.095),(.52,18,'f_azul',.10),(.67,24,'girasol',.10),(.80,30,'f_rosa',.095)):
        for i in range(k): b=i*2*np.pi/k+R*3; flor(J,C+(math.cos(b)*u+math.sin(b)*w)*R+n*(.09+r.uniform(-.01,.03)-R*.06),n+(math.cos(b)*u+math.sin(b)*w)*.35*R,e,I[q],I['centro'] if q in('girasol',) else I['girasol'],r,10)
    J.v if hasattr(J,'v') else None; o=J.obj('silletero',[M[k] for k in N],False,c); o.location=(x,y,z); o.rotation_euler=(math.radians(5),0,a); return o
def perro(J,x,y,z,a,k,kn):
    M=rot2(a); f=lambda V:np.column_stack([np.asarray(V)[:,:2]@M.T+[x,y],np.asarray(V)[:,2]+z]); ad=lambda VF,q:J.add(f(VF[0]),VF[1],q)
    ad(tubo([[0,.36,.46],[0,.30,.48],[0,0,.47],[0,-.26,.50],[0,-.33,.53]],[.06,.125,.115,.145,.10],12),k); ad(tubo([[0,-.28,.55],[0,-.42,.74]],[.10,.075],10),k); V,F=esfera(.105,12,9); ad((V*[.88,1.05,.95]+[0,-.46,.80],F),k); ad(tubo([[0,-.52,.77],[0,-.64,.755]],[.058,.042],9),k); V,F=esfera(.022,7,5); ad((V+[0,-.68,.775],F),kn)
    for s in (-1,1): ad(tubo([[s*.075,-.43,.88],[s*.115,-.42,.80],[s*.11,-.44,.70]],[.030,.042,.018],7),k); [ad(tubo([[s*.075,yy,.45],[s*.08,yy+.02*dd,.22],[s*.08,yy,.02]],[.058,.034,.030],8),k) for yy,dd in ((-.24,1),(.29,2))]
    ad(tubo([[0,.38,.50],[0,.52,.60],[0,.58,.76]],[.035,.026,.012],7),k)
