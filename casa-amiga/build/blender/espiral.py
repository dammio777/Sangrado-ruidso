# Versión mejorada de montana.py: pasto tupido, árboles de hojas, casas con teja y cimiento, base de caja de música, mar de nubes, luz dorada y Gordo de peluche.
# «La montaña en espiral»: una montañita que gira como caja de música. Un carrito sube desde la ciudad, cruza las nubes, los pinos y las flores, y llega a Casa Amiga.
# Uso: python3.11 montana.py <carpeta> <ancho> <alto> <muestras> <cuadros ini:fin:paso[,…]>
import bpy, math, os, sys, time, numpy as np
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import maqueta as Q, lindo as LI, gordo6 as G6
from maqueta import Junta, caja, torno, esf, petalo, M, obj, malla, mat, lin, sm, rebote, ruido, rad, TAU, emisor
L_ = LI.L_
FPS, N = 24, 424                                                                            # 17,6 s de «What a Lovely Little Day» desde 185,36 s: la música estalla en 13,75 s
FI, W_, R0, R1, H = 8.5, .92, 6.3, 3.0, 8.2                                                  # vueltas (en radianes), ancho del camino, radio abajo y arriba, alto
FF = 8.95                                                                                    # hacia dónde mira la cabaña
Rm = lambda p: np.where(np.asarray(p, float) < 0, R0 - .10 * np.asarray(p, float), R0 + (R1 - R0) * np.clip(np.asarray(p, float), 0, None) / FI)
def Zm(p): u = np.clip(np.asarray(p, float) / FI, 0, 1); return H * (u * .94 + .06 * u * u * (3 - 2 * u))
def borde(p):                                                                                # orilla de arriba de la ladera
    p = np.asarray(p, float); u = np.clip((p - (FI - TAU)) / TAU, 0, 1); u = u * u * (3 - 2 * u); return np.where(p + TAU <= FI, Rm(p + TAU) + W_ / 2, Rm(FI) + W_ / 2 - W_ * 1.02 * u), np.where(p + TAU <= FI, Zm(p + TAU), H)
AV = .26; SD = .62                                                                           # SD: dónde empieza la tarima de la cabaña, medido desde el centro de la cima
def sup(p, v):                                                                               # punto de la montaña: p = giro, v = 0 orilla del camino … AV pared … 1 camino de la vuelta siguiente
    p, v = np.broadcast_arrays(np.asarray(p, float), np.asarray(v, float)); re, ri, z0 = Rm(p) + W_ / 2, Rm(p) - W_ / 2, Zm(p); ru, z1 = borde(p); q = np.clip((v - AV) / (1 - AV), 0, 1); r = np.where(v < AV, re - (v / AV) * W_, ri + (ru - ri) * q ** 1.25); z = np.where(v < AV, z0, z0 + (z1 - z0) * q)
    b = np.sin(np.pi * q) * np.clip((z1 - z0) / 2, 0, 1); n = ruido(p * R0 * .42, z * .55, 5); r = r + b * .30 * n; z = z + b * .10 * ruido(p * 3, v * 5, 8); return np.stack([r * np.cos(p), r * np.sin(p), z], -1)
def normal(p, v, e=.01): a = sup(p + e, v) - sup(p - e, v); b = sup(p, min(1, v + e)) - sup(p, v - e); n = np.cross(a, b); return n / (np.linalg.norm(n) + 1e-9)

Q.HORAS['juguete'] = (['#ffe9c4', '#e2eff0', '#a5d8f0', '#5fb8ea', '#2f93dd'], '#ffdba6', 5.3, 31, 58, '#cfe2f2', 1.12, '#d8e9ee', 46, 190, 110, 0.05, 0, .06)
def carro(W, MC, MW, MV):                                                                    # carrito juguete naranja con parrilla, canasto y matas en el techo; mira hacia +x
    g = obj('carro', None); J = Junta(); O, CR, NE = lin('#f07a2b'), lin('#fff3dd'), lin('#2a2422')
    def pz(d, loc, c, b=.03, rot=(0, 0, 0), arr=None):
        V, F = caja(d, b)
        if arr: k = (V[:, 2:] / d[2] + .5); V = V * np.hstack([1 - (1 - arr[0]) * k, 1 - (1 - arr[1]) * k, np.ones_like(k)]) + np.hstack([arr[2] * k, 0 * k, 0 * k])
        J.mas(V, F, c, M(loc, rot))
    pz((1.50, .66, .30), (0, 0, .34), O, .10); pz((.52, .60, .12), (.46, 0, .52), O, .05, (0, .07, 0)); pz((1.06, .62, .36), (-.20, 0, .66), O, .06, arr=(.80, .88, -.02)); pz((.90, .56, .05), (-.215, 0, .855), CR, .025)
    pz((1.54, .69, .05), (0, 0, .27), CR, .02); pz((.05, .62, .09), (.765, 0, .25), CR, .02); pz((.05, .62, .09), (-.765, 0, .25), CR, .02); pz((.03, .34, .13), (.752, 0, .385), lin('#fbe3b8'), .02)
    for s in (-1, 1): pz((.05, .05, .03), (.30, s * .33, .60), NE, .01)
    obj('carroceria', J.cerrar('carroceria', MC), padre=g); J = Junta(); GL = lin('#9fd3dc')
    for s in (-1, 1):
        for x, w in ((.10, .32), (-.24, .30), (-.55, .22)): V, F = caja((w, .02, .20), .03); J.mas(V, F, GL, M((x - .02, s * .287, .69), (s * .09, 0, 0)))
    V, F = caja((.02, .46, .20), .03); J.mas(V, F, GL, M((.268, 0, .69), (0, -.30, 0))); J.mas(V, F, GL, M((-.692, 0, .69), (0, .20, 0))); mg = mat('vidrio', attr='Col', rough=.08, bump=(3, 0)); obj('vidrios', J.cerrar('vidrios', mg), padre=g)
    mf, _ = emisor('faro', lin('#fff0b8'), 1.6); J = Junta()
    for s in (-1, 1): V, F = torno([(0, 0), (.065, 0), (.06, .03), (0, .045)], 18); J.mas(V, F, (1, 1, 1), M((.755, s * .235, .395), (0, math.pi / 2, 0)))
    obj('faros', J.cerrar('faros', mf), padre=g); W.ruedas = []; J = Junta(); V, F = torno([(0, -.06), (.15, -.06), (.165, -.04), (.165, .04), (.15, .06), (0, .06)], 26); J.mas(V, F, NE, M((0, 0, 0), (math.pi / 2, 0, 0))); V, F = torno([(0, .066), (.085, .064), (.09, .05)], 20); J.mas(V, F, CR, M((0, 0, 0), (math.pi / 2, 0, 0))); J.mas(V, F, CR, M((0, 0, 0), (-math.pi / 2, 0, 0)))
    for k in range(5): V, F = caja((.03, .145, .03), .008); J.mas(V, F, lin('#d9603a'), M((.055 * math.cos(k * TAU / 5), 0, .055 * math.sin(k * TAU / 5))))
    mr = J.cerrar('rueda', MC)
    for x in (-.45, .46):
        for s in (-1, 1): W.ruedas.append(obj('rueda', mr, (x, s * .31, .165), padre=g))
    J = Junta()                                                                              # parrilla con canasto, maleta y matas
    for y in (-.2, -.07, .07, .2): V, F = caja((.80, .035, .02), .006); J.mas(V, F, lin('#a9683c'), M((-.215, y, .915)))
    V, F = caja((.30, .34, .17), .03); J.mas(V, F, lin('#c98f4e'), M((-.44, 0, 1.01))); V, F = caja((.32, .36, .03), .01); J.mas(V, F, lin('#e8b872'), M((-.44, 0, 1.10))); obj('parrilla', J.cerrar('parrilla', MW), padre=g); J = Junta(); V, F = torno([(0, 0), (.075, 0), (.10, .15), (.085, .15), (0, .13)], 18); J.mas(V, F, lin('#f7efe2'), M((-.08, .08, .925))); J.mas(V, F, lin('#e8574a'), M((.07, -.10, .925), (0, 0, 0), .85)); obj('potes', J.cerrar('potes', MC), padre=g); J = Junta()
    for (x, y, z, n, l) in ((-.08, .08, 1.06, 13, .26), (.07, -.10, 1.04, 10, .20)):
        for k in range(n): V, F = petalo(l * (.8 + .4 * ((k * 7) % 5) / 5), .055, 1.3 - k * .05, -.8, 7, 4); J.mas(V, F, np.array(lin('#5aa548')) * (.75 + .1 * ((k * 3) % 6)), M((x, y, z), (0, 0, k * 2.4)))
    W.matas_c = obj('matas_c', J.cerrar('matas_c', MV), padre=g)
    for (x, y, z, c) in ((-.08, .08, 1.24, '#ffc21f'), (-.02, .0, 1.20, '#ff6f91'), (.07, -.12, 1.19, '#fff6ea')): obj('flor_c', W.fl['clavel' if c != '#fff6ea' else 'margarita'], (x, y, z), (.5, .1, 0), .36, lin(c), padre=g)
    return g

def teja(J, w, l, c, loc, inc, esp=.03):                                                     # faldón de teja de barro: ondas a lo ancho y escalones a lo largo
    nx, ny = int(w / .022), 6; X = np.linspace(-w / 2, w / 2, nx + 1); V, C = [], []; r = np.random.default_rng(int(w * 1000))
    for k in range(ny):
        for y, z in ((k / ny * l, .012), ((k + 1) / ny * l + .012, -.004)):
            for x in X: V.append((x, y, z + .016 * abs(math.sin(x / .085 * math.pi)) + .012 * (1 - k / ny))); C.append(np.array(c) * (.86 + .22 * (.5 + .5 * math.sin(int((x + 9) / .085) * 12.9 + k * 7.7))) * (1.08 if z > 0 else .86))
    m = nx + 1; F = [(a * m + b, a * m + b + 1, (a + 1) * m + b + 1, (a + 1) * m + b) for k in range(ny) for a in [2 * k] for b in range(nx)]; J.mas(np.array(V), F, np.array(C), M(loc, inc))
def casas(MC):                                                                               # casitas de barrio con cimiento, teja, postigos, balcón con flores y chimenea; torres de ladrillo
    ms = []; r = np.random.default_rng(9); techo = [lin('#cf5f3c'), lin('#dd7a4e'), lin('#bb5439')]; col = ['#f6c25b', '#f0906a', '#fbeeda', '#8fcabb', '#f2aca6', '#f7d9a0', '#9fc4e6', '#ffffff']; pu = ['#3f8f8a', '#7a4a2c', '#d9603a', '#3f6fa8']
    for k, c in enumerate(col):
        J = Junta(); w, d, h = r.uniform(.62, .80), r.uniform(.55, .7), r.uniform(.5, .95); V, F = caja((w, d, h), .02); u = np.clip(V[:, 2:] / h + .5, 0, 1); J.mas(V, F, L_(c) * (.86 + .18 * u), M((0, 0, h / 2))); V, F = caja((w + .03, d + .03, .96), .02); J.mas(V, F, L_('#b79c78'), M((0, 0, -.42)))
        for s in (-1, 1):                                                                    # muro de piedra
            for f_ in range(9):
                for la, lo in ((w, 0), (d, 1)):
                    x = -la / 2
                    while x < la / 2 - .03: b = min(r.uniform(.09, .17), la / 2 - x + .02); V, F = caja((b - .012, .05, .088), .018); J.mas(V, F, L_(['#e6d6b8', '#d3bd98', '#c9b08c', '#efe3cb', '#bfa98c'][int(r.integers(0, 5))]) * r.uniform(.9, 1.08), M((x + b / 2, s * (d / 2 + .015), .015 - f_ * .10) if not lo else (s * (w / 2 + .015), x + b / 2, .015 - f_ * .10), (0, 0, 0 if not lo else math.pi / 2))); x += b
        a = .20; y = d / 2 + .07; T = techo[k % 3]; P = pu[k % 4]
        for s in (-1, 1):
            J.mas([(s * w / 2, -d / 2, h - .01), (s * w / 2, d / 2, h - .01), (s * w / 2, 0, h + a)], [(0, 1, 2, 2)], L_(c) * .96); l = math.hypot(y, a); teja(J, w + .14, l, T, (0, 0, h + a + .012), (0, 0, 0 if s > 0 else math.pi)) if False else teja(J, w + .14, l, T, (0, 0, h + a + .012), (-math.atan2(a, y), 0, 0) if s > 0 else (-math.atan2(a, y), 0, math.pi))
        V, F = torno([(0, -(w + .15) / 2), (.03, -(w + .15) / 2), (.03, (w + .15) / 2), (0, (w + .15) / 2)], 10); J.mas(V, F, np.array(T) * .8, M((0, 0, h + a + .02), (0, math.pi / 2, 0)))
        if k % 2: V, F = caja((.10, .10, .26), .01); J.mas(V, F, L_('#fbeeda') * .95, M((w * .28, .10, h + a + .05))); V, F = caja((.13, .13, .03), .01); J.mas(V, F, T, M((w * .28, .10, h + a + .19)))
        for s in (-1, 1):
            V, F = caja((.16, .03, .29), .01); J.mas(V, F, L_('#fff6e6'), M((-w * .22, s * (d / 2 + .002), .14))); V, F = caja((.12, .04, .25), .01); J.mas(V, F, lin(P), M((-w * .22, s * (d / 2 + .004), .125)))
            for zz in ([.34] if h < .7 else [.34, .70]):
                for xx in ([w * .2] if zz < .5 else [-w * .22, w * .2]):
                    V, F = caja((.18, .03, .17), .008); J.mas(V, F, L_('#fff8ea'), M((xx, s * d / 2, zz))); V, F = caja((.13, .04, .12), .006); J.mas(V, F, L_('#ffd98a') if (k + int(zz * 9)) % 3 == 0 else L_('#5f9fb8'), M((xx, s * d / 2, zz)))
                    for q in (-1, 1): V, F = caja((.055, .035, .17), .006); J.mas(V, F, lin(P), M((xx + q * .115, s * (d / 2 + .008), zz)))
                    V, F = caja((.20, .07, .05), .01); J.mas(V, F, L_('#a9683c'), M((xx, s * (d / 2 + .035), zz - .115))); E, FE = esf(7, 5)
                    for q in range(6): J.mas(E * .026, FE, L_(['#ff6f8f', '#ffd23f', '#5fae52'][q % 3]), M((xx - .075 + .03 * q, s * (d / 2 + .045), zz - .075 + .01 * (q % 2))))
        ms.append(J.cerrar('casa%d' % k, MC, liso=False))
    for k in range(3):
        J = Junta(); w, h = .62, 1.7 + .5 * k; V, F = caja((w, w, h), .02); J.mas(V, F, np.array(lin('#c8744a')) * (.92 + .08 * k), M((0, 0, h / 2))); V, F = caja((w * .5, w * .5, .16), .02); J.mas(V, F, lin('#f4e2c8'), M((0, 0, h + .07)))
        for z in np.arange(.25, h - .12, .27):
            for s, rt in ((-1, 0), (1, 0), (-1, 1), (1, 1)):
                for xx in (-.17, 0, .17): V, F = caja((.10, .03, .14), .01) if not rt else caja((.03, .10, .14), .01); J.mas(V, F, lin('#fff0cf' if (int(z * 10) + int(xx * 9) + k) % 3 else '#8fc3d2'), M((xx, s * w / 2, z) if not rt else (s * w / 2, xx, z)))
            V, F = caja((w + .05, w + .05, .025), .01); J.mas(V, F, lin('#f7e8d2'), M((0, 0, z + .115)))
        ms.append(J.cerrar('torre%d' % k, MC, liso=False))
    return ms

def construir():
    bpy.ops.wm.read_factory_settings(use_empty=True); W = Q.Mundo(); W.sc = bpy.context.scene; W.anim = []; W.solo_mallas = True; Q.HAZE.clear(); r = np.random.default_rng(21)
    MP = mat('pasto', attr='Col', rough=.9, bump=(9, .1), transl=.15); MC = mat('col', attr='Col', rough=.6, var=.05); MO = mat('petalos', attr='obj', rough=.55, bump=(20, .05), transl=.22); MW = LI.madera('madera', 0, 1.6, fuerza=.62); MH = LI.mat_hoja(); MCA = mat('col_c', attr='Col', rough=.35, bump=(3, 0)); MCA.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .7; MF = mat('fieltro', attr='Col', rough=.95, bump=(30, .1))
    MV = mat('verde', attr='Col', rough=.7, transl=.18, var=.08, bump=(6, .1)); MPI = mat('pino', attr='Col', rough=.9, bump=(8, .2), var=.10); MA = LI.mat_nube(.10, '#a9c8e8', .80, .22)
    G = W.G = obj('montana', None); W.pop = []                                               # todo lo que gira cuelga de aquí
    # ladera + camino en una sola cinta
    P = np.linspace(-TAU, FI, 760); VV = np.concatenate([np.linspace(0, AV, 7), np.linspace(AV, 1, 40)[1:]]); PP, V2 = np.meshgrid(P, VV, indexing='ij'); X = sup(PP, V2); n, m = PP.shape; F = np.array([(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)]); z = X[..., 2]
    def verde(p, z): k = np.clip(.5 + .5 * ruido(p * 4, z * 1.4, 3), 0, 1)[..., None]; a = np.array(lin('#6cab4c')) * (1 - k) + np.array(lin('#a3cf5e')) * k; b = np.array(lin('#4f9450')) * (1 - k) + np.array(lin('#7dba5c')) * k; c = np.array(lin('#8fc24e')) * (1 - k) + np.array(lin('#c3dd6c')) * k; q = np.clip((z - 1.0) / 2.4, 0, 1)[..., None]; w = np.clip((z - 5.0) / 1.6, 0, 1)[..., None]; return (a * (1 - q) + b * q) * (1 - w) + c * w
    C = verde(PP, z); cam = (V2 < AV + .012) & (V2 > .02); C[cam] = np.array(lin('#f3dfb8')) * (1 + .05 * ruido(PP[cam] * 9, V2[cam] * 20, 6))[:, None]; C[(V2 <= .02)] = lin('#fff3da'); obj('ladera', malla('ladera', X.reshape(-1, 3), F, MP, C.reshape(-1, 3)), padre=G)
    zc = lambda R: H + .05 * np.clip(1 - np.asarray(R, float) / 2.45, 0, 1)                   # cima: la altura solo depende del radio (sin grieta donde cierra la vuelta)
    q = np.linspace(FI - TAU, FI, 220); ru, _ = borde(q); AN = [.5, 1.0, 1.5, 2.0, 2.45]; k = len(q); RR = np.vstack([np.full(k, a) for a in AN] + [ru]); V = np.vstack([[(0, 0, float(zc(0)))]] + [np.stack([a * np.cos(q), a * np.sin(q), zc(a)], -1) for a in RR]); F = [(0, i + 1, i + 2, i + 2) for i in range(k - 1)] + [(1 + l * k + i, 1 + (l + 1) * k + i, 2 + (l + 1) * k + i, 2 + l * k + i) for l in range(len(RR) - 1) for i in range(k - 1)]; obj('cima', malla('cima', V, F, MP, verde(np.arctan2(V[:, 1], V[:, 0]), V[:, 2])), padre=G)
    # sendero: el camino sigue por la cima y llega a la puerta
    r2 = np.random.default_rng(77); aq = np.linspace(FI - .30, FI, 14); P0 = np.array([3.0 * math.cos(FI), 3.0 * math.sin(FI)]); T = np.array([-math.sin(FI), math.cos(FI)]); D = np.array([math.cos(FF), math.sin(FF)]); PD = D * SD; u = np.linspace(0, 1, 40)[1:, None]; bz = (1 - u) ** 3 * P0 + 3 * (1 - u) ** 2 * u * (P0 + T * .85) + 3 * (1 - u) * u * u * (PD + D * .75) + u ** 3 * PD
    CL = np.vstack([np.stack([Rm(aq) * np.cos(aq), Rm(aq) * np.sin(aq)], -1), bz]); L = len(CL); tg = np.gradient(CL, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); nl = np.stack([tg[:, 1], -tg[:, 0]], -1); uu = np.concatenate([np.zeros(14), u[:, 0]]); an = .44 + (.30 - .44) * uu ** .8 + .10 * np.sin(np.pi * uu) + .015 * np.sin(np.arange(L) * .9); zs = np.concatenate([Zm(aq) + np.linspace(-.03, .012, 14).clip(-.03, .012), zc(np.linalg.norm(bz, axis=1)) + .016]); w = np.linspace(-1, 1, 9)
    V = np.array([(*(CL[i] + nl[i] * an[i] * a), zs[i] - (.03 if abs(a) == 1 else 0)) for i in range(L) for a in w]); F = [(i * 9 + j, (i + 1) * 9 + j, (i + 1) * 9 + j + 1, i * 9 + j + 1) for i in range(L - 1) for j in range(8)]; cs_ = np.array(lin('#f3dfb8')) * (1 + .05 * ruido(V[:, 0] * 5, V[:, 1] * 5, 6))[:, None]; cs_[[i * 9 + j for i in range(L) for j in (0, 8)]] = lin('#fff3da'); obj('sendero', malla('sendero', V, F, MP, cs_), padre=G)
    # pasto de la cima (sin tapar el sendero ni la cabaña)
    n = 34000; p = r2.uniform(FI - TAU, FI, n); R = np.sqrt(r2.uniform(.05, .97, n)) * borde(p)[0]; X = np.stack([R * np.cos(p), R * np.sin(p), zc(R)], -1); dm = np.min(np.linalg.norm(X[:, None, :2] - CL[None], axis=2) - an[None], axis=1); lx = X[:, :2] @ np.array([-D[1], D[0]]); ly = X[:, :2] @ D; ok = (dm > .02) & ~((np.abs(lx) < 1.5) & (ly < SD + .02) & (ly > -1.95)); X, p = X[ok], p[ok]; LI.pasto(X, np.tile((0, 0, 1.), (len(X), 1)), G, .15, .010, r=np.random.default_rng(31), color=verde(p, X[:, 2]) * 1.02, nombre='pasto_c')
    V, F = torno([(0, -.02), (7.35, -.02), (7.5, -.07), (7.55, -.20)], 120); obj('plato', malla('plato', V, F, MP, np.array(lin('#8dbb58')) * (1 + .12 * ruido(V[:, 0], V[:, 1], 4))[:, None]), padre=G)
    J = Junta(); V, F = torno([(0, -1.45), (7.6, -1.45), (7.95, -1.35), (8.0, -1.15), (7.8, -1.05), (7.78, -.42), (7.95, -.32), (7.95, -.18), (7.6, -.12), (0, -.12)], 140); J.mas(V, F, lin('#b8743c')); obj('base', J.cerrar('base', LI.madera('base', 0, .55, (.22, .42), .55, .55))); ORO = mat('laton', lin('#f3b63f'), rough=.24, bump=(6, .02)); ORO.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1
    for zr, rr, g_ in ((-.12, 7.80, .055), (-1.12, 7.98, .07), (-.40, 7.80, .03)): J = Junta(); V, F = torno([(rr + g_ * math.cos(a), zr + g_ * math.sin(a)) for a in np.linspace(-1.9, 1.9, 9)], 180); J.mas(V, F, (1, 1, 1)); obj('aro', J.cerrar('aro', ORO))
    al = -math.pi / 2 + .82; W.llave = lv = obj('llave', None, (7.8 * math.cos(al), 7.8 * math.sin(al), -.74)); lv.rotation_mode = 'QUATERNION'; W.llave_q = Vector((math.cos(al), math.sin(al), 0)).to_track_quat('Z', 'Y'); J = Junta(); V, F = torno([(0, 0), (.20, 0), (.20, .06), (.075, .10), (.065, .55), (.10, .60), (.10, .74), (0, .78)], 24); J.mas(V, F, (1, 1, 1))
    for s in (-1, 1): a = np.linspace(0, TAU, 33); G6.tubo(J, np.stack([s * (.36 + .28 * np.cos(a)), 0 * a, .84 + .22 * np.sin(a)], -1), .070, .070, np.ones(3))
    obj('llave_m', J.cerrar('llave_m', ORO), padre=lv)
    # pasto
    def nor(p, v, e=.01): a = sup(p + e, v) - sup(p - e, v); b = sup(p, np.minimum(1, v + e)) - sup(p, v - e); q = np.cross(a, b); return q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-9)
    r5 = np.random.default_rng(55); n = 230000; p = r5.uniform(-TAU, FI, n); z1 = borde(p)[1] - Zm(p); k = r5.random(n) < np.clip(.12 + z1 / 3.0, 0, 1) * np.clip(Rm(p) / 6, .4, 1); p = p[k]; n = len(p); v = np.where(r5.random(n) < .05, r5.uniform(.0, .02, n), r5.uniform(AV + .012, .992, n)); X = sup(p, v); no = nor(p, v); no[v < .03] = (0, 0, 1); no = LI.un(no * .75 + (0, 0, .65)); q = np.clip(.5 + .5 * ruido(p * 7, X[:, 2] * 2.4, 13), 0, 1)[:, None]; LI.pasto(X, no, G, .155, .0125, r=r5, color=verde(p, X[:, 2]) * (.86 + .42 * q) * (1.05, 1.03, .92), viento=(0, 0, .1))
    n = 26000; p = r5.uniform(-TAU, 0, n); ri = Rm(p) + W_ / 2 + .02; R = np.sqrt(r5.uniform(ri ** 2, 7.46 ** 2)); X = np.stack([R * np.cos(p), R * np.sin(p), np.full(n, -.025)], -1); LI.pasto(X, np.tile((0, 0, 1.), (n, 1)), G, .14, .012, '#5f9c40', '#a5cf5c', r5, nombre='pasto_p')
    p = r5.uniform(.6, FI, 2600); v = r5.uniform(AV + .05, .97, 2600); X = sup(p, v); k = (X[:, 2] > 1.2) & (borde(p)[1] - Zm(p) > .3) & (.5 + .5 * ruido(p * 3, X[:, 2] * 1.3, 19) > .42); LI.florecitas(X[k], LI.un(nor(p[k], v[k]) + (0, 0, .5)), G, .062, .13, r=r5)
    Q.flores(W, MO, MV); W.pino_ms = LI.pinos_ms(MH); W.nube_ms = LI.nubes_ms(MA)[:4]; AR = LI.arboles_ms(MH, (('#5f9f48', '#b2dc66'), ('#7fa83f', '#dbe67a'), ('#4f9450', '#97cf6a')), 420); MT_ = LI.matas_ms(MH, '#7cc25a', '#7fc45c'); pos = []
    def libre(X, d): 
        if any((X[0] - a) ** 2 + (X[1] - b) ** 2 + (X[2] - c) ** 2 < (d + e) ** 2 for a, b, c, e in pos): return False
        pos.append((*X, d)); return True
    def pon(me, X, rz, s, fase, color=None, inc=(0, 0)): o = obj('pop', me, X, (inc[0], inc[1], rz), s, color, G); W.pop.append((o, s, fase, r.uniform(0, TAU))); return o
    # ciudad: plato de abajo y barrio trepado en la ladera
    cs = casas(MC); CO_ = {}; PL = []
    def choca(me, X, rz, s):                                                                 # ¿alguna parte de la casa queda encima del camino de la vuelta de arriba?
        if me.name not in CO_: v = np.array([x.co[:] for x in me.vertices]); a, b = v.min(0), v.max(0); CO_[me.name] = np.stack(np.meshgrid(*[np.linspace(a[i], b[i], 7) for i in range(3)], indexing='ij'), -1).reshape(-1, 3)
        v = CO_[me.name] * s; x = X[0] + v[:, 0] * math.cos(rz) - v[:, 1] * math.sin(rz); y = X[1] + v[:, 0] * math.sin(rz) + v[:, 1] * math.cos(rz); q_ = np.arctan2(y, x) % TAU; return bool((((np.hypot(x, y) - Rm(q_)) < W_ / 2 + .04) & (X[2] + v[:, 2] > Zm(q_) - .03) & (np.hypot(x, y) > Rm(q_) - W_ / 2)).any())
    for _ in range(2600):
        if r.random() < .45: p = r.uniform(-TAU, 0); R = r.uniform(5.0, 7.1); X = np.array([R * math.cos(p), R * math.sin(p), -.03]); ok = abs(R - float(Rm(p if p > -3.4 else p + TAU))) > .82 or p < -3.4 and R > 6.0; q = p if p > -4 else p + TAU
        else: q = r.uniform(-1.6, 1.35); v = r.uniform(AV + .10, .62 if q < .7 else .45); X = sup(q, v); X[2] -= .16; ok = X[2] < 3.0; p = q
        if not ok or not libre(X, .40): continue
        torre = r.random() < .22 and .1 < X[2] < 1.6; me = cs[8 + int(r.integers(0, 3))] if torre else cs[int(r.integers(0, 8))]; rz, es = p + math.pi / 2 + r.uniform(-.2, .2), r.uniform(.85, 1.12) * (.9 if torre else 1)
        if p < -.3 and X[2] < 0:                                                             # casa del plato: se corre hacia afuera hasta no atravesar el camino de la vuelta de arriba
            R = math.hypot(X[0], X[1])
            for _k in range(40):
                if not choca(me, X, rz, es): break
                if R < 7.02: R += .05
                else: es *= .94
                X = np.array([R * math.cos(p), R * math.sin(p), X[2]])
            if any(math.hypot(X[0] - a, X[1] - b) < (1.12 if R > 6.75 else .74) for a, b in PL): r.uniform(0, TAU); continue   # sin amontonarse, y con huecos para que se vea el carro
            PL.append((X[0], X[1]))
        pon(me, X, rz, es, q)
        if X[2] > .1:                                                                        # maticas al pie del muro para que la casa nazca de la ladera
            for l_ in (-.26, .02, .28): R = math.hypot(X[0], X[1]) + .40 * es; a_ = p + l_ * es / R; pon(MT_[1], np.array([R * math.cos(a_), R * math.sin(a_), X[2] - .74 * es]), l_ * 9, .52 * es, q)
    for k, (da, R, e) in enumerate(((.03, 6.62, .40), (.05, 6.95, .48), (.00, 7.25, .36), (-.07, 6.86, .30))): obj('tapa', W.pino_ms[k % 3], (R * math.cos(-TAU + da), R * math.sin(-TAU + da), -.05), (0, 0, k * 1.7), e, None, G)   # pinitos donde arranca el camino
    # pinos
    for _ in range(1500):
        q = r.uniform(1.5, 5.6); v = r.uniform(AV + .07, .93); X = sup(q, v); X[2] -= .12
        if X[2] < 1.4 or X[2] > 6.6 or (q < 2.3 and r.random() < .6) or not libre(X, .30 + .16 * r.random()): continue
        pon(W.pino_ms[int(r.integers(0, 3))], X, r.uniform(0, 6), r.uniform(.62, .98) * (.8 if v > .75 else 1), q)
    for _ in range(300):                                                                     # filita de pinos bajitos por la orilla de afuera
        q = r.uniform(2.3, 4.9); X = sup(q, .0); d = np.array([math.cos(q), math.sin(q), 0]); X = X + d * .06; X[2] -= .55
        if not libre(X, .42): continue
        pon(W.pino_ms[int(r.integers(0, 3))], X, r.uniform(0, 6), r.uniform(.34, .46), q)
    for _ in range(900):                                                                     # árboles redondos y matas para que la ladera no quede vacía
        q = r5.uniform(-.6, 6.4); v = r5.uniform(AV + .10, .84); X = sup(q, v); X[2] -= .10; g_ = r5.random() < .42
        if X[2] < .5 or float(borde(q)[1]) - float(Zm(q)) < .9 or not libre(X, .30 if g_ else .17): continue
        pon(AR[int(r5.integers(0, 3))] if g_ else MT_[1], X, r5.uniform(0, 6), r5.uniform(.42, .66) if g_ else r5.uniform(.55, .95), q)
    # flores: brotan al paso del carro
    tipos = ['hortensia', 'girasol', 'clavel', 'agapanto', 'margarita']; tam = dict(hortensia=.62, girasol=.78, clavel=.80, agapanto=1.0, margarita=.95)
    for _ in range(5200):
        q = r.uniform(4.7, FI + .0); v = r.uniform(AV + .035, .97); X = sup(q, v); z1 = float(borde(q)[1]) - float(Zm(q))
        if z1 < .35 or (q < 5.6 and r.random() < .5): continue
        t = tipos[int(r.choice(5, p=[.32, .18, .20, .12, .18]))]; s = tam[t] * r.uniform(.62, 1.0)
        if not libre(X, .30 * s + .04): continue
        nn = Vector(normal(q, v)); nn = (nn + Vector((0, 0, .35))).normalized(); e = nn.to_track_quat('Z', 'Y').to_euler(); o = pon(W.fl[t], Vector(X) + nn * .12, 0, s, q, lin(W.pal[t][int(r.integers(0, len(W.pal[t])))])); o.rotation_euler = e
        if t == 'girasol': obj('centro', W.fl['centro'], padre=o)
        if t == 'margarita': obj('boton', W.fl['boton'], padre=o)
    # orilla de la cima: flores en corona
    J = Junta(); x_ = np.linspace(0, 1, 7); V = []; [V.extend([(.26 * a, -.055 * math.sin(math.pi * min(1, a * .92 + .06)), .10 * math.sin(a * 2.4) - .05), (.26 * a, 0, .10 * math.sin(a * 2.4) - .065), (.26 * a, .055 * math.sin(math.pi * min(1, a * .92 + .06)), .10 * math.sin(a * 2.4) - .05)]) for a in x_]; J.mas(V, [(i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1) for i in range(6) for j in range(2)], lin('#4f9a48')); HO = J.cerrar('hoja_corona', MV)
    for k in range(120):
        q = FI - TAU + .55 + r.uniform(0, TAU - .95); ru = float(borde(q)[0]) - r.uniform(.05, .42); X = np.array([ru * math.cos(q), ru * math.sin(q), H + .10]); da = (q - FF + math.pi) % TAU - math.pi
        if abs(da) < .42 or not libre(X, .20): continue
        t = tipos[int(r.integers(0, 5))]; s = tam[t] * r.uniform(.5, .78); al = .16 if t == 'hortensia' else .20; X[2] = H + al; o = pon(W.fl[t], X, 0, s, 7.2 + .9 * r.random(), lin(W.pal[t][int(r.integers(0, len(W.pal[t])))])); o.rotation_euler = (Vector((math.cos(q) * .8, math.sin(q) * .8, 1))).to_track_quat('Z', 'Y').to_euler()
        if t == 'girasol': obj('centro', W.fl['centro'], padre=o)
        if t == 'margarita': obj('boton', W.fl['boton'], padre=o)
        for a in range(7):                                                                   # hojas debajo de la flor
            g_ = a / 7 * TAU + r2.uniform(-.3, .3); h_ = obj('hoja', HO, (0, 0, 0), (0, 0, 0), 1 / s, None, o); h_.matrix_parent_inverse = Matrix.Identity(4); d_ = (o.rotation_euler.to_matrix().inverted() @ Vector((math.cos(g_), math.sin(g_), -.15))).normalized(); h_.location = o.rotation_euler.to_matrix().inverted() @ Vector((0, 0, -al + .10)) / s; h_.rotation_euler = d_.to_track_quat('X', 'Z').to_euler(); h_.scale = (float(r2.uniform(.75, 1.15)) / s,) * 3
    # la cabaña en la cima
    antes = set(bpy.data.objects); W.c = c = obj('cima_c', None, (.42 * math.cos(FF + math.pi), .42 * math.sin(FF + math.pi), H - .02), (0, 0, FF + math.pi / 2), .50, padre=G); Q.cabana(W, MW, MC, MV, MO); G6.gordo(W, None, 'echado', False, True, .8); J = Junta(); a_, h0, h1 = Q.A - .03, Q.HI + .16, Q.HD + .14
    for y in (2.70, 2.60): J.mas([(-a_, y, .3), (a_, y, .3), (a_, y, h1), (-a_, y, h0)], [(0, 1, 2, 3)], lin('#7d3a1d'))
    for x, h in ((-a_ + .02, h0), (a_ - .02, h1)): J.mas([(x, .06, .3), (x, 2.7, .3), (x, 2.7, h), (x, .06, h)], [(0, 1, 2, 3)], lin('#7d3a1d'))
    obj('forro', J.cerrar('forro', MW, liso=False), padre=c); J = Junta(); y0 = 2.72; mv, _ = emisor('vent_a', lin('#ffdf9c'), 1.15); x0, z0, vw, vh = .75, 1.05, 1.15, .92
    obj('vidrio_a', malla('vidrio_a', [(x0 - vw / 2, y0 + .02, z0), (x0 + vw / 2, y0 + .02, z0), (x0 + vw / 2, y0 + .02, z0 + vh), (x0 - vw / 2, y0 + .02, z0 + vh)], [(0, 1, 2, 3)], mv), padre=c)
    for cx, cz, dx, dz in ((x0, z0, vw + .2, .09), (x0, z0 + vh, vw + .2, .09), (x0 - vw / 2, z0 + vh / 2, .09, vh), (x0 + vw / 2, z0 + vh / 2, .09, vh), (x0, z0 + vh / 2, .05, vh), (x0, z0 + vh / 2, vw, .05)): V, F = caja((dx, .09, dz), .015); J.mas(V, F, L_('#f3dfb8'), M((cx, y0 + .05, cz)))
    V, F = caja((vw + .1, .26, .20), .03); J.mas(V, F, L_('#a9683c'), M((x0, y0 + .15, z0 - .16)))
    for f_ in range(4):
        for i_ in range(6 - f_): V, F = torno([(0, -.22), (.10, -.22), (.105, .22), (0, .22)], 14); J.mas(V, F, L_('#c98f58') * r5.uniform(.75, 1.2), M((-2.0 + .215 * i_ + .107 * f_, y0 + .26, .42 + .185 * f_), (math.pi / 2, 0, 0)))      # leña arrumada
    obj('espalda', J.cerrar('espalda', MW), padre=c); J = Junta(); hv = petalo(.17, .075, .35, .3, 4, 4); fl_p, fl_n = [], []
    for k_ in range(520):                                                                    # enredadera que trepa por la esquina y corre bajo el techo; geranios en la jardinera
        s_ = r5.random(); q_ = r5.random(); x_, z_ = (2.02 + r5.normal(0, .16), .3 + 2.1 * q_) if s_ < .40 else (2.1 - 3.6 * q_, 2.35 + .13 * (2.1 - 3.6 * q_) / 2 - .10 * abs(math.sin(q_ * 9)) + r5.normal(0, .09)) if s_ < .72 else (x0 + r5.uniform(-.6, .6), z0 + r5.uniform(-.14, .14)); y_ = y0 + (.06 if s_ < .72 else .18) + r5.uniform(0, .10); n_ = Vector((r5.uniform(-.7, .7), .55, r5.uniform(-.9, .35))); J.mas(*hv, L_('#5fa548') * r5.uniform(.6, 1.45), np.array(Matrix.Translation((x_, y_, z_)) @ n_.to_track_quat('X', 'Y').to_matrix().to_4x4())); k_ % 5 or (fl_p.append((x_, y_ + .05, z_)), fl_n.append((0, .9, .35)))
    obj('enredadera', J.cerrar('enredadera', MH), padre=c); LI.florecitas(np.array(fl_p), LI.un(np.array(fl_n)), c, .085, .04, ('#ff8fb3', '#ffffff', '#ff6f5e', '#ffd23f'), r5)
    for o in set(bpy.data.objects) - antes - {c}:
        if o.parent is None: o.parent = c
    # nubes: anillo que se abre, nubes alrededor de la base y nubes de fondo
    W.anillo = []
    for k in range(34): q = 1.35 + 2.15 * k / 33 + r.uniform(-.06, .06); fuera = (.0, .8, .45)[k % 3] + r.uniform(-.1, .3); W.anillo.append((obj('nube', W.nube_ms[k % 4], padre=G), q, fuera, (.45, -.75, 1.5)[k % 3] + r.uniform(-.25, .3), r.uniform(.50, .80), r.uniform(0, TAU)))
    W.bajas = []
    for k in range(26): a = k / 26 * TAU + r.uniform(-.08, .08); R = r.uniform(7.6, 9.6); fr = abs((a + math.pi / 2 + math.pi) % TAU - math.pi) < .75; W.bajas.append((obj('baja', W.nube_ms[k % 4], (R * math.cos(a), R * math.sin(a), r.uniform(-3.5, -3.1) if fr else r.uniform(-2.1, -1.5)), (0, 0, r.uniform(0, 6)), r.uniform(1.0, 1.6)), r.uniform(0, TAU)))
    W.fondo = [(obj('fondo', W.nube_ms[k % 4], loc, (0, 0, .1), e), Vector(loc), v) for k, (loc, e, v) in enumerate([((-7.5, 12, 11.5), 1.7, .10), ((7.8, 14, 14.0), 1.5, -.08), ((-6.6, 10, 5.4), 1.3, .07), ((8.6, 11, 7.2), 1.6, -.06), ((3.2, 18, 17.5), 1.3, .05), ((-4.5, 16, 17.0), 1.1, .06)])]
    W.mar = []; r6 = np.random.default_rng(66)
    for k in range(120): y = 16 + 92 * r6.random() ** 1.2; x = r6.uniform(-1, 1) * (12 + y * .42); W.mar.append((obj('mar', W.nube_ms[k % 4], (x, y, -9.5 + .030 * y + r6.uniform(-1.0, .8)), (0, 0, r6.uniform(-.4, .4)), r6.uniform(3.0, 5.2) * (1 + y / 130)), x, r6.uniform(.10, .3)))
    for k in range(63): i_, j_ = k % 9, k // 9; x, y = -16.5 + 4.1 * i_ + r6.uniform(-1, 1), -14 + 4.3 * j_ + r6.uniform(-1, 1); W.mar.append((obj('mar', W.nube_ms[k % 4], (x, y, -8.8 - .5 * r6.random() - .05 * y + (1.4 if abs(x) > 9 else 0)), (0, 0, r6.uniform(-.5, .5)), r6.uniform(2.6, 3.8)), x, r6.uniform(.08, .25)))
    for o, *_ in W.mar + W.fondo: o.visible_shadow = False
    mb_ = mat('sierra', attr='Col', rough=.95, bump=(.5, .2), bruma=True)
    for i, (y, h_, z0_, c_, c2) in enumerate([(66, 13, -9, '#4f9c6c', '#7fc07c'), (96, 21, -9, '#5a9fa4', '#84bcc4'), (135, 33, -9, '#74aacb', '#9accdf')]):
        n, m = 220, 30; X, U = np.meshgrid(np.linspace(-1, 1, n) * (56 + i * 24), np.linspace(0, 1, m)); per = .55 + .34 * ruido(X * (.075 - .015 * i), 0 * X, 71 + i) + .06 * ruido(X * .3, 0 * X, 75 + i); Z = z0_ + per * h_ * np.sin(U * math.pi / 2) ** 1.1; V = np.stack([X, y - 14 * (1 - U), Z + .5 * ruido(X * .3, U * 6, 50 + i)], -1).reshape(-1, 3); F = np.array([(j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k) for j in range(m - 1) for k in range(n - 1)]); q = np.clip(.5 + .5 * ruido(V[:, 0] * .16, V[:, 2] * .3, 60 + i), 0, 1)[:, None]; obj('sierra', malla('sierra', V, F, mb_, L_(c_) * (1 - q) + L_(c2) * q))
    W.car = carro(W, MCA, MW, MV); Q.bichos(W, MO); W.ciudad = []; W.letra_mat = mat('x', (1, 1, 1)).node_tree.nodes['Principled BSDF']; Q.cielo(W); LI.cielo(W); W.disco_o.location = W.luna_o.location = (0, 90, -60)
    for o, *_ in W.lucis: o.hide_render = True
    # letras en la base de madera (la base no gira: siempre se leen)
    f = bpy.data.fonts.load(Q.FUENTE.replace('.ttf', '-union.ttf'));             # misma letra con los trazos unidos (si no, la A sale mordida)
    ml = mat('letra', lin('#ffd84a'), rough=.28, bump=(24, .01)); ml.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .6; a = -.5
    txt = 'SANTA ELENA'; an = [.0]; ws = []
    for ch in txt:
        c = bpy.data.curves.new('l', 'FONT'); c.body = ch; c.font = f; c.size = .72; c.extrude = .05; c.bevel_depth = .015; c.align_x = 'CENTER'; c.materials.append(ml); o = obj('letra', c); bpy.context.view_layer.update(); ws.append((o, max(o.dimensions.x, .30)))
    tot = sum(w for _, w in ws) + .13 * (len(ws) - 1); x = -tot / 2
    for o, w in ws: a = (x + w / 2) / 7.85 - math.pi / 2; x += w + .13; o.location = (7.84 * math.cos(a), 7.84 * math.sin(a), -1.0); o.rotation_euler = (math.pi / 2, 0, a + math.pi / 2)
    print('piezas', len(W.pop), 'objetos', len(bpy.data.objects)); return W

ent = lambda t, a, b: min(1.0, max(0.0, (t - a) / (b - a)))
T0, T1 = 1.85, 13.45                                                                           # el carro arranca y llega
def fcar(t):                                                                                 # giro del carro: arranque y frenada suaves, velocidad pareja
    u = ent(t, T0, T1); k = .10; d = 1 / (1 - k); s = d * u * u / (2 * k) if u < k else (d * (u - k / 2) if u < 1 - k else 1 - d * (1 - u) ** 2 / (2 * k)); return -.75 + (FI - .18 + .75) * s
def cuadro(W, n):
    t = n / FPS; fc = fcar(t); u = sm(ent(t, .25, 2.7)); v = sm(ent(t, 12.7, 14.7)); fe = (FF - 2 * TAU + .10 * t) * (1 - u) + (fc + .10) * u; fe = fe * (1 - v) + (FF + .07 * (t - 15.3)) * v; W.G.rotation_euler = (0, 0, -math.pi / 2 - fe)
    # carro
    X = sup(fc, AV * .5); d = sup(fc + .02, AV * .5) - sup(fc - .02, AV * .5); r = math.hypot(d[0], d[1]); W.car.parent = W.G; W.car.location = X + (0, 0, .015 + .012 * abs(math.sin(19 * t)) * (T0 < t < T1)); W.car.rotation_euler = Euler((.02 * math.sin(9 * t), -math.atan2(d[2], r), math.atan2(d[1], d[0]))); W.car.scale = (.70,) * 3
    for o in W.ruedas: o.rotation_euler = (0, fc * 5 / (.165 * .70) % TAU, 0)
    # lo que brota al paso del carro
    for o, s, f, p in W.pop: k = rebote(ent(fc, f - 1.35, f - .55)) if f > .55 else 1.0; k = 1 if t < .9 or t > 16.2 else k; k = max(k, .001 if t > 2.4 else 1 - sm(ent(t, .9, 2.0)) * (1 - k)); o.scale = (s * k,) * 3
    # nubes
    for o, q, fu, dz, e, p in W.anillo: a = ent(fc, q - 1.15, q - .20); a = a * a * (3 - 2 * a); a = a if t < 14.6 else a * (1 - sm(ent(t, 14.6, 16.6))); R = float(Rm(q)) + fu + 1.0 + 2.6 * a; w = q + .10 * math.sin(.5 * t + p) - .5 * a; o.location = (R * math.cos(w), R * math.sin(w), float(Zm(q)) + dz + .07 * math.sin(1.1 * t + p) + .5 * a); o.rotation_euler = (0, 0, w + math.pi / 2); o.scale = (max(.001, e * (1 - .72 * a)),) * 3
    for o, l, w in W.fondo: o.location = l + Vector((w * 2.5 * (t - 7), 0, 0))
    for o, x, w in W.mar: o.location[0] = x + w * t
    W.llave.rotation_quaternion = W.llave_q @ Euler((0, 0, -.55 * t)).to_quaternion()
    # luz: mañana dorada, bombillos al llegar
    lam = sm(ent(t, 13.6, 14.3)); Q.poner_hora(W, Q.hora([(0, 'juguete')], t), .25 + .7 * lam); Q.bombillos(W, lambda i: rebote(ent(t, 13.70 + .035 * i, 14.05 + .035 * i)) if t > 2 else .5); W.tarima.energy *= .25; W.rell.data.energy *= 1.6; W.rell.location = (-9, -22, 14); W.rell.rotation_euler = (Vector((0, 0, 4)) - W.rell.location).to_track_quat('-Z', 'Y').to_euler()
    for l, _ in W.luz_int: l.energy *= .25
    for _, l, i in W.bomb:
        if l: l.energy *= .25
    W.cola.rotation_euler = (0, .10 * math.sin(7 * t), .45 * math.sin(9 * t)); W.cabeza.rotation_euler = (.03 * math.sin(2.1 * t), .10 * math.sin(1.3 * t), .16 * math.sin(.9 * t)); Q.mariposas(W, t, [((0, 0, -50), .3, 0)] * 4)
    # cámara: afiche → baja al carro → sube con él → cabaña → afiche
    zc, Rc = float(X[2]), float(Rm(fc)); A = (Vector((0, -41, 9.0)), Vector((0, 0, 5.35)), 41.0); q = ent(t, 2.2, 13.0); B = (Vector((1.6 - 2.4 * q, -Rc - 10.6 + .8 * math.sin(q * 3), zc + 2.7)), Vector((.25, -Rc + .6, zc + 1.35)), 10.4); C = (Vector((.7, -12.7, H + 2.25)), Vector((0, 0, H + 1.15)), 11.8)
    a, b, c = sm(ent(t, .35, 2.75)), sm(ent(t, 12.3, 14.2)), sm(ent(t, 15.1, 17.35)); mz = lambda P, S, k: (P[0].lerp(S[0], k), P[1].lerp(S[1], k), P[2] * (1 - k) + S[2] * k); K = mz(mz(mz(A, B, a), C, b), A, c); far = (1 - a) + c; Q.camara(W, K[0], K[1], 50, 2.6 + 3.5 * min(1, far), (K[1] - K[0]).length if far > .5 else K[2])

if __name__ == '__main__':
    out, w, h, m, q = sys.argv[1], *map(int, sys.argv[2:5]), sys.argv[5]; os.makedirs(out, exist_ok=True); t0 = time.time(); W = construir(); print('armado %.0f s' % (time.time() - t0), flush=True); Q.ajustes(W, w, h, m, .05); LI.curvas(W.sc); W.sc.cycles.max_bounces, W.sc.cycles.diffuse_bounces = 4, 2; t0 = time.time(); k = 0
    for tr in q.split(','):
        a = [int(x) for x in tr.split(':')]; a = a if len(a) == 3 else [a[0], a[0] + 1, 1]
        for n in range(*a):
            f = f'{out}/c_{n:04d}.png'
            if os.path.exists(f): continue
            cuadro(W, n); W.sc.render.filepath = f + '.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(f + '.tmp.png', f); k += 1; print('cuadro', n, '%.1f s' % ((time.time() - t0) / k), flush=True)
