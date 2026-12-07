"""Reel «Dos nuevos en la carta» (1080x1920, 30 fps). Fotos enteras, sin zoom. Uso: python reel_nuevos.py salida.mp4"""
import sys, subprocess, numpy as np
from PIL import Image
from fx import *
W,H,FPS=1080,1920,30; BG=(14,11,9,255); INK=(247,240,230,255); SOFT=(247,240,230,160); AMB=(233,161,59,255); DK=(26,18,10,255)
A='assets/'
let=card(Image.open(A+'letrero.jpg'),700,940); pat=card(Image.open(A+'patacones_c.jpg'),800,1070); chu=card(Image.open(A+'chuzo_a.jpg'),800,1070)
pat_s=card(Image.open(A+'patacones_c.jpg'),400,540,22); chu_s=card(Image.open(A+'chuzo_a.jpg'),400,540,22)
logo=Image.open('../06-nuevo/assets/logo_crop.png').convert('RGBA'); logo.thumbnail((240,240),Image.LANCZOS)
from PIL import ImageDraw as _D
_m=Image.new('L',logo.size,0); _D.Draw(_m).ellipse((4,4,logo.width-5,logo.height-5),255); logo.putalpha(Image.fromarray(np.minimum(np.asarray(logo.getchannel('A')),np.asarray(_m))))
fT=font('disp',96); fT2=font('disp',76); fS=font('med',38); fSm=font('semi',28); fP=font('disp',26); fB=font('disp',84)
bgimg=Image.new('RGBA',(W,H),BG)
g=np.zeros((H,W,4),np.uint8); yy,xx=np.mgrid[0:H,0:W]; r=np.hypot(xx-540,yy-760)/1300
g[...,0]=255;g[...,1]=200;g[...,2]=130;g[...,3]=(np.clip(1-r,0,1)**2*22).astype(np.uint8); bgimg.alpha_composite(Image.fromarray(g))
DUR=13.5
def frame(t):
    im=bgimg.copy()
    # Escena 1 (0–3.0): letrero
    if t<3.4:
        k=ease(t/0.9); out=eio((t-3.0)/0.4)
        put(im,*let,540,860+(1-k)*500-out*0,alpha=(1-out)*min(1,t/0.35),rot=(1-k)*-4)
        text(im,'Algo nuevo',fT,540,1480,INK,min(1,max(0,(t-0.5)/0.4))*(1-out),-2)
        text(im,'despegó en la carta',fT2,540,1570,AMB,min(1,max(0,(t-0.8)/0.4))*(1-out),-1)
    # Escenas 2 y 3: platos
    for c,t0,name,tag,desc in [(pat,3.2,'Canasta de patacones','AEROENTRADA','Para compartir antes del despegue.'),(chu,6.6,'Chuzo de pollo','EN LA CARTA','Con papas, ensalada y arepa.')]:
        u=t-t0
        if -0.1<u<3.8:
            k=ease(u/0.8); out=eio((u-3.4)/0.4)
            x=540+(1-k)*900-out*900
            put(im,*c,x,820,alpha=1,rot=(1-k)*6+out*-6)
            a=min(1,max(0,(u-0.45)/0.35))*(1-out)
            pill(im,'NUEVO',fP,110,250,AMB,DK,a); text(im,tag,fSm,970,244,SOFT,a,5,'r')
            text(im,name,fB if len(name)<16 else fT2,540,1480,INK,min(1,max(0,(u-0.6)/0.35))*(1-out),-2)
            text(im,desc,fS,540,1550,SOFT,min(1,max(0,(u-0.8)/0.35))*(1-out))
    # Escena 4 (10.4–13.5): cierre
    u=t-10.4
    if u>-0.05:
        k1=ease(u/0.7); k2=ease((u-0.12)/0.7)
        put(im,*pat_s,305,770+(1-k1)*1300,rot=-4)
        put(im,*chu_s,775,770+(1-k2)*1300,rot=4)
        a=min(1,max(0,(u-0.6)/0.4))
        text(im,'¿Cuál pides primero?',fT2,540,1300,INK,a,-1.5)
        text(im,'Comenta 1 o 2',fS,540,1375,AMB,min(1,max(0,(u-0.9)/0.4)))
        b=min(1,max(0,(u-1.1)/0.4))
        if b>0:
            L=logo.copy(); L.putalpha(L.getchannel('A').point(lambda v:int(v*b))); im.alpha_composite(L,(540-L.width//2,1500))
        text(im,'1 · Patacones',fSm,305,1110,SOFT,a,1); text(im,'2 · Chuzo',fSm,775,1110,SOFT,a,1)
        text(im,'Santa Elena · @aero.burger',fSm,540,H-170,SOFT,b,1)
    return im.convert('RGB')
if __name__=='__main__':
    if sys.argv[1]=='stills':
        for t in map(float,sys.argv[2:]): frame(t).save(f'/tmp/claude-0/-home-user-Sangrado-ruidso/0b5a8461-eb45-580e-9088-2514990f7124/scratchpad/n_{t}.jpg',quality=85)
    else:
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
        for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait()
