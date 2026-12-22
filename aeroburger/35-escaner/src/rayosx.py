"""Maleta pasada por un escáner de aeropuerto. Los objetos son volúmenes que absorben la luz según su grosor, como los rayos X.
Uso: python rayosx.py salida.png [ancho=2160] [muestras=24]      1 unidad = 10 cm, cámara ortográfica mirando hacia abajo (-Z)"""
import bpy,bmesh,sys,random
from math import *
from mathutils import Vector,Matrix,noise
OUT=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 2160; SPP=int(sys.argv[3]) if len(sys.argv)>3 else 24
random.seed(7); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; co=sc.collection
def mat(n,c,d):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); s=t.nodes.new('ShaderNodeBsdfTransparent'); v=t.nodes.new('ShaderNodeVolumeAbsorption')
    v.inputs['Color'].default_value=(*c,1); v.inputs['Density'].default_value=d; t.links.new(s.outputs[0],o.inputs['Surface']); t.links.new(v.outputs[0],o.inputs['Volume']); return m
NAR=(.93,.52,.07); VER=(.12,.76,.28); AZU=(.05,.24,.82)
M={k:mat(k,*v) for k,v in dict(pan=(NAR,.27),corteza=(NAR,2.2),carne=((.80,.33,.04),.66),grano=((.78,.30,.04),1.5),queso=((.98,.66,.0),1.5),hoja=(VER,2.6),tocino=((.86,.30,.05),3.6),semilla=(NAR,7),papa=((.95,.56,.05),3.4),
  tubo=(AZU,3.6),cepillo=((.05,.62,.42),6.5),casco=(NAR,.8),tela=(NAR,.12),ropa=((.94,.62,.2),1.5),plast=(NAR,2.2),plast2=(VER,2.8),vidrio=(VER,5.2),metal=(AZU,15),metalf=(AZU,6.0),acero=((.02,.10,.40),12)).items()}
def ob(bm,m,loc=(0,0,0),rot=(0,0,0),bev=0,seg=3,sub=0):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces) if not getattr(ob,'raw',False) else None
    me=bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('o',me); co.objects.link(o); me.materials.append(M[m]); o.location=loc; o.rotation_euler=rot
    for p in me.polygons: p.use_smooth=True
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'
    if sub: s=o.modifiers.new('s','SUBSURF'); s.render_levels=s.levels=sub
    return o
def caja(m,s,loc=(0,0,0),rot=(0,0,0),bev=.03): bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Diagonal((*s,1))); return ob(bm,m,loc,rot,bev)
def esf(m,s,loc,rot=(0,0,0)): bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1,matrix=Matrix.Diagonal((*s,1))); return ob(bm,m,loc,rot)
def cil(m,r,h,loc=(0,0,0),rot=(0,0,0),bev=.02,r2=None): bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=64,radius1=r,radius2=r if r2 is None else r2,depth=h); return ob(bm,m,loc,rot,bev)
def torno(m,perfil,loc=(0,0,0),f=None,n=160):          # perfil cerrado (r,y) girado alrededor del eje Y
    bm=bmesh.new(); a=[[bm.verts.new(((r*(f(t,y) if f else 1))*cos(t),y,(r*(f(t,y) if f else 1))*sin(t))) for r,y in perfil] for t in (2*pi*i/n for i in range(n))]; k=len(perfil)
    for i in range(n):
        for j in range(k): bm.faces.new((a[i][j],a[(i+1)%n][j],a[(i+1)%n][(j+1)%k],a[i][(j+1)%k]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); return ob(bm,m,loc)
def tubo(m,pts,r,loc=(0,0,0),rot=(0,0,0),cerrado=False,hueco=0):
    def uno(r,m):
        c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6; c.use_fill_caps=not cerrado; s=c.splines.new('NURBS'); s.points.add(len(pts)-1); s.order_u=4; s.use_endpoint_u=True; s.use_cyclic_u=cerrado; s.resolution_u=10
        for p,q in zip(s.points,pts): p.co=(*q,1)
        o=bpy.data.objects.new('t',c); co.objects.link(o); c.materials.append(M[m]); o.location=loc; o.rotation_euler=rot; return o
    return uno(r,m)
def lamina(m,f,esp,n=120,loc=(0,0,0),rot=(0,0,0)):        # superficie f(u,v)->(x,y,z) con grosor
    bm=bmesh.new(); g=[[bm.verts.new(f(i/n,j/n)) for j in range(n+1)] for i in range(n+1)]
    for i in range(n):
        for j in range(n): bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
    o=ob(bm,m,loc,rot); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=esp; s.offset=0; return o
def redondo(w,h,r,k=14): return [(sx*(w/2-r)+r*cos(a0+pi/2*i/k),sy*(h/2-r)+r*sin(a0+pi/2*i/k)) for sx,sy,a0 in ((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)) for i in range(k+1)]
def placa(m,ext,h,loc=(0,0,0),rot=(0,0,0),inn=None,bev=.02):   # contorno extruido en Z, con hueco opcional
    bm=bmesh.new(); L=[]
    for z in (-h/2,h/2): L.append([[bm.verts.new((x,y,z)) for x,y in c] for c in ([ext]+([inn] if inn else []))])
    def pared(a,b,rev): 
        n=len(a)
        for i in range(n): f=(a[i],a[(i+1)%n],b[(i+1)%n],b[i]); bm.faces.new(f if not rev else f[::-1])
    pared(L[0][0],L[1][0],False)
    if inn:
        pared(L[0][1],L[1][1],True); n=len(ext)
        for z in (0,1):
            for i in range(n): bm.faces.new((L[z][0][i],L[z][0][(i+1)%n],L[z][1][(i+1)%n],L[z][1][i]))
    else: bm.faces.new(L[0][0][::-1]); bm.faces.new(L[1][0])
    return ob(bm,m,loc,rot,bev)
R=radians
# ---------- maleta ----------
w,h,d=7.4,9.2,2.4; e1,i1=redondo(w,h,.95),redondo(w-.22,h-.22,.85)
placa('casco',e1,d,inn=i1,bev=.05); placa('tela',redondo(w-.26,h-.26,.84),.5,(0,0,-1.0)); placa('tela',redondo(w-.26,h-.26,.84),.5,(0,0,1.0))
for x in (-2.55,-1.7,-.85,0,.85,1.7,2.55): caja('tela',(.16,h-.7,.9),(x,0,-1.05))
z=redondo(w-.11,h-.11,.9,20); P=[Vector((*a,0)) for a in z]; D=[0]
for a,b in zip(P,P[1:]+P[:1]): D.append(D[-1]+(b-a).length)
n=int(D[-1]/.125); k=0
for q in range(n):
    s=D[-1]*q/n
    while D[k+1]<s: k+=1
    a,b=P[k],P[(k+1)%len(P)]; p=a.lerp(b,(s-D[k])/(D[k+1]-D[k])); caja('metal',(.05,.10,.12),(p.x,p.y,0),(0,0,atan2((b-a).y,(b-a).x)),0)
for x in (-1.25,1.25):                                       # tubos del mango
    placa('tubo',redondo(.26,8.9,.08),.16,(x,.05,-1.02),inn=redondo(.18,8.82,.05)); placa('metalf',redondo(.17,.75,.05),.14,(x,4.72,-1.02),inn=redondo(.10,.68,.03)); cil('acero',.09,.2,(x,4.28,-1.02))
placa('plast',redondo(3.1,.46,.2),.42,(0,5.14,-1.02)); placa('metalf',redondo(2.6,.13,.05),.12,(0,5.14,-1.02))
for x in (-2.75,2.75):                                       # ruedas
    cil('plast2',.36,.3,(x,-4.98,-.5)); cil('metal',.15,.34,(x,-4.98,-.5)); cil('acero',.06,.6,(x,-4.98,-.5)); placa('plast',redondo(.95,.5,.15),.6,(x,-4.66,-.5))
# ---------- hamburguesa (eje Y) ----------
HB=len(co.objects); bx,by=0,-.12; B=lambda y:(bx,by+y,0)
rug=lambda a,s:(lambda t,y:1+a*noise.noise(Vector((cos(t)*s,sin(t)*s,y*2.2))))
def domo(r,y0,alto,k=26,n=2.35): return [(0,y0)]+[(r-.18,y0),(r-.05,y0+.05)]+[(r*cos(pi/2*i/k)**(2/n),y0+.17+(alto-.17)*sin(pi/2*i/k)**(2/n)) for i in range(k)]+[(0,y0+alto)]
A1=domo(2.12,.70,1.42); torno('pan',A1,B(0),rug(.03,1.2)); 
def cascara(per,esc,cy): 
    ob.raw=True; bm=bmesh.new(); N=160; f=rug(.03,1.2); K=len(per)
    for sgn,s in ((1,1),(-1,esc)):
        s*=1.006; a=[[bm.verts.new((r*s*f(t,y)*cos(t),cy+(y-cy)*s,r*s*f(t,y)*sin(t))) for r,y in per] for t in (2*pi*i/N for i in range(N))]
        for i in range(N):
            for j in range(K): q=(a[i][j],a[i][(j+1)%K],a[(i+1)%N][(j+1)%K],a[(i+1)%N][j]); bm.faces.new(q if sgn>0 else q[::-1])
    bmesh.ops.dissolve_degenerate(bm,dist=1e-5,edges=bm.edges); o=ob(bm,'corteza',B(0)); ob.raw=False; return o
cascara(A1,.965,1.28)
for i in range(120):                                         # ajonjolí sobre la cáscara
    t,q=random.uniform(0,2*pi),random.uniform(.32,.97)*pi/2; r=2.12*cos(q)**(2/2.35); y=.87+1.25*sin(q)**(2/2.35); esf('semilla',(.085,.05,.05),(bx+r*cos(t),by+y,r*sin(t)),(0,random.uniform(0,3),random.uniform(-.6,.6)))
def barra(r,y0,a,k=8,q=.17): return [(0,y0)]+[(r-q+q*sin(pi/2*i/k),y0+q-q*cos(pi/2*i/k)) for i in range(k+1)]+[(r-q+q*cos(pi/2*i/k),y0+a-q+q*sin(pi/2*i/k)) for i in range(k+1)]+[(0,y0+a)]
A2=barra(2.05,-1.86,.62,q=.27); torno('pan',A2,B(0),rug(.03,1.2)); cascara(A2,.965,-1.55)
for y0,sd in ((-1.16,3),(-.34,11)):
    torno('carne',barra(2.10,y0,.62,q=.26),B(0),(lambda sd:(lambda t,y:1+.085*noise.noise(Vector((cos(t)*2.6+sd,sin(t)*2.6,y*3)))))(sd))
    for i in range(190): t,r=random.uniform(0,2*pi),1.95*sqrt(random.random()); s=random.uniform(.05,.15); esf('grano',(s,s*random.uniform(.6,1),s),(bx+r*cos(t),by+y0+random.uniform(.12,.5),r*sin(t)))
def queso(y0,g):
    def f(u,v): x,z=(u-.5)*4.15,(v-.5)*4.15; r=hypot(x,z); q=max(0,r-1.93); return (x*cos(g)-z*sin(g))*(1-.10*q),y0-1.05*q**1.25+.02*sin(x*5),(x*sin(g)+z*cos(g))*(1-.10*q)
    lamina('queso',f,.10,loc=B(0))
queso(.36,R(38)); queso(-.46,R(52))
for x,zz,g in ((-.55,.55,.16),(.62,-.3,-.12),(.1,-1.0,.3)):       # tocineta
    lamina('tocino',lambda u,v,x=x,zz=zz,g=g:((u-.5)*4.75*cos(g)+x*.35,.50+.075*sin(u*25+x*9)+.03*sin(v*6)-.55*max(0,abs(u-.5)*2-.86)*3,zz+(v-.5)*.62+(u-.5)*4.75*sin(g)),.05,90,loc=B(0))
def lech(u,v): t=2*pi*u; r=1.55+.95*v+.16*sin(5*t)*v; p=v**2; return r*cos(t),-1.21+p*(.17*sin(13*t)+.11*sin(29*t+1))-.10*p,r*sin(t)
lamina('hoja',lech,.045,220,loc=B(0))
for x,zz,r in ((-.7,.2,.72),(.75,-.4,.8),(.1,.9,.6)):
    for rr in (r,r*.72): torno('plast2',[(rr-.05,.58),(rr+.05,.58),(rr+.05,.68),(rr-.05,.68)],(bx+x,by,zz))
cil('papa',.035,1.5,B(2.3),(R(90),0,0),0)
bpy.context.view_layer.update(); K=Matrix.Translation((0,.05,0))@Matrix.Scale(1.17,4)
for o in co.objects[HB:]: o.matrix_world=K@o.matrix_world
# ---------- ropa doblada: capas suaves con pliegues ----------
def ropa(x,y,a,b,g,z,s):
    lamina('ropa',lambda u,v:((u-.5)*a+.05*sin(v*9+s),(v-.5)*b+.05*sin(u*8+s),.10*sin(u*7+s+2*v)+.07*sin(v*17+u*5+s)+.05*noise.noise(Vector((u*5,v*5,s)))),.11,90,(x,y,z),(0,0,R(g)))
ropa(-1.5,2.55,3.4,3.3,4,-.55,1); ropa(1.7,2.7,3.0,3.1,-6,-.4,2); ropa(-1.6,-2.8,3.3,2.7,-5,-.5,3); ropa(1.6,-2.95,3.3,2.5,5,-.62,4); ropa(.1,-3.2,2.4,1.9,0,-.25,5); ropa(-.2,3.3,2.2,1.6,3,-.2,6)
# ---------- lo demás ----------
hx,hy=-1.95,3.05                                             # audífonos
tubo('metalf',[(hx+1.12*cos(a),hy-.25+1.15*sin(a),.35) for a in (pi*(-.02+1.04*i/16) for i in range(17))],.05); tubo('plast',[(hx+1.12*cos(a),hy-.25+1.15*sin(a),.35) for a in (pi*(.12+.76*i/16) for i in range(17))],.14)
for s in (-1,1):
    X=(hx+s*1.05,hy-.45,.35); q=(0,R(90-s*8),0); cil('plast',.47,.36,X,q,.08); cil('plast2',.36,.1,X,q); cil('metal',.22,.16,X,q); cil('acero',.10,.2,X,q)
ax,ay,ar=1.95,3.12,R(-38); Q=Matrix.Translation((ax,ay,.3))@Matrix.Rotation(ar,4,'Z')           # avioncito de juguete
def en(o): o.matrix_world=Q@o.matrix_basis; o.matrix_basis=o.matrix_world; return o
for o in (esf('metalf',(.17,1.15,.17),(0,0,0)),placa('vidrio',[(-1.18,-.12),(-1.18,-.3),(0,-.05),(1.18,-.3),(1.18,-.12),(0,.42)],.10),placa('vidrio',[(-.45,-.95),(-.45,-1.07),(0,-1.0),(.45,-1.07),(.45,-.95),(0,-.68)],.08),
  cil('acero',.09,.34,(-.5,.18,0),(R(90),0,0)),cil('acero',.09,.34,(.5,.18,0),(R(90),0,0)),caja('metal',(.05,.42,.36),(0,-.86,.2))): en(o)
lx,ly=-1.85,-2.95                                              # gafas
for s in (-1,1): c=redondo(.98,.74,.3); placa('vidrio',c,.07,(lx+s*.6,ly,.5)); placa('plast2',redondo(1.1,.86,.35),.12,(lx+s*.6,ly,.5),inn=c); tubo('metalf',[(lx+s*1.13,ly+.25,.5),(lx+s*1.0,ly+.42,.4),(lx+s*.3,ly+.47,.3),(lx-s*.62,ly+.38,.3)],.035)
tubo('metalf',[(lx-.12,ly+.08,.5),(lx,ly+.17,.5),(lx+.12,ly+.08,.5)],.04)
kx,ky=.35,-3.25                                               # llaves
tubo('metal',[(kx+.3*cos(a),ky+.3*sin(a),.3) for a in (2*pi*i/14 for i in range(14))],.035,cerrado=True)
for g,l in ((-2.55,1.0),(-1.95,.92),(-3.1,1.05)):
    c=Vector((kx+.42*cos(g),ky+.42*sin(g),.3)); u=Vector((cos(g),sin(g),0)); cil('metal',.24,.09,c+u*.12); caja('metal',(l*.72,.13,.09),c+u*(.2+l*.36),(0,0,g),.01)
    for i in range(4): p=c+u*(.42+.12*i)+Vector((-u.y,u.x,0))*.08; caja('metal',(.06,.07+.03*(i%2),.07),p+Vector((0,0,.004)),(0,0,g),0)
gx,gy=2.35,-3.3                                               # cargador enrollado
for i in range(5): r=.52+.055*i; tubo('metalf',[(gx+(r+.02*sin(3*a+i))*cos(a),gy+(r*.86)*sin(a),.1+.09*i) for a in (2*pi*j/18 for j in range(18))],.022,cerrado=True)
placa('plast',redondo(.62,.62,.12),.5,(gx-.05,gy,.7)); placa('plast2',redondo(.4,.4,.05),.1,(gx-.05,gy,.7)); caja('acero',(.22,.2,.2),(gx-.08,gy+.02,.7))
for x in (-.13,.13): caja('metal',(.07,.34,.03),(gx-.05+x,gy+.46,.7),bev=0)
placa('cepillo',redondo(.17,2.3,.08),.13,(3.22,-.3,.6),(0,0,R(4))); placa('cepillo',redondo(.25,.62,.09),.12,(3.13,1.0,.6),(0,0,R(4)))   # cepillo de dientes
for i in range(8): caja('metalf',(.17,.035,.3),(3.16-.007*i,.77+.066*i,.75),(0,0,R(4)),0)
tubo('metalf',[(-3.32,-1.1,.7),(-3.32,1.0,.7),(-3.25,1.3,.7),(-3.09,1.25,.7),(-3.09,-.95,.7),(-3.17,-1.2,.7),(-3.25,-1.0,.7),(-3.23,.85,.7)],.028)   # clip
# papas escondidas: 7
PAPAS=[(-3.0,1.75,58),(-.08,3.35,82),(3.0,2.15,-70),(2.95,-1.85,38),(-.42,-2.72,-14),(-2.45,-4.02,-14),(1.35,-3.95,20)]
for i,(x,y,g) in enumerate(PAPAS): caja('papa',(1.02+.12*(i%3),.2,.2),(x,y,-.35),(R(20*i),0,R(g)),.02)
# ---------- cámara y salida ----------
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=14.0; c.clip_end=100; o=bpy.data.objects.new('c',c); co.objects.link(o); o.location=(0,1.08,20); sc.camera=o
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_adaptive_sampling=False; cy.use_denoising=False; cy.max_bounces=0; cy.transparent_max_bounces=1024; cy.volume_bounces=0; cy.volume_biased=True; cy.filter_width=1.2
sc.view_settings.view_transform='Standard'; sc.render.resolution_x=W; sc.render.resolution_y=W*5//4; sc.render.image_settings.file_format='PNG'; sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
