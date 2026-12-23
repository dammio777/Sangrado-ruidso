"""Saca de las cartas del sitio (assets/carta-original) la madera y las franjas, y arma la cinta crema, el logo y las estampillas con foto.
Uso: python src/texturas.py"""
import cv2,numpy as np,os,io
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
A=os.path.dirname(os.path.abspath(__file__))+'/../'; X=A+'assets/textura/'; os.makedirs(X,exist_ok=True)
lee=lambda n: cv2.imread(A+'assets/carta-original/'+n+'.webp')
def g(n,i,q): cv2.imwrite(X+n+'.webp',i,[cv2.IMWRITE_WEBP_QUALITY,q]); print(n,i.shape[:2],os.path.getsize(X+n+'.webp')//1024,'KB')
b=lee('burgers-2')
# madera: trozo limpio de arriba, en espejo para que repita sin costura
m=lee('bebidas')[44:156,40:860]; m=np.vstack([m,m[::-1]]); m=np.hstack([m,m[:,::-1]]).astype('f4'); m=(m-m.mean((0,1)))*1.9+np.array([14,12,12],'f4'); g('madera',np.clip(m,0,255).astype('u1'),93)
# franjas: la horizontal repite cada 900 px (8 franjas) y las de los lados cada 13 franjas
up=lambda i: cv2.resize(i,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4)
g('franja-h',up(b[0:28]),84); p=1600/14; y0=29; y1=y0+round(13*p); g('franja-i',up(b[y0:y1,0:28]),84); g('franja-d',up(b[y0:y1,872:900]),84)
# cinta crema: papel gastado, con más desgaste en las puntas
r=np.random.default_rng(7); H,W=220,1100; ru=lambda s: cv2.resize(r.random((max(2,int(H/s)),max(2,int(W/s)))).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)
n=.5*ru(1.3)+.3*ru(5)+.55*ru(34)+.45*ru(80); n=(n-n.mean())/n.std(); x=np.abs(np.linspace(-1,1,W))[None]; u=n-(x**3)*2.9+2.15
a=np.clip(u*2.2+.3,0,1)[...,None]; c=np.array([224,235,240],'f4')*a+np.array([112,116,118],'f4')*(1-a); g('cinta',np.clip(c+ru(2)[...,None]*8-4,0,255).astype('u1'),70)
# logo crema con fondo transparente (y la marca de agua, más chica)
l=cv2.cvtColor(cv2.imread(A+'assets/logo_sitio.png')[105:350,22:428],cv2.COLOR_BGR2GRAY); l=cv2.resize(l,None,fx=2.4,fy=2.4,interpolation=cv2.INTER_LANCZOS4).astype('f4'); al=np.clip((l-88)/80,0,1)*255
yy,xx=np.mgrid[:l.shape[0],:l.shape[1]]; al[np.hypot(xx/2.4+22-225,yy/2.4+105-225)>214]=0   # fuera las esquinas del círculo
g('logo',np.dstack([np.full(l.shape,v,'u1') for v in (224,236,241)]+[al.astype('u1')]),90)
# estampillas: papel crema con borde perforado y la foto completa del plato
f=TTFont(A+'assets/fuentes/libre-franklin-latin-700-normal.woff2'); f.flavor=None; o=io.BytesIO(); f.save(o)
for n in ('airbus','torre','gavilan','chuzo','patacones','jugos'):
    i=Image.open(A+f'assets/platos/{n}.webp').convert('RGB'); L=1000; s=40; m=46; w=L-2*m; h=round(i.height*w/i.width); h-=(h+2*m+34)%s; i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS); t=(i.height-h)//2; i=i.crop((0,t,w,t+h)); Hh=h+2*m+34
    P=Image.new('RGB',(L,Hh),(241,236,224)); gr=r.normal(0,3.2,(Hh,L,1)); P=Image.fromarray(np.clip(np.asarray(P)+gr,0,255).astype('u1')); P.paste(i,(m,m)); d=ImageDraw.Draw(P)
    ft=ImageFont.truetype(io.BytesIO(o.getvalue()),25)
    def esp(t,x,der=False):
        a=sum(d.textlength(c,ft)+4 for c in t)-4; x=x-a if der else x
        for c in t: d.text((x,Hh-m-22),c,font=ft,fill=(11,16,32)); x+=d.textlength(c,ft)+4
    esp('AERO BURGER',m); esp('SANTA ELENA · ANTIOQUIA',L-m,True)
    M=Image.new('L',(L*2,Hh*2),255); e=ImageDraw.Draw(M); R=25
    for k in range(0,L//s+1):
        for yy in (0,Hh*2): e.ellipse((k*s*2-R,yy-R,k*s*2+R,yy+R),fill=0)
    for k in range(0,Hh//s+1):
        for xx in (0,L*2): e.ellipse((xx-R,k*s*2-R,xx+R,k*s*2+R),fill=0)
    P.putalpha(M.resize((L,Hh),Image.LANCZOS)); P.save(X+f'estampilla-{n}.webp',quality=82,method=6); print(n,P.size,os.path.getsize(X+f'estampilla-{n}.webp')//1024,'KB')
# icono de la pestaña: la hamburguesa del logo sobre negro
q=cv2.imread(X+'logo.webp',-1); q=q[:310]; w=q.shape[1]; k=np.zeros((w+60,w+60,3),'f4'); y=(w+60-310)//2; a=q[...,3:]/255; k[y:y+310,30:30+w]=q[...,:3]*a; g('icono',cv2.resize(k,(192,192),interpolation=cv2.INTER_AREA).astype('u1'),85)
