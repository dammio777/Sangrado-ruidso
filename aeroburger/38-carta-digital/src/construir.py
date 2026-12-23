"""Arma la carta en un solo archivo. Uso: python src/construir.py   (lee src/datos.json y src/carta.html)"""
import json,base64,io,os,re,subprocess
import cv2,numpy as np
from fontTools import subset
A=os.path.dirname(os.path.abspath(__file__))+'/../'; b64=lambda b,m:f'data:{m};base64,'+base64.b64encode(b).decode()
def webp(i,q): return b64(cv2.imencode('.webp',i,[cv2.IMWRITE_WEBP_QUALITY,q])[1].tobytes(),'image/webp')
D=json.load(open(A+'src/datos.json')); t=open(A+'src/carta.html').read(); Fo={}
for p in D['platos']:
    b=open(A+f"assets/platos/{p['id']}.webp",'rb').read(); i=cv2.imdecode(np.frombuffer(b,'u1'),1); h,w=i.shape[:2]; l=min(h,w); c=i[(h-l)//2:(h-l)//2+l,(w-l)//2:(w-l)//2+l]
    v=cv2.GaussianBlur(cv2.resize(i,(96,round(96*h/w)),interpolation=cv2.INTER_AREA),(0,0),9)
    Fo[p['id']]={'foto':b64(b,'image/webp'),'w':w,'h':h,'mini':webp(cv2.resize(c,(330,330),interpolation=cv2.INTER_AREA),82),'velo':webp(v,80)}
us={g['e'] for g in D['grupos']}|{p['e'] for p in D['platos']}|{e for p in D['platos'] for e in p['s']}|{e for p in D['platos'] for _,e in p['c']}
Em={e:webp(cv2.resize(cv2.imread(A+f'../32-afiches-emojis/emojis/{e}.png',-1),(200,200),interpolation=cv2.INTER_AREA),86) for e in sorted(us)}
txt=''.join(chr(c) for c in range(32,127))+'áéíóúüñÁÉÍÓÚÜÑ¿¡«»·−–—…°$'; css=''
for n,w in (('Medium',500),('SemiBold',600),('Bold',700)):
    o=subset.Options(); o.flavor='woff2'; o.layout_features=['*']; f=subset.load_font(f'/usr/share/fonts/opentype/inter/InterDisplay-{n}.otf',o); s=subset.Subsetter(o); s.populate(text=txt); s.subset(f); u=io.BytesIO(); f.flavor='woff2'; f.save(u)
    css+=f"@font-face{{font-family:'Inter Display';font-weight:{w};font-display:swap;src:url({b64(u.getvalue(),'font/woff2')}) format('woff2')}}\n"
lo=re.sub(r'#1E1813','#FFF6EA',open(A+'../36-en-caso-de-hambre/assets/logo_boceto.svg').read()).replace('<svg ','<svg role="img" aria-label="Aero Burger" ',1)
lo=re.sub(r'(\d+)\.0(?=[^\d])',r'\1',lo)
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
for a,b in (('/*FUENTES*/',css),('<!--LOGO-->',lo),('/*DATOS*/null',J({k:D[k] for k in ('grupos','platos')})),('/*FOTOS*/null',J(Fo)),('/*EMOJIS*/null',J(Em))): assert t.count(a)==1,a; t=t.replace(a,b)
S=A+'AeroBurger_carta_digital.html'; open(S,'w').write(t); print(S,os.path.getsize(S)//1024,'KB')
