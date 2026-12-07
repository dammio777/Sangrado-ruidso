"""Afiche «Abiertos esta semana» (lunes 7 a domingo 13 de diciembre, miércoles 9 cerrado). Historia 1080x1920 y feed 1080x1350, claro y oscuro."""
import numpy as np
from PIL import Image
from fx import *
import piezas_base as pb
AMB=(233,161,59,255); DK=(26,18,10,255)
PH=Image.open('assets/letrero.jpg')
for dark in (False,True):
    INK,SOFT=pb.pal(dark); tn='negro' if dark else 'blanco'
    for fmt,(W,H) in (('story',(1080,1920)),('feed',(1080,1350))):
        im=pb.base(W,H,dark); st=fmt=='story'
        Y=dict(tag=440,t1=600,t2=725,c=850,date=1030,cy=1365,cmw=440,cmh=500,info=1700,h=1760) if st else dict(tag=150,t1=300,t2=420,c=540,date=715,cy=960,cmw=320,cmh=360,info=1245,h=1300)
        if st: L=pb.logo.copy(); im.alpha_composite(L,(540-L.width//2,150))
        text(im,'7 AL 13 DE DICIEMBRE',font('semi',28),540,Y['tag'],SOFT,1,6)
        text(im,'Abiertos',font('disp',150 if st else 130),540,Y['t1'],INK,1,-5)
        text(im,'esta semana',font('disp',104 if st else 92),540,Y['t2'],AMB,1,-3)
        days=['L','M','M','J','V','S','D']; nums=['7','8','9','10','11','12','13']; r=54 if st else 50; gap=134 if st else 130; x0=540-gap*3; y=Y['c']
        Lr=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(Lr)
        OFF=2
        for i in range(7):
            if i==OFF: d.ellipse((x0+i*gap-r,y-r,x0+i*gap+r,y+r),outline=SOFT,width=4)
            else: d.ellipse((x0+i*gap-r,y-r,x0+i*gap+r,y+r),fill=AMB)
        im.alpha_composite(Lr)
        for i in range(7):
            text(im,days[i],font('disp',44),x0+i*gap,y+16,SOFT if i==OFF else DK); text(im,nums[i],font('semi',28),x0+i*gap,y+r+50,SOFT)
        Lx=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(Lx).line((x0+OFF*gap-r*.7,y+r*.7,x0+OFF*gap+r*.7,y-r*.7),fill=SOFT,width=5); im.alpha_composite(Lx)
        text(im,'Todos los días, menos el miércoles 9',font('med',38 if st else 34),540,Y['date'],INK)
        put(im,*card(PH,Y['cmw'],Y['cmh'],26),540,Y['cy'])
        text(im,'Santa Elena · Terraza al aire libre · Petfriendly',font('med',32 if st else 30),540,Y['info'],SOFT); text(im,'@aero.burger',font('semi',28 if st else 26),540,Y['h'],SOFT,1,1)
        im.convert('RGB').save(f'out/{tn}_semana_{fmt}.jpg',quality=93)
print('ok')
