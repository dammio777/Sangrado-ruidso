# «Maquillaje» de las escenas 3D de Casa Amiga: madera con veta, nubes de coliflor, pinos de agujas, árboles de hojas, pasto tupido (cabello de Blender),
# florecitas, cielo que también ilumina y vapor. Se usa junto con maqueta.py (Q) y gordo6.py.
import bpy, math, numpy as np
from mathutils import Vector, Euler, Matrix
import maqueta as Q
from maqueta import Junta, malla, obj, mat, lin, esf, torno, caja, petalo, M, rad, TAU, ruido, sm, emisor
from gordo5 import mallar, smin
L_ = lambda h: np.array(lin(h)); un = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def nodos(m): m.use_nodes = True; return m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']

# ------------------------------------------------------------------ madera con veta, nudos y poro
def madera(nombre='madera', eje=0, esc=1.0, rough=(.34, .58), fuerza=.55, coat=.0, color=None):
    m = bpy.data.materials.new(nombre); N, L, b = nodos(m); tc = N.new('ShaderNodeTexCoord'); at = N.new('ShaderNodeAttribute'); at.attribute_name = 'Col'; sp = N.new('ShaderNodeSeparateColor'); L.new(at.outputs['Color'], sp.inputs[0]); de = N.new('ShaderNodeVectorMath'); de.operation = 'SCALE'; de.inputs[0].default_value = (91.7, 57.3, 33.1); L.new(sp.outputs[0], de.inputs['Scale']); ad = N.new('ShaderNodeVectorMath'); L.new(tc.outputs['Object'], ad.inputs[0]); L.new(de.outputs[0], ad.inputs[1])    # cada tabla con su propia veta
    s = [1.0, 1.0, 1.0]; s[eje] = .10; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = [q * esc for q in s]; L.new(ad.outputs[0], mp.inputs[0])
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 2.2; n1.inputs['Detail'].default_value = 2; n1.inputs['Distortion'].default_value = .6; L.new(mp.outputs[0], n1.inputs['Vector']); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 34; L.new(n1.outputs[0], mu.inputs[0]); sn = N.new('ShaderNodeMath'); sn.operation = 'SINE'; L.new(mu.outputs[0], sn.inputs[0])
    s2 = [1.0, 1.0, 1.0]; s2[eje] = .03; mp2 = N.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = [q * esc * 26 for q in s2]; L.new(ad.outputs[0], mp2.inputs[0]); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1; n2.inputs['Detail'].default_value = 2; L.new(mp2.outputs[0], n2.inputs['Vector'])
    a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .16; a.inputs[2].default_value = .16; L.new(sn.outputs[0], a.inputs[0]); c = N.new('ShaderNodeMath'); c.operation = 'MULTIPLY_ADD'; c.inputs[1].default_value = .9; L.new(n2.outputs[0], c.inputs[0]); L.new(a.outputs[0], c.inputs[2])
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .25; mr.inputs[2].default_value = .95; mr.inputs[3].default_value = 1 - fuerza; mr.inputs[4].default_value = 1 + fuerza * .45; L.new(c.outputs[0], mr.inputs[0]); mx = N.new('ShaderNodeVectorMath'); mx.operation = 'SCALE'; (L.new(at.outputs['Color'], mx.inputs[0]) if color is None else setattr(mx.inputs[0], 'default_value', color)); L.new(mr.outputs[0], mx.inputs['Scale']); L.new(mx.outputs[0], b.inputs['Base Color'])
    r2 = N.new('ShaderNodeMapRange'); r2.inputs[1].default_value = .3; r2.inputs[2].default_value = .9; r2.inputs[3].default_value = rough[1]; r2.inputs[4].default_value = rough[0]; L.new(c.outputs[0], r2.inputs[0]); L.new(r2.outputs[0], b.inputs['Roughness']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .02 / esc; L.new(c.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .15; return m

# ------------------------------------------------------------------ nubes de coliflor
def mat_nube(fuerza=.16, sombra='#b9d3ea', base=.95, tr=.42):
    m = bpy.data.materials.new('nube_l'); N, L, b = nodos(m); b.inputs['Base Color'].default_value = (base, base, base + .01, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; t = N.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value = (.97, .93, .90, 1); a = N.new('ShaderNodeMixShader'); a.inputs[0].default_value = tr; L.new(b.outputs[0], a.inputs[1]); L.new(t.outputs[0], a.inputs[2]); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(sombra), 1); e.inputs[1].default_value = fuerza; s = N.new('ShaderNodeAddShader'); L.new(a.outputs[0], s.inputs[0]); L.new(e.outputs[0], s.inputs[1]); L.new(s.outputs[0], N['Material Output'].inputs['Surface']); return m
def nubes_ms(MA, cuantas=5, h=.040):
    ms = []
    for v in range(cuantas):
        r = np.random.default_rng(60 + v); la = [1.25, 1.0, 1.35, .85, 1.1][v % 5]; B = [((x, r.uniform(-.16, .16), .10 + .34 * (1 - (x / la) ** 2) * r.uniform(.6, 1.15)), (.20 + .24 * (1 - (x / la) ** 2)) * r.uniform(.85, 1.15)) for x in np.linspace(-la * .92, la * .92, 7)]; S = list(B)
        for c, q in B:                                                                       # borbotones sobre los borbotones
            for _ in range(15): d = un(r.normal(size=3) * (1, 1, 1) + (0, 0, .5)); e = q * r.uniform(.30, .52); S.append((tuple(np.array(c) + d * q * .86), e))
        for c, q in S[len(B):][::2]:
            for _ in range(2): d = un(r.normal(size=3) + (0, 0, .3)); S.append((tuple(np.array(c) + d * q * .85), q * r.uniform(.36, .55)))
        C = np.array([c for c, _ in S]); R = np.array([q for _, q in S])
        def f(P):
            d = np.full(len(P), 9.)
            for c, q in zip(C, R): d = smin(d, np.sqrt(((P - c) ** 2).sum(1)) - q, .028)
            return -smin(-d, P[:, 2] + .13 + .02 * np.sin(P[:, 0] * 9), .07)
        V, F = mallar(f, (-la - .55, -.85, -.3), (la + .55, .85, 1.15), h); ms.append(malla('nube%d' % v, V, F, MA))
    return ms

# ------------------------------------------------------------------ pinos de agujas y árboles de hoja
def mat_hoja(nombre='hoja_l', tr=.28): return mat(nombre, attr='Col', rough=.62, bump=(18, .04), transl=tr)
def pinos_ms(MH, cuantos=3, claro='#6fae5a', oscuro='#1f5a3a'):
    ms = []; A, B = L_(oscuro), L_(claro)
    for v in range(cuantos):
        J = Junta(); r = np.random.default_rng(80 + v); V, F = torno([(0, 0), (.075, 0), (.05, .5), (.02, 1.9), (0, 1.9)], 10); J.mas(V, F, lin('#6b4a30')); H = 11; k = 0
        for i in range(H):
            u = i / (H - 1); z = .34 + 1.80 * u ** .94; R = (.66 * (1 - u) ** .85 + .07) * r.uniform(.94, 1.07); n = int(30 - 17 * u)
            for j in range(n):
                a = j / n * TAU + i * .9 + r.uniform(-.08, .08); l = R * r.uniform(.84, 1.12); V, F = petalo(l, .062 + .03 * (1 - u), -.18 - .12 * (1 - u), -.55, 4, 3); q = np.clip(np.hypot(V[:, 0], V[:, 1]) / (R + 1e-6), 0, 1.1)[:, None] ** 1.5; c = (A * (1 - q) + B * q) * r.uniform(.80, 1.18); J.mas(V, F, c, M((0, 0, z + .20 * (1 - u) + .08), (r.uniform(-.2, .2), 0, a)))
        V, F = petalo(.22, .03, 0, 0, 3, 3); [J.mas(V, F, B, M((0, 0, 2.12), (0, -1.35, a))) for a in (0, 2.1, 4.2)]; ms.append(J.cerrar('pino%d' % v, MH, liso=True))
    return ms
def arboles_ms(MH, pal=(('#3f7d3a', '#8fc75a'), ('#5a8a34', '#c3d86a'), ('#2f6f45', '#74b56a')), hojas=620):
    ms = []
    for v, (o, c) in enumerate(pal):
        J = Junta(); r = np.random.default_rng(90 + v); V, F = torno([(0, 0), (.085, 0), (.055, .35), (.05, .8), (0, .8)], 10); J.mas(V, F, lin('#7a5234')); BO = [(np.array((r.uniform(-.22, .22), r.uniform(-.22, .22), 1.0 + r.uniform(-.12, .30))), r.uniform(.30, .44)) for _ in range(5)]; Vh, Fh = petalo(.15, .062, .15, .4, 3, 3); E, FE = esf(14, 10)
        for b, q in BO: J.mas(E * q * .88, FE, L_(o) * .55, M(b))
        for i in range(hojas): b, q = BO[i % 5]; d = un(r.normal(size=3) + (0, 0, .15)); k = np.clip(.5 + .5 * d[2] + r.normal(0, .18), 0, 1); J.mas(Vh, Fh, (L_(o) * (1 - k) + L_(c) * k), np.array(Matrix.Translation(Vector(b + d * q * r.uniform(.82, 1.02))) @ Vector(un(d * .6 + r.normal(size=3) * .55 + (0, 0, -.25))).to_track_quat('X', 'Z').to_matrix().to_4x4()))
        ms.append(J.cerrar('arbol%d' % v, MH, liso=True))
    return ms
def matas_ms(MH, c0='#5fa548', c1='#3f8f4c'):                                                                            # helecho, matica redonda
    r = np.random.default_rng(95); out = []
    for v, (c, n, l, w, al, cu) in enumerate(((c0, 16, .62, .085, 1.25, -1.5), (c1, 60, .30, .075, .9, -.4))):
        J = Junta()
        for k in range(n): V, F = petalo(l * r.uniform(.7, 1.15), w, al - k * .02 * (v == 0) - (k / n) * .9 * (v == 1), cu, 6, 3); q = np.clip(V[:, 0] / l, 0, 1)[:, None]; J.mas(V, F, L_(c) * (.55 + .75 * q) * r.uniform(.85, 1.2), M((0, 0, 0), (0, 0, k * 2.4)))
        out.append(J.cerrar('mata%d' % v, MH))
    return out

# ------------------------------------------------------------------ pasto y florecitas
def mat_pasto():
    m = bpy.data.materials.get('pasto_l')
    if m: return m
    m = bpy.data.materials.new('pasto_l'); N, L, b = nodos(m); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; L.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6; b.inputs['Specular IOR Level'].default_value = .25; return m
def pasto(P, NO, padre=None, largo=.16, grueso=.011, c0='#3c7a34', c1='#a9cf5c', r=None, viento=(.35, 0, 0), tono=None, nombre='pasto', color=None):
    """Pelitos de pasto en los puntos P (n,3) con normales NO. tono: 0..1 por punto (mezcla de colores)."""
    r = r or np.random.default_rng(7); n = len(P); k = 3; l = largo * r.uniform(.55, 1.25, n); T = un(r.normal(size=(n, 3)) * .55 + np.array(viento)); T = T - NO * (T * NO).sum(1, keepdims=True); X = np.zeros((n, k, 3))
    for j, t in enumerate((0, .5, 1)): X[:, j] = P + NO * (l * (t - .18 * t * t))[:, None] + T * (l * .75 * t * t)[:, None] - NO * .01
    h = bpy.data.hair_curves.new(nombre); h.add_curves([k] * n); h.position_data.foreach_set('vector', X.astype(np.float32).ravel()); a = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', (np.tile([1, .78, .12], n) * np.repeat(grueso * r.uniform(.7, 1.3, n), k)).astype(np.float32))
    q = np.clip((tono if tono is not None else .5 + .5 * ruido(P[:, 0], P[:, 1], 3)) + r.normal(0, .15, n), 0, 1)[:, None]; C = L_(c0) * (1 - q) + L_(c1) * q if color is None else color * r.uniform(.78, 1.28, (n, 1)); c4 = np.ones((n * k, 4), np.float32); c4[:, :3] = np.clip(np.repeat(C, k, 0) * np.tile([.62, 1.0, 1.28], n)[:, None], 0, .95); a = h.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', c4.ravel()); h.set_types(type='CATMULL_ROM'); h.materials.append(mat_pasto()); o = bpy.data.objects.new(nombre, h); bpy.context.scene.collection.objects.link(o)
    if padre: o.parent = padre
    return o
def florecitas(P, NO, padre=None, tam=.07, alto=.12, cols=('#ffffff', '#ffd23f', '#ff8fb3', '#b79bf0', '#ff6f5e'), r=None, nombre='florecitas'):
    r = r or np.random.default_rng(8); J = Junta(); V0, F0 = petalo(1, .42, .22, .2, 3, 3); E, FE = esf(8, 5); mt = bpy.data.materials.get('floreci') or mat('floreci', attr='Col', rough=.6, bump=(20, .02), transl=.25)
    for p, n in zip(P, NO):
        s = tam * r.uniform(.7, 1.3); c = L_(cols[int(r.integers(0, len(cols)))]); d = Vector(un(n + r.normal(0, .25, 3))); T = Matrix.Translation(Vector(p + n * alto * r.uniform(.6, 1.2))) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale(s, 4)
        for k in range(5): J.mas(V0, F0, c * r.uniform(.88, 1.08), np.array(T @ Matrix.Rotation(k * TAU / 5, 4, 'Z')))
        J.mas(E * .28, FE, L_('#ffc22e') if c[2] > .1 else L_('#7a4218'), np.array(T @ Matrix.Translation((0, 0, .10))))
    return obj(nombre, J.cerrar(nombre, mt), padre=padre)
def en_malla(o_me, n, r, libre=None):                                                        # puntos al azar sobre una malla con su normal
    me = o_me; V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3).astype(float); me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; no = np.cross(b - a, c - a); w = np.linalg.norm(no, axis=1); no = no / (w[:, None] + 1e-12); w = w * (libre((a + b + c) / 3) if libre else 1); f = r.choice(len(T), n, p=w / w.sum()); u, v = np.sqrt(r.random((n, 1))), r.random((n, 1)); return a[f] * (1 - u) + b[f] * u * (1 - v) + c[f] * u * v, no[f] * np.where(no[f][:, 2:] < 0, -1, 1)

# ------------------------------------------------------------------ cielo: el mismo degradado se ve, se refleja e ilumina
def cielo(W, suelo='#d9c9a8', fuerza=.95):
    """Después de Q.cielo(W): los reflejos y la luz ambiente usan el degradado del cielo (no un color plano)."""
    nt = W.sc.world.node_tree; N, L = nt.nodes, nt.links; W.amb.inputs[1].default_value = fuerza
    for n in N:
        if n.type == 'LIGHT_PATH': lp = n
    mx = [l.to_node for l in lp.outputs['Is Camera Ray'].links][0]; a = N.new('ShaderNodeMath'); a.operation = 'MAXIMUM'; L.new(lp.outputs['Is Camera Ray'], a.inputs[0]); L.new(lp.outputs['Is Glossy Ray'], a.inputs[1]); L.new(a.outputs[0], mx.inputs[0])
def rampa(W, cols, pos=(0, .22, .45, .72, 1)):
    for e, p, c in zip(W.rampa.elements, pos, cols): e.position = p; e.color = (*(c if not isinstance(c, str) else lin(c)), 1)

# ------------------------------------------------------------------ vapor: cintas de humo suave que suben ondulando
def mat_vapor(c=(1, .97, .92), f=.85):
    m = bpy.data.materials.new('vapor'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = f; t = N.new('ShaderNodeBsdfTransparent'); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; s = N.new('ShaderNodeSeparateColor'); L.new(a.outputs['Color'], s.inputs[0]); mx = N.new('ShaderNodeMixShader'); L.new(s.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs['Surface']); return m
class Vapor:
    def __init__(s, puntos, alto=7, ancho=1.1, fuerza=.34, semilla=3):
        s.r = np.random.default_rng(semilla); s.m = mat_vapor(); s.nu, s.nv = 11, 46; s.c = []; F = np.array([(i * s.nu + j, i * s.nu + j + 1, (i + 1) * s.nu + j + 1, (i + 1) * s.nu + j) for i in range(s.nv - 1) for j in range(s.nu - 1)])
        for p in puntos: me = malla('vapor', np.zeros((s.nu * s.nv, 3)), F, s.m, np.zeros((s.nu * s.nv, 3))); o = obj('vapor', me, p); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; s.c.append((o, me, s.r.uniform(0, 9, 4), alto * s.r.uniform(.8, 1.2), ancho * s.r.uniform(.7, 1.3)))
        s.f = fuerza
    def pon(s, t, cam, k=1.0):
        v = np.repeat(np.linspace(0, 1, s.nv), s.nu); u = np.tile(np.linspace(-1, 1, s.nu), s.nv)
        for o, me, q, al, an in s.c:
            w = an * (.35 + 1.1 * v) * (1 + .35 * np.sin(5 * v - 1.6 * t + q[0])); x = u * w + (.15 + .9 * v) * .75 * np.sin(4.2 * v - 1.25 * t + q[1]) + .28 * v * np.sin(9.5 * v - 2.1 * t + q[2]); y = .3 * v * np.sin(5 * v - t + q[3]); d = np.clip(1 - u * u, 0, 1) ** 1.6 * (np.clip(v / .10, 0, 1) * np.clip((1 - v) / .62, 0, 1) ** 1.3) * (.55 + .45 * np.sin(7 * v - 2.0 * t + q[2] + 1.6 * u)) * (.75 + .25 * np.sin(17 * v - 2.6 * t + q[0] - 2.4 * u)); C = np.ones((len(u), 4), np.float32); C[:, :3] = np.clip(d * s.f * k, 0, 1)[:, None]; me.vertices.foreach_set('co', np.stack([x, y, v * al], -1).astype(np.float32).ravel()); me.color_attributes['Col'].data.foreach_set('color', C.ravel()); me.update(); o.rotation_euler[2] = math.atan2(cam[1] - o.location[1], cam[0] - o.location[0]) + math.pi / 2; o.hide_render = k < .01

def mejora_cabana(W, objs):                                                                  # cambia la madera lisa de la cabaña por la de veta y baja el naranja
    mv = madera('madera_c', 0, 1.6, fuerza=.62)
    for o in objs:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in ('madera',): o.data.materials[0] = mv
def curvas(sc, sub=2): sc.cycles_curves.shape = 'RIBBONS'; sc.cycles_curves.subdivisions = sub; sc.cycles.transparent_max_bounces = 12
