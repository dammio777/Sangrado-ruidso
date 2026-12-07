"""Utilidades de composición (PIL) para los Reels: tarjetas con foto entera, sombra, texto con tracking."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD='/usr/share/fonts/opentype/inter/'
def font(w,s): return ImageFont.truetype(FD+{'disp':'InterDisplay-Bold.otf','med':'Inter-Medium.otf','semi':'Inter-SemiBold.otf'}[w],s)
def ease(t): t=min(max(t,0),1); return 1-(1-t)**3
def eio(t): t=min(max(t,0),1); return t*t*(3-2*t)
def card(img,maxw,maxh,r=30):
    s=min(maxw/img.width,maxh/img.height); w,h=round(img.width*s),round(img.height*s)
    c=img.resize((w,h),Image.LANCZOS).convert('RGBA'); m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,255); c.putalpha(m)
    pad=90; sh=Image.new('L',(w+2*pad,h+2*pad),0); ImageDraw.Draw(sh).rounded_rectangle((pad,pad+24,pad+w,pad+h+24),r,150); sh=sh.filter(ImageFilter.GaussianBlur(34))
    return c,sh,pad
def put(base,c,sh,pad,cx,cy,alpha=1.0,rot=0.0):
    if rot:
        c=c.rotate(rot,Image.BICUBIC,expand=True); sh=sh.rotate(rot,Image.BICUBIC,expand=True)
    if alpha<1:
        a=c.getchannel('A').point(lambda v:int(v*alpha)); c=c.copy(); c.putalpha(a); sh=sh.point(lambda v:int(v*alpha))
    blk=Image.new('RGBA',sh.size,(0,0,0,255)); blk.putalpha(sh)
    base.alpha_composite(blk,(int(cx-sh.width/2),int(cy-sh.height/2)))
    base.alpha_composite(c,(int(cx-c.width/2),int(cy-c.height/2)))
def text(base,s,f,cx,y,fill,alpha=1.0,track=0,anchor='c'):
    if alpha<=0: return
    L=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    ws=[f.getlength(ch) for ch in s]; tot=sum(ws)+track*(len(s)-1)
    x=cx-tot/2 if anchor=='c' else (cx if anchor=='l' else cx-tot)
    col=fill[:3]+(int((fill[3] if len(fill)>3 else 255)*alpha),)
    if track==0: d.text((x,y),s,font=f,fill=col,anchor='ls')
    else:
        for ch,w in zip(s,ws): d.text((x,y),ch,font=f,fill=col,anchor='ls'); x+=w+track
    base.alpha_composite(L)
def pill(base,s,f,x,y,bg,fg,alpha=1.0,track=4):
    w=sum(f.getlength(c) for c in s)+track*(len(s)-1)+44
    L=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    d.rounded_rectangle((x,y-37,x+w,y+15),26,fill=bg[:3]+(int(255*alpha),)); base.alpha_composite(L)
    text(base,s,f,x+22,y,fg,alpha,track,'l'); return w
