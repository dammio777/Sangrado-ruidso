"""Montaje de los Reels con video (cuadros con súper-resolución) + textos + cierre.
Uso: python reel_gen.py <reel> salida.mp4   |   python reel_gen.py <reel> stills t1 t2 ...   (en stills usa cuadros de baja si falta la alta)"""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageFilter
from fx import *
SCR='/tmp/claude-0/-home-user-Sangrado-ruidso/0b5a8461-eb45-580e-9088-2514990f7124/scratchpad'
W,H,FPS=1080,1920,30; INK=(247,240,230,255); SOFT=(247,240,230,175); AMB=(233,161,59,255); BG=(14,11,9,255); DK=(26,18,10,255)
fH=font('disp',92); fM=font('disp',64); fS=font('med',36); fSm=font('semi',28)
R=f'{SCR}/reels'
# segmento: (dir, primer cuadro 1-based, último, [(texto, 'top1'|'top2'|'bot'|'bot2', t0, t1)])  — tiempos relativos al segmento
SPEC={
 'fuego':[(f'{R}/fuego/a_cruda',1,60,[('Del fuego','top1',0.1,3.4),('a tu mesa','top2',0.35,3.4)]),
          (f'{R}/fuego/b_plancha',1,120,[('Directo a la plancha','bot',0.2,3.9)]),
          (f'{R}/fuego/c_chisporrotea',1,48,[('Bien dorada','bot',0.1,1.55)]),
          (f'{R}/fuego/d_queso',1,90,[('Queso derretido encima','bot',0.1,2.95)]),
          (f'{SCR}/sr19',46,165,[('Se arma al momento','bot',0.1,3.9)]),
          (f'{SCR}/sr19',166,271,[('Empacada para despegar','bot',0.1,3.45)]),
          (f'{R}/fuego/f_ventanilla',1,135,[('Lista en la ventanilla','bot',0.1,4.4)]),
          (f'{SCR}/sr23',1,163,[('Directo a tu mesa','top1',0.2,9),('Terraza al aire libre · Santa Elena','bot2',0.6,9)])],
 'platos':[(f'{R}/platos/a_plancha',1,103,[('Nuevo en la carta','top1',0.1,3.4),('Chuzo de pollo','top2',0.35,3.4)]),
           (f'{R}/platos/b_ensalada',1,165,[('Servido al momento','bot',0.2,5.4)]),
           (f'{R}/platos/c_mesa',1,192,[('Chuzo de pollo','bot',0.2,6.3),('Con papas, ensalada y arepa','bot2',0.45,6.3)]),
           (f'{R}/platos/d_patacones',1,83,[('Y de aeroentrada…','top1',0.05,2.75),('Canasta de patacones','bot',0.2,2.75)])],
 'llegas':[(f'{R}/llegas/a_carretera',1,173,[('POV: vas para','top1',0.1,5.7),('Aero Burger','top2',0.35,5.7)]),
           (f'{R}/llegas/b_llegada',1,210,[('Ya casi…','bot',0.3,2.7),('¿Ves el avión?','bot',2.85,4.25),('Ahí está','bot',4.5,5.8),('Llegaste','bot',6.0,6.95)]),
           (f'{R}/llegas/c_local',1,295,[('Bienvenido a bordo','top1',0.2,4.6),('Terraza al aire libre','bot',4.9,9.7),('Petfriendly','bot2',5.2,9.7)])],
}
END={'fuego':('Te esperamos','en Santa Elena','Terraza al aire libre · Petfriendly'),
     'llegas':('Te esperamos','en Santa Elena','Terraza al aire libre · Petfriendly'),
     'platos':None}
REEL=sys.argv[1]; SEGS=SPEC[REEL]; PREVIEW=sys.argv[2]=='stills'
lens=[(b-a+1)/FPS for _,a,b,_ in SEGS]; starts=np.cumsum([0]+lens); TV=starts[-1]; TEND=3.2; DUR=TV+TEND
logo=Image.open('../06-nuevo/assets/logo_crop.png').convert('RGBA'); logo.thumbnail((300,300),Image.LANCZOS)
_m=Image.new('L',logo.size,0); ImageDraw.Draw(_m).ellipse((4,4,logo.width-5,logo.height-5),255); logo.putalpha(Image.fromarray(np.minimum(np.asarray(logo.getchannel('A')),np.asarray(_m))))
gy=np.linspace(0,1,H)[:,None]
def grad(top,amt,span):
    a=np.clip(1-gy/span,0,1)**1.6 if top else np.clip((gy-(1-span))/span,0,1)**1.6
    g=np.zeros((H,W,4),np.uint8); g[...,3]=(a*255*amt).astype(np.uint8).repeat(W,1); return Image.fromarray(g)
GT=grad(True,.55,.3); GB=grad(False,.6,.3)
def fade(t,a,b,fi=.25,fo=.25): return min(1,max(0,(t-a)/fi))*min(1,max(0,(b-t)/fo))
def st(im,s,f,y,col,al,tr=0):
    if al<=0: return
    L=Image.new('RGBA',im.size,(0,0,0,0)); text(L,s,f,540,y,(0,0,0,150),al,tr); L=L.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(L); text(im,s,f,540,y,col,al,tr)
POS={'top1':(300,fH,INK,-2),'top2':(400,fH,AMB,-2),'bot':(1650,fM,INK,-1),'bot2':(1720,fS,INK,0)}
def getframe(d,i):
    p=f'{d}/hi/{i:04d}.png' if os.path.isdir(d+'/hi') else f'{d}/{i:04d}.png'
    if not os.path.exists(p):
        if not PREVIEW: raise SystemExit('falta '+p)
        p=f'{d}/lo/{i:04d}.png'
    im=Image.open(p).convert('RGBA'); return im if im.size==(W,H) else im.resize((W,H),Image.LANCZOS)
def vid(t):
    k=min(len(SEGS)-1,int(np.searchsorted(starts,t,side='right')-1)); d,a,b,caps=SEGS[k]; u=t-starts[k]
    im=getframe(d,min(b,a+int(u*FPS))); im.alpha_composite(GT); im.alpha_composite(GB)
    for s,pos,t0,t1 in caps:
        y,f,c,tr=POS[pos]; st(im,s,f,y,c,fade(u,t0,t1),tr)
    return im
BGI=Image.new('RGBA',(W,H),BG)
PS=[card(Image.open('assets/patacones_c.jpg'),400,540,22),card(Image.open('assets/chuzo_a.jpg'),400,540,22)]
def end(u):
    im=BGI.copy(); b=ease(u/0.6)
    if END[REEL]:
        t1,t2,sub=END[REEL]
        L=logo.copy(); L.putalpha(L.getchannel('A').point(lambda v:int(v*b))); im.alpha_composite(L,(540-L.width//2,int(620+(1-b)*60)))
        text(im,t1,fH,540,1100,INK,fade(u,0.3,99),-2); text(im,t2,fH,540,1200,AMB,fade(u,0.45,99),-2)
        text(im,sub,fS,540,1300,SOFT,fade(u,0.7,99)); text(im,'@aero.burger',fSm,540,H-200,SOFT,fade(u,0.9,99),1)
    else:
        k1=ease(u/0.7); k2=ease((u-0.12)/0.7)
        put(im,*PS[0],305,700+(1-k1)*1300,rot=-4); put(im,*PS[1],775,700+(1-k2)*1300,rot=4)
        a=fade(u,0.5,99); text(im,'1 · Patacones',fSm,305,1040,SOFT,a,1); text(im,'2 · Chuzo',fSm,775,1040,SOFT,a,1)
        text(im,'¿Cuál pides primero?',font('disp',76),540,1230,INK,a,-1.5); text(im,'Comenta 1 o 2',fS,540,1305,AMB,fade(u,0.8,99))
        L=logo.copy(); L.thumbnail((220,220)); L.putalpha(L.getchannel('A').point(lambda v:int(v*fade(u,1.0,99)))); im.alpha_composite(L,(540-L.width//2,1420))
        text(im,'Santa Elena · @aero.burger',fSm,540,H-170,SOFT,fade(u,1.0,99),1)
    return im
def frame(t):
    if t<TV: return vid(t).convert('RGB')
    im=end(t-TV); x=1-min(1,(t-TV)/0.3)
    if x>0: im=Image.blend(im,vid(TV-1/FPS),x)
    return im.convert('RGB')
if __name__=='__main__':
    if PREVIEW:
        for t in map(float,sys.argv[3:]): frame(t).save(f'{SCR}/g_{REEL}_{t}.jpg',quality=85)
    else:
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
        for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait(); print(REEL,'dur',round(DUR,2))
