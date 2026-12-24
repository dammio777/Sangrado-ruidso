"""Panel de 5 interruptores de cabina. Rinde cada paso del movimiento; en 2D se recorta cada interruptor del paso que toque.
python x_panel.py carpeta escala% muestras paso...    pasos: 0-5 = los 4 primeros bajando->subiendo (tapa cerrada) · 6-11 = se abre la tapa del quinto · 12-16 = sube el quinto"""
from base import *; import rueda, json
from bpy_extras.object_utils import world_to_camera_view as wv
out,esc,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); pasos=[int(x) for x in sys.argv[4:]]; os.makedirs(out,exist_ok=True)
gr=mat((.075,.082,.095),.55,ruido=26,var=.12,bump=.05); me=metal((.80,.80,.82),.20,.25); ne=mat((.015,.015,.017),.35); bl=mat((.95,.94,.90),.5,emi=(1,.98,.92),ef=.35); ro=mat((.70,.012,.012),.22,Coat_Weight=.7); am=mat((.95,.62,.02),.4)
W_,H_=12.8,13.; caja((0,.25,-H_/2),(W_,.5,H_),gr,.22)
caja((0,-.012,-.62),(9.4,.03,.012),bl,0); [cil((x,-.02,z),(x,.05,z),.15,me,6) for x in (-4.95,4.95) for z in (-.42,-H_+.42)]; [caja((x,-.045,z),(.20,.02,.035),ne,0,(0,R(35),0)) for x in (-4.95,4.95) for z in (-.42,-H_+.42)]
N_=['LETRERO','TERRAZA','BARRA','LÁMPARA','ANTOJO']; X=[-3.9,-1.95,0,1.95,3.9]; ZT=-2.75; PV=[]; LED=[]
for i,(n,x) in enumerate(zip(N_,X)):
    texto(n,.49,bl,(x,-.012,-1.13),(pi/2,0,0),'Bold',.006,0); l=mat((.05,.05,.05),.2,emi=(.10,1.,.35) if i<4 else (1.,.25,.05),ef=0); esfera(.13,l,(x,-.02,-1.62),24); torno([(.13,0),(.20,0),(.20,.05),(.13,.07)],me,40,(x,0,-1.62)).rotation_euler=(pi/2,0,0); LED.append(l)
    a=torno([(0,0),(.52,0),(.52,.10),(.44,.16),(.30,.16),(.30,.30),(.22,.34),(0,.34)],me,6 if 0 else 48,(x,0,ZT)); a.rotation_euler=(pi/2,0,0)
    pv=vacio((x,-.22,ZT)); PV.append(pv); k=torno([(0,-.05),(.115,-.05),(.12,.3),(.17,.95),(.20,1.12),(.17,1.26),(.09,1.33),(0,1.34)],me,48); hijo(k,pv)
    [setattr(o,'scale',(1.28,1.28,1.28)) for o in (a,pv)]
for i in range(1,5): caja(((X[i-1]+X[i])/2,-.01,-2.45),(.012,.02,3.4),bl,0)
# rayas amarillas y tapa roja del quinto
G=vacio((X[4],-.12,ZT+1.20)); g=[caja((s*.68,-.64,-1.2),(.10,1.25,2.45),ro,.04) for s in (-1,1)]+[caja((0,-1.27,-1.2),(1.46,.10,2.45),ro,.05),caja((0,-.66,-2.38),(1.46,1.25,.10),ro,.04)]; [hijo(o,G) for o in g]; cil((X[4]-.80,-.12,ZT+1.20),(X[4]+.80,-.12,ZT+1.20),.09,me)
for s in (-1,1):
    for q in range(9): caja((X[4]+s*.92,-.012,ZT-1.2+.28*q),(.13,.02,.15),am if q%2 else ne,0,(0,R(0),0))
luz((-6,-9,5),4,900,(0,0,-3),(1,.95,.88)); luz((7,-6,1),3,330,(0,0,-3),(.65,.8,1)); luz((0,-7,-11),4,130,(0,0,-4),(1,.6,.4)); mundo((.45,.5,.58),.4)
c=camara((0,-21.5,2.6),(0,0,-.05),42.); rueda.ajusta(N,esc,.04); r=sc.render; r.image_settings.color_mode='RGBA'; r.film_transparent=True
bpy.context.view_layer.update(); P=lambda q:(lambda v:(round(v.x*1080,2),round((1-v.y)*1920,2)))(wv(sc,c,V(q)))
json.dump(dict(cortes=[P(((X[i-1]+X[i])/2,0,-2.5))[0] for i in range(1,5)],led=[P((x,-.05,-1.62)) for x in X],pal=[P((x,-.3,ZT)) for x in X],arriba=P((0,0,0))[1],nom=[P((x,0,-1.13)) for x in X],bajo=P((0,0,-4.2))[1]),open(out+'/panel.json','w'))
A0,A1=R(124),R(44)                                           # abajo / arriba (90 = apunta a la cámara)
for k in pasos:
    u=[0,.12,.38,.70,.96,1.][min(k,5)]; v=[0,.10,.35,.68,.93,1.][min(5,max(0,k-6))] if k>=6 else 0; w=[.15,.45,.78,.97,1.][k-12] if k>=12 else 0
    for i,p in enumerate(PV): p.rotation_euler=(mix(A0,A1,u if i<4 else w),0,0)
    G.rotation_euler=(R(112)*v,0,0) if v else (0,0,0)
    for i,l in enumerate(LED): l.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=(9 if (u if i<4 else w)>.6 else 0)
    r.filepath=os.path.abspath(out)+f'/panel{k:02d}.png'; bpy.ops.render.render(write_still=True)
