"""8 · Adivina el hamburguesa: un muro de cubos que va girando de color liso a foto. El centro se queda para el final."""
from base import *
import random
DUR=16.; N=8; MUEVE=[]; AJ=dict(um=.08); K=10
rg=random.Random(3); ORD=sorted([(f,c) for f in range(K) for c in range(K)],key=lambda p:-hypot(p[0]-5.2,p[1]-4.6)+rg.uniform(-1.3,1.3)); QUEDAN=22
TT={}
for i,p in enumerate(ORD[:-QUEDAN]): u=i/(K*K-QUEDAN-1); TT[p]=.55+10.2*(.80*u+.20*u*u)
for i,p in enumerate(ORD[-QUEDAN:]): TT[p]=11.45+.035*hypot(p[0]-5,p[1]-4.5)*3+rg.uniform(0,.05)
def pct(t): return sum(1 for a in TT.values() if t>=a+.30)/(K*K)
def arma():
    global CU,CAM
    im=bpy.data.images.load(os.path.abspath(AS+'t/burger.jpg')); w,h=im.size; px=np.empty(w*h*4,'f4'); im.pixels.foreach_get(px); px=px.reshape(h,w,4)[...,:3]
    mf=mat((1,1,1),.25,n='cubofoto',Coat_Weight=.25,Coat_Roughness=.12); n=Nodo(mf); i=n.img(AS+'t/burger.jpg'); n.p.inputs['Base Color'].default_value=(.02,.02,.02,1); n.l(i.outputs[0],n.p.inputs['Emission Color']); n.p.inputs['Emission Strength'].default_value=.96
    mc=mat((1,1,1),.35,n='liso',Coat_Weight=.4,Coat_Roughness=.15); n=Nodo(mc); oi=n.n('ShaderNodeObjectInfo'); n.l(oi.outputs['Color'],n.p.inputs['Base Color']); n.l(oi.outputs['Color'],n.p.inputs['Emission Color']); n.p.inputs['Emission Strength'].default_value=.42
    ml=mat((.10,.035,.14),.4,Coat_Weight=.4); CU={}
    for f in range(K):
        for c in range(K):
            y0,y1=h-(f+1)*h//K,h-f*h//K; col=px[y0:y1,c*w//K:(c+1)*w//K].reshape(-1,3).mean(0); lin=np.where(col<=.04045,col/12.92,((col+.055)/1.055)**2.4)
            s=.488; P=[(x,y,z) for x in (-s,s) for y in (-s,s) for z in (-s,s)]; me=bpy.data.meshes.new('cu')
            # caras: frente(-y) liso, derecha(+x) foto, las demás oscuras
            Fc=[(0,4,5,1),(4,6,7,5),(6,2,3,7),(2,0,1,3),(1,5,7,3),(0,2,6,4)]; me.from_pydata(P,[],Fc); u=me.uv_layers.new()
            for m in (mc,mf,ml): me.materials.append(m)
            for k,p in enumerate(me.polygons): p.material_index=(0,1,2,2,2,2)[k]
            for k,(a,b) in enumerate(((0,0),(1,0),(1,1),(0,1))): e=.012; u.data[4+k].uv=((c+e+(1-2*e)*a)/K,1-(f+1-e-(1-2*e)*b)/K)
            o=obj(me,None,((c-(K-1)/2),0,(K-1)/2-f+.05)); bisel(o,.028,3); o.color=(*[float(x) for x in lin],1); CU[(f,c)]=o
    plano(60,60,mat((.035,.018,.05),.22,Coat_Weight=.5,Coat_Roughness=.15),(0,0,-K/2-.02)); plano(80,60,mat((.11,.045,.16),.8,ruido=.8,var=.25),(0,9,10),(pi/2,0,0))
    luz((-7,-9,9),5,700,(0,0,0),(1,.86,.95)); luz((8,-7,2),3,330,(0,0,0),(.72,.40,1)); luz((0,7,-3),12,900,(0,9,4),(.75,.25,1),1.5); mundo((.42,.30,.55),.45)
    CAM=camara((0,-29.5,1.3),(0,0,.62),49.5); MUEVE.extend(CU.values())
def cuadro(t):
    for (f,c),o in CU.items():
        a=TT[(f,c)]; d=t-a; x0,z0=c-(K-1)/2,(K-1)/2-f+.05; u=s5(.12,.62,d); s=sin(pi*q01(d/.74))**1.2 if 0<d<.74 else 0
        on=max(0,1-abs((t-12.95)*7-hypot(f-5,c-4.5))/1.3) if 12.6<t<14.2 else 0        # onda final
        o.location=(x0,-1.55*s-.55*on,z0); o.rotation_euler=(0,0,-pi/2*u); q=1-.10*s; o.scale=(q,q,q)
