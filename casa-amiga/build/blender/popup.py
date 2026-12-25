# «Cuento corto para subir a Santa Elena»: libro pop-up de papel. Cada página que se pasa levanta una escena (ciudad, montaña, flores, cabaña).
# Mecánica real: las capas quedan paralelas a la página de atrás, así que se doblan solas cuando la hoja se cierra.
# Uso: python3.11 popup.py <carpeta> <ancho> <alto> <muestras> <cuadros ini:fin:paso[,…]>
import bpy, math, os, sys, time, json, numpy as np
from mathutils import Vector, Euler
from mathutils.geometry import tessellate_polygon
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import maqueta as Q
from maqueta import Junta, caja, torno, esf, M, obj, malla, mat, lin, sm, rebote, rad, TAU, emisor
FPS = 24; T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'popup_tiempos.json')))      # {"vueltas": [4 segundos], "dur": s}
VU, DUR = T['vueltas'], T['dur']; N = round(DUR * FPS); DV = .80                              # cada hoja tarda DV en pasar
L, WX, TH, Z0, ES = 4.2, 2.06, rad(113), .34, .035                                           # largo de página, medio ancho, ángulo abierto, altura del libro, grueso del papel
FT = '/tmp/claude-0/s/793906176791/scratchpad/maq/%s.ttf'; ent = lambda t, a, b: min(1.0, max(0.0, (t - a) / (b - a)))
CLARO = np.array(lin('#fff4e2'))

def rec(J, pts, c, lift=0.0, es=ES, canto=None):                                             # recorte de papel: polígono (x, alto) con grueso
    P = [Vector((x, z, 0)) for x, z in pts]; ar = sum(P[i].x * P[(i + 1) % len(P)].y - P[(i + 1) % len(P)].x * P[i].y for i in range(len(P)))
    if ar < 0: P = P[::-1]
    n = len(P); tr = tessellate_polygon([P]); V = np.array([(p.x, -lift - es, p.y) for p in P] + [(p.x, -lift, p.y) for p in P]); c = np.array(lin(c) if isinstance(c, str) else c)
    J.mas(V[:n], np.array([(a, b, d, d) for a, b, d in tr]), c); J.mas(V, np.array([(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]), c * .55 + CLARO * .45 if canto is None else lin(canto)); return J
circ = lambda x, z, r, n=36, ry=None: [(x + r * math.cos(a), z + (ry or r) * math.sin(a)) for a in np.linspace(0, TAU, n, endpoint=False)]
rect = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def nube(x, z, s): b = [(-.62, .0, .20), (-.34, .16, .27), (.04, .24, .33), (.40, .13, .26), (.66, .0, .18)]; o = []; [o.extend([(x + s * (bx + r * math.cos(a)), z + s * (bz + r * math.sin(a))) for a in np.linspace(math.pi * .86 if i else math.pi * 1.3, math.pi * .22 if i < 4 else -math.pi * .3, 9)]) for i, (bx, bz, r) in enumerate(b)]; return o
def loma(f, n=60, x0=-WX + .06, x1=WX - .06): X = np.linspace(x0, x1, n); return [(x0, 0)] + [(float(x), float(f(x))) for x in X][:] + [(x1, 0)]
def pino(x, z, h, k=4): w = h * .30; p = [(x - h * .035, z), (x - h * .035, z + h * .14)]; iz, de = [], []; [(iz.extend([(x - w * (1 - i / k) - .01, z + h * (.14 + .80 * i / k)), (x - max(h * .012, w * (1 - (i + 1) / k) * .62), z + h * (.14 + .80 * (i + 1) / k))])) for i in range(k)]; de = [(2 * x - a, b) for a, b in iz[::-1]]; return p + iz + [(x, z + h * .965)] + de + [(x + h * .035, z + h * .14), (x + h * .035, z)]

class Esc: pass
def construir():
    bpy.ops.wm.read_factory_settings(use_empty=True); W = Q.Mundo(); W.sc = bpy.context.scene; W.solo_mallas = True; Q.HAZE.clear(); r = np.random.default_rng(5)
    MP = W.MP = mat('papel', attr='Col', rough=.96, bump=(55, .035), var=.035, transl=.06); MO = mat('petalos', attr='obj', rough=.55, bump=(20, .05), transl=.22); MV = mat('verde', attr='Col', rough=.7, transl=.18, var=.08, bump=(6, .1)); MW = mat('mesa', attr='Col', rough=.50, bump=(1.6, .10), var=.22, estira=(1, 7, 7)); MT = mat('tapa', attr='Col', rough=.75, bump=(60, .06)); W.el = []; W.emis = []
    # mesa de madera y pared clara
    J = Junta()
    for i in range(9): V, F = caja((26, 2.3, .2), .03); J.mas(V, F, np.array(lin('#ecd3ae')) * (.93 + .035 * (i % 4)), M((0, -9.2 + i * 2.31, -.10)))
    obj('mesa', J.cerrar('mesa', MW, liso=False)); obj('pared', malla('pared', [(-30, 11.6, -1), (30, 11.6, -1), (30, 11.6, 26), (-30, 11.6, 26)], [(0, 1, 2, 3)], mat('pared', lin('#8cc7d6'), rough=1, bump=(3, .02))))
    # tapas y bloque de hojas
    J = Junta(); V, F = caja((2 * WX + .24, L + .16, .10), .04); J.mas(V, F, lin('#d9603a'), M((0, -L / 2 + .02, .06))); obj('tapa', J.cerrar('tapa', MT)); J = Junta()
    for k in range(9): V, F = caja((2 * WX - .012 * (k % 3), L - .02 * (k % 2), .024), .004); J.mas(V, F, np.array(lin('#fff3df')) * (.93 + .03 * (k % 3)), M((.004 * (k % 2), -L / 2, .125 + k * .0245)))
    obj('hojas', J.cerrar('hojas', MP, liso=False)); J = Junta(); V, F = torno([(0, -WX - .12), (.17, -WX - .12), (.17, WX + .12), (0, WX + .12)], 20); J.mas(V, F, lin('#c4502e'), M((0, .02, .17), (0, math.pi / 2, 0))); obj('lomo', J.cerrar('lomo', MT))
    # hojas que pasan: malla curva que se actualiza en cada cuadro. frente = piso de su escena, revés = fondo de la siguiente
    PISO = ['#e0593a', '#f0b06a', '#8fcb7c', '#9ed484', '#a8d678']; FONDO = ['#ffe3bd', '#a9def5', '#ffdbe6', '#bfe6f2']; W.hoja = []; W.nu = nu = 25
    for i in range(4):
        F = []; 
        for a in range(nu - 1): q = a * 2; F += [(q, q + 1, q + 3, q + 2)]
        n = nu * 2; F = np.array(F); FF = np.vstack([F, F[:, ::-1] + n, [(0, 1, 1 + n, n), (n - 2, n - 1, 2 * n - 1, 2 * n - 2)], np.array([(q, q + 2, q + 2 + n, q + n) for q in range(0, n - 2, 2)]), np.array([(q + 1, q + 3, q + 3 + n, q + 1 + n) for q in range(0, n - 2, 2)])]); C = np.vstack([np.tile(lin(PISO[i]), (n, 1)), np.tile(lin(FONDO[i]), (n, 1))]); me = malla('hoja%d' % i, np.zeros((2 * n, 3)), FF, MP if i else MT, C, liso=False); W.hoja.append((obj('hoja%d' % i, me), .10 if i == 0 else .022))
    # el piso de la última escena es el bloque
    J = Junta(); V, F = caja((2 * WX, L, .012), .003); J.mas(V, F, lin(PISO[4]), M((0, -L / 2, Z0 - .008))); obj('piso4', J.cerrar('piso4', MP, liso=False))
    def pon(e, d, J, x=0, z=0, tipo='capa', lag=0, m=None, ini=0, **k): q = Esc(); q.e, q.d, q.x, q.z, q.tipo, q.lag, q.ini, q.k = e, d, x, z, tipo, lag, ini, k; q.o = obj('el', J.cerrar('el', m or MP, liso=False) if isinstance(J, Junta) else J); q.f = r.uniform(0, TAU); W.el.append(q); return q
    def letras(e, d, ren, tam, z0=.0, inter=.62, col='#ffd23f', canto='#a8481c', fu='shrikhand', ini=.35, esp=.05):
        f = bpy.data.fonts.load(FT % fu, check_existing=True); ml = bpy.data.materials.get('letra' + col) or mat('letra' + col, lin(col), rough=.6, bump=(40, .02)); mc = bpy.data.materials.get('canto' + canto) or mat('canto' + canto, lin(canto), rough=.7, bump=(40, .02)); k = 0
        for j, tx in enumerate(ren):
            ws = []
            for w in tx.split():
                c = bpy.data.curves.new('l', 'FONT'); c.body = w; c.font = f; c.size = tam; c.extrude = esp; c.bevel_depth = .006; c.resolution_u = 5; tmp = obj('tmp', c); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(tmp); no = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('normal', no); me.materials.clear(); me.materials.append(ml); me.materials.append(mc); me.polygons.foreach_set('material_index', (np.abs(no[2::3]) < .5).astype(np.int32)); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); x0, x1 = V[:, 0].min(), V[:, 0].max(); V = np.stack([V[:, 0] - (x0 + x1) / 2, -V[:, 2], V[:, 1]], -1); me.vertices.foreach_set('co', V.ravel().astype(np.float32)); me.update(); ws.append((me, x1 - x0))
            tot = sum(w for _, w in ws) + tam * .24 * (len(ws) - 1); x = -tot / 2
            if tot > 2 * WX - .15: print('OJO renglón ancho', tx, round(tot, 2))
            for me, w in ws: pon(e, d, me, x + w / 2, z0 + (len(ren) - 1 - j) * inter * tam / .62 * .9, 'pop', ini=ini + .09 * k); x += w + tam * .24; k += 1
    # ------- tapa (escena 0, acostada sobre la hoja 0)
    f_ = [('Cuento corto', .80, 1.05), ('para subir a', .56, 1.72), ('Santa Elena', .84, 2.52)]
    for tx, tam, y in f_: antes = len(W.el); letras(0, 0, [tx], tam, ini=-9, esp=.03); [setattr(q, 'tipo', 'tapa') or setattr(q, 'z', y) for q in W.el[antes:]]
    J = Junta(); rec(J, loma(lambda x: .42 + .30 * math.exp(-((x - .75) / .55) ** 2) + .16 * math.sin(2.1 * x + 1), x0=-WX + .22, x1=WX - .22), '#f7b267', 0); rec(J, loma(lambda x: .24 + .22 * math.exp(-((x + .8) / .6) ** 2) + .05 * math.sin(4 * x), x0=-WX + .22, x1=WX - .22), '#7fbf6a', .035)
    for x, h in ((-1.35, .62), (-1.05, .48), (.35, .44), (1.5, .55)): rec(J, pino(x, .16, h), '#3f8a5a', .07)
    rec(J, rect(-.42, .28, .10, .60), '#8f3f22', .07); rec(J, [(-.52, .56), (.20, .72), (.20, .80), (-.52, .64)], '#5a2614', .10); rec(J, rect(-.24, .28, -.10, .50), '#ffe08a', .11); q = pon(0, 0, J, 0, 3.98, 'tapa'); J = Junta(); rec(J, circ(-.80, .0, .25), '#ffcf3f'); pon(0, 0, J, 0, 3.40, 'tapa')
    # ------- 1 · la ciudad con afán
    J = Junta(); rec(J, circ(.95, 3.15, .62), '#ffc93c'); rec(J, circ(.95, 3.15, .46), '#ffdd6e', ES); pon(1, .05, J)
    J = Junta(); rec(J, loma(lambda x: 2.55 + .35 * math.sin(1.3 * x + .6) + .12 * math.sin(3.7 * x)), '#f3b183'); pon(1, .14, J); J = Junta(); rec(J, loma(lambda x: 1.95 + .42 * math.sin(1.1 * x + 2.6) + .10 * math.sin(4.1 * x)), '#e99a72')
    for _ in range(90):
        x = r.uniform(-1.9, 1.9); t = 1.95 + .42 * math.sin(1.1 * x + 2.6) + .10 * math.sin(4.1 * x); z = r.uniform(.9, t - .12); s = r.uniform(.05, .08); rec(J, rect(x, z, x + s, z + s), ['#fff0d0', '#f7c98b', '#d97a5b', '#fbe3c0'][int(r.integers(0, 4))], ES, .014)
    pon(1, .30, J)
    def torre(J, x, w, h, c, lift=0, vent='#fff0c8', punta=0):
        rec(J, rect(x - w / 2, 0, x + w / 2, h) if not punta else [(x - w / 2, 0), (x + w / 2, 0), (x + w / 2, h * .80), (x + .03, h * 1.0), (x + .012, h * 1.20), (x - .012, h * 1.20), (x - .03, h), (x - w / 2, h * .80)], c, lift); nx = max(2, int(w / .15)); m = w / nx
        for i in range(nx):
            for z in np.arange(.18, h * (.74 if punta else 1) - .12, .19): rec(J, rect(x - w / 2 + m * (i + .25), z, x - w / 2 + m * (i + .75), z + .10), vent if r.random() < .8 else '#7fc4cf', lift + ES, .010)
    J = Junta(); torre(J, -.35, .56, 2.65, '#fbeedb', 0, '#c98a5c', 1); torre(J, -1.45, .62, 2.05, '#e2725b'); torre(J, .50, .66, 2.25, '#d9603a'); torre(J, 1.40, .70, 1.85, '#f0a04b'); pon(1, .75, J, lag=.03)
    J = Junta(); torre(J, -1.72, .52, 1.35, '#f4c04f', 0, '#fff6df'); torre(J, -.98, .60, 1.72, '#5fb3a8', 0, '#e8fbf2'); torre(J, -.02, .62, 1.38, '#f08a6b', 0, '#fff0d0'); torre(J, .92, .54, 1.62, '#3f8f8a', 0, '#fff0c8'); torre(J, 1.65, .50, 1.18, '#f7d27c', 0, '#c9714a'); pon(1, 1.25, J, lag=.06)
    J = Junta()
    for i, (x, w, h, c, t) in enumerate([(-1.62, .62, .56, '#fff0da', '#d9603a'), (-.93, .58, .74, '#f2a7a0', '#b84f38'), (-.26, .60, .52, '#8fcabb', '#d9603a'), (.42, .60, .70, '#ffd27a', '#b84f38'), (1.08, .58, .54, '#f6efe2', '#d9704a'), (1.70, .52, .66, '#9fc4e6', '#b84f38')]):
        rec(J, rect(x - w / 2, 0, x + w / 2, h), c, .02 * (i % 2)); rec(J, [(x - w / 2 - .06, h - .02), (x + w / 2 + .06, h - .02), (x, h + .26)], t, .02 * (i % 2) + ES); rec(J, rect(x - .07, 0, x + .07, .26), '#8a4a2a', .02 * (i % 2) + ES, .012); [rec(J, rect(x + s * w * .28 - .06, h * .52, x + s * w * .28 + .06, h * .52 + .13), '#6fb0c4', .02 * (i % 2) + ES, .012) for s in (-1, 1)]
    pon(1, 1.80, J, lag=.09)
    def bus(c, w, h, bus_=True):
        J = Junta(); rec(J, [(-w / 2, .08), (w / 2, .08), (w / 2, h * .62), (w / 2 - .05, h), (-w / 2 + .04, h), (-w / 2, h * .8)], c); n = 4 if bus_ else 2
        for i in range(n): u = -w / 2 + .07 + i * (w - .12) / n; rec(J, rect(u, h * .55, u + (w - .12) / n - .035, h * .86), '#dff3f5', ES, .01)
        for s in (-1, 1): rec(J, circ(s * w * .30, .085, .085, 20), '#3a2a22', ES + .005, .02); rec(J, circ(s * w * .30, .085, .038, 14), '#fff0d8', ES + .025, .01)
        return J
    J = Junta()
    for x, c in ((-1.8, '#58a854'), (-1.28, '#6cba5e'), (1.45, '#58a854'), (1.86, '#6cba5e')): rec(J, rect(x - .025, 0, x + .025, .30), '#8a5630'); rec(J, circ(x, .46, .21, 20), c, .02); rec(J, circ(x + .06, .52, .11, 16), '#8fd077', .055)
    pon(1, 2.95, J, lag=.12); pon(1, 3.30, bus('#ff7b4f', 1.02, .54), tipo='pista', pista=(-1.35, 1.2, .8, 3.4)); J = Junta(); rec(J, rect(-1.95, 0, 1.95, .035), '#fff3d6'); [rec(J, rect(x - .02, 0, x + .02, .16), '#fff3d6', .01) for x in np.linspace(-1.9, 1.9, 13)]; rec(J, rect(-1.95, .12, 1.95, .155), '#fff3d6', .02); pon(1, 3.75, J, lag=.15)
    pon(1, 2.18, bus('#2f9a8c', .86, .44), tipo='pista', pista=(-1.5, 1.35, .5, 3.4)); pon(1, 2.34, bus('#ffc72e', .50, .32, False), tipo='pista', pista=(1.6, -1.2, .4, 3.4), alreves=1)
    # ------- 2 · una carretera que subía al cielo
    h2 = [lambda x: 2.95 + .40 * math.sin(1.2 * x - .6) + .10 * math.sin(3.1 * x), lambda x: 2.30 + .42 * math.sin(1.05 * x + 2.2) + .08 * math.sin(3.7 * x), lambda x: 1.58 + .34 * math.sin(1.25 * x + 4.6) + .06 * math.sin(4.3 * x), lambda x: .86 + .20 * math.sin(1.35 * x + 1.2) + .04 * math.sin(4.6 * x)]
    def via(J, f, x0, x1, u0, u1, w, lift): X = np.linspace(x0, x1, 40); K = [f(x) * (u0 + (u1 - u0) * i / 39) for i, x in enumerate(X)]; rec(J, [(x, z + w / 2) for x, z in zip(X, K)] + [(x, z - w / 2) for x, z in list(zip(X, K))[::-1]], '#fff0cc', lift, .014)
    for k, (d, c) in enumerate(((.10, '#9bd3cf'), (.55, '#76bf97'), (1.10, '#57a968'), (1.75, '#86c65f'))):
        J = Junta(); rec(J, loma(h2[k]), c)
        if k == 1: via(J, h2[1], -1.9, 1.95, .97, .70, .09, ES)
        if k == 2: via(J, h2[2], 1.98, -1.98, .92, .62, .13, ES)
        if k == 3: W.via = h2[3]; via(J, h2[3], -1.98, 1.98, .55, .92, .20, ES)
        for _ in range((0, 9, 9, 6)[k]):
            x = r.uniform(-1.85, 1.85); u = r.uniform(.25, .52) if k < 3 else r.uniform(.05, .22); rec(J, pino(x, h2[k](x) * u, (.0, .30, .38, .42)[k] * r.uniform(.85, 1.2)), ['#3f8f6a', '#2f7a50', '#4c9c57'][k - 1], ES + .004 * _)
        pon(2, d, J, lag=.03 * k)
    J = Junta(); a, b = (-2.0, 1.55), (2.0, 3.65); rec(J, [(a[0], a[1]), (b[0], b[1]), (b[0], b[1] + .022), (a[0], a[1] + .022)], '#7a5a48', 0, .012); pon(2, .86, J)      # metrocable
    J = Junta(); rec(J, rect(-.012, -.02, .012, .16), '#7a5a48', 0, .012); rec(J, [(-.15, -.26), (.15, -.26), (.19, -.06), (.13, .0), (-.13, .0), (-.19, -.06)], '#ff7b4f'); rec(J, rect(-.115, -.15, .115, -.045), '#e8fbff', ES, .012); 
    for q in (0, .5): pon(2, .90, J.cerrar('cabina', MP, liso=False), tipo='cable', cable=(a, b, q))
    for x, z, s, d in ((-1.15, 3.30, .78, .35), (.62, 3.05, .62, 1.38), (1.35, 3.72, .60, .32), (-1.30, 2.30, .55, 1.45)): J = Junta(); rec(J, nube(0, 0, s), '#ffffff'); rec(J, rect(-.006, s * .5, .006, max(.3, 4.15 - z)), '#fff6e6', -.01, .008); pon(2, d, J, x, z, 'hilo')
    def carro_():
        J = Junta(); rec(J, [(-.30, .07), (.31, .07), (.32, .17), (.27, .22), (.12, .235), (.07, .37), (-.25, .37), (-.30, .23)], '#f07a2b'); rec(J, rect(-.215, .235, -.085, .335), '#e6f7f7', ES, .01); rec(J, [(-.06, .235), (.075, .235), (.045, .335), (-.06, .335)], '#e6f7f7', ES, .01); rec(J, rect(-.24, .37, .06, .39), '#8a5630', 0, .03); rec(J, rect(-.22, .39, -.06, .47), '#c98f4e', .01, .02); [rec(J, circ(x, .075, .075, 20), '#3a2a22', ES, .02) or rec(J, circ(x, .075, .034, 14), '#fff0d8', ES + .02, .01) for x in (-.18, .19)]; rec(J, circ(.02, .45, .06, 12), '#5aa548', .01, .02); return J
    pon(2, 1.86, carro_(), tipo='via')
    for d, xs, h, c in ((2.35, (-1.7, -1.05, 1.15, 1.75), .74, '#3f9460'), (2.95, (-1.82, -1.2, -.62, 1.35, 1.88), .66, '#57ab64'), (3.5, (-1.6, -.95, .95, 1.62), .52, '#3f9460')):
        J = Junta(); [rec(J, pino(x, 0, h * r.uniform(.85, 1.15)), c, .006 * i) for i, x in enumerate(xs)]; pon(2, d, J, lag=.10 + d * .01)
    J = Junta(); rec(J, rect(-.03, 0, .03, .52), '#8a5630', -.02); rec(J, [(-.42, .34), (.30, .34), (.44, .46), (.30, .58), (-.42, .58)], '#ffcf3f'); rec(J, [(-.30, .435), (.12, .435), (.12, .39), (.26, .46), (.12, .53), (.12, .485), (-.30, .485)], '#b5522c', ES, .012); pon(2, 3.25, J, .12, 0, 'pop', ini=.5)
    for x, y, s_, d in ((-.35, .30, .42, 2.6), (.75, .22, .36, 3.05)): J = Junta(); rec(J, nube(0, 0, s_), '#ffffff'); pon(2, d, J, x, y, 'hilo')
    # ------- 3 · flores
    J = Junta(); [rec(J, pino(x, 0, h), c, .006 * i) for i, (x, h, c) in enumerate([(-1.7, 3.1, '#8cc9b4'), (-.95, 3.5, '#9ad3bd'), (-.1, 3.0, '#8cc9b4'), (.75, 3.6, '#9ad3bd'), (1.55, 3.2, '#8cc9b4')])]; pon(3, .12, J)
    J = Junta(); [rec(J, pino(x, 0, h), c, .006 * i) for i, (x, h, c) in enumerate([(-1.45, 2.5, '#4f9f7c'), (-.5, 2.75, '#439270'), (.35, 2.4, '#4f9f7c'), (1.2, 2.8, '#439270')])]; pon(3, .60, J, lag=.03)
    J = Junta(); rec(J, loma(lambda x: .95 + .22 * math.sin(1.5 * x + .8)), '#6cb868'); pon(3, 1.05, J, lag=.05); J = Junta(); rec(J, loma(lambda x: .55 + .16 * math.sin(1.9 * x + 3.0)), '#93cf66'); pon(3, 1.75, J, lag=.08)
    def flor(tipo, R):
        J = Junta()
        if tipo == 'girasol': [rec(J, [(R * (q * math.cos(a) - s * .16 * math.sin(a)), R * (q * math.sin(a) + s * .16 * math.cos(a))) for q, s in ((.25, -.6), (.65, -1), (1.0, 0), (.65, 1), (.25, .6))], c, l, .02) for a, c, l in [(k * TAU / 14, '#ffc21f', 0) for k in range(14)] + [((k + .5) * TAU / 14, '#ffdb5a', .022) for k in range(14)]]; rec(J, circ(0, 0, R * .36), '#6b3a1c', .044, .03); [rec(J, circ(R * .26 * math.sqrt(i / 22) * math.cos(i * 2.4), R * .26 * math.sqrt(i / 22) * math.sin(i * 2.4), R * .035, 8), '#c98a3c', .074, .01) for i in range(22)]
        elif tipo == 'margarita': [rec(J, [(R * (q * math.cos(a) - s * .15 * math.sin(a)), R * (q * math.sin(a) + s * .15 * math.cos(a))) for q, s in ((.2, -.5), (.75, -1), (.98, -.4), (.98, .4), (.75, 1), (.2, .5))], '#ffffff', .012 * (k % 2), .018) for k in range(12) for a in [k * TAU / 12]]; rec(J, circ(0, 0, R * .28), '#ffc93c', .03, .03)
        else:
            cs = dict(rosa=('#f47fa8', '#ffa9c4', '#ffd0de'), lila=('#8f83e8', '#b1a4f4', '#dcd3ff'), rojo=('#e8485a', '#ff7a78', '#ffc0ac'), azul=('#5f93e6', '#8fb8f5', '#d3e4ff'))[tipo]
            for j, c in enumerate(cs): n = 9 - j * 2; q = R * (1 - .28 * j); rec(J, [((q * (.86 + .14 * math.cos(n * a))) * math.cos(a + j * .3), (q * (.86 + .14 * math.cos(n * a))) * math.sin(a + j * .3)) for a in np.linspace(0, TAU, 90, endpoint=False)], c, j * .03, .026)
            rec(J, circ(0, 0, R * .16), '#ffd84a', .09, .02)
        return J
    W.flor = flor; tip = ['girasol', 'rosa', 'margarita', 'lila', 'rojo', 'azul']; me = {t: flor(t, 1.0) for t in tip}; me = {t: J.cerrar('flor_' + t, MP, liso=False) for t, J in me.items()}
    def mata(e, d, x, h, t, R, ini):
        J = Junta(); rec(J, [(-.022, 0), (.022, 0), (.016, h), (-.016, h)], '#3f8f4c'); [rec(J, [(0, z), (s * .20, z + .06), (s * .30, z + .20), (s * .12, z + .17)], '#58a854', .004, .018) for s, z in ((-1, h * .22), (1, h * .42))]; pon(e, d, J, x, 0, 'pop', ini=ini, pie=1); pon(e, d + .05, me[t], x, h, 'pop', ini=ini + .10, R=R, gira=1)
    k = 0
    for d, xs, h, R in ((1.30, (-1.65, -.95, -.2, .55, 1.30), 1.75, .33), (2.0, (-1.35, -.58, .2, .95, 1.68), 1.12, .32), (2.55, (-1.72, -.98, -.24, .54, 1.28), .72, .28), (3.05, (-1.40, -.62, .18, .92, 1.66), .48, .26), (3.55, (-1.74, -1.02, -.24, .52, 1.26), .26, .24)):
        for x in xs: mata(3, d, x + r.uniform(-.06, .06), h * r.uniform(.82, 1.16), tip[(k * 5 + int(d * 2)) % 6], R * r.uniform(.88, 1.15), .22 + .040 * ((k * 7) % 25)); k += 1
    # barranquero en su rama y mariposas
    J = Junta(); rec(J, [(-2.0, 2.78), (-.35, 2.92), (-.33, 2.98), (-2.0, 2.90)], '#8a5630'); rec(J, [(-.9, 2.90), (-.60, 3.16), (-.56, 3.13), (-.82, 2.90)], '#8a5630', 0); [rec(J, [(x, z), (x + .16, z + .08), (x + .26, z + .02), (x + .12, z - .05)], '#58a854', .02, .015) for x, z in ((-.60, 3.14), (-.40, 2.98), (-1.75, 2.90))]; pon(3, .95, J, lag=.05)
    J = Junta(); rec(J, [(.03, -.05), (.07, -.05), (.10, -.72), (.17, -.80), (.10, -.92), (.02, -.80), (.055, -.72)], '#2f86c4', -.01, .018); rec(J, [(-.02, -.05), (.02, -.05), (.0, -.62), (.05, -.71), (-.03, -.82), (-.09, -.70), (-.035, -.62)], '#3a9bd4', .0, .018); rec(J, [(-.13, .0), (.10, -.10), (.15, .22), (.05, .45), (-.10, .42), (-.17, .18)], '#3fae76', .01); rec(J, [(-.02, -.02), (.13, -.12), (.17, .22), (.06, .30)], '#2f8f86', .05, .02); rec(J, circ(-.04, .50, .155, 28), '#3fae76', .02); rec(J, [(-.18, .55), (-.10, .67), (.04, .68), (.12, .56), (-.02, .59)], '#4fb4e8', .06, .02); rec(J, [(-.20, .47), (-.02, .43), (.10, .50), (-.02, .55), (-.16, .53)], '#22201f', .06, .02); rec(J, circ(-.075, .495, .026, 12), '#e8574a', .085, .01); rec(J, [(-.18, .51), (-.38, .42), (-.17, .43)], '#22201f', .05, .02); q = pon(3, 1.0, J, -1.15, 2.92, 'pop', ini=.55, ave=1)
    for x, z, c, i in ((.45, 2.70, '#ff9f3c', 0), (1.35, 2.25, '#ff7fa8', 1), (-.25, 2.10, '#6fa8f0', 2)):
        for s in (-1, 1): J = Junta(); rec(J, [(0, -.02), (s * .10, .16), (s * .24, .20), (s * .27, .08), (s * .15, .0), (s * .20, -.12), (s * .10, -.18), (0, -.06)], c, 0, .014); rec(J, circ(s * .17, .10, .035, 12), '#fff4d8', .014, .008); pon(3, 1.5 + .3 * i, J, x, z, 'ala', lado=s, fase=i)
    # ------- 4 · la cabaña
    J = Junta(); rec(J, circ(-1.05, 3.05, .55), '#ffcf4a'); rec(J, circ(-1.05, 3.05, .40), '#ffe07e', ES); pon(4, .05, J); J = Junta(); rec(J, loma(lambda x: 2.35 + .35 * math.sin(1.2 * x + 1.0)), '#a9d6a0'); pon(4, .15, J)
    J = Junta(); [rec(J, pino(x, 0, h), c, .006 * i) for i, (x, h, c) in enumerate([(-1.75, 2.7, '#5aa77a'), (-1.1, 3.2, '#4c9a6d'), (.2, 3.3, '#5aa77a'), (1.05, 3.55, '#4c9a6d'), (1.72, 2.9, '#5aa77a')])]; pon(4, .50, J, lag=.03)
    zt = lambda x: 1.62 + .34 * (x + 1.45) / 2.9; J = Junta(); z = .16
    while z < 1.96: x0 = -1.45 if z + .13 <= 1.62 else min(1.45, -1.45 + (z + .13 - 1.62) / .34 * 2.9); x0 < 1.4 and rec(J, rect(x0, z, 1.45, z + .125), ['#8f4122', '#a04b28', '#96441f', '#aa5530'][int(r.integers(0, 4))], .004 * (int(z * 50) % 3), .035); z += .13
    for a, b, c, d in ((-1.28, .70, -.55, 1.26), (.42, .74, 1.30, 1.36)): [rec(J, rect(*q), '#6f2f17', .045, .03) for q in ((a - .05, b - .05, c + .05, b), (a - .05, d, c + .05, d + .05), (a - .05, b, a, d), (c, b, c + .05, d))]
    [rec(J, rect(*q), '#6f2f17', .045, .03) for q in ((-.43, .16, -.37, 1.50), (.27, .16, .33, 1.50), (-.45, 1.46, .35, 1.53))]; rec(J, rect(-1.62, .02, 1.62, .16), '#c08550', .06, .08); rec(J, [(-1.78, 1.60), (1.80, 2.02), (1.80, 2.15), (-1.78, 1.73)], '#4a2a1c', .06, .07); rec(J, [(-1.74, 1.55), (1.76, 1.965), (1.76, 2.02), (-1.74, 1.60)], '#b9743f', .10, .05); pon(4, 1.25, J, lag=.06)
    mv, W.luzv = emisor('ventana', lin('#ffd98a'), 1); J = Junta(); [rec(J, rect(*q), (1, 1, 1), .042, .006) for q in ((-1.28, .70, -.55, 1.26), (.42, .74, 1.30, 1.36), (-.37, .16, .27, 1.46))]; pon(4, 1.25, J, lag=.06, m=mv); J = Junta()
    for a, c, z in ((-1.28, -.55, .70), (-1.28, -.55, .985), (.42, 1.30, .74), (.42, 1.30, 1.05)):
        rec(J, rect(a, z, c, z + .03), '#8a4a24', .05, .02); x = a + .08
        while x < c - .05: s = r.uniform(.045, .065); rec(J, [(x - s * .8, z + .03), (x + s * .8, z + .03), (x + s, z + .03 + s * 1.7), (x - s, z + .03 + s * 1.7)], ['#fff4e2', '#e8574a', '#5fb3a8', '#f4c04f', '#8f83e8'][int(r.integers(0, 5))], .05, .02); rec(J, [(x, z + .03 + s * 1.6), (x - s * 1.1, z + .10 + s * 2.6), (x, z + .06 + s * 2.2), (x + s * 1.1, z + .10 + s * 2.6)], '#4f9c50', .045, .012); x += r.uniform(.13, .17)
    for x, z, w, h, c in ((-.23, 1.02, .20, .26, '#e8574a'), (.05, 1.08, .22, .20, '#5fb3a8'), (.04, .74, .16, .22, '#f4c04f')): rec(J, rect(x - .02, z - .02, x + w + .02, z + h + .02), '#6f3a20', .05, .012); rec(J, rect(x, z, x + w, z + h), '#fff8ea', .062, .006); rec(J, circ(x + w / 2, z + h / 2, w * .28, 16), c, .068, .006)
    pon(4, 1.25, J, lag=.06)
    J = Junta(); rec(J, [(x, z) for x, z in [(-.52 + .04, 0), (.52 - .04, 0), (.52, .04), (.52, .30), (.48, .34), (-.48, .34), (-.52, .30), (-.52, .04)]], '#e6b473', 0, .05); s_ = pon(4, 1.42, J, -.04, 1.52, 'pop', ini=.42, sin_giro=1)
    mt = bpy.data.materials.new('tallado'); mt.use_nodes = True; Nn, Ll = mt.node_tree.nodes, mt.node_tree.links; t = Nn.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(Q.ASSETS, 'letrero-tallado.png')); t.image.colorspace_settings.name = 'Non-Color'; b = Nn['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin('#5a2612'), 1); b.inputs['Roughness'].default_value = .8; Ll.new(t.outputs[0], b.inputs['Alpha']); me_ = malla('tallado', [(-.46, -.053, .0), (.46, -.053, .0), (.46, -.053, .345), (-.46, -.053, .345)], [(0, 1, 2, 3)], mt, liso=False); u = me_.uv_layers.new(name='UV'); u.data.foreach_set('uv', np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32)); pon(4, 1.42, me_, -.04, 1.52, 'pop', ini=.42, sin_giro=1)
    W.focos = []
    for i in range(15): x = -1.62 + 3.24 * i / 14; m, e = emisor('foco%d' % i, lin('#ffd98a'), 1); J = Junta(); rec(J, circ(0, 0, .045, 16), (1, 1, 1), 0, .03); pon(4, 1.36, J, x, 1.50 + .118 * (x + 1.62) - .085 * abs(math.sin(math.pi * i / 3.5)), m=m, tipo='foco'); W.focos.append((e, i))
    mg = bpy.data.materials.new('gordo'); mg.use_nodes = True; Nn, Ll = mg.node_tree.nodes, mg.node_tree.links; t = Nn.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(Q.ASSETS, 'album', 'gordo-sticker.webp')); t.image.alpha_mode = 'CHANNEL_PACKED'; b = Nn['Principled BSDF']; b.inputs['Roughness'].default_value = .7; g = Nn.new('ShaderNodeGamma'); g.inputs[1].default_value = 1.45; mx = Nn.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.clamp_result = True; mx.inputs[7].default_value = (.66, .64, .60, 1); Ll.new(t.outputs[0], g.inputs[0]); Ll.new(g.outputs[0], mx.inputs[6]); Ll.new(mx.outputs[2], b.inputs['Base Color']); Ll.new(t.outputs[1], b.inputs['Alpha']); gw, gh = .95, .95 * 888 / 1340; me_ = malla('gordo', [(-gw, 0, 0), (gw, 0, 0), (gw, 0, 2 * gh), (-gw, 0, 2 * gh)], [(0, 1, 2, 3)], mg, liso=False); u = me_.uv_layers.new(name='UV'); u.data.foreach_set('uv', np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32)); pon(4, 2.95, me_, .72, -.14, 'pop', ini=.75, gordo=1)
    J = Junta(); rec(J, loma(lambda x: .24 + .10 * math.sin(2.3 * x + 1.4)), '#8fcf6c'); pon(4, 1.95, J, lag=.09); k = 0
    for d, xs, h, R in ((1.70, (-1.78, 1.80), .72, .22), (2.25, (-1.70, -1.18, -.66), .46, .23), (2.75, (-1.42, -.90, 1.74), .36, .22), (3.25, (-1.72, -1.10, -.45), .24, .21), (3.62, (1.05, 1.62, -.78, .35), .16, .17)):
        for x in xs: mata(4, d, x, h * r.uniform(.85, 1.15), tip[(k * 5 + 1) % 6], R * r.uniform(.9, 1.1), .55 + .06 * k); k += 1
    # decoración de la mesa: flores de verdad y un lápiz
    Q.flores(W, MO, MV)
    for t, x, y, s, c, rz in (('hortensia', -3.0, -4.2, .95, '#f7a8c9', 0), ('margarita', -2.75, -5.3, 1.15, '#fffaf0', .4), ('clavel', 2.95, -4.9, 1.0, '#ff8a3d', 1), ('hortensia', 3.2, -1.6, 1.1, '#8f8fe8', 0), ('hortensia', -2.1, 1.25, 1.25, '#f7a8c9', 0), ('margarita', -1.0, 1.75, 1.5, '#ffffff', .3), ('girasol', .35, 1.45, 1.5, '#ffc21f', .2), ('hortensia', 1.55, 1.7, 1.2, '#8fb2f0', 0), ('clavel', 2.45, 1.2, 1.25, '#ff7a5c', .5), ('girasol', -3.2, -1.2, 1.2, '#ffc21f', .6), ('margarita', 2.75, -5.9, 1.0, '#ffd9e8', 0)):
        o = obj('fl', W.fl[t], (x, y, .14), (rad(-18), 0, rz), s, lin(c)); t == 'girasol' and obj('c', W.fl['centro'], padre=o); t == 'margarita' and obj('b', W.fl['boton'], padre=o)
    J = Junta(); V, F = torno([(0, 0), (.02, .06), (.075, .30), (.075, 2.3), (0, 2.3)], 6); J.mas(V, F, lin('#f7b52e'), M((0, 0, 0))); V, F = torno([(.078, 2.3), (.078, 2.45), (.07, 2.62), (0, 2.62)], 12); J.mas(V, F, lin('#f29a9a')); obj('lapiz', J.cerrar('lapiz', MT, liso=False), (-1.6, -5.35, .08), (0, rad(90), rad(-14)))
    # luz: ventana cálida con sombra de hojas
    sc = W.sc; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*lin('#f4f1ea'), 1); w.node_tree.nodes['Background'].inputs[1].default_value = .62
    l = bpy.data.lights.new('sol', 'SUN'); l.energy = 3.5; l.angle = rad(5); l.color = lin('#fff0da'); o = bpy.data.objects.new('sol', l); sc.collection.objects.link(o); o.rotation_euler = (rad(40), rad(-20), rad(-22)); l = bpy.data.lights.new('rel', 'AREA'); l.size = 6; l.energy = 190; l.color = lin('#fff8ee'); o = bpy.data.objects.new('rel', l); sc.collection.objects.link(o); o.location = (4, -11, 6.5); o.rotation_euler = (Vector((0, 0, 1)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    l = W.punto = bpy.data.lights.new('cab', 'POINT'); l.color = (1, .68, .35); l.shadow_soft_size = .3; o = bpy.data.objects.new('cab', l); sc.collection.objects.link(o); o.location = (0, -2.6, 1.5); c = bpy.data.cameras.new('cam'); W.cam = bpy.data.objects.new('cam', c); sc.collection.objects.link(W.cam); sc.camera = W.cam; c.dof.use_dof = True
    print('piezas', len(W.el)); return W

def giro(i, t):                                                                              # ángulo de la hoja i: arranca despacio, cae, y rebota un pelito
    if i < 0: return TH
    if i > 3: return 0.0
    u = ent(t, VU[i], VU[i] + DV); a = TH * (u * u * (3 - 2 * u)) ; e = t - VU[i] - DV * .97
    return a - (rad(4.5) * math.exp(-6 * e) * abs(math.sin(13 * e)) if e > 0 else 0)
def dobla(W, i, th):                                                                         # la punta de la hoja va atrasada: se curva
    o, g = W.hoja[i]; nu = W.nu; s = np.linspace(0, 1, nu); q = th / TH; cu = (.05 if i == 0 else .95) * math.sin(math.pi * min(1, max(0, q))) ** 1.0; a = th - cu * s ** 1.4; ds = L / (nu - 1); y = np.concatenate([[0], np.cumsum(-np.cos(a[:-1]) * ds)]); z = np.concatenate([[0], np.cumsum(np.sin(a[:-1]) * ds)]); n = np.stack([np.sin(a), np.cos(a)], -1); up = Z0 + .024 * (4 - i) * (1 - q) + .004; sh = q * (.10 if i == 0 else -.024 * i); w = WX + (.12 if i == 0 else 0); V = []
    for lado in (1, 0): V += [(sx * w, y[k] + n[k, 0] * (sh - (0 if lado else g)), up + z[k] + n[k, 1] * (sh - (0 if lado else g))) for k in range(nu) for sx in (-1, 1)]
    o.data.vertices.foreach_set('co', np.array(V, np.float32).ravel()); o.data.update(); W.curva[i] = np.hypot(y, z), np.arctan2(z, -y + 1e-6), .022 * math.sin(math.pi * min(1, max(0, q)))
def debajo(W, q, fa, z, R):                                                                  # la hoja que pasa va curvada: lo de abajo se acuesta hasta caber debajo y no la atraviesa
    r, p, mg = W.curva[q.e - 1]; D = q.d + .024 * q.e
    if mg < 1e-4: return fa
    q.alto = getattr(q, 'alto', None) or max(v[2] for v in q.o.bound_box); h = z + R * q.alto * np.linspace(0, 1, 7); cabe = lambda f: np.all(np.arctan2(h * math.sin(f), D + h * math.cos(f)) <= np.interp(np.hypot(D + h * math.cos(f), h * math.sin(f)), r, p) - mg)
    if fa <= 0 or cabe(fa): return fa
    a, b = 0.0, fa
    for _ in range(14): m = (a + b) / 2; a, b = (m, b) if cabe(m) else (a, m)
    W.toca = max(W.toca, fa - a); return a
def cuadro(W, n):
    t = n / FPS; th = [giro(i, t) for i in range(4)]; W.curva, W.toca = {}, 0.0
    for i in range(4): dobla(W, i, th[i])
    for q in W.el:
        if q.tipo == 'tapa':                                                                  # pegado a la tapa
            a = th[0]; q.o.hide_render = a > rad(100); e = np.array((0, -math.cos(a), math.sin(a))); nn = np.array((0, math.sin(a), math.cos(a))); q.o.location = e * (L - q.z if False else q.z) * 1.0 + nn * .012 + (q.x, 0, Z0 + .10 * (1 - a / TH)); q.o.location = np.array((q.x, 0, Z0 + .024 * 4 * (1 - a / TH) + .004)) + e * (q.z) + nn * .008; q.o.rotation_euler = (-math.pi / 2 - a, 0, 0) if False else (math.pi * 1.5 - a - math.pi * 2, 0, 0); q.o.scale = (1, .8, 1); continue
        fa, ce = giro(q.e - 1, t - q.lag), th[q.e] if q.e <= 3 else 0.0; ab = fa - ce; q.o.hide_render = ab < rad(3)
        if q.o.hide_render: continue
        t0 = VU[q.e - 1] + DV * .62; tt = t - t0; e = Vector((0, -math.cos(ce), math.sin(ce))); up = Vector((0, -math.cos(fa), math.sin(fa))); nn = Vector((0, math.sin(ce), math.cos(ce))); x, z, sx, rz, s = q.x, q.z, 1.0, 0.0, 1.0; k = q.k
        if q.tipo == 'pop': s = max(.001, rebote(ent(tt, q.ini, q.ini + .42)))
        if q.tipo == 'pista': a, b, t1, t2 = k['pista']; u = ent(tt, t1, t2); x = a + (b - a) * u; z = .02 + .012 * abs(math.sin(16 * t)); sx = -1 if k.get('alreves') else 1
        if q.tipo == 'via': u = .06 + .84 * sm(ent(tt, .15, 2.9)); x = -1.9 + 3.8 * u; f = lambda x: W.via(x) * (.55 + .37 * (x + 1.98) / 3.96); z = f(x) - .03 + .008 * abs(math.sin(15 * t)); rz = -math.atan2(f(x + .05) - f(x - .05), .1)
        if q.tipo == 'cable': a, b, f = k['cable']; u = (f + .10 * tt) % 1.0; x = a[0] + (b[0] - a[0]) * u; z = a[1] + (b[1] - a[1]) * u - .14; rz = .05 * math.sin(2.3 * t + q.f); s = min(1, ent(u, 0, .05) * 1.0, ent(1 - u, 0, .05)) or .001
        if q.tipo == 'hilo': x += .05 * math.sin(1.3 * t + q.f); rz = .04 * math.sin(1.6 * t + q.f)
        if q.tipo == 'ala': x += .16 * math.sin(1.5 * t + k['fase'] * 2); z += .12 * math.sin(2.6 * t + k['fase']); 
        if k.get('gira'): rz = .16 * math.sin(1.4 * t + q.f) + (1 - min(1, s)) * 2.4
        if k.get('ave'): rz = .05 * math.sin(2 * t)
        if k.get('gordo'): rz = .018 * math.sin(3 * t); s *= 1 + .012 * math.sin(2.6 * t)
        R = k.get('R', 1.0) * s; f2 = debajo(W, q, fa, z, R) if q.e > 0 else fa; up = Vector((0, -math.cos(f2), math.sin(f2))) if f2 != fa else up; ap = max(.02, min(1, ab / TH)); pr = min(1.0, ap * 1.1); q.o.location = Vector((x, 0, Z0 + .024 * max(0, 4 - q.e) * (1 - (ce / TH)) + .008)) + e * (q.d + .024 * (q.e - 1) + .024) + up * z + nn * 0
        bas = up; pe = Vector((1, 0, 0)).cross(bas); Rm = __import__('mathutils').Matrix((Vector((1, 0, 0)), pe * -1 if pe.y < 0 else pe, bas)).transposed()
        if k.get('lado'): b = .15 + 1.15 * abs(math.sin(8 * t + k['fase'])); Rm = Rm @ Euler((0, 0, k['lado'] * -b)).to_matrix()
        q.o.rotation_euler = (Rm @ Euler((0, rz, 0)).to_matrix()).to_euler(); q.o.scale = (sx * R, pr * (R if 'R' in k else 1), R)
    enc = VU[3] + DV; W.luzv.inputs[1].default_value = .75 + 2.6 * sm(ent(t, enc + .5, enc + 1.1)); W.punto.energy = 26 * sm(ent(t, enc + .5, enc + 1.1))
    for e, i in W.focos: e.inputs[1].default_value = .8 + 7 * rebote(ent(t, enc + .55 + .05 * i, enc + .8 + .05 * i))
    # cámara: de arriba (se lee la tapa) baja a la altura del libro; un vaivén leve deja ver las capas
    u = sm(ent(t, VU[0] - .25, VU[0] + 1.25)); v = sm(ent(t, enc - .2, DUR - .6)); mz = lambda a, b, k: a + (b - a) * k; el = rad(mz(mz(66, 23, u), 20, v)); R = mz(mz(11.9, 14.1, u), 13.3, v); m = Vector((0, -2.0, .2)).lerp(Vector((0, -1.2, 2.45)), u).lerp(Vector((0, -1.4, 2.42)), v); az = rad(6.0 * math.sin((t - VU[0]) * .72) * u); p = m + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * R; (R, m) = (R * (.86 if t < .5 else .80), m + Vector((0, 0, 0 if t < .5 else .16))) if os.environ.get('CAM') == 'carrusel' else (R, m); az = 0 if t < .5 else az; p = m + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * R; Q.camara(W, p, m, 50, 5.0, R - .8)
    if os.environ.get('CAM') == 'mesa':                                                       # solo la mesa con flores: fondo para la última lámina
        for o in bpy.data.objects: o.hide_render = o.hide_render or o.name.split('.')[0] in ('tapa', 'hojas', 'lomo', 'piso4', 'el', 'lapiz', 'hoja0', 'hoja1', 'hoja2', 'hoja3')
        Q.camara(W, (0, -4.0, 12.6), (0, -2.05, 0), 50, 8, 12.6)

if __name__ == '__main__':
    out, w, h, m, q = sys.argv[1], *map(int, sys.argv[2:5]), sys.argv[5]; os.makedirs(out, exist_ok=True); t0 = time.time(); W = construir(); print('armado %.0f s' % (time.time() - t0), 'cuadros', N, flush=True); Q.ajustes(W, w, h, m, .05); t0 = time.time(); k = 0
    for tr in q.split(','):
        a = [int(x) for x in tr.split(':')]; a = a if len(a) == 3 else [a[0], a[0] + 1, 1]
        for n in range(*a):
            f = f'{out}/c_{n:04d}.png'
            if os.path.exists(f): continue
            cuadro(W, n); W.sc.render.filepath = f + '.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(f + '.tmp.png', f); k += 1; print('cuadro', n, '%.1f s' % ((time.time() - t0) / k), flush=True)
