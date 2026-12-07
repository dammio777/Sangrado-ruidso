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
