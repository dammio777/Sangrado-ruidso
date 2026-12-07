"""Reel «Así se arma tu vuelo»: cocina (WA0025 con súper-resolución) + servida en la terraza (WA0023) + cierre.
Uso: python reel_arma.py dir_cocina dir_mesa salida.mp4 | stills dir_cocina dir_mesa t1 t2..."""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageFilter
from fx import *
W,H,FPS=1080,1920,30; INK=(247,240,230,255); SOFT=(247,240,230,170); AMB=(233,161,59,255); BG=(14,11,9,255)
HI=sys.argv[2] if sys.argv[1]=='stills' else sys.argv[1]
NA=len(os.listdir(HI)); TA=NA/FPS            # 17.0 s de cocina
HB=sys.argv[3] if sys.argv[1]=='stills' else sys.argv[2]
NB=len(os.listdir(HB))
TB=NB/FPS; T0B=TA; T0C=TA+TB; DUR=T0C+3.0
fH=font('disp',92); fH2=font('disp',92); fM=font('disp',64); fS=font('med',36); fSm=font('semi',28)
logo=Image.open('../06-nuevo/assets/logo_crop.png').convert('RGBA'); logo.thumbnail((300,300),Image.LANCZOS)
_m=Image.new('L',logo.size,0); ImageDraw.Draw(_m).ellipse((4,4,logo.width-5,logo.height-5),255); logo.putalpha(Image.fromarray(np.minimum(np.asarray(logo.getchannel('A')),np.asarray(_m))))
gy=np.linspace(0,1,H)[:,None]
def grad(top=True,amt=.55,span=.32):
    a=np.clip(1-gy/span,0,1)**1.6 if top else np.clip((gy-(1-span))/span,0,1)**1.6
    g=np.zeros((H,W,4),np.uint8); g[...,3]=(a*255*amt).astype(np.uint8).repeat(W,1); return Image.fromarray(g)
GT=grad(True); GB=grad(False,.6,.3)
def fade(t,a,b,fi=.3,fo=.3): return min(1,max(0,(t-a)/fi))*min(1,max(0,(b-t)/fo))
def shadowtext(im,s,f,cx,y,col,al,tr=0):
    if al<=0: return
    L=Image.new('RGBA',im.size,(0,0,0,0)); text(L,s,f,cx,y,(0,0,0,150),al,tr); L=L.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(L); text(im,s,f,cx,y,col,al,tr)
def kitchen(t):
    i=min(NA-1,int(t*FPS)); im=Image.open(f'{HI}/{i+1:04d}.png').convert('RGBA')
    im.alpha_composite(GT); im.alpha_composite(GB)
    a=fade(t,0.15,3.2); shadowtext(im,'Así se arma',fH,540,300,INK,a,-2); shadowtext(im,'tu próximo vuelo',fH2,540,400,AMB,fade(t,0.45,3.2),-2)
    shadowtext(im,'Doble carne, doble queso',fM,540,1700,INK,fade(t,2.0,5.4),-1)
    shadowtext(im,'Empacada para despegar',fM,540,1700,INK,fade(t,5.7,8.9),-1)
    shadowtext(im,'Lista para despegar',fM,540,1700,INK,fade(t,9.3,12.9),-1)
    shadowtext(im,'Con papas al lado',fM,540,1700,INK,fade(t,13.2,16.9),-1)
    return im
BGI=Image.new('RGBA',(W,H),BG)
def table(u):
    i=min(NB-1,int(u*FPS)); im=Image.open(f'{HB}/{i+1:04d}.png').convert('RGBA').resize((W,H),Image.LANCZOS)
    im.alpha_composite(GT); im.alpha_composite(GB)
    shadowtext(im,'Directo a tu mesa',fH,540,330,INK,fade(u,0.2,TB+1),-2)
    shadowtext(im,'Terraza al aire libre · Santa Elena',fS,540,1700,INK,fade(u,0.6,TB+1))
    return im
def end(u):
    im=BGI.copy(); b=ease(u/0.6)
    L=logo.copy(); L.putalpha(L.getchannel('A').point(lambda v:int(v*b))); im.alpha_composite(L,(540-L.width//2,int(620+(1-b)*60)))
    text(im,'Te esperamos',fH,540,1100,INK,fade(u,0.3,9),-2); text(im,'en Santa Elena',fH,540,1200,AMB,fade(u,0.45,9),-2)
    text(im,'Terraza al aire libre · Petfriendly',fS,540,1300,SOFT,fade(u,0.7,9)); text(im,'@aero.burger',fSm,540,H-200,SOFT,fade(u,0.9,9),1)
    return im
def frame(t):
    if t<T0B: return kitchen(t).convert('RGB')
    if t<T0C:
        im=table(t-T0B)
        x=1-min(1,(t-T0B)/0.25)
        if x>0: im=Image.blend(im,kitchen(TA-1/FPS),x)
        return im.convert('RGB')
    im=end(t-T0C); x=1-min(1,(t-T0C)/0.3)
    if x>0: im=Image.blend(im,table(TB-1/FPS),x)
    return im.convert('RGB')
if __name__=='__main__':
    if sys.argv[1]=='stills':
        for t in map(float,sys.argv[4:]): frame(t).save(f'/tmp/claude-0/-home-user-Sangrado-ruidso/0b5a8461-eb45-580e-9088-2514990f7124/scratchpad/a_{t}.jpg',quality=85)
    else:
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',sys.argv[3]],stdin=subprocess.PIPE)
        for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait(); print('dur',DUR)
