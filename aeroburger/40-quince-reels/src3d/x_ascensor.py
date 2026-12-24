"""Ascensor visto desde adentro: marco (con el hueco transparente) y puertas cerradas.   python x_ascensor.py carpeta escala% muestras"""
from base import *; import rueda, json
from bpy_extras.object_utils import world_to_camera_view as wv
out,esc,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); os.makedirs(out,exist_ok=True)
A_,H_=4.3,7.0                                               # hueco
ac=metal((.62,.63,.66),.30,.30); os_=metal((.30,.31,.33),.34,.3); ne=mat((.012,.012,.014),.25,Coat_Weight=.5); ma=madera(.12,.0,(.5,.5),.9,.36,.9,'mesa_recta.jpg')
for s in (-1,1): caja((s*(A_/2+1.6),.05,4.0),(3.2,.30,H_+12),ac,.05); caja((s*(A_/2+.06),-.13,H_/2-.05),(.12,.12,H_+.1),os_,.03)
caja((0,.05,H_+3),(A_+.01,.30,6),ac,.05); caja((0,-.13,H_+.06),(A_+.24,.12,.12),os_,.03)
for s in (-1,1): caja((s*4.3,-3,3.),(.2,8,H_+12),ac,.05); cil((s*4.0,-6,2.7),(s*4.0,.0,2.7),.09,os_)
caja((0,-3,-.12),(8,8.4,.24),mat((.035,.035,.04),.18,Coat_Weight=.7,ruido=3,var=.5),0); caja((0,.05,-.04),(A_,.6,.12),os_,.02)
pa=caja((0,-.16,H_+1.15),(3.5,.12,1.25),ne,.08)              # pantalla
bt=[]; caja((A_/2+.56,-.14,3.15),(.78,.08,4.0),os_,.06)
for i in range(5): x,z=A_/2+.56,1.75+.70*i; cil((x,-.17,z),(x,-.24,z),.24,ac,48,bis=.03); t=texto(str(i+1),.26,ne,(x,-.246,z),(pi/2,0,0),'Bold',.004,0); bt.append((x,-.25,z))
PU=[]
for s in (-1,1):
    p=caja((s*(A_/4+.1),.30,H_/2),(A_/2-.008+.2,.12,H_+.3),ac,.02); PU.append(p); PU.append(caja((s*A_/4,.235,H_/2+.2),(A_/2-.62,.02,H_-1.5),os_,.01))
luz((0,-3.2,10.2),5,520,(0,-.5,2),(1,.97,.92),2.5); luz((-3,-7,8),4,260,(0,0,3),(.85,.92,1)); luz((0,-8,2),5,120,(0,0,2),(1,.85,.7)); mundo((.55,.58,.62),.35)
c=camara((0,-15.5,4.05),(0,0,4.05),49.); c.data.shift_y=0; rueda.ajusta(N,esc,.03); r=sc.render; r.image_settings.color_mode='RGBA'; r.film_transparent=True
bpy.context.view_layer.update(); P=lambda q:(lambda v:(round(v.x*1080,2),round((1-v.y)*1920,2)))(wv(sc,c,V(q)))
json.dump(dict(hueco=[P((-A_/2,-.1,H_)),P((A_/2,-.1,0))],puerta=[P((-A_/2,.24,H_)),P((A_/2,.24,0))],pantalla=[P((-1.75,-.22,H_+1.775)),P((1.75,-.22,H_+.525))],botones=[P(q) for q in bt],r=P((.24+A_/2+.56,-.25,1.75))[0]-P((A_/2+.56,-.25,1.75))[0]),open(out+'/ascensor.json','w'))
r.filepath=os.path.abspath(out)+'/asc_cerrado.png'; bpy.ops.render.render(write_still=True)
for p in PU: p.hide_render=True
r.filepath=os.path.abspath(out)+'/asc_marco.png'; bpy.ops.render.render(write_still=True)
