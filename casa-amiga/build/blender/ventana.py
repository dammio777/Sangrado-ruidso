# «Lo que ve Gordo cuando subimos»: Gordo va con la cabeza por la ventana de la camioneta y vemos el paisaje por encima de él.
# Uso: python3.11 ventana.py <carpeta> <ancho> <alto> <muestras> <cuadros ini:fin:paso[,…]>
import bpy, math, os, sys, time, numpy as np
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import maqueta as Q, montana as Mo
from maqueta import Junta, caja, torno, esf, petalo, M, obj, malla, mat, lin, sm, rebote, ruido, rad, TAU, emisor
FPS, N = 24, 438                                                                            # 18,25 s de «Be Like a Woman» desde 218,87 s: la canción se va apagando sola al final
TA, TN, TP, TB, TF, TM, TC = 2.95, 5.16, 7.34, 10.26, 11.73, 14.58, 16.09                    # cortes en el pulso: ciudad, nubes, pinos, Gordo afuera, flores, «mi casa», cabaña
VEL, XC, SU = 5.0, 84.0, -1.6; ent = lambda t, a, b: min(1.0, max(0.0, (t - a) / (b - a)))
ARB = [TP + .37 + .735 * k for k in range(4)]                                                # pasa un pino por la ventana cada dos pulsos
VX, VZ0, VZ1 = .98, .28, 2.55                                                                # hueco de la ventana
def recorrido(t):                                                                            # dónde va la camioneta
    if t < TA: return 54 + VEL * t
    if t < TF: return VEL * (t - TA)
    u = min(t, 15.0); a = 13.2; return XC - 4.5 - VEL * (a - u) if u < a else XC - 4.5 + VEL * (u - a) - VEL / 3.6 * (u - a) ** 2
def suelo(x, y):                                                                             # alto del terreno: a la izquierda el valle, después la montaña
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); d = np.clip(-y - 3.4, 0, None); s = lambda a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1)); n = ruido(x * .16, y * .16, 3) * np.clip(d / 5, 0, 1)
    valle = -.27 * np.clip(d, 0, 26) + .50 * np.clip(d - 33, 0, 40) + 1.0 * n; pin = .16 * d + .8 * n; flo = .40 * np.clip(d - .6, 0, 15) + .10 * np.clip(d - 15, 0, 99) + .4 * n; k1, k2 = s(17, 25), s(38, 46); h = (valle * (1 - k1) + pin * k1) * (1 - k2) + flo * k2; c = np.clip(1.6 - np.abs(x - XC) / 4.6, 0, 1); c = c * c * (3 - 2 * c) * np.clip((13 - d) / 3, 0, 1); return SU + h * (1 - c) + .03 * d * c
def anillo(J, x0, z0, x1, z1, r, X0, Z0, X1, Z1, ya, yb, c, bis=.05, n=20):                  # panel con hueco redondeado
    P = []
    for cx, cz, a0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)): P += [(cx + r * math.cos(rad(a0 + 90 * i / n)), cz + r * math.sin(rad(a0 + 90 * i / n))) for i in range(n + 1)]
    P = np.array(P); m = np.array([(x0 + x1) / 2, (z0 + z1) / 2]); D = P - m; k = np.minimum(np.where(D[:, 0] > 0, (X1 - m[0]) / np.maximum(D[:, 0], 1e-6), (X0 - m[0]) / np.minimum(D[:, 0], -1e-6)), np.where(D[:, 1] > 0, (Z1 - m[1]) / np.maximum(D[:, 1], 1e-6), (Z0 - m[1]) / np.minimum(D[:, 1], -1e-6))); O = m + D * k[:, None]; dn = D / np.linalg.norm(D, axis=1, keepdims=True); q = len(P); an = []
    for R, y in ((O, ya), (P + dn * bis, ya), (P + dn * bis * .3, ya + (yb - ya) * .12), (P, ya + (yb - ya) * .35), (P, yb - (yb - ya) * .35), (P + dn * bis * .3, yb - (yb - ya) * .12), (P + dn * bis, yb), (O, yb)): an.append(np.stack([R[:, 0], np.full(q, y), R[:, 1]], -1))
    V = np.vstack(an); F = [(a * q + i, a * q + (i + 1) % q, (a + 1) * q + (i + 1) % q, (a + 1) * q + i) for a in range(len(an) - 1) for i in range(q)]; J.mas(V, F, c)
def cinta(nu, nv): return np.array([(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)])

def construir():
    bpy.ops.wm.read_factory_settings(use_empty=True); W = Q.Mundo(); W.sc = bpy.context.scene; W.anim = []; W.solo_mallas = True; Q.HAZE.clear(); r = np.random.default_rng(33)
    MP = mat('pasto', attr='Col', rough=.9, bump=(9, .1), transl=.15); MC = mat('col', attr='Col', rough=.55, var=.05); MO = mat('petalos', attr='obj', rough=.55, bump=(20, .05), transl=.22); MW = mat('madera', attr='Col', rough=.58, bump=(5, .16), var=.28, estira=(.5, 3, 7)); MF = mat('fieltro', attr='Col', rough=.95, bump=(30, .1)); MV = mat('verde', attr='Col', rough=.7, transl=.18, var=.08, bump=(6, .1)); MPI = mat('pino', attr='Col', rough=.9, bump=(8, .2), var=.10); MA = mat('algodon', (.95, .94, .95), rough=1, bump=(3.2, .30), transl=.35); ML = mat('latas', attr='Col', rough=.28, bump=(2, .01)); MT = mat('tela', attr='Col', rough=.95, bump=(60, .12), transl=.45)
    T = W.T = obj('tren', None); Q.pinos(W, MPI); Q.nubes(W, MA); Q.flores(W, MO, MV)         # todo el paisaje cuelga de T y es lo que se mueve
    # terreno y vía
    x = np.linspace(-60, 125, 330); y = np.concatenate([np.linspace(14, -3.0, 9), np.linspace(-3.4, -24, 46), np.linspace(-26, -80, 22)]); X, Y = np.meshgrid(x, y, indexing='ij'); Z = suelo(X, Y); k = np.clip(.5 + .5 * ruido(X * .5, Y * .5, 7), 0, 1)[..., None]; C = np.array(lin('#7fb651')) * (1 - k) + np.array(lin('#a9d05e')) * k; q = np.clip((-Y - 24) / 26, 0, 1)[..., None]; C = C * (1 - q) + np.array(lin('#6fae9c')) * q; F = np.array([(i * len(y) + j, (i + 1) * len(y) + j, (i + 1) * len(y) + j + 1, i * len(y) + j + 1) for i in range(len(x) - 1) for j in range(len(y) - 1)])[:, ::-1]; obj('suelo', malla('suelo', np.stack([X, Y, Z], -1).reshape(-1, 3), F, MP, C.reshape(-1, 3)), padre=T)
    V, F = caja((190, 4.6, .06), .02); obj('via', malla('via', V, F, MP, np.array(lin('#f3dfb8'))), (32, .75, SU + .0), padre=T)
    n = 60000; gx = r.uniform(-50, 100, n); d = r.exponential(4.2, n) + .02; gy = -1.55 - d; gy = np.where(r.random(n) < .12, 3.05 + d, gy); gz = suelo(gx, gy); h = r.uniform(.10, .30, (n, 1)); t = r.normal(size=(n, 2)); t /= np.linalg.norm(t, axis=1, keepdims=True); P0 = np.stack([gx, gy, gz - .02], -1); tt = np.stack([t[:, 0], t[:, 1], 0 * gx], -1); V = np.stack([P0 - tt * .022, P0 + tt * .022, P0 + np.array((0, 0, 1)) * h + r.normal(0, .05, (n, 3))], 1).reshape(-1, 3); c = (np.array(lin('#7fb651')) + r.random((n, 1)) * (np.array(lin('#b8d96a')) - np.array(lin('#7fb651')))) * r.uniform(.75, 1.15, (n, 1)); obj('hojitas', malla('hojitas', V, np.arange(n * 3).reshape(-1, 3), MP, np.stack([c * .7, c * .7, c * 1.2], 1).reshape(-1, 3)), padre=T)
    pos = []; tipos_ = ['margarita', 'hortensia', 'clavel']
    def libre(x, y, d):
        if any((x - a) ** 2 + (y - b) ** 2 < (d + e) ** 2 for a, b, e in pos): return False
        pos.append((x, y, d)); return True
    def pon(me, x, y, rz, s, dz=0, color=None): return obj('p', me, (x, y, float(suelo(x, y)) + dz), (0, 0, rz), s, color, T)
    # ciudad que se queda abajo
    cs = Mo.casas(MC)
    for _ in range(1500):
        x, y = r.uniform(-24, 19), -r.uniform(6.2, 33); 
        if not libre(x, y, .95 + .02 * -y): continue
        torre = y < -13 and r.random() < .30; pon(cs[8 + int(r.integers(0, 3))] if torre else cs[int(r.integers(0, 8))], x, y, math.pi + r.uniform(-.25, .25), r.uniform(1.7, 2.2), -.35)
    J = Junta(); V, F = caja((.22, .22, .30), .02)                                            # casitas lejanas en la ladera de enfrente
    for _ in range(34):
        bx, by = r.uniform(-42, 42), -r.uniform(37, 66)
        for _ in range(48): x, y = bx + r.normal(0, 3.2), by + r.normal(0, 2.4); J.mas(V * r.uniform(1.0, 1.9) * (1, 1, r.choice([1, 1, 1, 2.2])), F, lin(['#e08a62', '#f6e3cb', '#c96a48', '#f0b98a', '#d9785a'][int(r.integers(0, 5))]), M((x, y, float(suelo(x, y)) + .15), (0, 0, r.uniform(-.3, .3))))
    obj('lejos', J.cerrar('lejos', MC, liso=False), padre=T); J = Junta()
    for x in np.arange(-20, 24, 2.2): V, F = torno([(0, 0), (.085, 0), (.075, .95), (0, .98)], 12); J.mas(V, F, lin('#c98f5a'), M((x, -3.6, SU), (r.normal(0, .03), r.normal(0, .03), 0)))
    for z in (.45, .78): V, F = caja((44, .05, .09), .015); J.mas(V, F, lin('#d9a56c'), M((2, -3.6, SU + z)))
    obj('cerca', J.cerrar('cerca', MW), padre=T)
    # nubes al ras de la ventana
    W.nb = []
    for k in range(46): x, y = r.uniform(12, 30), -r.uniform(6.0, 32); s = r.uniform(1.3, 2.6) * (1 - .3 * (y > -9)); W.nb.append((obj('nube', W.nube_ms[k % 4], (x, y, 0), (0, 0, r.uniform(-.4, .4)), s, padre=T), x, y, -2.2 + r.uniform(-.7, 1.6) - .06 * -y + (2.4 if k % 6 == 0 else 0), r.uniform(0, TAU)))
    W.nb.append((obj('nube', W.nube_ms[1], (0, 0, 0), (0, 0, .2), .80, padre=T), VEL * (6.25 - TA), -2.35, .95, 0.0))
    # pinos: uno grande por pulso doble y bosque atrás
    for k, t in enumerate(ARB): x = VEL * (t - TA); pos.append((x, -4.2, 1.3)); pon(W.pino_ms[k % 3], x, -4.2, k, 2.05, -.30)
    for _ in range(1600):
        x, y = r.uniform(17, 45), -r.uniform(12.5, 34)
        if libre(x, y, .62): pon(W.pino_ms[int(r.integers(0, 3))], x, y, r.uniform(0, 6), r.uniform(1.6, 2.4), -.2)
    for _ in range(160):                                                                     # florecitas entre los pinos
        x, y, t = r.uniform(20, 38), -r.uniform(6, 12), tipos_[int(r.integers(0, 3))]
        if libre(x, y, .5): o = obj('fl', W.fl[t], (x, y, float(suelo(x, y)) + .25), (0, 0, 0), .8, lin(W.pal[t][int(r.integers(0, len(W.pal[t])))]), T); o.rotation_euler = Vector((0, 1, .9)).to_track_quat('Z', 'Y').to_euler(); t == 'margarita' and obj('boton', W.fl['boton'], padre=o)
    for _ in range(260):                                                                     # bosque en lo alto de las flores
        x, y = r.uniform(44, 118), -r.uniform(18.5, 30)
        if libre(x, y, .8) and not (abs(x - XC) < 3 and y > -14): pon(W.pino_ms[int(r.integers(0, 3))], x, y, r.uniform(0, 6), r.uniform(1.7, 2.6), -.2)
    # flores
    tipos = ['hortensia', 'girasol', 'clavel', 'agapanto', 'margarita']; tam = dict(hortensia=.95, girasol=1.15, clavel=1.15, agapanto=1.35, margarita=1.35)
    for _ in range(9000):
        x = r.uniform(38, 100); d = .55 + 15 * r.random() ** 1.5; y = -3.4 - d; t = tipos[int(r.choice(5, p=[.32, .18, .20, .12, .18]))]; s = tam[t] * r.uniform(.75, 1.25)
        if abs(x - XC) < 3.6 and d < 11 or abs(x - XC) < 5.2 and 1.2 < d < 8 and x > XC or not libre(x, y, .36 * s): continue
        zf = float(suelo(x, y)); o = obj('fl', W.fl[t], (x, y, zf + .30 * s + r.uniform(0, .25)), (-.75 + r.uniform(-.25, .25), r.uniform(-.25, .25), math.pi * 0 + r.uniform(-.4, .4)), s, lin(W.pal[t][int(r.integers(0, len(W.pal[t])))]), T); o.rotation_euler = (Vector((r.uniform(-.3, .3), 1.0, .9))).to_track_quat('Z', 'Y').to_euler()
        if t == 'girasol': obj('centro', W.fl['centro'], padre=o)
        if t == 'margarita': obj('boton', W.fl['boton'], padre=o)
    # la cabaña
    antes = set(bpy.data.objects); W.c = c = obj('casa', None, (XC, -8.6, SU + .12), (0, 0, math.pi), 1, padre=T); Q.cabana(W, MW, MC, MV, MO); J = Junta(); a_, h0, h1 = Q.A - .03, Q.HI + .16, Q.HD + .14
    for y in (2.70, 2.60): J.mas([(-a_, y, .3), (a_, y, .3), (a_, y, h1), (-a_, y, h0)], [(0, 1, 2, 3)], lin('#7d3a1d'))
    for x, h in ((-a_ + .02, h0), (a_ - .02, h1)): J.mas([(x, .06, .3), (x, 2.7, .3), (x, 2.7, h), (x, .06, h)], [(0, 1, 2, 3)], lin('#7d3a1d'))
    obj('forro', J.cerrar('forro', MW, liso=False), padre=c)
    for o in set(bpy.data.objects) - antes - {c}:
        if o.parent is None: o.parent = c
    W.car = Mo.carro(W, MC, MW, MV); W.car.parent = T; W.car.location = (XC + 2.25, -2.9, float(suelo(XC + 2.25, -2.9)) + .03); W.car.rotation_euler = (0, 0, math.pi + .16); W.car.scale = (1.55,) * 3
    # Gordo con su pañoleta amarilla
    W.gordo_fino = True; Q.gordo(W, MF); E, FE = esf(20, 12); W.viento = []
    for o in W.cabeza.children:
        if o.data and o.name.split('.')[0] in ('piel_c', 'pelo_c'): V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); W.viento.append((o, V.copy(), np.clip((V[:, 2] - .15) / .17, 0, 1) ** 1.4, np.clip((-V[:, 2] + .06) / .2, 0, 1) * np.clip((np.abs(V[:, 0]) - .10) / .12, 0, 1)))
        if o.name.startswith('lengua'): o.hide_render = True
    J = Junta(); a = np.linspace(0, TAU, 40, endpoint=False); b = np.linspace(0, TAU, 12, endpoint=False); V = np.array([((.225 + .058 * math.cos(q) * (1 + .12 * math.sin(5 * p))) * math.cos(p), (.215 + .058 * math.cos(q)) * math.sin(p), .070 * math.sin(q) + .012 * math.sin(7 * p + q)) for p in a for q in b]); F = [(i * 12 + j, (i + 1) % 40 * 12 + j, (i + 1) % 40 * 12 + (j + 1) % 12, i * 12 + (j + 1) % 12) for i in range(40) for j in range(12)]; J.mas(V, F, lin('#ffd23c') , M((.37, -.10, .565), (.50, .18, 0))); obj('panoleta', J.cerrar('panoleta', MT), padre=W.gordo)
    nu, nv = 26, 7; W.punta = [obj('punta', malla('punta', np.zeros((nu * nv, 3)), cinta(nu, nv), MT, np.array(lin('#ffc72e')) * (1.0 if k else .9)), padre=W.gordo) for k in range(2)]; ln = bpy.data.materials['lengua']; W.leng = obj('lengua2', malla('lengua2', np.zeros((16 * 7, 3)), cinta(16, 7), ln), padre=W.cabeza); md = W.leng.modifiers.new('s', 'SOLIDIFY'); md.thickness = .018; md.offset = 0
    # camioneta: por fuera naranja y crema, por dentro verde agua con techo claro
    K = W.K = obj('camioneta', None); J = Junta(); anillo(J, -VX, VZ0, VX, VZ1, .36, -2.7, -1.5, 2.2, 3.2, -.60, -.50, lin('#f07a2b'), .05); V, F = caja((4.9, .06, .20), .03); J.mas(V, F, lin('#fff1da'), M((-.25, -.615, -.10))); V, F = caja((.42, .07, .07), .03); J.mas(V, F, lin('#f4f1ea'), M((-1.42, -.645, .10))); V, F = caja((5.0, 4.4, .26), .10); J.mas(V, F, lin('#fff1da'), M((-.25, 1.5, 3.32))); V, F = caja((.12, 3.6, 4.6), .05); J.mas(V, F, lin('#f07a2b'), M((-2.72, 1.28, .85))); obj('lata', J.cerrar('lata', ML), padre=K)
    J = Junta(); anillo(J, -VX + .035, VZ0 + .035, VX - .035, VZ1 - .035, .33, -VX - .055, VZ0 - .055, VX + .055, VZ1 + .055, -.635, -.575, lin('#2c2a2b'), .02); obj('caucho', J.cerrar('caucho', MC), padre=K)
    J = Junta(); anillo(J, -VX, VZ0, VX, VZ1, .36, -2.6, -1.5, 2.2, 3.12, -.49, -.38, lin('#4fa39b'), .07); 
    for x in (-1.32, 1.32): V, F = caja((.05, .05, 4.6), .02); J.mas(V, F, lin('#fff1da'), M((x, -.365, .85)))
    V, F = caja((4.8, .16, .11), .045); J.mas(V, F, lin('#e2b57c'), M((-.2, -.35, VZ0 - .06)))
    for k in range(9): V, F = caja((4.8, .44, .05), .015); J.mas(V, F, np.array(lin('#fbeed8')) * (.96 + .02 * (k % 3)), M((-.2, -.18 + k * .46, 3.10)))
    obj('dentro', J.cerrar('dentro', MC), padre=K); J = Junta(); V, F = caja((4.6, 1.5, .34), .12); J.mas(V, F, lin('#e8654a'), M((-.2, .42, .10))); V, F = caja((4.6, .9, 1.5), .10); J.mas(V, F, lin('#d9553c'), M((-.2, .72, -.75))); obj('silla', J.cerrar('silla', MT), padre=K)
    W.cort = [(s, obj('cortina', malla('cortina', np.zeros((30 * 26, 3)), cinta(30, 26), MT, lin('#fff6e4')), padre=K)) for s in (-1, 1)]; J = Junta(); V, F = torno([(0, -1.3), (.022, -1.3), (.022, 1.3), (0, 1.3)], 12); J.mas(V, F, lin('#c98f4e'), M((0, -.27, VZ1 + .12), (0, math.pi / 2, 0))); obj('varilla', J.cerrar('varilla', MC), padre=K)
    W.amarre = []
    for s in (-1, 1): V, F = torno([(.085, -.03), (.11, 0), (.085, .03)], 20); W.amarre.append(obj('amarre', malla('amarre', V, F, MC, lin('#ffc72e')), (s * 1.06, -.27, 1.05), padre=K))
    # barranquero
    b = W.ave = obj('ave', None); J = Junta(); J.mas(E * [.13, .27, .125], FE, lin('#3fae76'), M((0, 0, 0), (.15, 0, 0))); J.mas(E * [.105, .115, .105], FE, lin('#46b888'), M((0, -.27, .08))); J.mas(E * [.095, .09, .055], FE, lin('#56bdf0'), M((0, -.28, .150))); J.mas(E * [.108, .05, .030], FE, lin('#1c1b1d'), M((0, -.335, .085))); V, F = torno([(.036, 0), (.024, .10), (0, .20)], 12); J.mas(V, F, lin('#1c1b1d'), M((0, -.36, .06), (rad(100), 0, 0)))
    for s in (-1, 1): V, F = caja((.018, .62, .012), .004); J.mas(V, F, lin('#3a9bd4'), M((s * .035, .52, -.05), (0, 0, s * -.05))); J.mas(E * [.045, .085, .012], FE, lin('#2f86c4'), M((s * .055, .88, -.05))); J.mas(E * .017, FE, lin('#e8574a'), M((s * .092, -.315, .10)))
    obj('avec', J.cerrar('avec', MF), padre=b); W.alas = []
    for s in (-1, 1):
        J = Junta()
        for k in range(7): V, F = petalo(.42 - .03 * abs(k - 2), .085, .05, .25, 7, 4); J.mas(V, F, lin(['#2f9b8a', '#3fae76', '#3a9bd4'][k % 3]), M((0, -.10 + .045 * k, .004 * k), (0, 0, .30 - .17 * k)))
        me = J.cerrar('ala', MF); o = obj('ala', me, (s * .08, 0, .05), padre=b); o.scale = (s, 1, 1); W.alas.append((s, o))
    Q.bichos(W, MO); W.ciudad = []; W.letra_mat = mat('x', (1, 1, 1)).node_tree.nodes['Principled BSDF']; Q.cielo(W); W.disco_o.location = W.luna_o.location = (0, 90, -60)
    for o, *_ in W.lucis: o.hide_render = True
    l = bpy.data.lights.new('techo', 'AREA'); l.size = 2.6; l.color = lin('#fff4e4'); W.techo = bpy.data.objects.new('techo', l); W.sc.collection.objects.link(W.techo); W.techo.location = (.9, 3.0, 2.9); W.techo.rotation_euler = (Vector((0, -.4, 1.0)) - W.techo.location).to_track_quat('-Z', 'Y').to_euler(); W.nieve = [(obj('cz', W.nube_ms[k % 4], (0, 0, 0), (0, 0, .2 * k), e), x, y, z) for k, (x, y, z, e) in enumerate(((-9, -58, 17, 4.0), (8, -62, 21, 3.4), (20, -60, 15, 3.8), (-24, -60, 20, 3.6)))]
    for o, *_ in W.nieve: o.visible_shadow = False
    for _ in range(420):                                                                     # pinos sueltos entre las flores, para las tomas de afuera
        x, y = r.uniform(38, 68), -r.uniform(5.6, 13)
        if all((x - a) ** 2 + (y - b_) ** 2 > (1.5 if e > .7 else .75) ** 2 for a, b_, e in pos): pos.append((x, y, .9)); pon(W.pino_ms[int(r.integers(0, 3))], x, y, r.uniform(0, 6), r.uniform(1.5, 2.3), -.25)
    for _ in range(520):                                                                     # orilla florecida pegada a la vía y monte del otro lado
        x, y, t = r.uniform(18, 68), -r.uniform(1.75, 3.9), tipos[int(r.integers(0, 5))]; s = tam[t] * r.uniform(.42, .72)
        if x < 36 and r.random() < .6 or not libre(x, y, .34 * s): continue
        o = obj('fl', W.fl[t], (x, y, SU + .22 + .3 * s), (0, 0, 0), s, lin(W.pal[t][int(r.integers(0, len(W.pal[t])))]), T); o.rotation_euler = Vector((.9, .35, .9)).to_track_quat('Z', 'Y').to_euler()
        if t == 'girasol': obj('centro', W.fl['centro'], padre=o)
        if t == 'margarita': obj('boton', W.fl['boton'], padre=o)
    for _ in range(300): x, y = r.uniform(-4, 70), r.uniform(4.2, 13.5); libre(x, y, .8) and pon(W.pino_ms[int(r.integers(0, 3))], x, y, r.uniform(0, 6), r.uniform(1.5, 2.4), -.2)
    print('objetos', len(bpy.data.objects)); return W

def cinta_viento(o, nu, nv, L, ancho, base, dir_, t, amp, fr, cae=0.0, fase=0.0, punta=.35):  # tira de tela que ondea: arranca firme y la punta azota
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-.5, .5, nv), indexing='ij'); d = np.array(dir_) / np.linalg.norm(dir_); up = np.array((0, 0, 1.0)); lat = np.cross(d, up); lat /= np.linalg.norm(lat) + 1e-9; w = ancho * (1 - (1 - punta) * u); on = amp * u ** .8 * np.sin(8.5 * u - fr * t + fase); on2 = amp * .6 * u * np.sin(6 * u - fr * .7 * t + fase + 1); P = np.array(base) + d * (L * u)[..., None] + up * (v * w + on2 - cae * u * u)[..., None] + lat * (on + .02 * np.sin(9 * v + 5 * u))[..., None]; o.data.vertices.foreach_set('co', P.reshape(-1).astype(np.float32)); o.data.update()
def cuadro(W, n):
    t = n / FPS; pov = TA <= t < TB or TF <= t < TC; fuera = t < TA or TB <= t < TF; fin = t >= TC; sc = W.sc
    for k in (-1, 0, 1): W.T.location = (-recorrido(t + k / FPS) if not fin else -XC, 0, 0); W.T.keyframe_insert('location', index=0, frame=n + k)
    for f in W.T.animation_data.action.fcurves if hasattr(W.T.animation_data.action, 'fcurves') else W.T.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for kp in f.keyframe_points: kp.interpolation = 'LINEAR'
    X = recorrido(t) if not fin else XC; v = 0 if fin else (recorrido(t + .02) - recorrido(t - .02)) / .04 if t < TA - .05 or t > TA + .05 else VEL; w = min(1.0, max(0, v) / VEL); g = W.gordo
    for o in [W.K] + list(W.K.children): o.hide_render = fin
    # Gordo: cuerpo
    sal = .07 * w * math.sin(17 * t) * .12 + .010 * math.sin(6.1 * t) * w
    if fin: g.location = (-1.58, -8.6 + 1.22, SU + .12 + .305); g.rotation_euler = (0, 0, math.pi - rad(6))
    else: g.location = (-.447, -.36 - (.22 if fuera else 0), VZ0 + .02 + sal); g.rotation_euler = (0, 0, 0)
    g.scale = (1.16, 1.16, 1.16 * (1 + .010 * math.sin(3.6 * t)))
    rz, rx, ry = .20 * math.sin(1.7 * t), .04 * math.sin(2.3 * t), .05 * math.sin(1.3 * t); ade = 0.0
    if fuera: rz = rad(58) + .10 * math.sin(2.1 * t); rx = -.10 + .04 * math.sin(3 * t); ry = .06 * math.sin(1.9 * t)
    if t >= TB and fuera: k = sm(ent(t, TB + .30, TB + .62)); rz = rad(58) * (1 - k) + rad(74) * k; ry = -.34 * k                                           # nos mira y ladea la cabeza
    if TA <= t < TP: k = math.exp(-((t - 6.30) / .30) ** 2); rz = rad(-12) + .16 * math.sin(1.5 * t) + rad(16) * k; rx += .20 * k; ade = .13 * k                                                    # le tira un mordisco a la nube
    if TP <= t < TB:                                                                          # sigue cada árbol con la cabeza y vuelve por el siguiente
        u = ((t - ARB[0]) / .735 + .5) % 1.0; rz = rad(46) * (1 - 2 * sm(u / .74)) if u < .74 else rad(46) * (2 * sm((u - .74) / .26) - 1)
    if TF <= t < TC: k = sm(ent(t, TF + .2, TF + 1.4)); q = sm(ent(t, 13.4, 14.3)); rz = (rad(34) * (1 - 2 * k)) * (1 - q) + .10 * math.sin(4 * t) * q; rx = .06 * math.sin(9 * t) * q; ade = .06 * q
    if fin: rz = .14 * math.sin(1.3 * t); ry = .10 * math.sin(1.6 * t)
    W.cabeza.rotation_euler = (rx, ry, rz); W.cabeza.location = (.385, -.18 - ade, .745 + .012 * math.sin(6 * t)); ct = 9 + 7 * (t > TM - .2); W.cola.rotation_euler = (0, .10 * math.sin(7 * t), (.45 + .2 * (t > TM - .2)) * math.sin(ct * t))
    for o in W.ojos: o.scale = (1, 1, .08 if any(abs(t - q) < .055 for q in (1.35, 11.35, 17.05)) else (.80 if t < TA else 1))
    # viento en las orejas, los cachetes, la lengua y la pañoleta (dirección del viento vista desde la cabeza)
    d = Vector((-1, .10, .05)); dl = np.array(Euler((rx, ry, rz)).to_matrix().inverted() @ d)
    for o, V, we, wc in W.viento:
        a = w * (.085 + .030 * math.sin(15 * t)); P = V + np.outer(we * a, dl) + np.outer(we * np.sign(V[:, 0]) * .028 * w * np.sin(21 * t + V[:, 0] * 9), (0, 0, -1.0)) + np.outer(wc * w * (.012 + .012 * np.sin(24 * t + V[:, 1] * 30 + V[:, 2] * 22)), dl); P[:, 2] -= we * .05 * w; o.data.vertices.foreach_set('co', P.ravel().astype(np.float32)); o.data.update()
    u, vv = np.meshgrid(np.linspace(0, 1, 16), np.linspace(-1, 1, 7), indexing='ij'); an = .040 * np.sqrt(np.clip(1 - np.clip((u - .55) / .46, 0, 1) ** 2, .03, 1)) * (1 + .10 * u); wi = w * (1 if fuera else .5); L = .17 + .05 * wi; P = np.stack([vv * an, -.262 - .045 * np.sin(u * 2.4) - .012 * vv ** 2, -.128 - L * u], -1); fl = wi * (.60 + .25 * math.sin(17 * t)) * u ** 1.5; P = P + (fl * L)[..., None] * dl + np.stack([0 * u, 0 * u, fl * L * .55], -1) + (wi * .018 * u * np.sin(10 * u - 26 * t))[..., None] * np.array((.3, .6, .7)); W.leng.data.vertices.foreach_set('co', P.reshape(-1).astype(np.float32)); W.leng.data.update()
    for k, o in enumerate(W.punta): cinta_viento(o, 26, 7, .52 - .10 * k, .17, (.17, .04 + .03 * k, .60), (-1, .16 + .22 * k, .10 - .22 * k) if w > .15 else (-.35, .25 + .2 * k, -1), t, .045 * w + .006, 17, .05, 1.6 * k)
    for s, o in W.cort:                                                                       # cortina recogida: pliegues que respiran
        zz, xx = np.meshgrid(np.linspace(0, 1, 30), np.linspace(0, 1, 26), indexing='ij'); z = VZ1 + .10 - 2.30 * zz; cint = np.exp(-((zz - .67) / .17) ** 2); an = .46 * (1 - .74 * cint) * (1 - .15 * zz); x0 = s * (1.22 - .10 * cint); wv = (.020 + .05 * w * zz) * np.sin(7 * zz - 9 * t + s) ; P = np.stack([x0 - s * an * xx + wv * .5, -.27 + .035 * np.sin(xx * 26) * (1 - .5 * cint) + .05 * wv * 4 * xx + .10 * w * zz * xx * (1 + np.sin(6.3 * t + 3 * zz)), z], -1); o.data.vertices.foreach_set('co', P.reshape(-1).astype(np.float32)); o.data.update()
    for o, x, y, z, p in W.nb: o.location = (x, y, z + .10 * math.sin(1.4 * t + p))
    for o, x, y, z in W.nieve: o.location = (x + .5 * t, y, z)
    # barranquero: acompaña la ventana un rato
    a = W.ave; k = ent(t, TF + .25, 14.1); a.hide_render = not (TF <= t < 14.2)
    for o in a.children: o.hide_render = a.hide_render
    a.location = (-1.9 + 3.6 * sm(k) if k < 1 else 9, -2.3 - .5 * math.sin(2 * t), 1.95 + .16 * math.sin(3.2 * t) + .5 * max(0, k - .7)); a.rotation_euler = (.12 * math.sin(3.2 * t), .10 * math.sin(2.4 * t), rad(98) + .15 * math.sin(2 * t)); a.scale = (1.25,) * 3
    for s, o in W.alas: o.rotation_euler = (0, -s * (.15 + .85 * math.sin(20 * t)), 0)
    # luz
    lam = sm(ent(t, TM - .25, TM + .3)); Q.poner_hora(W, Q.hora([(0, 'juguete')], t), .25 + .7 * lam); Q.bombillos(W, lambda i: rebote(ent(t, TM - .2 + .03 * i, TM + .12 + .03 * i)) if t > TF else 0); W.tarima.energy *= .5; W.rell.data.energy = 0; W.sol.rotation_euler = (rad(48), 0, rad(52)) if fuera else (rad(46), 0, rad(180 + (28 if not fin else -26))); W.sol.data.energy = 4.4; W.techo.data.energy = 210 if pov else 0; Q.mariposas(W, t, [((0, 0, -50), .3, 0)] * 4)
    # cámara
    br = w * (.012 * math.sin(13 * t) + .008 * math.sin(21 * t + 1)); sc.render.use_motion_blur = not fin; sc.render.motion_blur_shutter = .38
    if fuera and t < TA: k = sm(t / TA); Q.camara(W, (3.35 - .45 * k, -1.52 + .10 * k, 1.42 + br), (.0, -.98, 1.48 + br * .6), 32, 1.1, 3.0 - .45 * k)
    elif fuera: k = sm(ent(t, TB, TF)); Q.camara(W, (2.75 - .25 * k, -1.48, 1.40 + br), (.0, -1.0, 1.45 + br * .6), 32, 1.1, 2.5 - .25 * k)
    elif pov: q = t - TA; k = sm(ent(t, 13.2, 15.4)); Q.camara(W, (.05 + .06 * math.sin(.8 * q), 2.85 - .40 * k, 1.66 + br * .8), (.0, -.6, 1.62 - .02 * k + br * .5), 30, 6, 7.5)
    else: k = ent(t, TC, N / FPS); Q.camara(W, (.55 - .10 * k, 13.0 - .9 * sm(k), 1.5), (.35, -8.0, 2.75), 50, 6, 20.5)
    sc.frame_set(n)

if __name__ == '__main__':
    out, w, h, m, q = sys.argv[1], *map(int, sys.argv[2:5]), sys.argv[5]; os.makedirs(out, exist_ok=True); t0 = time.time(); W = construir(); print('armado %.0f s' % (time.time() - t0), flush=True); Q.ajustes(W, w, h, m, .05); t0 = time.time(); k = 0
    for tr in q.split(','):
        a = [int(x) for x in tr.split(':')]; a = a if len(a) == 3 else [a[0], a[0] + 1, 1]
        for n in range(*a):
            f = f'{out}/c_{n:04d}.png'
            if os.path.exists(f): continue
            cuadro(W, n); W.sc.render.filepath = f + '.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(f + '.tmp.png', f); k += 1; print('cuadro', n, '%.1f s' % ((time.time() - t0) / k), flush=True)
