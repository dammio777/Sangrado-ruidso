"""Arma la carta desde src/datos.json y src/carta.html. Uso: python src/construir.py
Salen: publica/ (la que va a internet, con las fotos aparte para que cargue rápido) y AeroBurger_carta_digital.html (un solo archivo)."""
import json,base64,hashlib,os,re,shutil,math,html
from fontTools.ttLib import TTFont
A=os.path.dirname(os.path.abspath(__file__))+'/../'; D=json.load(open(A+'src/datos.json')); t=open(A+'src/carta.html').read(); P=A+'publica/'
shutil.rmtree(P,ignore_errors=True); os.makedirs(P); e=html.escape
R=TTFont(A+'assets/fuentes/rye-latin-400-normal.woff2'); cm,hm,um=R.getBestCmap(),R['hmtx'],R['head'].unitsPerEm
ancho=lambda s: round(sum(hm[cm[ord(c)]][0] for c in s.upper().replace("'",'’'))/um*1.015,2)   # ancho del texto en em: la letra se ajusta sola a la cinta
pesos=lambda n: '$'+f'{n:,}'.replace(',','.')
olas='<svg class="olas" viewBox="0 0 118 24" aria-hidden="true">'+''.join('<path d="M%d %d%s"/>'%(x,y,''.join(' q 9 -7 18 0 t 18 0' for _ in range(3))) for x,y in ((1,7),(5,12),(3,17),(8,22)))+'</svg>'
def estrella():
    q=' '.join('%.1f,%.1f'%(50+r*math.cos(a),50+r*math.sin(a)) for k in range(56) for r,a in [((48,43)[k%2],k*math.pi/28)])
    est=lambda x,y,r: '<path d="M'+' L'.join('%.1f %.1f'%(x+rr*math.sin(k*math.pi/5),y-rr*math.cos(k*math.pi/5)) for k in range(10) for rr in [r if k%2==0 else r*.42])+'Z"/>'
    return f'''<svg class="sello" viewBox="0 0 100 100" role="img" aria-label="Burger estrella"><defs><linearGradient id="oro" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#C8924A"/><stop offset=".45" stop-color="#EBCF86"/><stop offset="1" stop-color="#A8743A"/></linearGradient></defs><polygon points="{q}" fill="url(#oro)"/><circle cx="50" cy="50" r="38" fill="none" stroke="#1A1408" stroke-width="1" stroke-dasharray="4 2.4"/><g transform="rotate(-11 50 50)" fill="#15110A" text-anchor="middle" font-family="Libre Franklin,Arial,sans-serif" font-weight="900" font-size="13.2"><path d="M39 33 L37 22 L43.5 27 L50 19 L56.5 27 L63 22 L61 33Z"/><text x="50" y="47.5">BURGER</text><text x="50" y="60.5" textLength="60" lengthAdjust="spacingAndGlyphs">ESTRELLA</text>{est(38,71,4)}{est(50,73,5.4)}{est(62,71,4)}</g></svg>'''
cinta=lambda s,c,tag='h3',x='': f'<{tag} class="cinta {c}" style="--w:{ancho(s)}"{x}><span>{e(s,False)}</span></{tag}>'
negr=lambda s: re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',e(s,False))
def foto(n,alt): 
    from PIL import Image
    w,h=Image.open(A+f'assets/textura/estampilla-{n}.webp').size; return f'<img alt="{e(alt)}" src="{{{{estampilla_{n}}}}}" width="{w}" height="{h}" loading="lazy" decoding="async">'
def plato(p,g):
    c,q=g['cinta'],{'azul':'pq','naranja':'pn'}[g['pildora']]
    if p.get('al_reves'): c,q=('naranja','pq') if c=='azul' else ('azul','pn')
    nom=p.get('pedido',p['n']); pr=''
    for i,(tam,v) in enumerate(p['p']):
        b=f'<div><strong class="preg">Pregunta el precio</strong></div>' if v is None else f'<div>{f"<small>{tam}</small>" if tam else ""}<strong>{pesos(v)}</strong></div><div class="pide" data-k="{p["id"]}-{i}" data-n="0" data-nom="{e(nom)}" data-tam="{tam}" data-v="{v}"><button class="pildora" data-k="{p["id"]}-{i}" aria-label="Pedir {e(nom)}{" "+tam.lower() if tam else ""}, {pesos(v)}">Pedir<i aria-hidden="true">+</i></button></div>'
        pr+=f'<div class="precio">{b}</div>'
    fila=g['id'] in ('bebidas','calientes'); f=f'<figure>{foto(p["foto"],nom)}</figure>' if p.get('foto') else ''
    det=(f'<p class="sub">{e(p["sub"],False)}</p>' if p.get('sub') else '')+(f'<p>{negr(p["d"])}</p>' if p.get('d') else ''); det=f'<div class="detalle">{det}</div>' if det else ''
    k=f'<h3>{e(p["n"],False)}</h3>' if fila else cinta(p['n'],c); s=estrella() if p.get('sello') else ''
    return f'<article class="plato {q}{" fila" if fila else ""}" id="p-{p["id"]}">{f}{k}{s}{det}<div class="precios">{pr}</div></article>'
menu=''.join(f'<section class="{g["id"]}" id="{g["id"]}">{cinta(g["n"],"titulo","h2")}{olas}'+(f'<figure class="solo">{foto(g["foto"],g["foto_alt"])}</figure>' if g.get('foto') else '')+f'<div class="platos">{"".join(plato(p,g) for p in g["items"])}</div>'+(f'<div class="cierre">{olas}<p>{g["cierre"]}</p>{olas}</div>' if g.get('cierre') else '')+'</section>' for g in D['grupos'])
indice=''.join(f'<a class="{"pq" if i%2==0 else "pn"}" href="#{g["id"]}">{cinta(g["n"],("naranja","azul")[i%2],"span")}<b>{len(g["items"])} {"bebidas" if g["id"] in ("bebidas","calientes") else "platos"}</b></a>' for i,g in enumerate(D['grupos']))
nav=''.join(f'<a href="#{g["id"]}">{g.get("corto",g["n"])}</a>' for g in D['grupos'])
V={'olas':olas,'menu':menu,'indice':indice,'nav':nav,'whatsapp':D['whatsapp'],'w_titulo':ancho('Carta de vuelo'),'w_pedido':ancho('Mi pedido')}
fu=[('Rye',400,'rye-latin-400-normal'),('Philosopher',400,'philosopher-latin-400-normal'),('Philosopher',700,'philosopher-latin-700-normal'),('Libre Franklin',700,'libre-franklin-latin-700-normal'),('Libre Franklin',900,'libre-franklin-latin-900-normal')]
V['fuentes']='\n'.join(f"@font-face{{font-family:'{n}';font-weight:{w};font-display:swap;src:url({{{{fuente_{i}}}}}) format('woff2')}}" for i,(n,w,_) in enumerate(fu))
AR={k:'assets/textura/'+v+'.webp' for k,v in {'madera':'madera','franja_h':'franja-h','franja_i':'franja-i','franja_d':'franja-d','cinta':'cinta','logo':'logo','icono':'icono'}.items()}
AR.update({f'fuente_{i}':f'assets/fuentes/{n}.woff2' for i,(_,_,n) in enumerate(fu)}); AR.update({f'estampilla_{n}':f'assets/textura/estampilla-{n}.webp' for n in {x.get('foto') for g in D['grupos'] for x in [g]+g['items']}-{None}})
for k in ('menu','indice','nav','olas','fuentes','whatsapp','w_titulo','w_pedido'): t=t.replace('{{'+k+'}}',str(V[k]))
def url(k,junto):
    f=A+AR[k]
    if junto: return f"data:{'font/woff2' if f.endswith('woff2') else 'image/webp'};base64,"+base64.b64encode(open(f,'rb').read()).decode()
    n=os.path.basename(f); shutil.copy(f,P+n); return n+'?v='+hashlib.sha1(open(f,'rb').read()).hexdigest()[:8]   # si la foto cambia, el celular la vuelve a bajar
for junto,s in ((False,P+'index.html'),(True,A+'AeroBurger_carta_digital.html')):
    x=re.sub(r'\{\{(\w+)\}\}',lambda m:url(m[1],junto),t); assert '{{' not in x; open(s,'w').write(x)
print(sum(len(g['items']) for g in D['grupos']),'productos · publica/',sum(os.path.getsize(P+f) for f in os.listdir(P))//1024,'KB en',len(os.listdir(P)),'archivos · un solo archivo',os.path.getsize(A+'AeroBurger_carta_digital.html')//1024,'KB')
