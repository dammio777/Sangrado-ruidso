"""Las 3 maletas por fuera, alineadas al píxel con sus radiografías (misma cámara).   python x_maletas.py n salida.png ancho muestras"""
from base import *; import rueda
n,out,W,N=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); c=((.95,.62,.03),(.02,.42,.45),(.55,.045,.20))[n-1]
ca=mat(c,.30,ruido=14,var=.05,Coat_Weight=.5,Coat_Roughness=.12); ne=mat((.02,.02,.022),.45); me=metal((.8,.8,.82),.2,.2); w,h,d=7.4,9.2,2.4
def redonda(w,h,r,z,al,m,b):
    P=[(sx*(w/2-r)+r*cos(a0+pi/2*i/14),sy*(h/2-r)+r*sin(a0+pi/2*i/14)) for sx,sy,a0 in ((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)) for i in range(15)]; k=len(P); me_=bpy.data.meshes.new('r'); me_.from_pydata([(x,y,z-al/2) for x,y in P]+[(x,y,z+al/2) for x,y in P],[],[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]); return bisel(suave(obj(me_,m)),b,6)
redonda(w,h,.95,0,d,ca,.34); redonda(w+.05,h+.05,.96,0,.12,ne,.03)
for i in range(7): x=-2.7+.9*i; redonda(.42,h-1.55,.2,d/2,.16,ca,.07).location.x=x
for x in (-1.25,1.25): caja((x,4.72,-1.02),(.26,.75,.16),me,.04)
caja((0,5.14,-1.02),(3.1,.46,.42),ne,.12)
for x in (-2.75,2.75): cil((x,-4.98,-.65),(x,-4.98,-.35),.36,ne,48,bis=.08); cil((x,-4.98,-.7),(x,-4.98,-.3),.15,me,24); caja((x,-4.66,-.5),(.95,.5,.6),ne,.1)
for sx in (-1,1):
    for sy in (-1,1): e=esfera(.5,ne,(sx*(w/2-.55),sy*(h/2-.55),d/2-.30)); e.scale=(1,1,.62)
# etiqueta con el número
redonda(2.5,2.9,.3,d/2+.16,.10,mat((.95,.93,.88),.5),.03); t=texto(str(n),2.35,mat((.02,.02,.02),.5),(0,0,d/2+.215),(0,0,0),'ExtraBold',.012,.004)
luz((-6,7,11),5,1500,(0,0,0),(1,.96,.9)); luz((8,-3,8),4,500,(0,0,0),(.75,.85,1)); luz((0,-10,7),6,420,(0,0,0)); mundo((.6,.65,.72),.55)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=14.0; c.clip_end=100; o=bpy.data.objects.new('c',c); co.objects.link(o); o.location=(0,1.08,20); sc.camera=o; rueda.ajusta(N,100,.03); r=sc.render; r.resolution_x=W; r.resolution_y=W*5//4; r.film_transparent=True; r.image_settings.color_mode='RGBA'; r.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
