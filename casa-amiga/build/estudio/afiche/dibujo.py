# Dibuja (SVG) la casita de Casa Amiga y a Gordo en el estilo plano del afiche «Santa Elena», para montarlos sobre el video de referencia.
# Coordenadas en píxeles de 720x1280. Medidas de la casa tomadas de las fotos (las mismas de blender/maqueta.py).
# Uso: python3 dibujo.py <carpeta>  → casa-dia.svg, casa-noche.svg, luces.svg, gordo-*.svg (después: node pinta.js <carpeta>)
import math, random, sys, base64, os
R = random.Random(4); A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/'); OUT = sys.argv[1]
K, CX, SUELO = 45.6, 462, 1040                                                              # escala, centro, tarima
X = lambda x: CX + x * K
Y = lambda z: SUELO - (z - .30) * K
HI, HD, AN = 3.32, 4.02, 2.75
techo = lambda x: HI + (HD - HI) * (x + AN) / (2 * AN)
VENT = [(-2.52, -1.02, 1.72, 2.56), (.66, 2.52, 1.80, 2.74)]; PX0, PX1, PZ = -.86, .46, 3.0
b64 = lambda f: 'data:image/png;base64,' + base64.b64encode(open(A + f, 'rb').read()).decode()
def rect(x0, z0, x1, z1, c, e=''): return f'<rect x="{X(x0):.2f}" y="{Y(z1):.2f}" width="{(x1-x0)*K:.2f}" height="{(z1-z0)*K:.2f}" fill="{c}" {e}/>'
def pol(p, c, e=''): return '<polygon points="%s" fill="%s" %s/>' % (' '.join(f'{x:.2f},{y:.2f}' for x, y in p), c, e)
def hoja(x, y, ang, l, w, c):                                                               # hoja con punta desde (x, y)
    a = math.radians(ang); dx, dy = math.cos(a), -math.sin(a); nx, ny = -dy, dx; m = (x + dx * l * .45, y + dy * l * .45); p = (x + dx * l, y + dy * l + l * .10)
    return f'<path d="M{x:.1f},{y:.1f} Q{m[0]+nx*w:.1f},{m[1]+ny*w:.1f} {p[0]:.1f},{p[1]:.1f} Q{m[0]-nx*w:.1f},{m[1]-ny*w:.1f} {x:.1f},{y:.1f}Z" fill="{c}"/>'
DIA = dict(p1='#8a4527', p2='#94502f', linea='#6a3119', marco='#a9592f', techo='#4b3b37', techo2='#5a4842', borde='#7a4225', viga='#6a3b24', dentro='#e8cfa4', dentro2='#c99a63', vid='#5d7f86', deck='#8d5535', deck2='#7a472b', base='#5a3c29', let='#d9a869', tal='#4a2412', gris='#a2988e', negro='#33302f', h1='#3f8a4c', h2='#5aa557', h3='#2f7443', guadua='#b7a556', bomb='#f6ecd2', cable='#1f1a18', bl='#f1ece2', tronco='#c19763')
NOC = dict(p1='#7c4a28', p2='#87522c', linea='#4e2a18', marco='#a4622f', techo='#231b22', techo2='#2b2027', borde='#4a2a20', viga='#4b2c1e', dentro='#ffd48a', dentro2='#d99a50', vid='#ffc869', deck='#4d3024', deck2='#40281f', base='#1d1a22', let='#d39b55', tal='#3d1d0e', gris='#5a5054', negro='#1a1920', h1='#2f5a3c', h2='#406b40', h3='#223f36', guadua='#5c5338', bomb='#ffd98c', cable='#0f0c10', bl='#e8c795', tronco='#6b4a33')
ARTE = ['#e8573f', '#f2b134', '#2f7f79', '#f3a7b5', '#3c5fa8', '#7a4b9a']
def casa(C, noche):
    R.seed(4); s = []; a = s.append
    # tarima (misma base del afiche: el borde de abajo lo tapa el pasto)
    a(pol([(X(-AN - .42), Y(.30)), (X(AN + .42), Y(.30)), (X(AN + .42), Y(-1.25)), (X(-AN - .42), Y(-1.25))], C['base'])); a(rect(-AN - .42, .16, AN + .42, .30, C['deck'])); a(rect(-AN - .42, .02, AN + .42, .16, C['deck2']))
    for i in range(1, 16): x = -AN - .42 + i * (2 * AN + .84) / 16; a(rect(x - .008, .16, x + .008, .30, C['deck2']))
    # guadua y plantas detrás
    for x, z in ((3.02, 3.0), (3.16, 2.7)): a(rect(x, .3, x + .085, z, C['guadua'])); [a(rect(x - .012, .3 + q * .42, x + .097, .325 + q * .42, C['linea'], 'opacity=".45"')) for q in range(1, int((z - .3) / .42) + 1)]
    # pared
    a(pol([(X(-AN), Y(.30)), (X(AN), Y(.30)), (X(AN), Y(HD)), (X(-AN), Y(HI))], C['p1'])); a('<clipPath id="pared"><polygon points="%s"/></clipPath><g clip-path="url(#pared)">' % ' '.join(f'{x:.1f},{y:.1f}' for x, y in [(X(-AN), Y(.30)), (X(AN), Y(.30)), (X(AN), Y(HD)), (X(-AN), Y(HI))]))
    z = .30; n = 0
    while z < HD:
        if n % 2: a(rect(-AN, z, AN, z + .235, C['p2'], 'opacity=".55"'))
        a(rect(-AN, z - .009, AN, z + .009, C['linea'], 'opacity=".75"')); z += .235; n += 1
    a('</g>')
    # puerta abierta con cuadros adentro
    a(rect(PX0, .30, PX1, PZ, C['dentro'])); a(rect(PX0, .30, PX1, .52, C['dentro2']))
    for (cx, cz, dx, dz), c in zip([(-.58, 2.28, .36, .46), (-.10, 2.38, .38, .30), (-.10, 1.88, .30, .38), (-.58, 1.62, .32, .30)], ARTE): a(rect(cx - dx / 2, cz - dz / 2, cx + dx / 2, cz + dz / 2, '#4a2f20')); a(rect(cx - dx / 2 + .035, cz - dz / 2 + .035, cx + dx / 2 - .035, cz + dz / 2 - .035, '#fff6e4')); a(f'<circle cx="{X(cx):.1f}" cy="{Y(cz):.1f}" r="{min(dx,dz)*K*.24:.1f}" fill="{c}"/>'); a(f'<circle cx="{X(cx+.05):.1f}" cy="{Y(cz-.04):.1f}" r="{min(dx,dz)*K*.13:.1f}" fill="{ARTE[(ARTE.index(c)+2)%6]}"/>')
    a(rect(.02, .42, .30, .98, '#f7efe0' if not noche else '#ffe6b8')); a(f'<path d="M{X(.10):.1f},{Y(.98):.1f} q-6,-10 0,-15 q1,-4 -1,-6 h7 q-2,3 -1,6 q6,5 0,15Z" fill="#e8573f"/>')
    a(f'<circle cx="{X(-.2):.1f}" cy="{Y(2.74):.1f}" r="4" fill="{"#fff3cf" if noche else "#fbe9c4"}"/>'); a(rect(-.207, 2.8, -.193, PZ, C['cable']))
    for x in (PX0, PX1): a(rect(x - .07, .30, x + .07, PZ + .07, C['marco']))
    a(rect(PX0 - .13, PZ - .01, PX1 + .13, PZ + .12, C['marco']))
    # vitrinas con materitas, hongo, libros y jarrones
    for q, (x0, x1, z0, z1) in enumerate(VENT):
        zm = (z0 + z1) / 2 + .02; a(rect(x0, z0, x1, z1, C['vid'])); a(rect(x0, z0, x1, z1, '#fff' if not noche else '#ffe9b8', 'opacity=".12"'))
        for zz in (z0 + .04, zm + .03):
            x = x0 + .15
            while x < x1 - .12:
                if q == 1 and zz < zm and abs(x - 1.02) < .16: x += .10; continue
                t = R.random(); w = R.uniform(.075, .095)
                c = R.choice([C['bl'], C['bl'], '#d97a5b', '#e8b04b', '#6fa79a'])
                if t < .68: a(pol([(X(x - w), Y(zz + .15)), (X(x + w), Y(zz + .15)), (X(x + w * .7), Y(zz)), (X(x - w * .7), Y(zz))], c)); [a(hoja(X(x), Y(zz + .14), an, 6.2, 1.7, C['h2'] if an % 2 else C['h1'])) for an in (45, 90, 135, 67)]
                elif t < .84: a(f'<path d="M{X(x)-2.6:.1f},{Y(zz):.1f} q-3.6,-6 0,-9 q1.4,-1.6 .8,-3.6 h3.6 q-.6,2 .8,3.6 q3.6,3 0,9Z" fill="{c}"/>')
                else: [a(rect(x - .06 + j * .045, zz, x - .022 + j * .045, zz + .20 + .02 * j, cc)) for j, cc in enumerate(('#c8553d', '#2f6f73', '#e8c468'))]
                x += R.uniform(.215, .265)
        if q == 1:
            hx = 1.02; a(f'<path d="M{X(hx)-3:.1f},{Y(z0+.04):.1f} q1.4,-5 .6,-10 h4.8 q-.8,5 .6,10Z" fill="#fff1e2"/><path d="M{X(hx)-8.6:.1f},{Y(z0+.25):.1f} a8.6,8 0 0 1 17.2,0 q-8.6,2.6 -17.2,0Z" fill="{"#f0392b" if not noche else "#ff5a3c"}"/>'); [a(f'<circle cx="{X(hx)+u:.1f}" cy="{Y(z0+.25)-v:.1f}" r="{r}" fill="#fff4e6"/>') for u, v, r in ((-4.4, 2.2, 1.1), (-.6, 5.2, 1.3), (4.0, 2.6, 1.1), (1.2, 1.4, .8))]
        for zz, h in ((z0 - .06, .10), (z1 - .04, .10), (zm - .03, .06)): a(rect(x0 - .09, zz, x1 + .09, zz + h, C['marco']))
        for x in (x0, x1): a(rect(x - .05, z0 - .06, x + .05, z1 + .06, C['marco']))
    # letrero colgado con el tallado original
    for x in (-.66, .26): a(rect(x - .01, 3.3, x + .01, techo(x) + .1, '#8f8a84'))
    w, h = 1.34, .47; a(f'<g transform="translate({X(-.20):.1f},{Y(3.315):.1f})"><rect x="{-w*K/2:.1f}" y="{-h*K/2:.1f}" width="{w*K:.1f}" height="{h*K:.1f}" rx="1.2" fill="{C["let"]}"/><mask id="t"><image href="{b64("letrero-tallado.png")}" x="{-w*K/2+1:.1f}" y="{-h*K/2+.4:.1f}" width="{w*K-2:.1f}" height="{h*K:.1f}"/></mask><rect x="{-w*K/2:.1f}" y="{-h*K/2:.1f}" width="{w*K:.1f}" height="{h*K:.1f}" fill="{C["tal"]}" mask="url(#t)"/></g>')
    # techo inclinado de lámina con vigas
    r = .74; xa, xb = -AN - r, AN + r; za, zb = techo(xa) + .02, techo(xb) + .02
    for i in range(11): x = -AN - .55 + i * (2 * AN + 1.1) / 11; a(pol([(X(x), Y(techo(x) + .10)), (X(x + .10), Y(techo(x + .10) + .10)), (X(x + .10), Y(techo(x) - .06)), (X(x), Y(techo(x) - .06))], C['viga']))
    a(pol([(X(xa), Y(za)), (X(xb), Y(zb)), (X(xb), Y(zb + .15)), (X(xa), Y(za + .15))], C['borde'])); top = [(X(xa) - 1, Y(za + .14)), (X(xb) + 1, Y(zb + .14)), (X(xb) - 3, Y(zb + .62)), (X(xa) + 12, Y(za + .56))]; a(pol(top, C['techo']))
    for i in range(1, 40): u = i / 40; x0 = top[0][0] * (1 - u) + top[1][0] * u; y0 = top[0][1] * (1 - u) + top[1][1] * u; x1 = top[3][0] * (1 - u) + top[2][0] * u; y1 = top[3][1] * (1 - u) + top[2][1] * u; a(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{C["techo2"]}" stroke-width="{1.5 if i%2 else .8}"/>')
    # materas de la entrada: gris cuadrada, negra grande, tronquito
    gx, gy = X(-2.36), Y(.30)
    for i, an in enumerate((158, 28, 140, 46, 122, 64, 104, 84, 170, 14)): a(hoja(gx + (i % 3 - 1) * 2, gy - 17, an, 25 + (i * 7) % 9, 5.2, (C['h1'], C['h2'], C['h3'])[i % 3]))
    a(pol([(gx - 11, gy - 19), (gx + 11, gy - 19), (gx + 9, gy), (gx - 9, gy)], C['gris'])); a(f'<rect x="{gx-12:.1f}" y="{gy-20.5:.1f}" width="24" height="3.6" fill="{C["gris"]}"/>')
    sx = X(-1.72); [a(hoja(sx, gy - 9, an, 13, 1.7, C['h2'] if an % 3 else C['h1'])) for an in (20, 40, 62, 84, 106, 128, 150, 168)]; a(pol([(sx - 6, gy - 10), (sx + 6, gy - 10), (sx + 4.6, gy), (sx - 4.6, gy)], C['negro']))
    nx = X(2.86); [a(hoja(nx + (i % 3 - 1) * 2, gy - 22, an, 30 + (i * 5) % 13, 2.4, (C['h2'], C['h1'], C['h3'])[i % 3])) for i, an in enumerate((160, 146, 132, 118, 104, 92, 80, 66, 52, 38, 24))]; a(pol([(nx - 13, gy - 24), (nx + 13, gy - 24), (nx + 10, gy), (nx - 10, gy)], C['negro'])); a(f'<rect x="{nx-14:.1f}" y="{gy-25:.1f}" width="28" height="3.4" fill="{C["negro"]}"/>')
    # guirnalda igual a la del afiche
    B = bombillos(); d = f'M{B[0][0]-9:.1f},{B[0][1]-8:.1f}'
    for (x, y), (x2, y2) in zip(B, B[1:]): d += f' Q{x-4:.1f},{y-6:.1f} {x:.1f},{y-3.4:.1f} Q{(x+x2)/2-3:.1f},{(y+y2)/2-6:.1f} {(x+x2)/2:.1f},{(y+y2)/2-9.6:.1f}'
    x, y = B[-1]; d += f' Q{x-4:.1f},{y-6:.1f} {x:.1f},{y-3.4:.1f} l8,-6'
    a(f'<path d="{d}" fill="none" stroke="{C["cable"]}" stroke-width="1.1"/>'); [a(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{C["bomb"]}"/>') for x, y in B]
    return ''.join(s)
def bombillos(): return [(X(x), Y(techo(x) - .15)) for x in [-AN - .45 + i * (2 * AN + .9) / 12 for i in range(13)]]
def luces():                                                                                # resplandor cálido de la noche (se suma)
    s = ['<defs><radialGradient id="g"><stop offset="0" stop-color="#ffc46a" stop-opacity=".95"/><stop offset=".25" stop-color="#ff9f3f" stop-opacity=".42"/><stop offset="1" stop-color="#ff8a2a" stop-opacity="0"/></radialGradient><radialGradient id="h"><stop offset="0" stop-color="#e08a3c" stop-opacity=".55"/><stop offset=".55" stop-color="#a8602c" stop-opacity=".22"/><stop offset="1" stop-color="#7a4420" stop-opacity="0"/></radialGradient></defs>']
    s.append(f'<ellipse cx="{X(0)}" cy="{Y(2.0)}" rx="215" ry="120" fill="url(#h)"/>')
    for x, y in bombillos(): s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="15" fill="url(#g)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="#ffe3a0"/>')
    s.append(f'<ellipse cx="{X(-.2):.1f}" cy="{Y(.24):.1f}" rx="60" ry="9" fill="url(#g)" opacity=".8"/><ellipse cx="{X(-.2):.1f}" cy="{Y(1.6):.1f}" rx="42" ry="70" fill="url(#g)" opacity=".30"/>')
    for x0, x1, z0, z1 in VENT: s.append(f'<ellipse cx="{X((x0+x1)/2):.1f}" cy="{Y((z0+z1)/2):.1f}" rx="{(x1-x0)*K*.8:.1f}" ry="34" fill="url(#g)" opacity=".34"/>')
    return ''.join(s)
# ---------------------------------------------------------------- Gordo echado (unidades propias 0..230 x 0..160, piso en y=150)
def pelaje(p, n, alto, cerrado=True, sem=1):                                                # contorno con mechones de pelo
    r = random.Random(sem); L = [math.dist(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]; T = sum(L); pts = []
    for k in range(n):
        for u, h in ((k / n, 0), ((k + .55) / n, 1)):
            d = u * T; i = 0
            while d > L[i]: d -= L[i]; i += 1
            a, b = p[i], p[(i + 1) % len(p)]; f = d / L[i]; x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f; dx, dy = (b[0] - a[0]) / L[i], (b[1] - a[1]) / L[i]; q = alto * h * r.uniform(.6, 1.2); pts.append((x + dy * q + dx * q * .5, y - dx * q + dy * q * .5))
    return pts
def curva(p, m=10):                                                                         # Catmull-Rom cerrada
    o = []; n = len(p)
    for i in range(n):
        a, b, c, d = (p[(i + j - 1) % n] for j in range(4))
        for k in range(m): t = k / m; o.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    return o
P = lambda p, c: '<polygon points="%s" fill="%s"/>' % (' '.join(f'{x:.1f},{y:.1f}' for x, y in p), c)
GD = dict(o='#3b3a40', g='#6f6b6d', g2='#8c8683', b='#f4efe6', s='#d8cfc3', r='#c59a8c', n='#201d1f', l='#e58290'); GN = dict(o='#2a2329', g='#5b4a44', g2='#75604f', b='#e2c199', s='#b8946c', r='#94644e', n='#140f12', l='#b8604f')
def gordo(c):
    cola = P(pelaje(curva([(46, 118), (24, 112), (8, 88), (12, 62), (34, 50), (52, 62), (46, 82), (58, 100)]), 26, 6, sem=2), c['g']) + P(pelaje(curva([(24, 98), (12, 78), (18, 60), (36, 54), (44, 66), (34, 80)]), 14, 4, sem=3), c['b'])
    cu = P(pelaje(curva([(40, 150), (34, 122), (48, 98), (84, 88), (124, 86), (158, 78), (186, 96), (190, 150)]), 40, 5, sem=4), c['g2']) + P(pelaje(curva([(52, 112), (66, 94), (104, 86), (144, 82), (150, 98), (112, 108), (80, 114)]), 26, 5, sem=5), c['g'])
    cu += P(pelaje(curva([(38, 151), (48, 136), (86, 132), (128, 128), (150, 151)]), 24, 4, sem=6), c['b']) + P(pelaje(curva([(44, 151), (46, 128), (70, 118), (92, 130), (90, 151)]), 18, 4, sem=7), c['s']) + P(curva([(62, 152), (64, 143), (96, 141), (104, 148), (100, 153)]), c['b'])
    cu += P(pelaje(curva([(132, 150), (130, 104), (150, 84), (178, 84), (198, 104), (196, 150)]), 30, 7, sem=8), c['b']) + P(curva([(128, 153), (130, 134), (146, 126), (160, 134), (160, 153)]), c['b']) + P(curva([(170, 153), (170, 132), (186, 126), (200, 134), (202, 153)]), c['b'])
    cu += ''.join(f'<path d="M{x},{146} v6" stroke="{c["s"]}" stroke-width="1.8" stroke-linecap="round"/>' for x in (138, 146, 153, 179, 187, 194)) + f'<path d="M162,150 V128" stroke="{c["s"]}" stroke-width="2.4"/>'
    def cabeza(cerrados):
        s = ''
        for sg in (-1, 1): q = lambda x: 164 + sg * x; s += P([(q(12), 32), (q(22), -2), (q(38), 40)], c['o']) + P([(q(18), 28), (q(23), 9), (q(32), 36)], c['r'])
        s += P(pelaje(curva([(164, 22), (190, 28), (206, 52), (208, 76), (190, 98), (164, 104), (138, 98), (120, 76), (122, 52), (138, 28)]), 34, 6, sem=9), c['b'])
        s += P(curva([(164, 21), (188, 27), (203, 46), (205, 62), (194, 54), (182, 44), (172, 46), (164, 62), (156, 46), (146, 44), (134, 54), (123, 62), (125, 46), (140, 27)]), c['o'])
        s += P(curva([(144, 40), (152, 38), (156, 43), (149, 46)]), c['b']) + P(curva([(184, 40), (176, 38), (172, 43), (179, 46)]), c['b'])
        s += P(curva([(146, 80), (164, 68), (182, 80), (178, 95), (164, 99), (150, 95)]), c['b']) + f'<path d="M156,75 Q164,69 172,75 Q171,84 164,85 Q157,84 156,75Z" fill="{c["n"]}"/><path d="M164,85 V90 M164,90 Q157,96 150,90 M164,90 Q171,96 178,90" fill="none" stroke="{c["n"]}" stroke-width="2" stroke-linecap="round"/><path d="M159,93 Q164,106 169,93 Q164,95 159,93Z" fill="{c["l"]}"/>'
        for x in (148, 180): s += f'<path d="M{x-6},60 q6,5 12,0" fill="none" stroke="{c["n"]}" stroke-width="2.4" stroke-linecap="round"/>' if cerrados else f'<ellipse cx="{x}" cy="59" rx="4.9" ry="5.6" fill="{c["n"]}"/><circle cx="{x+1.7}" cy="56.8" r="1.6" fill="#fff"/>'
        return s
    cu = '<clipPath id="piso"><rect x="-10" y="-20" width="260" height="171"/></clipPath><g clip-path="url(#piso)">' + cu + P(curva([(140, 101), (164, 107), (190, 101), (184, 110), (164, 117), (146, 110)]), c['s']) + '</g>'
    return dict(cola=cola, cuerpo=cu, cabeza=cabeza(False), dormido=cabeza(True))
svg = lambda c, w=720, h=1280, vb=None: f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb or f"0 0 {w} {h}"}">{c}</svg>'
os.makedirs(OUT, exist_ok=True); w = lambda n, t: open(f'{OUT}/{n}.svg', 'w').write(t)
w('casa-dia', svg(casa(DIA, False))); w('casa-noche', svg(casa(NOC, True))); w('luces', svg(luces()))
for m, c in (('dia', GD), ('noche', GN)): [w(f'gordo-{k}-{m}', svg(v, 240, 180, '-5 -15 240 180')) for k, v in gordo(c).items()]
