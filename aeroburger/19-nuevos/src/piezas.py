"""Carrusel «Nuevo en la carta» (portada y cierre 1080x1350) e historias del letrero y la pared (1080x1920), tema claro y oscuro."""
import numpy as np
from PIL import Image
from fx import *
A='assets/'
logo=Image.open('../06-nuevo/assets/logo_crop.png').convert('RGBA'); logo.thumbnail((200,200),Image.LANCZOS)
_m=Image.new('L',logo.size,0); ImageDraw.Draw(_m).ellipse((3,3,logo.width-4,logo.height-4),255); logo.putalpha(Image.fromarray(np.minimum(np.asarray(logo.getchannel('A')),np.asarray(_m))))
def base(W,H,dark):
    bg=(14,11,9,255) if dark else (239,232,222,255); im=Image.new('RGBA',(W,H),bg)
    yy,xx=np.mgrid[0:H,0:W]; r=np.hypot(xx-W/2,yy-H*.4)/1400; g=np.zeros((H,W,4),np.uint8)
    g[...,:3]=(255,200,130) if dark else (255,252,246); g[...,3]=(np.clip(1-r,0,1)**2*(22 if dark else 90)).astype(np.uint8); im.alpha_composite(Image.fromarray(g)); return im
def pal(dark): return ((247,240,230,255),(247,240,230,160)) if dark else ((59,50,41,255),(59,50,41,150))
AMB=(233,161,59,255); DK=(26,18,10,255)
P=Image.open(A+'patacones_c.jpg'); C=Image.open(A+'chuzo_a.jpg')
for dark in (False,True):
    INK,SOFT=pal(dark); tn='negro' if dark else 'blanco'
    # Portada
    im=base(1080,1350,dark)
    put(im,*card(P,400,540,24),330,560,rot=6); put(im,*card(C,400,540,24),750,580,rot=-6)
    pill(im,'NUEVO',font('disp',26),110,150,AMB,DK)
    text(im,'Nuevo en la carta',font('disp',96),540,1000,INK,1,-3)
    text(im,'Dos platos recién aterrizados',font('med',38),540,1068,SOFT)
    f=font('semi',32); s='Desliza para verlos  →'; w=f.getlength(s)+70
    L=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(L).rounded_rectangle((540-w/2,1130,540+w/2,1200),35,fill=AMB); im.alpha_composite(L); text(im,s,f,540,1176,DK)
    text(im,'Santa Elena · @aero.burger',font('semi',26),540,1290,SOFT,1,1)
    im.convert('RGB').save(f'out/{tn}_0_portada.jpg',quality=93)
    # Cierre
    im=base(1080,1350,dark)
    text(im,'ÚLTIMA PARADA',font('semi',24),540,150,SOFT,1,5)
    text(im,'¿Cuál pides primero?',font('disp',84),540,250,INK,1,-2)
    put(im,*card(P,380,500,24),300,640,rot=-3); put(im,*card(C,380,500,24),780,640,rot=3)
    for x,n,l in [(300,'1','Patacones'),(780,'2','Chuzo')]:
        L=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(L).ellipse((x-40,920,x+40,1000),fill=AMB); im.alpha_composite(L)
        text(im,n,font('disp',46),x,977,DK); text(im,l,font('semi',32),x,1050,INK)
    text(im,'Comenta el número  👇',font('disp',52),540,1170,AMB,1,-1) if False else text(im,'Comenta el número',font('disp',52),540,1170,AMB,1,-1)
    text(im,'Y guarda el post para tu próximo vuelo',font('med',34),540,1230,SOFT)
    im.convert('RGB').save(f'out/{tn}_3_cierre.jpg',quality=93)
    # Historias: letrero y pared
    for nm,src,t1,t2,sub in [('letrero','letrero.jpg','Motores encendidos','Te esperamos en Santa Elena','Terraza al aire libre · Petfriendly'),
                             ('pared','pared.jpg','Cada rincón','tiene su historia','Ven a conocerlo en Santa Elena')]:
        im=base(1080,1920,dark); ph=Image.open(A+src)
        c=card(ph,860,1040 if nm=='letrero' else 900,30); cy=900 if nm=='letrero' else 860; put(im,*c,540,cy)
        text(im,t1,font('disp',84),540,1565 if nm=='letrero' else 1380,INK,1,-2)
        text(im,t2,font('disp',84 if nm=='pared' else 52),540,1645 if nm=='letrero' else 1475,AMB if nm=='pared' else SOFT,1,-2 if nm=='pared' else -1)
        text(im,sub,font('med',36),540,1725 if nm=='letrero' else 1555,SOFT)
        L=logo.copy(); im.alpha_composite(L,(540-L.width//2,90))
        im.convert('RGB').save(f'out/{tn}_historia_{nm}.jpg',quality=93)
print('ok')
