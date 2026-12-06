"""Aero Burger · carrusel «Abre el regalo»: papel rojo rasgado que revela la Airbus (4 láminas 1080x1350).
Todo procedural: papel, rasgado con fibras, sombras y rollo de papel. Se dibuja al doble y se reduce."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=2; W,H=1080*S,1350*S
PHOTO=Image.open('assets/airbus_sr.png').convert('RGB')    # 2160x2846 = 2x de la foto original (1080x1423)
FB='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'; FM='/usr/share/fonts/opentype/inter/Inter-Medium.otf'; FS='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
CREAM=(246,226,186)
def noise2(h,w,cells,seed):
    r=np.random.default_rng(seed).random((max(2,int(h/cells)+2),max(2,int(w/cells)+2))).astype(np.float32)
    return np.asarray(Image.fromarray(r).resize((w,h),Image.BICUBIC),np.float32)-.5
def fbm2(h,w,base,octs,seed,aniso=1.0):
    out=np.zeros((h,w),np.float32); a=1.0
    for o in range(octs):
        c=base/2**o; r=np.random.default_rng(seed+o).random((max(2,int(h/c)+2),max(2,int(w/(c*aniso))+2))).astype(np.float32)
        out+=a*(np.asarray(Image.fromarray(r).resize((w,h),Image.BICUBIC),np.float32)-.5); a*=.55
    return out
def per1(n,pts,seed):   # ruido periódico 1D (para el contorno en ángulo)
    r=np.random.default_rng(seed).random(pts)-.5; x=np.linspace(0,pts,n,endpoint=False); i=np.floor(x).astype(int); f=x-i
    p0,p1,p2,p3=r[(i-1)%pts],r[i%pts],r[(i+1)%pts],r[(i+2)%pts]
    return .5*((2*p1)+(-p0+p2)*f+(2*p0-5*p1+4*p2-p3)*f*f+(-p0+3*p1-3*p2+p3)*f**3)
def lin1(xs,span,pts,seed):  # ruido 1D suave a lo largo de x
    r=np.random.default_rng(seed).random(pts+3)-.5; t=np.clip(xs/span,0,1)*pts
    return np.interp(t,np.arange(pts+3),r)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
GRAIN=fbm2(H,W,6,3,11)            # grano fino
FIB=fbm2(H,W,3,2,21,aniso=4.0)    # fibras cortas
HIF=fbm2(H,W,5,2,31)              # para pelusa del borde
def blur(m,s): return np.asarray(Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s*S)),np.float32)/255
def photo(k,ax,ay,tx,ty):
    a=1/k; c=2*ax-2*tx/k; f=2*ay-2*ty/k
    im=PHOTO.transform((W,H),Image.AFFINE,(a,0,c,0,a,f),resample=Image.BICUBIC,fillcolor=(20,12,10))
    return np.asarray(im,np.float32)/255
def blob(cx,cy,rx,ry,rot,seed,jag=1.0):
    """campo con signo en píxeles: <0 dentro del hueco."""
    cx,cy,rx,ry=cx*S,cy*S,rx*S,ry*S; c,s=np.cos(rot),np.sin(rot)
    u=((XX-cx)*c+(YY-cy)*s)/rx; v=(-(XX-cx)*s+(YY-cy)*c)/ry; rn=np.sqrt(u*u+v*v); th=(np.arctan2(v,u)+np.pi)/(2*np.pi)
    n=2048; idx=(th*n).astype(int)%n
    edge=1+.2*per1(n,5,seed)[idx]+.09*jag*per1(n,17,seed+1)[idx]+.035*jag*per1(n,70,seed+2)[idx]+.015*per1(n,300,seed+5)[idx]
    rn=rn+.025*jag*fbm2(H,W,18*S,3,seed+3)
    return (rn-edge)*min(rx,ry)
def band(y0,y1,seed,amp=40,tilt=0):
    xs=XX[0]; top=(y0*S+tilt*(xs-W/2)+amp*S*lin1(xs,W,7,seed)+14*S*lin1(xs,W,40,seed+1)+5*S*lin1(xs,W,200,seed+5))[None,:]; bot=(y1*S+tilt*(xs-W/2)+amp*S*lin1(xs,W,7,seed+2)+14*S*lin1(xs,W,40,seed+3)+5*S*lin1(xs,W,200,seed+6))[None,:]
    return np.maximum(top-YY,YY-bot)+6*S*fbm2(H,W,12*S,3,seed+4)
def tear(xl,xf,cy,hmax,tilt,seed):
    """hueco alargado: punta redondeada a la izquierda y alto completo al llegar al rollo (derecha)."""
    xl,xf,cy,hmax=xl*S,xf*S,cy*S,hmax*S; xs=XX[0]; sN=np.clip((xs-xl)/(xf-xl),0,1.5)
    h=hmax*np.clip(sN,0,1)**.42
    c=cy+tilt*(xs-xf)+18*S*lin1(xs,W,6,seed+9)
    top=(c-h*(1+.10*lin1(xs,W,9,seed))+12*S*lin1(xs,W,45,seed+1)+4*S*lin1(xs,W,220,seed+2))[None,:]
    bot=(c+h*(1+.10*lin1(xs,W,9,seed+3))+12*S*lin1(xs,W,45,seed+4)+4*S*lin1(xs,W,220,seed+5))[None,:]
    f=np.maximum(np.maximum(np.maximum(top-YY,YY-bot),(xl-XX)*.6),XX-(xf+45*S))+5*S*fbm2(H,W,10*S,3,seed+6)
    i=int(min(xf,W-1)); return f,float(top[0,i])/S,float(bot[0,i])/S
def paper_rgb():
    base=np.array([.66,.055,.09],np.float32)
    lum=1+.06*fbm2(H,W,300*S,3,5)+.035*GRAIN+.03*FIB
    light=1.06-.12*((XX/W)*.4+(YY/H)*.6)          # luz suave desde arriba a la izquierda
    return base[None,None,:]*(lum*light)[...,None]
def sstep(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def compose(img,field,flap=None,shadow=(3,9,11),rimw=17):
    """img: foto colocada. field: <0 hueco. flap: dict(x,w,top,bot,slope)"""
    fz=field+5*S*np.clip(HIF*2.2,-1,1)                      # borde fibroso, no liso
    A=sstep(-1.2*S,1.2*S,fz)                                   # papel (con antialias)
    F=np.zeros((H,W),np.float32)
    if flap:
        fx0,fw=flap['x']*S,flap['w']*S; sl=flap.get('slope',0)
        top=flap['top']*S+sl*(XX-fx0)+16*S*lin1(XX[0],W,60,88)[None,:]+5*S*fbm2(H,W,6*S,2,89)
        bot=flap['bot']*S-sl*.6*(XX-fx0)+16*S*lin1(XX[0],W,60,98)[None,:]+5*S*fbm2(H,W,6*S,2,99)
        F=(sstep(fx0-1.2*S,fx0+1.2*S,XX)*(1-sstep(fx0+fw-1.2*S,fx0+fw+1.2*S,XX))*sstep(top-1.2*S,top+1.2*S,YY)*(1-sstep(bot-1.2*S,bot+1.2*S,YY)))
    P=np.maximum(A,F)
    dx,dy,sg=shadow
    sh=blur(np.roll(np.roll(P,dy*S,0),dx*S,1),sg)
    out=img*(1-.55*sh[...,None])*(1-.18*blur(P,22)[...,None])
    pr=paper_rgb()
    Pb=blur(A,4); gy=np.gradient(Pb,axis=0); gx=np.gradient(Pb,axis=1); lit=np.clip(1+(-gy*1.0-gx*.5)*S*7,.8,1.3)
    pr=pr*lit[...,None]
    # borde rasgado: capa interna más clara, ancho variable y con fibras
    w=(rimw+9*fbm2(H,W,30*S,2,77))*S
    rimA=(1-sstep(0,1,field/np.maximum(w,1)))*(field>-3*S)*(.55+.45*np.clip(FIB*2+.5,0,1))
    rimc=np.array([.95,.42,.45],np.float32)
    pr=pr*(1-rimA[...,None]*.95)+rimc*(rimA[...,None]*.95)
    out=out*(1-A[...,None])+pr*A[...,None]
    # pelusa: fibras finas y semitransparentes que se meten al hueco
    fzA=np.clip((HIF-.08)*6,0,1)*sstep(-7*S,-1*S,field)*(1-A)*.55
    out=out*(1-fzA[...,None])+np.array([.97,.82,.8])*fzA[...,None]
    if flap:
        t=np.clip((XX-fx0)/fw*2-1,-1,1); nz=np.sqrt(np.clip(1-t*t,0,1)); L=np.array([-.5,-.3,.82]); L/=np.linalg.norm(L)
        d=np.clip(t*L[0]+nz*L[2],0,1); shade=.42+.7*d+.12*np.exp(-((t+.3)/.25)**2)
        fc=np.array([.66,.055,.09],np.float32)*shade[...,None]*(1+.035*GRAIN[...,None]+.03*FIB[...,None])
        out=out*(1-.38*(blur(np.roll(F,14*S,1),13)*(1-F))[...,None])
        # bordes de arriba y abajo del rollo, rasgados y claros
        er=np.minimum(np.abs(YY-top),np.abs(YY-bot)); ra=(1-sstep(0,(7+6*np.clip(HIF+.5,0,1))*S,er))*(.6+.4*np.clip(FIB*2+.5,0,1))
        fc=fc*(1-ra[...,None]*.8)+rimc*.95*(ra[...,None]*.8)
        out=out*(1-F[...,None])+fc*F[...,None]
    return np.clip(out,0,1)
def text(draw,s,cx,y,font,col,track=0,anchor='ms'):
    w=sum(font.getlength(ch) for ch in s)+track*(len(s)-1); x=cx-w/2
    for i,ch in enumerate(s):
        # kerning con el par anterior
        draw.text((x,y),ch,font=font,fill=col,anchor='ls'); x+=font.getlength(s[i:i+2])-font.getlength(s[i+1:i+2]) if i+1<len(s) else 0; x+=track
def finish(arr,texts,name):
    im=Image.fromarray((arr*255+.5).astype(np.uint8)); d=ImageDraw.Draw(im)
    for s,y,f,size,col,tr in texts:
        font=ImageFont.truetype(f,size*S)
        # sombra suave
        sh=Image.new('L',im.size,0); ds=ImageDraw.Draw(sh); text(ds,s,W/2,y*S+4*S,font,140,tr*S); sh=sh.filter(ImageFilter.GaussianBlur(8*S))
        im=Image.composite(Image.new('RGB',im.size,(60,0,5)),im,sh.point(lambda v:int(v*.55))); d=ImageDraw.Draw(im)
        text(d,s,W/2,y*S,font,col,tr*S)
    im.resize((1080,1350),Image.LANCZOS).save(f'out/{name}.jpg',quality=95); print('ok',name)
import sys
which=sys.argv[1:] or ['1','2','3','4']
# coordenadas en 1080x1350. La Airbus en la foto original: x 82–796, y 683–1291 (centro ~440,990)
if '1' in which:
    img=photo(1.05,430,990,480,650); f,t,b_=tear(170,720,650,120,-.06,101)
    finish(compose(img,f,flap=dict(x=712,w=120,top=t-14,bot=b_+12,slope=-.08)),[('Desliza para abrir',1060,FB,74,CREAM,-2.5),('el regalo',1145,FB,74,CREAM,-2.5)],'regalo_1')
if '2' in which:
    img=photo(1.08,440,985,520,800); f,t,b_=tear(40,850,790,250,-.05,202)
    finish(compose(img,f,flap=dict(x=842,w=165,top=t-16,bot=b_+14,slope=-.08)),[('¿Ya sabes qué es?',400,FB,80,CREAM,-2.5)],'regalo_2')
if '3' in which:
    img=photo(1.12,486,1000,540,905); f=band(560,1250,303,amp=40,tilt=-.04)
    finish(compose(img,f),[('Un poquito más…',420,FB,82,CREAM,-2.5)],'regalo_3')
if '4' in which:
    img=photo(1.0,540,830,540,757); f=-band(255,1262,404,amp=22,tilt=-.03)
    f=band(255,1262,404,amp=22,tilt=-.03)
    finish(compose(img,f,rimw=14),[('Es una Airbus',150,FB,92,CREAM,-3),('Doble carne · doble cheddar · tocineta',212,FM,36,(250,236,210),0),
        ('Aero Burger · Santa Elena · @aero.burger',1322,FS,28,(250,236,210),1)],'regalo_4')
