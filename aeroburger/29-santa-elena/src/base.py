"""Base común: skia (vectores y texto con kerning real), lectura de clips a velocidad real, color, grano y salida."""
import skia, numpy as np, cv2, math, subprocess, os, sys, json, uharfbuzz as hb, functools
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
AQUI=os.path.dirname(os.path.abspath(__file__)); AB=os.path.normpath(AQUI+'/../..'); S=float(os.environ.get('ESC','1')); W,H,FPS=1080,1920,30
FD='/usr/share/fonts/opentype/inter/InterDisplay-%s.otf'; EMO=AB+'/24-videos-voz/assets/emoji_apple/'
clamp=lambda v,a=0.,b=1.:max(a,min(b,v))
def ss(a,b,t): x=clamp((t-a)/(b-a)) if b!=a else float(t>=a); return x*x*(3-2*x)
def eo(a,b,t,p=4): x=clamp((t-a)/(b-a)); return 1-(1-x)**p
def ei(a,b,t,p=3): return clamp((t-a)/(b-a))**p
def eio(a,b,t,p=3): x=clamp((t-a)/(b-a)); return .5*(2*x)**p if x<.5 else 1-.5*(2-2*x)**p
def spring(a,t,f=2.1,d=6.5): x=t-a; return 0. if x<=0 else 1-math.exp(-d*x)*math.cos(2*math.pi*f*x)
@functools.lru_cache(None)
def _face(w):
    p=FD%w if '/' not in w else w; tf=skia.FontMgr().makeFromFile(p) if hasattr(skia.FontMgr,'makeFromFile') else skia.Typeface.MakeFromFile(p); return tf,hb.Font(hb.Face(hb.Blob.from_file_path(p)))
@functools.lru_cache(4096)
def forma(txt,w,sz,tr):
    tf,hf=_face(w); b=hb.Buffer(); b.add_str(txt); b.guess_segment_properties(); hb.shape(hf,b,{'kern':True,'liga':True,'tnum':txt.replace('.','').replace(' ','').isdigit()}); k=sz/hf.face.upem; x=0; ids=[];pos=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions): ids.append(i.codepoint); pos.append((x+p.x_offset*k,-p.y_offset*k)); x+=p.x_advance*k+tr*sz
    f=skia.Font(tf,sz); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); return f,ids,pos,x-tr*sz
def ancho(t,w,sz,tr=-.015): return forma(t,w,sz,tr)[3]
def texto(c,t,x,y,w='SemiBold',sz=60,col=(255,255,255),a=1.,al='c',tr=-.015,blur=0,sombra=0.,halo=30):
    """y = línea base. al: l c r"""
    if a<=.003 or not t: return 0
    f,ids,pos,an=forma(t,w,sz,tr); x0=x-(an/2 if al=='c' else an if al=='r' else 0); b=skia.TextBlobBuilder(); b.allocRunPos(f,ids,[skia.Point(*p) for p in pos]); bl=b.make()
    if sombra: c.drawTextBlob(bl,x0,y+sz*.03,skia.Paint(Color=skia.Color4f(0,0,0,sombra*a),AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,halo)))
    p=skia.Paint(Color=skia.Color4f(col[0]/255,col[1]/255,col[2]/255,a),AntiAlias=True)
    if blur>.3: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    c.drawTextBlob(bl,x0,y,p); return an
def palabras(c,t,x,y,t0,ahora,w='SemiBold',sz=60,paso=.07,dur=.55,al='c',tr=-.015,sombra=.35,fin=None,a=1.,halo=30,sub=.5,col=(255,255,255)):
    """aparece palabra por palabra: sube, enfoca"""
    esp=ancho(' x',w,sz,tr)-ancho('x',w,sz,tr); ws=t.split(' '); an=[ancho(q,w,sz,tr) for q in ws]; tot=sum(an)+esp*(len(ws)-1); xx=x-(tot/2 if al=='c' else tot if al=='r' else 0)
    ex=1-ss(fin,fin+.3,ahora) if fin else 1
    ts=paso if isinstance(paso,list) else [t0+i*paso for i in range(len(ws))]
    for i,(q,n) in enumerate(zip(ws,an)):
        k=eo(ts[i],ts[i]+dur,ahora); texto(c,q,xx,y+(1-k)*sz*sub-(1-ex)*sz*.25,w,sz,col,a*min(1,k*1.4)*ex,'l',tr,(1-k)*9+(1-ex)*8,sombra,halo); xx+=n+esp
    return tot
_voces=None
def dialogo(c,t,cual,y=1500,sz=58,alto=72,quien=False):
    """subtítulos sincronizados con la voz real (datos/voces.json): cada palabra entra cuando suena"""
    global _voces
    if _voces is None: _voces=json.load(open(AQUI+'/../datos/voces.json'))
    for q,lineas,fin in _voces[cual]:
        ini=lineas[0][0][0]-.06
        if not ini<=t<fin+.05: continue
        y0=y if quien else y-alto*.46*(len(lineas)-1)
        if quien: texto(c,q,540,y0-74,'Medium',30,a=.72*eo(ini,ini+.3,t)*(1-ss(fin-.2,fin,t)),sombra=.6,halo=14,tr=.01)
        for k,l in enumerate(lineas):
            ws=[]; ts=[]
            for a,b,fr in l:
                p=fr.split(' '); L=[len(x)+1 for x in p]; tot=sum(L); r=0
                for x,n in zip(p,L): ws.append(x); ts.append(a-.05+(b-a)*r/tot); r+=n
            palabras(c,' '.join(ws),540,y0+k*alto,0,t,'SemiBold',sz,ts,.34,sombra=.6,fin=fin-.22,halo=22)
def cruda(lineas,c,x,y,sz,alto=1.08,**k):
    for i,l in enumerate(lineas): palabras(c,l,x,y+i*sz*alto,k.get('t0',0)+i*k.get('dl',.12),k['ahora'],k.get('w','SemiBold'),sz,al=k.get('al','c'),fin=k.get('fin'),sombra=k.get('sombra',.35),a=k.get('a',1.),tr=k.get('tr',-.015))
@functools.lru_cache(64)
def imagen(p): 
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED); assert a is not None,p
    a=cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA if a.shape[2]==4 else cv2.COLOR_BGR2RGBA); return skia.Image.fromarray(a.copy(),colorType=skia.kRGBA_8888_ColorType)
MIP=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
def pon(c,im,cx,cy,w,a=1.,rot=0,esc=1.):
    if a<=.003 or esc<=.003: return
    h=w*im.height()/im.width(); c.save(); c.translate(cx,cy); c.rotate(rot); c.scale(esc,esc); c.drawImageRect(im,skia.Rect.MakeXYWH(-w/2,-h/2,w,h),MIP,skia.Paint(Alphaf=a,AntiAlias=True)); c.restore()
def lienzo(arr):
    """arr RGB uint8 -> (rgba, superficie, canvas escalado a coordenadas 1080x1920)"""
    q=np.empty(arr.shape[:2]+(4,),np.uint8); q[...,:3]=arr; q[...,3]=255; q=np.ascontiguousarray(q); s=skia.Surface(q,colorType=skia.kRGBA_8888_ColorType); c=s.getCanvas(); c.scale(arr.shape[1]/W,arr.shape[0]/H); return q,s,c
def degradado(c,y0,y1,a0,a1,col=(0,0,0)):
    m=lambda a:skia.Color4f(col[0]/255,col[1]/255,col[2]/255,a).toColor()
    c.drawRect(skia.Rect.MakeLTRB(0,min(y0,y1),W,max(y0,y1)),skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0,y0),skia.Point(0,y1)],[m(a0),m(a1)])))
class Clip:
    """Lee cuadros por tiempo real, recorta a 9:16"""
    def __init__(s,p,t0=0,dx=.5): s.p=p; s.t0=t0; s.dx=dx; s.v=None
    def __call__(s,t,ow=None,oh=None):
        ow=ow or int(W*S); oh=oh or int(H*S)
        if s.v is None: s.v=cv2.VideoCapture(s.p); s.f=s.v.get(5); s.n=int(s.v.get(7)); s.i=-1; s.u=None
        k=int(clamp(round((t+s.t0)*s.f),0,s.n-1))
        if k<s.i or k>s.i+40: s.v.set(cv2.CAP_PROP_POS_FRAMES,k); s.i=k-1; s.u=None
        while s.i<k:
            if s.i<k-1: ok=s.v.grab()
            else:
                ok,fr=s.v.read()
                if ok: s.u=fr
            s.i+=1
            if not ok: break
        f=s.u; h,w=f.shape[:2]; e=max(ow/w,oh/h); cw,ch=ow/e,oh/e; x=(w-cw)*s.dx; y=(h-ch)/2; M=np.float32([[e,0,-x*e],[0,e,-y*e]])
        if e<.95: return cv2.resize(f[int(y):int(y+ch),int(x):int(x+cw)],(ow,oh),interpolation=cv2.INTER_AREA)[...,::-1]
        return cv2.warpAffine(f,M,(ow,oh),flags=cv2.INTER_CUBIC if e>1.05 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[...,::-1]
def color(im,exp=1.,con=1.,sat=1.,cal=0.,neg=0.,som=None):
    f=im.astype(np.float32)/255*exp; f=neg+f*(1-neg); f=np.clip(f,0,1); f=f+(f*f*(3-2*f)-f)*(con-1); g=(f@np.array([.3,.59,.11],np.float32))[...,None]; f=g+(f-g)*sat
    f=f*np.array([1+cal*.09,1+cal*.015,1-cal*.10],np.float32)
    if som is not None: f=f+np.array(som,np.float32)*(1-np.clip(g*2.2,0,1))**2
    return (np.clip(f,0,1)*255+.5).astype(np.uint8)
_gr=None
def grano(im,i,am=5.):
    global _gr
    if _gr is None: r=np.random.default_rng(3); _gr=[cv2.GaussianBlur(r.standard_normal((H+64,W+64)).astype(np.float32),(0,0),.8) for _ in range(5)]; _gr=[g/g.std() for g in _gr]
    g=_gr[i%5]; r=np.random.default_rng(i); a,b=r.integers(0,60,2); g=g[a:a+H,b:b+W]
    if im.shape[0]!=H: g=cv2.resize(g,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_LINEAR)
    l=im[...,1].astype(np.float32)/255; return np.clip(im.astype(np.float32)+(g*am*(.55+.45*(4*l*(1-l))))[...,None],0,255).astype(np.uint8)
def desenfoque(im,s): 
    if s<.4: return im
    k=max(1,int(s/3)); h,w=im.shape[:2]; q=cv2.resize(im,(w//k,h//k),interpolation=cv2.INTER_AREA) if k>1 else im; q=cv2.GaussianBlur(q,(0,0),s/k); return cv2.resize(q,(w,h),interpolation=cv2.INTER_LINEAR) if k>1 else q
X264=['-c:v','libx264','-preset','slow','-crf','16','-maxrate','22M','-bufsize','44M','-pix_fmt','yuv420p','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-movflags','+faststart']
def salida(p,w,h,fast=False): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv']+(X264 if not fast else ['-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv'])+[p],stdin=subprocess.PIPE)
def _parte(a):
    mod,fn,i0,i1,p=a; cv2.setNumThreads(1); m=__import__(mod); f=getattr(m,fn); w,h=int(W*S),int(H*S); e=salida(p,w,h,True)
    for i in range(i0,i1): e.stdin.write(f(i).tobytes())
    e.stdin.close(); e.wait(); return p
def hoja(mod,fn,ts,p,cols=None,anc=360):
    m=__import__(mod); f=getattr(m,fn); r=[]
    for t in ts:
        q=cv2.resize(f(int(round(t*FPS))),(anc,anc*16//9),interpolation=cv2.INTER_AREA).copy(); cv2.putText(q,f'{t:.1f}',(8,24),0,.7,(255,60,60),2); r.append(q)
    cols=cols or len(r); 
    while len(r)%cols: r.append(np.zeros_like(r[0]))
    cv2.imwrite(p,np.vstack([np.hstack(r[k:k+cols]) for k in range(0,len(r),cols)])[...,::-1])
def rinde(mod,fn,N,p,n=4,partes=8):
    """render en paralelo por tramos y unión; p = video mudo"""
    b=[round(N*k/partes) for k in range(partes+1)]; js=[(mod,fn,b[k],b[k+1],f'{p}.{k}.mp4') for k in range(partes)]
    with ProcessPoolExecutor(n,mp_context=mp.get_context('spawn')) as ex: ps=list(ex.map(_parte,js))
    open(p+'.txt','w').write(''.join(f"file '{os.path.abspath(q)}'\n" for q in ps)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',p+'.txt']+X264+[p],check=True)
    for q in ps+[p+'.txt']: os.remove(q)
