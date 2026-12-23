# Mete la sección «Exposiciones» en la web de Casa Amiga (un solo index.html ya compilado). Uso: python3 insertar.py <index original> <index nuevo>
import sys, os, re, base64, json
A = os.path.dirname(os.path.abspath(__file__)); t = open(sys.argv[1], encoding='utf8').read()
def cambia(a, b, n=1):
    global t
    assert t.count(a) == n, (a[:80], t.count(a)); t = t.replace(a, b)
assert 'id:"exposiciones"' not in t, 'ya está puesta'
for k in range(15, 6, -1):                                               # las secciones de abajo corren un número
    m = re.findall(r'"%02d — ' % k, t); assert len(m) == 1, (k, len(m)); t = t.replace('"%02d — ' % k, '"%02d — ' % (k + 1))
cambia('{href:"#galeria",label:"Galería"},', '{href:"#galeria",label:"Galería"},{href:"#exposiciones",label:"Exposiciones"},')
cambia('["#galeria","Galería"],', '["#galeria","Galería"],["#exposiciones","Exposiciones"],')
cambia('f.jsx(pA,{}),f.jsx(Nr,{}),', 'f.jsx(pA,{}),f.jsx(Nr,{}),f.jsx(EXP,{}),f.jsx(Nr,{}),')
cambia('function g3(){', open(A + '/seccion.js', encoding='utf8').read().strip() + '\nfunction g3(){')
i = t.index('</head>'); im = {f[:-5]: 'data:image/webp;base64,' + base64.b64encode(open(f'{A}/img/{f}', 'rb').read()).decode() for f in sorted(os.listdir(A + '/img')) if f.endswith('.webp')}
t = t[:i] + '<style>\n' + open(A + '/seccion.css', encoding='utf8').read() + '</style>\n<script>window.EX_IMG=' + json.dumps(im) + ';</script>\n' + t[i:]
open(sys.argv[2], 'w', encoding='utf8').write(t); print('listo', len(t) // 1024, 'KB')
