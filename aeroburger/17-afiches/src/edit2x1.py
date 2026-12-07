"""Cambia «MIÉRCOLES, JUEVES Y VIERNES» por «LUNES Y MARTES» en el afiche 2x1 del cliente y re-centra la línea (icono + texto)."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC,OUT,FONT=sys.argv[1:4]
src=Image.open(SRC).convert('RGB'); A=np.asarray(src).astype(np.float32); G=A.mean(2)
INK=np.array([50,48,46],np.float32); BGL=205.0
X0,X1,Y0,Y1=115,968,1747,1815
def uf(a,n):
    k=np.ones(n)/n; return np.stack([np.convolve(np.pad(a[:,c],(n//2,n-1-n//2),mode='edge'),k,'valid') for c in range(3)],1)
top=uf(A[Y0-4:Y0].mean(0)[X0:X1],41); bot=uf(A[Y1:Y1+2].mean(0)[X0:X1],41)
t=np.linspace(0,1,Y1-Y0)[:,None,None]; B=A.copy(); B[Y0:Y1,X0:X1]=top[None]*(1-t)+bot[None]*t
# alfa de tinta del icono + «VÁLIDO SOLO»
PX0,PX1=130,446; patch=np.clip((BGL-G[Y0:Y1,PX0:PX1])/(BGL-INK.mean()),0,1)
f=ImageFont.truetype(FONT,44); TR=0.6
words=(sys.argv[4] if len(sys.argv)>4 else 'LUNES Y MARTES').split(); SP=13
def width():
    w=0
    for i,wd in enumerate(words):
        w+=sum(f.getlength(c)+TR for c in wd)-TR+(SP if i<len(words)-1 else 0)
    return w
TX0=457-137  # inicio del texto nuevo relativo al icono (mismo espacio que el original)
gw=TX0+width(); gx=round(540-gw/2)   # x del icono
dx=gx-137
al=np.zeros(G.shape,np.float32); al[Y0:Y1,PX0+dx:PX1+dx]=patch
L=Image.new('L',src.size,0); d=ImageDraw.Draw(L); bb=f.getbbox('H'); x=gx+TX0; y=1765-bb[1]
for i,wd in enumerate(words):
    for c in wd: d.text((x,y),c,font=f,fill=255); x+=f.getlength(c)+TR
    x+=SP-TR
L=np.asarray(L.filter(ImageFilter.GaussianBlur(0.3))).astype(np.float32)/255
al=np.maximum(al,L)[...,None]
B=B*(1-al)+INK*al
Image.fromarray(np.clip(B,0,255).astype(np.uint8)).save(OUT,quality=95)
print('icono x',gx,'fin texto',round(x))
