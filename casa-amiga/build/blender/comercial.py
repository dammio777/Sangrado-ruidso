# Piezas para los anuncios 3D de Casa Amiga: estudio de luz, materas reales de la tienda (gato, elefante, ballena, erizo, perrito, bulldog, oso, torre, dragón),
# plantas, cabaña, letreros, confeti y utilidades de animación. Las escenas están en anuncios.py
import bpy, math, os, sys, time, numpy as np
from mathutils import Vector, Euler, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import maqueta as Q, lindo as LI, gordo6 as G6
from maqueta import sm, rebote, lin, TAU, rad, M, Junta, obj, malla, mat, caja, torno, esf, petalo, ruido, emisor
from lindo import L_, un
from gordo5 import mallar, sd_elip, smin
FPS = 24; ent = lambda b, a, c: min(1.0, max(0.0, (b - a) / (c - a))); mz = lambda a, b, u: tuple(np.array(a, float) * (1 - u) + np.array(b, float) * u)
FU = '/tmp/claude-0/s/793906176791/scratchpad/ttf/'
def cap(P, a, b, ra, rb):                                                                    # cápsula de radio variable
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; h = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - h[:, None] * d, axis=1) - (ra + (rb - ra) * h)
def el(P, c, r): return sd_elip(P, np.asarray(c, float), np.asarray(r, float))
def une(ds, k=.06):
    d = ds[0]
    for q in ds[1:]: d = smin(d, q, k)
    return d
def hueco(d, P, c, r, piso, k=.02):                                                          # hoyo cilíndrico donde va la tierra
    h = np.maximum(np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) - r, piso - P[:, 2]); return -smin(-d, h, k)
def baila(g, z, e, t, a, fase=0, per=.46464, h=.17):                                             # brinquitos al compás desde a, con un ladeo suave
    a = math.ceil(a / per - 1e-6) * per                                                      # cae con el pulso de la canción
    if t < a: return
    if 'giro0' not in g: g['giro0'] = list(g.rotation_euler)
    v = (t - a) / per + fase; u = v % 1; k = min(1, (t - a) / .3); q = g['giro0']; g.location[2] = z + h * 4 * u * (1 - u) * k; aplasta(g, e, k * (.13 * math.exp(-u * 9) + .10 * math.exp(-(1 - u) * 11) - .05 * math.sin(math.pi * u))); g.rotation_euler = (q[0], q[1] + .09 * k * math.sin(math.pi * v), q[2])
def vacio(n='v', loc=(0, 0, 0), padre=None, rot=(0, 0, 0), esc=1): return obj(n, None, loc, rot, esc, padre=padre)
def golpe(t, a, dur=.55): return rebote(ent(t, a, a + dur))                                  # aparición con rebote
def salto(t, a, b, h): u = ent(t, a, b); return h * 4 * u * (1 - u)
def aplasta(o, e, k): o.scale = (e * (1 + .5 * k), e * (1 + .5 * k), e * (1 - k))             # k>0 se aplasta, k<0 se estira
def cae(t, a, b, h):                                                                         # cae de h a 0 entre a y b y da dos rebotes; devuelve (altura, aplastón)
    if t < a: return h, 0
    u = (t - a) / (b - a)
    if u < 1: return h * (1 - u * u), -.10 * u
    v = (t - b); y = 0
    for d, q in ((.30, .10), (.20, .035)):
        if v < d: return h * q * 4 * (v / d) * (1 - v / d), .20 * max(0, 1 - v / .10) if d == .30 else .06 * max(0, 1 - v / .08)
        v -= d
    return 0, 0

# ------------------------------------------------------------------ materiales
def brillante(nombre, rough=.28, coat=.6, attr='obj', sss=0, bump=(8, .01), color=None, metal=0):
    m = mat(nombre, color, rough=rough, attr=attr if color is None else None, bump=bump, sss=sss); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .10; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = .45; return m
def vidrio(nombre='vidrio', tinte=(1, 1, 1), f=.10):                                         # vidrio barato: transparente con reflejo en las orillas
    m = bpy.data.materials.new(nombre); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*tinte, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .04; lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35
    mr = N.new('ShaderNodeMapRange'); mr.inputs[3].default_value = f * .4; mr.inputs[4].default_value = min(1, f * 5); L.new(lw.outputs['Facing'], mr.inputs[0]); a = N.new('ShaderNodeMixShader'); L.new(mr.outputs[0], a.inputs[0]); L.new(t.outputs[0], a.inputs[1]); L.new(g.outputs[0], a.inputs[2]); L.new(a.outputs[0], N['Material Output'].inputs[0]); return m
def imagen(nombre, ruta, rough=.6, emis=0, alfa=False):
    m = bpy.data.materials.new(nombre); N, L, b = LI.nodos(m); t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(ruta), check_existing=True); L.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if emis: L.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emis
    if alfa: L.new(t.outputs[1], b.inputs['Alpha'])
    return m
def lamina(nombre, w, h, m, loc=(0, 0, 0), rot=(0, 0, 0), padre=None, nx=1, ny=1):            # rectángulo con UV, de pie (mira a -y)
    X, Z = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1)); V = np.stack([(X - .5) * w, 0 * X, (Z - .5) * h], -1).reshape(-1, 3); F = np.array([(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)])
    me = malla(nombre, V, F, m); u = me.uv_layers.new(name='UV'); q = np.stack([X, Z], -1).reshape(-1, 2)[F.ravel()]; u.data.foreach_set('uv', q.ravel().astype(np.float32)); return obj(nombre, me, loc, rot, padre=padre)
def letrero(txt, tam=1, fuente='shrik', m=None, grueso=.06, loc=(0, 0, 0), rot=(rad(90), 0, 0), padre=None, bisel=.012, ali='CENTER'):
    c = bpy.data.curves.new('txt', 'FONT'); c.body = txt; c.font = bpy.data.fonts.load(FU + fuente + '.ttf', check_existing=True); c.size = tam; c.align_x = ali; c.align_y = 'CENTER'; c.extrude = grueso; c.bevel_depth = bisel; c.bevel_resolution = 2; c.resolution_u = 6
    if m: c.materials.append(m)
    o = bpy.data.objects.new('txt', c); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.parent = padre; return o

# ------------------------------------------------------------------ estudio: ciclorama de color y luz de día suave
class Mundo: pass
def estudio(piso, pared, amb='#fff1dc', fa=.50, sol=(52, -52), fs=3.5, csol='#ffe2b4', fondo=14, ang=9, alto_p=26, ancho=30):
    bpy.ops.wm.read_factory_settings(use_empty=True); W = Q.Mundo(); sc = W.sc = bpy.context.scene; W.solo_mallas = True; Q.HAZE.clear(); W.r = np.random.default_rng(5)
    W.C = mat('col', attr='Col', rough=.5, var=.03, bump=(14, .03)); W.LO = brillante('loza'); W.HO = mat('hoja_c', attr='Col', rough=.42, bump=(9, .03), transl=.16); W.TI = mat('tierra', attr='Col', rough=1, bump=(26, .5)); W.BR = brillante('brilla', attr='Col', rough=.22); W.TE = mat('tela', attr='Col', rough=.95, bump=(60, .06))
    if piso:                                                                                 # piso y pared en una sola curva suave
        s = np.concatenate([np.linspace(-30, fondo, 40), fondo + 6 * np.sin(np.linspace(.08, math.pi / 2, 14)), np.full(8, fondo + 6)]); z = np.concatenate([np.zeros(40), 6 * (1 - np.cos(np.linspace(.08, math.pi / 2, 14))), np.linspace(7.5, alto_p, 8)]); xs = np.linspace(-ancho, ancho, 9); V = np.array([(x, a, b) for a, b in zip(s, z) for x in xs]); n = len(xs)
        F = np.array([(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(s) - 1) for j in range(n - 1)]); k = np.clip((V[:, 2] / alto_p) * 1.1 + .25 * np.clip((V[:, 1] + 4) / (fondo + 4), 0, 1), 0, 1)[:, None]; W.piso = obj('ciclo', malla('ciclo', V, F, mat('ciclo', attr='Col', rough=.75, bump=(3, .0)), L_(piso) * (1 - k) + L_(pared) * k))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; W.bg = w.node_tree.nodes['Background']; W.bg.inputs[0].default_value = (*lin(amb), 1); W.bg.inputs[1].default_value = fa
    l = bpy.data.lights.new('sol', 'SUN'); l.energy = fs; l.angle = rad(ang); l.color = lin(csol); W.sol = o = bpy.data.objects.new('sol', l); sc.collection.objects.link(o); o.rotation_euler = (rad(sol[0]), 0, rad(sol[1]))
    c = bpy.data.cameras.new('cam'); W.cam = bpy.data.objects.new('cam', c); sc.collection.objects.link(W.cam); sc.camera = W.cam; c.dof.use_dof = True; c.dof.aperture_blades = 0; return W
def area(W, loc, mira, tam, e, c='#fff0d8', reflejo=True):
    l = bpy.data.lights.new('area', 'AREA'); l.size = tam; l.energy = e; l.color = lin(c); o = bpy.data.objects.new('area', l); W.sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_glossy = reflejo; return o
def cielo(W, cols=('#fff3dc', '#e4f3ef', '#a9def1', '#6cc3ec', '#3aa2dc'), pos=(0, .10, .22, .50, 1)):      # fondo de cielo degradado para las escenas al aire libre
    w = W.sc.world.node_tree; N, L = w.nodes, w.links; tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sx.inputs[0]); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.10; mr.inputs[2].default_value = .55; L.new(sx.outputs['Z'], mr.inputs[0]); cr = N.new('ShaderNodeValToRGB'); L.new(mr.outputs[0], cr.inputs[0]); e = cr.color_ramp.elements
    while len(e) < 5: e.new(.5)
    for q, p, c in zip(e, pos, cols): q.position = p; q.color = (*lin(c), 1)
    b2 = N.new('ShaderNodeBackground'); L.new(cr.outputs[0], b2.inputs[0]); lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(W.bg.outputs[0], mx.inputs[1]); L.new(b2.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['World Output'].inputs[0])
def cam(W, p, m, lente=50, f=4, foco=None): Q.camara(W, p, m, lente, f, foco)
def ruta(W, t, K, f=4, foco=None):                                                           # cámara por claves (t, posición, mira, lente)
    i = max([j for j in range(len(K)) if K[j][0] <= t] or [0]); a, b = K[i], K[min(i + 1, len(K) - 1)]; u = sm(ent(t, a[0], b[0])) if b is not a else 0; cam(W, mz(a[1], b[1], u), mz(a[2], b[2], u), a[3] * (1 - u) + b[3] * u, f, foco)
def ajustes(W, w, h, m):
    Q.ajustes(W, w, h, m, .05); cy = W.sc.cycles; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transparent_max_bounces = 10; LI.curvas(W.sc)

# ------------------------------------------------------------------ plantas (mallas que nacen en z = 0)
_ms = {}
def _una(k, f):
    if k not in _ms or _ms[k].name not in bpy.data.meshes: _ms[k] = f()
    return _ms[k]
def roseta(c='#7fb59a', punta='#f0a7a0', n=46, R=.30, semilla=1):
    J = Junta()
    for i in range(n):
        u = (i + 1) / n; a = i * 2.39996; l = R * (.30 + .75 * u ** .8); V, F = petalo(l, .085 * (R / .30) * (.55 + .6 * u), 1.15 * (1 - u) + .12, -.10 + .5 * (1 - u), 6, 5); V[:, 2] += .05 * (R / .3); g = np.clip(V[:, 0] / l, 0, 1)[:, None]; k = np.clip((g - .72) / .28, 0, 1) ** 1.3
        J.mas(V, F, (L_(c) * (.62 + .55 * g)) * (1 - k * .75) + L_(punta) * k * .75, M((0, 0, .10 * (1 - u) * (R / .3)), (0, 0, a)))
    return J.cerrar('roseta', None)
def cactus(c='#4f9a5f', h=.62, r=.15, flor='#ff7fb0'):
    J = Junta(); m = 26; s = 66; V = []; F = []; E, FE = esf(6, 4)
    for i in range(m):
        u = i / (m - 1); z = h * u; q = r * (math.sin(math.pi * min(1, .20 + .55 * u)) ** .5) * math.sqrt(max(0, 1 - max(0, (u - .72) / .28) ** 2)) + .001
        for j in range(s): a = j / s * TAU; V.append((q * (1 + .13 * abs(math.cos(a * 5.5)) - .06) * math.cos(a), q * (1 + .13 * abs(math.cos(a * 5.5)) - .06) * math.sin(a), z))
    F = [(i * s + j, i * s + (j + 1) % s, (i + 1) * s + (j + 1) % s, (i + 1) * s + j) for i in range(m - 1) for j in range(s)]; V = np.array(V); a = np.arctan2(V[:, 1], V[:, 0]); k = np.abs(np.cos(a * 5.5))[:, None]; J.mas(V, F, L_(c) * (.55 + .75 * k))
    for i in range(11):
        z = h * (.10 + .08 * i); q = r * (math.sin(math.pi * min(1, .20 + .55 * z / h)) ** .5) * math.sqrt(max(0, 1 - max(0, (z / h - .72) / .28) ** 2)) * 1.07
        for j in range(11): b = j / 11 * TAU; J.mas(E * .011, FE, (.95, .93, .82), M((q * math.cos(b), q * math.sin(b), z)))
    if flor: [J.mas(*petalo(.13, .045, 1.1, -.6, 5, 4), L_(flor) * (1 - .12 * (i % 2)), M((0, 0, h - .015), (0, 0, i * TAU / 9))) for i in range(9)]; J.mas(E * .032, FE, L_('#ffd23f'), M((0, 0, h + .03)))
    return J.cerrar('cactus', None)
def sable(c='#5a9a4c', n=17, l=.50, claro='#c9e08a'):                                        # haworthia / aloe de hojas en punta
    J = Junta()
    for i in range(n): u = i / n; a = i * 2.39996; q = l * (1.05 - .35 * u); V, F = petalo(q, .060, 1.7 - 1.35 * u, -.25 - .5 * u, 8, 5); g = np.clip(V[:, 0] / (V[:, 0].max() + 1e-6), 0, 1)[:, None]; e = (np.abs(V[:, 1]) > .024)[:, None] * .45; J.mas(V, F, (L_(c) * (.55 + .5 * g)) * (1 - e) + L_(claro) * e, M((0, 0, 0), (0, 0, a)))
    return J.cerrar('sable', None)
def bonsai(c0='#2f6f3a', c1='#8fc75a', h=.62, hojas=620):
    J = Junta(); r = np.random.default_rng(4); E, FE = esf(12, 8); X = np.array([(.0, 0, 0), (.05, 0, .12), (-.03, .01, .24), (.03, 0, .36), (0, 0, .46)]) * [1, 1, h / .62]
    for a, b, q in zip(X[:-1], X[1:], (.055, .046, .038, .030)): V, F = torno([(q * 1.15, 0), (q, 1)], 10); d = b - a; J.mas(V * [1, 1, np.linalg.norm(d)], F, L_('#7a5233'), np.array(Matrix.Translation(Vector(a)) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()))
    BO = [((0, 0, h * .92), .20), ((.17, .03, h * .78), .15), ((-.18, .02, h * .74), .15), ((.02, -.15, h * .76), .14), ((0, .16, h * .80), .15)]; Vh, Fh = petalo(.075, .030, .35, -.3, 3, 3)
    for b, q in BO: J.mas(E * q * .86, FE, L_(c0) * .6, M(b))
    for i in range(hojas): b, q = BO[i % 5]; d = un(r.normal(size=3) + (0, 0, .2)); k = np.clip(.5 + .5 * d[2] + r.normal(0, .18), 0, 1); J.mas(Vh, Fh, L_(c0) * (1 - k) + L_(c1) * k, np.array(Matrix.Translation(Vector(np.array(b) + d * q * r.uniform(.82, 1.02))) @ Vector(d).to_track_quat('X', 'Z').to_matrix().to_4x4()) @ M((0, 0, 0), (r.uniform(-1, 1), r.uniform(-.6, .6), 0)))
    return J.cerrar('bonsai', None)
def rosario(c='#7cc06a', hilos=26, l=.62):                                                   # planta colgante de bolitas
    J = Junta(); r = np.random.default_rng(6); E, FE = esf(8, 6)
    for i in range(hilos):
        a = i / hilos * TAU; R = .20 + r.uniform(0, .05); q = l * r.uniform(.55, 1.0) * (.35 + .65 * (abs(math.sin(a)) if math.sin(a) < 0 or True else 1)); n = int(q / .042)
        for k in range(n + 5):
            if k < 5: b = k / 5 * math.pi / 2; p = (R + .16 * math.sin(b), .10 * math.sin(b * 2) + .02)
            else: p = (R + .16, .02 - (k - 5) * .042)
            J.mas(E * r.uniform(.022, .028), FE, L_(c) * r.uniform(.75, 1.2), M((p[0] * math.cos(a), p[0] * math.sin(a), p[1]), (0, 0, 0)))
    for i in range(60): a = r.uniform(0, TAU); q = r.uniform(0, .20); J.mas(E * .032, FE, L_(c) * r.uniform(.7, 1.15), M((q * math.cos(a), q * math.sin(a), r.uniform(.02, .09))))
    return J.cerrar('rosario', None)
def margaritas(cols=('#ffd23f', '#ff8fb3', '#ffffff', '#b79bf0'), n=9, l=.42):
    J = Junta(); r = np.random.default_rng(8); E, FE = esf(10, 6); P = petalo(.085, .030, .25, -.4, 4, 3); H = petalo(.22, .05, 1.0, -.7, 5, 4)
    for i in range(n):
        a = i * 2.4; q = .02 + .17 * math.sqrt(i / n); p = np.array((q * math.cos(a), q * math.sin(a), l * r.uniform(.65, 1.0))); V, F = torno([(.010, 0), (.008, 1)], 6); b = np.array((q * .4 * math.cos(a), q * .4 * math.sin(a), 0)); d = p - b; J.mas(V * [1, 1, np.linalg.norm(d)], F, L_('#5a9a4c'), np.array(Matrix.Translation(Vector(b)) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4())); T = M(p, (rad(26) * math.sin(-a) - .25, rad(26) * math.cos(a), 0)); c = cols[i % len(cols)]
        [J.mas(*P, L_(c) * (1 - .1 * (k % 2)), T @ M((0, 0, 0), (0, 0, k * TAU / 11))) for k in range(11)]; J.mas(E * [.036, .036, .022], FE, L_('#f29021' if c != '#ffd23f' else '#8a4a1c'), T @ M((0, 0, .012)))
    [J.mas(*H, L_('#5a9a4c') * r.uniform(.75, 1.15), M((0, 0, 0), (0, 0, k * 2.4))) for k in range(14)]; return J.cerrar('margaritas', None)
PL = dict(roseta=roseta, roseta2=lambda: roseta('#8ea9c9', '#c98ad0', 40, .28), roseta3=lambda: roseta('#a7c85a', '#ff8a5e', 42, .28), cactus=cactus, sable=sable, bonsai=bonsai, rosario=rosario, flores=margaritas)
def planta(W, tipo, padre, loc=(0, 0, 0), esc=1, rot=0):
    def f(): me = PL[tipo](); me.materials.clear(); me.materials.append(W.HO); return me
    return obj('planta', _una((id(W), 'p' + tipo), f), loc, (0, 0, rot), esc, padre=padre)

# ------------------------------------------------------------------ materas de la tienda. Cada cuerpo: función de distancia, caja, paso, hueco (x, y, radio, z de la tierra)
def f_gato(P):                                                                               # gato estirándose: la planta va en el lomo
    d = une([el(P, (-.42, 0, .50), (.30, .27, .36)), cap(P, (-.30, 0, .42), (.30, 0, .20), .23, .15), el(P, (.42, 0, .37), (.23, .26, .205))], .10)
    for s in (-1, 1): d = une([d, cap(P, (-.50, s * .15, .34), (-.50, s * .16, .07), .11, .085), el(P, (-.44, s * .16, .055), (.12, .075, .06)), cap(P, (.22, s * .15, .13), (.80, s * .15, .055), .085, .062), el(P, (.86, s * .15, .055), (.085, .072, .058))], .045); d = smin(d, cap(P, (.40, s * .155, .50), (.38, s * .195, .66), .070, .012), .03)
    a = np.linspace(0, 1, 7); T = [(-.68 - .10 * math.sin(q * 3), .0 + .18 * q, .40 + .42 * q) for q in a]
    for p, q in zip(T[:-1], T[1:]): d = smin(d, cap(P, p, q, .045, .042), .03)
    return hueco(np.maximum(d, P[:, 2] - .80), P, (-.42, 0), .215, .70)
def f_elefante(P):
    d = une([el(P, (.08, 0, .46), (.50, .42, .39)), el(P, (-.42, 0, .46), (.30, .29, .30))], .12)
    for a, b, r1, r2 in (((-.62, 0, .42), (-.76, 0, .22), .13, .095), ((-.76, 0, .22), (-.76, 0, .09), .095, .075), ((-.76, 0, .09), (-.88, 0, .07), .075, .065)): d = smin(d, cap(P, a, b, r1, r2), .05)
    for s in (-1, 1):
        for x in (-.22, .36): d = smin(d, cap(P, (x, s * .22, .30), (x, s * .23, .06), .135, .125), .05)
        d = smin(d, el(P, (-.26, s * .36, .46), (.24, .075, .27)), .02)
    d = np.maximum(d, -P[:, 2]); return hueco(np.maximum(d, P[:, 2] - .80), P, (.10, 0), .28, .70)
def f_ballena(P):
    d = une([el(P, (-.05, 0, .36), (.50, .38, .37)), cap(P, (.30, 0, .36), (.60, 0, .62), .22, .10), cap(P, (.60, 0, .62), (.68, 0, .90), .095, .055)], .10)
    for s in (-1, 1): d = smin(d, el(P, (.72, s * .13, .97), (.085, .17, .045)), .04); d = smin(d, el(P, (-.05, s * .40, .22), (.17, .10, .035)), .03)
    g = np.clip(1 - np.abs(((P[:, 2] * 1.0 - .02 * P[:, 0]) * 17) % 1 - .5) / .16, 0, 1) * (P[:, 2] < .27) * (P[:, 0] < .15); d = d + .010 * g; d = np.maximum(d, -P[:, 2] + .01); return hueco(np.maximum(d, P[:, 2] - .70), P, (-.10, 0), .27, .60)
def f_erizo(P):
    d = une([el(P, (.06, 0, .38), (.44, .40, .37)), cap(P, (-.26, 0, .32), (-.60, 0, .24), .24, .075)], .10); d = smin(d, el(P, (-.67, 0, .25), (.05, .05, .045)), .01)
    for s in (-1, 1): d = une([d, el(P, (-.34, s * .20, .055), (.12, .075, .06)), el(P, (.28, s * .22, .05), (.13, .085, .06)), el(P, (-.24, s * .23, .50), (.05, .06, .07))], .03)
    return hueco(np.maximum(np.maximum(d, -P[:, 2]), P[:, 2] - .72), P, (.08, 0), .25, .62)
def f_perrito(P):
    x = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], -1); d = une([el(x, (0, .04, .30), (.27, .27, .32)), el(x, (0, -.05, .76), (.31, .29, .29)), el(x, (0, -.31, .67), (.135, .13, .105)), cap(x, (.14, -.20, .34), (.14, -.25, .06), .10, .085), el(x, (.14, -.30, .055), (.095, .12, .06)), el(x, (.24, .06, .13), (.13, .19, .14))], .055)
    d = smin(d, el(x, (.305, -.02, .66), (.085, .13, .24)), .025); n = .012 * (np.sin(17 * P[:, 0] + 3 * np.sin(9 * P[:, 2])) * np.sin(16 * P[:, 2] + 2 * np.sin(11 * P[:, 1])) + .6 * np.sin(23 * P[:, 1] + 5 * P[:, 2])) * (1 - .8 * np.exp(-((x[:, 0]) / .20) ** 2 - ((P[:, 1] + .33) / .16) ** 2 - ((P[:, 2] - .74) / .18) ** 2)); return hueco(np.maximum(np.maximum(d - n, -P[:, 2]), P[:, 2] - 1.0), P, (0, -.03), .185, .92)
def f_bulldog(P):
    x = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], -1); d = une([el(x, (0, 0, .42), (.42, .37, .40)), el(x, (.10, -.30, .24), (.17, .14, .15)), el(x, (0, -.32, .38), (.14, .09, .085)), el(x, (0, -.31, .12), (.16, .10, .085))], .05)
    d = smin(d, el(x, (.18, -.29, .505), (.09, .06, .035)), .03); d = smin(d, el(x, (.195, -.315, .435), (.062, .040, .058)), .012); d = smin(d, el(x, (0, -.405, .385), (.075, .05, .052)), .012)
    d = smin(d, el(x, (.335, .02, .84), (.085, .050, .20)), .04); g = np.exp(-((np.hypot(x[:, 0], (P[:, 2] - .475) * 1.0) - .16) / .012) ** 2) * (P[:, 1] < -.1) * (P[:, 2] > .43); d = d + .010 * g; return hueco(np.maximum(np.maximum(d, -P[:, 2]), P[:, 2] - (.76 + 3 * np.clip(x[:, 0] - .22, 0, 1))), P, (0, .02), .235, .68)
def f_oso(P):
    x = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], -1); d = une([el(x, (0, 0, .42), (.47, .42, .42)), el(x, (0, -.36, .30), (.19, .15, .14)), el(x, (.37, .02, .76), (.15, .09, .15))], .04); return hueco(np.maximum(np.maximum(d, -P[:, 2]), P[:, 2] - (.76 + 3 * np.clip(x[:, 0] - .25, 0, 1))), P, (0, .02), .27, .68)
def f_dragon(P):                                                                             # dragón echado con la planta en el lomo, cresta de púas y cola enroscada
    x = np.stack([P[:, 0], np.abs(P[:, 1]), P[:, 2]], -1); esc = .007 * np.abs(np.sin(P[:, 0] * 34) * np.sin((x[:, 1] + P[:, 2]) * 34)) * (P[:, 0] > -.42)
    d = une([el(x, (.10, 0, .33), (.50, .37, .35)), cap(x, (-.25, 0, .36), (-.56, 0, .40), .20, .125), el(x, (.32, .27, .19), (.20, .13, .19)), cap(x, (.28, .37, .05), (.08, .41, .045), .062, .050), cap(x, (-.22, .24, .25), (-.42, .32, .06), .095, .060), el(x, (-.50, .33, .045), (.10, .070, .045))], .06) - esc
    T = [np.array((.55 + .30 * math.sin(q * 1.9) - .55 * q * q, .10 - .92 * math.sin(q * 1.5), .20 - .13 * q)) for q in np.linspace(0, 1, 11)]
    for k in range(10): d = smin(d, cap(P, T[k], T[k + 1], .150 * (1 - k / 11) + .012, .150 * (1 - (k + 1) / 11) + .012), .03)
    for k in range(1, 9): d = smin(d, cap(P, T[k] + (0, 0, .10 * (1 - k / 12)), T[k] + (0, 0, .235 * (1 - k / 14)), .034, .004), .010)
    h = une([el(x, (-.70, 0, .43), (.165, .150, .130)), el(x, (-.86, 0, .37), (.125, .105, .072)), el(x, (-.93, .045, .405), (.036, .030, .030)), el(x, (-.75, .085, .515), (.085, .040, .032)), el(x, (-.82, 0, .305), (.12, .080, .045))], .030); d = smin(d, h, .05)
    for a, b, r in (((-.66, .085, .53), (-.36, .17, .76), .046), ((-.62, .135, .46), (-.36, .30, .58), .036), ((-.62, .145, .40), (-.40, .34, .43), .032), ((-.64, .125, .34), (-.46, .27, .28), .028), ((-.62, 0, .55), (-.46, 0, .72), .036), ((-.50, 0, .52), (-.35, 0, .67), .034)): d = smin(d, cap(x, a, b, r, .004), .012)
    return hueco(np.maximum(np.maximum(d, -P[:, 2]), P[:, 2] - (.66 + 9 * (P[:, 0] < -.22))), P, (.12, 0), .245, .56)
def _torre(W):
    J = Junta(); V, F = torno([(0, 0), (.40, 0), (.42, .03), (.40, .12), (.33, .17), (.27, .30), (.235, .50), (.225, .66), (.25, .72), (.30, .76), (.315, .80), (.315, .90), (.25, .90), (.25, .80), (0, .80)], 60); J.mas(V, F, (1, 1, 1))
    for i in range(8): a = (i + .5) / 8 * TAU; V, F = caja((.075, .13, .11), .012); J.mas(V, F, (1, 1, 1), M((.283 * math.cos(a), .283 * math.sin(a), .945), (0, 0, a)))
    me = J.cerrar('torre', None, True); return me
def _puas(J, r):                                                                             # púas del erizo, hacia atrás
    for i in range(330):
        a = r.uniform(-1.05, 1.05) * math.pi * .5; b = r.uniform(-1.45, 1.45); n = np.array((math.sin(a) * 1.0, math.cos(a) * math.sin(b), math.cos(a) * math.cos(b))); p = np.array((.06, 0, .38)) + n * (.44, .40, .37)
        if p[0] < -.20 - .10 * n[2] or p[2] < .10 or (math.hypot(p[0] - .08, p[1]) < .275 and p[2] > .5): continue
        d = un(n * (.44, .40, .37) ** np.array(-1.0) if False else n + (.75, 0, .15)); V, F = torno([(.030, -.03), (.028, .03), (.016, .10), (.002, .16)], 7); J.mas(V, F, (1, 1, 1), np.array(Matrix.Translation(Vector(p - n * .02)) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()))
def _alas(J):                                                                                # alas plegadas a los lados, con varillas
    u, v = np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, 1, 9)); on = np.abs(np.sin(v * math.pi * 3)); X = -.20 + u * (.66 - .10 * v + .05 * on); Z = .60 - .34 * v * (.35 + .65 * u) + .10 * np.sin(u * 2.2); Y = .345 + .11 * np.sin(u * 2.4) + .012 * on - .02 * v
    F = np.array([(j * 15 + i, j * 15 + i + 1, (j + 1) * 15 + i + 1, (j + 1) * 15 + i) for j in range(8) for i in range(14)])
    for s in (-1, 1): V = np.stack([X, s * Y, Z], -1).reshape(-1, 3); J.mas(V, F, (1.35, 1.25, 1.35)); [J.mas(*_vara((-.20, s * .345, .60), (-.20 + .70 - .10 * w, s * .46, .60 - .34 * w + .08)), (1.6, 1.5, 1.6)) for w in (0, .33, .66, 1.0)]
def _vara(a, b, r=.016): a, b = np.array(a, float), np.array(b, float); V, F = torno([(r, 0), (r * .8, .6), (r * .2, 1)], 7); d = b - a; T = np.array(Matrix.Translation(Vector(a)) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()); V = V * [1, 1, np.linalg.norm(d)]; return V @ T[:3, :3].T + T[:3, 3], F
MT = dict(gato=(f_gato, (-.90, -.42, -.02), (1.0, .42, .84), .022, (-.42, 0, .205, .70), '#fbf7f0'), elefante=(f_elefante, (-1.0, -.50, -.02), (.66, .50, .86), .024, (.10, 0, .27, .70), '#b7c8dc'), ballena=(f_ballena, (-.62, -.55, -.02), (.86, .55, 1.06), .024, (-.10, 0, .26, .60), '#a8705c'), erizo=(f_erizo, (-.76, -.48, -.02), (.56, .48, .80), .024, (.08, 0, .24, .62), '#fbf7f0'),
          perrito=(f_perrito, (-.42, -.50, -.02), (.42, .36, 1.06), .019, (0, -.03, .175, .92), '#fbf7f0'), bulldog=(f_bulldog, (-.50, -.52, -.02), (.50, .42, 1.08), .019, (0, .02, .225, .68), '#fbf7f0'), oso=(f_oso, (-.60, -.58, -.02), (.60, .50, .98), .11, (0, .02, .26, .68), '#fbf7f0'), dragon=(f_dragon, (-1.02, -1.02, -.02), (1.0, .52, .82), .020, (.12, 0, .235, .56), '#5a5fd0'), torre=(None, None, None, None, (0, 0, .245, .82), '#fbf7f0'))
def matera(W, tipo, loc=(0, 0, 0), rot=0, esc=1, pl='roseta', color=None, padre=None, ep=1.0):
    """Devuelve el vacío raíz; .planta queda en W.plantas[root.name]."""
    f, lo, hi, h, (hx, hy, hr, hz), col = MT[tipo]; g = vacio('m_' + tipo, loc, padre, (0, 0, rot), esc)
    def cuerpo():
        if tipo == 'torre': me = _torre(W)
        else:
            V, F = mallar(f, lo, hi, h); J = Junta(); J.mas(V, F, (1, 1, 1)); tipo == 'erizo' and _puas(J, np.random.default_rng(3)); tipo == 'dragon' and _alas(J); me = J.cerrar('b_' + tipo, None, tipo != 'oso')
        me.materials.clear(); me.materials.append(W.LO); return me
    o = obj('b_' + tipo, _una((id(W), tipo), cuerpo), padre=g, color=lin(color or col))
    if tipo in ('gato', 'elefante', 'erizo', 'perrito', 'oso', 'dragon', 'ballena', 'bulldog'):
        def cara():
            J = Junta(); E, FE = esf(14, 10); ne = L_('#2b211d'); gr = L_('#8d8078')
            def linea(X, r, c): [J.mas(E * r, FE, c, M(p)) for p in X]
            if tipo == 'gato':                                                               # ojos cerrados y sonrisa, como la matera real, en trazo suave
                sup = lambda y, z: .42 + .23 * math.sqrt(max(0, 1 - (y / .26) ** 2 - ((z - .37) / .205) ** 2))
                for s in (-1, 1): linea([(sup(s * (.115 + .055 * q), .385 - .022 * (1 - q * q)) + .002, s * (.115 + .055 * q), .385 - .022 * (1 - q * q)) for q in np.linspace(-1, 1, 15)], .0085, gr); linea([(sup(s * .032 * (1 + q), .300 - .018 * math.sin(math.pi * (1 + q) / 2)) + .002, s * .032 * (1 + q), .300 - .018 * math.sin(math.pi * (1 + q) / 2)) for q in np.linspace(-1, 1, 11)], .0062, gr)
                J.mas(E * [.012, .020, .013], FE, L_('#e79a93'), M((sup(0, .325) + .004, 0, .325)))
            elif tipo == 'elefante': [linea([(-.42 - .30 * math.sqrt(max(0, 1 - (.20 / .29) ** 2 - ((z - .46) / .30) ** 2)) + .06 * q, s * (.205 + .02 * q), z) for q in np.linspace(-1, 1, 9) for z in [.52 - .015 * (1 - q * q)]], .011, L_('#5f6f86')) for s in (-1, 1)]
            elif tipo == 'erizo': [J.mas(E * .026, FE, ne, M((-.43, s * .125, .37))) for s in (-1, 1)]; J.mas(E * [.036, .040, .034], FE, ne, M((-.705, 0, .255)))
            elif tipo == 'perrito': [(J.mas(E * [.043, .026, .047], FE, ne, M((s * .115, -.322, .795))), J.mas(E * .012, FE, (1, 1, 1), M((s * .115 - .012, -.350, .812)))) for s in (-1, 1)]; J.mas(E * [.056, .036, .042], FE, ne, M((0, -.438, .705)))
            elif tipo == 'ballena': [J.mas(E * .024, FE, ne, M((-.40, s * .245, .42))) for s in (-1, 1)]
            elif tipo == 'dragon': [(J.mas(E * [.028, .018, .024], FE, L_('#ffcf33'), M((-.775, s * .122, .470))), J.mas(E * [.010, .010, .018], FE, ne, M((-.785, s * .136, .470)))) for s in (-1, 1)]
            elif tipo == 'bulldog':
                for s in (-1, 1): J.mas(E * [.046, .022, .038], FE, L_('#4a4240'), M((s * .190, -.348, .438))); J.mas(E * .010, FE, (1, 1, 1), M((s * .190 - .014, -.370, .452))); J.mas(E * [.014, .010, .011], FE, gr, M((s * .030, -.452, .385)))
            else:
                [J.mas(E * [.026, .016, .026], FE, gr, M((s * .165, -.378, .475))) for s in (-1, 1)]; J.mas(E * [.055, .025, .035], FE, gr, M((0, -.500, .335)))
            return J.cerrar('cara', W.BR)
        obj('cara', _una((id(W), 'c' + tipo), cara), padre=g)
    def tierra(): V, F = torno([(0, .012), (.5, .010), (.9, 0), (1.0, -.02)], 26); V[:, 2] += .012 * ruido(V[:, 0] * 9, V[:, 1] * 9, 7); return malla('tierra', V, F, W.TI, np.tile(L_('#5b3d28'), (len(V), 1)))
    obj('tierra', _una((id(W), 'ti'), tierra), (hx, hy, hz), esc=(hr, hr, 1), padre=g); W.plantas = getattr(W, 'plantas', {})
    if pl: W.plantas[g.name] = planta(W, pl, g, (hx, hy, hz), ep * hr / .24)
    g['h'] = (hx, hy, hz, hr); return g

# ------------------------------------------------------------------ cabaña con luces, vegetación y logo
def cabana(W, loc=(0, 0, 0), esc=1, padre=None, luz=.6):
    MV = mat('verde', attr='Col', rough=.6, transl=.2, var=.08, bump=(6, .1)); MO = mat('petalos', attr='obj', rough=.55, bump=(20, .05), transl=.25); MW = LI.madera('madera', 0, 1.6, fuerza=.62); g = W.casa = vacio('casa', loc, padre, esc=esc); antes = set(bpy.data.objects); Q.cabana(W, MW, W.C, MV, MO)
    for o in [o for o in bpy.data.objects if o not in antes and o.parent is None]: o.parent = g
    W.esc_casa = esc; W.MV, W.MO = MV, MO; luces(W, luz); return g
def luces(W, k, bom=None):                                                                    # k = lámparas; bom(i) = bombillos de la guirnalda
    e2 = W.esc_casa ** 2; W.lamp.inputs[1].default_value = 1 + 3.2 * k; W.hongo.inputs[1].default_value = .5 + 1.6 * k; W.pinta.inputs[1].default_value = .7 + 1.8 * k
    for l, e in W.luz_int: l.energy = e * (.22 + .62 * k) * e2
    f = bom or (lambda i: k); W.tarima.energy = 60 * e2 * sum(f(i) for i in range(21)) / 21; W.tarima.size = 5.2 * W.esc_casa; W.tarima.size_y = .5 * W.esc_casa
    for e, l, i in W.bomb:
        v = f(i); e.inputs[1].default_value = .7 + 9 * v
        if l: l.energy = 9 * v * e2
def bosque(W, sitios, padre=None, semilla=2):                                                 # sitios: (x, y, escala, tipo) tipo 0-2 pino, 3-5 árbol, 6-7 mata
    MH = W.MH = getattr(W, 'MH', None) or LI.mat_hoja(); ms = _una((id(W), 'bos'), lambda: LI.pinos_ms(MH)[0]); 
    if not hasattr(W, 'bms'): W.bms = LI.pinos_ms(MH) + LI.arboles_ms(MH) + LI.matas_ms(MH)
    return [(obj('arb', W.bms[k], (x, y, 0), (0, 0, i * 1.7), s, padre=padre), s, i) for i, (x, y, s, k) in enumerate(sitios)]
def nubes(W, L):                                                                              # L: (x, y, z), escala
    MA = LI.mat_nube(.12, tr=.30); nm = LI.nubes_ms(MA); return [(obj('nube', nm[i % 5], l, (0, 0, .4 * i), e), Vector(l)) for i, (l, e) in enumerate(L)]
class Confeti:                                                                                # papelitos y pétalos que salen disparados y caen girando
    def __init__(s, W, n, o, cols, fuerza=6, g=6, tam=.09, semilla=4, abre=.55, arriba=1.0):
        r = np.random.default_rng(semilla); s.o = []; s.g = g; m = mat('papelito', attr='obj', rough=.6, bump=(5, 0), transl=.2); P, F = petalo(1, .42, .1, .3, 4, 3); a = malla('pap', P - [.5, 0, 0], F, m, np.ones((len(P), 3))); C = caja((1, .55, .04), .01); b = malla('pap2', C[0], C[1], m, np.ones((len(C[0]), 3)))
        for i in range(n): th = r.uniform(0, TAU); q = r.uniform(0, abre); v = np.array((q * math.cos(th), q * math.sin(th), arriba)) * fuerza * r.uniform(.45, 1.1); s.o.append((obj('pap', a if i % 2 else b, o, color=lin(cols[i % len(cols)])), np.array(o, float), v, r.uniform(-7, 7, 3), r.uniform(0, 6, 3), tam * r.uniform(.7, 1.3)))
    def pon(s, t, piso=None):                                                                 # t desde el disparo; con freno del aire
        for o, p, v, w, f, e in s.o:
            if t <= 0: o.scale = (0, 0, 0); continue
            k = 1.7; x = p + v * (1 - math.exp(-k * t)) / k; x[2] -= s.g * (t - (1 - math.exp(-k * t)) / k) / k; q = f + w * t
            if piso is not None and x[2] < piso + .02: x[2] = piso + .02; q = np.array((0, 0, q[2]))
            o.location = x; o.rotation_euler = q; o.scale = (e,) * 3
def pasto_disco(W, R, loc=(0, 0, 0), padre=None, n=9000, largo=.16, libre=None, semilla=9, c0='#4d8f3a', c1='#b4d868'):
    r = np.random.default_rng(semilla); a = r.uniform(0, TAU, n); q = R * np.sqrt(r.uniform(0, 1, n)); x, y = q * np.cos(a), q * np.sin(a)
    if libre: k = libre(x, y); x, y = x[k], y[k]
    P = np.stack([x, y, 0 * x], -1) + np.array(loc); LI.pasto(P, np.tile((0, 0, 1.), (len(x), 1)), padre, largo, .013, c0, c1, r=r); return P
