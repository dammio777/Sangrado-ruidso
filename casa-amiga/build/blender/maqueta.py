# Casa Amiga · «Santa Elena en miniatura»: maqueta 3D hecha a mano (fieltro, plastilina y madera), de la mañana a la noche.
# Todo se arma con mallas directas de numpy (arma en segundos) y se renderiza con Cycles.
# Uso: python3.11 maqueta.py <carpeta> <ancho> <alto> <muestras> <segundos separados por coma | ini:fin:fps>
import bpy, math, os, sys, time, numpy as np
from mathutils import Vector, Matrix, Euler
AQUI = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(AQUI, '..', 'assets'); sys.path.insert(0, AQUI)
RG = np.random.default_rng(11); rad = math.radians; TAU = 2 * math.pi
FUENTE = os.environ.get('FUENTE', '/tmp/claude-0/s/793906176791/scratchpad/maq/Inter-800.ttf')
sm = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, x)))
lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5))          # color hexadecimal a lineal
def rebote(x):                                                                              # sale de golpe, se pasa un poquito y asienta
    x = min(1.0, max(0.0, x)); return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2 if x > 0 else 0.0

# ------------------------------------------------------------------ mallas
def malla(nombre, V, F, mat, col=None, liso=True):
    me = bpy.data.meshes.new(nombre); V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); k = F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k)); me.polygons.foreach_set('loop_total', np.full(len(F), k))
    me.polygons.foreach_set('use_smooth', np.full(len(F), liso)); me.update(calc_edges=True)
    if col is not None:
        c = np.ones((len(V), 4), np.float32); c[:, :3] = col; a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', c.ravel())
    if mat: me.materials.append(mat)
    return me
def obj(nombre, me, loc=(0, 0, 0), rot=(0, 0, 0), esc=1, color=None, padre=None):
    o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.scale = (esc,) * 3 if np.isscalar(esc) else esc
    if color: o.color = (*color, 1)
    if padre: o.parent = padre
    return o
class Junta:                                                                                # acumula piezas en una sola malla
    def __init__(s): s.V, s.F, s.C, s.n = [], [], [], 0
    def mas(s, V, F, col=(1, 1, 1), M=None):
        V = np.asarray(V, float); V = V if M is None else V @ np.asarray(M)[:3, :3].T + np.asarray(M)[:3, 3]
        s.V.append(V); s.F.append(np.asarray(F) + s.n); s.C.append(np.broadcast_to(np.asarray(col, float), (len(V), 3))); s.n += len(V)
    def cerrar(s, nombre, mat, liso=True): return malla(nombre, np.vstack(s.V), np.vstack(s.F), mat, np.vstack(s.C), liso)
def esf(seg=12, an=8):
    a = np.linspace(0, TAU, seg, endpoint=False); b = np.linspace(0, math.pi, an + 1); V = np.array([(math.sin(q) * math.cos(p), math.sin(q) * math.sin(p), math.cos(q)) for q in b for p in a])
    return V, np.array([(i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg) for i in range(an) for j in range(seg)])
def torno(perfil, seg=28):                                                                  # perfil [(r, z)] girado
    a = np.linspace(0, TAU, seg, endpoint=False); V = np.array([(r * math.cos(p), r * math.sin(p), z) for r, z in perfil for p in a]); n = len(perfil)
    return V, np.array([(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)])
def caja(d, b=.02):                                                                         # caja con canto redondeado suave
    x, y, z = [q / 2 for q in d]; b = min(b, x * .9, y * .9, z * .9); V = []; F = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): V += [(sx * x, sy * (y - b), sz * (z - b)), (sx * (x - b), sy * y, sz * (z - b)), (sx * (x - b), sy * (y - b), sz * z)]
    q = lambda i, j, k, e: ((i * 4 + j * 2 + k) * 3 + e)
    for s in (0, 1):
        F += [[q(s, 0, 0, 0), q(s, 1, 0, 0), q(s, 1, 1, 0), q(s, 0, 1, 0)], [q(0, s, 0, 1), q(1, s, 0, 1), q(1, s, 1, 1), q(0, s, 1, 1)], [q(0, 0, s, 2), q(1, 0, s, 2), q(1, 1, s, 2), q(0, 1, s, 2)]]
    for i in (0, 1):
        for j in (0, 1):
            F += [[q(i, j, 0, 0), q(i, j, 1, 0), q(i, j, 1, 1), q(i, j, 0, 1)], [q(i, 0, j, 0), q(i, 1, j, 0), q(i, 1, j, 2), q(i, 0, j, 2)], [q(0, i, j, 1), q(1, i, j, 1), q(1, i, j, 2), q(0, i, j, 2)]]
            for k in (0, 1): F.append([q(i, j, k, 0), q(i, j, k, 1), q(i, j, k, 2), q(i, j, k, 2)])
    V = np.array(V); F = np.array(F); c = V[F].mean(1); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); m = (n * c).sum(1) < 0; F[m] = F[m][:, ::-1]
    return V, F
def petalo(l=1., w=.4, alza=.25, curva=.3, nu=6, nv=5):                                     # hojita curva que nace en el origen y va hacia +x
    V = []
    for i in range(nu + 1):
        u = i / nu; an = w * math.sin(math.pi * min(1, u * .92 + .06)) ** .7
        for j in range(nv): v = j / (nv - 1) * 2 - 1; V.append((l * u * math.cos(curva * u), an * v, l * (alza * u + curva * u * u * .5) + .22 * an * v * v))
    return np.array(V), np.array([(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu) for j in range(nv - 1)])
def M(loc=(0, 0, 0), rot=(0, 0, 0), esc=1): return np.array(Matrix.LocRotScale(Vector(loc), Euler(rot), Vector((esc,) * 3 if np.isscalar(esc) else esc)))
def ruido(x, y, s=0):
    r = np.random.default_rng(100 + s); v = 0
    for o in range(5):
        f = 2 ** o * .5
        for k in range(3): a = r.uniform(0, TAU); v = v + np.sin((x * math.cos(a) + y * math.sin(a)) * f * r.uniform(.8, 1.3) + r.uniform(0, TAU)) / (3 * 1.9 ** o)
    return v

# ------------------------------------------------------------------ materiales
HAZE = []                                                                                   # (nodo color, nodo rampa) que cambian con la hora
def mat(nombre, color=None, rough=.62, attr=None, bump=(14, .08), emis=0, bruma=False, sss=0, transl=0, var=0, estira=None):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = .3; src = None
    if attr == 'Col': q = N.new('ShaderNodeAttribute'); q.attribute_name = 'Col'; src = q.outputs['Color']
    elif attr == 'obj': q = N.new('ShaderNodeObjectInfo'); q2 = N.new('ShaderNodeAttribute'); q2.attribute_name = 'Col'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L.new(q.outputs['Color'], mx.inputs[6]); L.new(q2.outputs['Color'], mx.inputs[7]); src = mx.outputs[2]
    else: b.inputs['Base Color'].default_value = (*color, 1)
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = estira or (1, 1, 1); L.new(tc.outputs['Object'], mp.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = bump[0]; nz.inputs['Detail'].default_value = 3; L.new(mp.outputs[0], nz.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump[1] * 3; bp.inputs['Distance'].default_value = .03; L.new(nz.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    if var:
        hs = N.new('ShaderNodeHueSaturation'); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = 1 - var; mr.inputs[4].default_value = 1 + var; L.new(nz.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], hs.inputs['Value'])
        if src is not None: L.new(src, hs.inputs['Color'])
        else: hs.inputs['Color'].default_value = (*color, 1)
        src = hs.outputs[0]
    if src is not None: L.new(src, b.inputs['Base Color'])
    if emis: b.inputs['Emission Color'].default_value = (*color, 1); b.inputs['Emission Strength'].default_value = emis
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.12, .06, .04); b.inputs['Subsurface Scale'].default_value = .5
    sal = b.outputs[0]
    if transl:
        t = N.new('ShaderNodeBsdfTranslucent'); a = N.new('ShaderNodeMixShader'); a.inputs[0].default_value = transl; L.new(sal, a.inputs[1]); L.new(t.outputs[0], a.inputs[2]); sal = a.outputs[0]
        if src is not None: L.new(src, t.inputs[0])
        else: t.inputs[0].default_value = (*color, 1)
    if bruma:
        cd = N.new('ShaderNodeCameraData'); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 20; mr.inputs[2].default_value = 80; L.new(cd.outputs['View Distance'], mr.inputs[0]); e = N.new('ShaderNodeEmission'); a = N.new('ShaderNodeMixShader')
        L.new(mr.outputs[0], a.inputs[0]); L.new(sal, a.inputs[1]); L.new(e.outputs[0], a.inputs[2]); sal = a.outputs[0]; HAZE.append((e, mr))
    L.new(sal, N['Material Output'].inputs['Surface']); return m
def emisor(nombre, c, f):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; N = m.node_tree.nodes; N.remove(N['Principled BSDF']); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = f
    m.node_tree.links.new(e.outputs[0], N['Material Output'].inputs['Surface']); return m, e

# ------------------------------------------------------------------ terreno
def alto(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); z = .10 * ruido(x * .7, y * .7, 1); d = np.clip((np.hypot(x * .75, (y - 1.2) * .9) - 2.6) / 2.2, 0, 1); z = z * d
    z = z - .085 * np.clip(-y - 3.2, 0, None) ** 1.25 - .30 * np.clip(y - 5.2, 0, None) ** 1.35 - .03 * np.clip(np.abs(x) - 5, 0, None) ** 1.5; return z

class Mundo: pass
def construir():
    bpy.ops.wm.read_factory_settings(use_empty=True); W = Mundo(); sc = bpy.context.scene; W.sc = sc; W.anim = []
    G1, G2, G3 = lin('#3f7d3a'), lin('#7fae4a'), lin('#a8c55c')
    MP = mat('pasto', attr='Col', rough=.9, bump=(9, .1), transl=.15); MC = mat('col', attr='Col', rough=.6, var=.06); MO = mat('petalos', attr='obj', rough=.55, bump=(20, .05), transl=.22)
    MW = mat('madera', attr='Col', rough=.58, bump=(5, .16), var=.28, estira=(.5, 3, 7)); MF = mat('fieltro', attr='Col', rough=.95, bump=(30, .1)); MV = mat('verde', attr='Col', rough=.7, transl=.18, var=.08, bump=(6, .1))
    MM = mat('monte', attr='Col', rough=.95, bump=(1.2, .25), bruma=True, var=.10); MPI = mat('pino', attr='Col', rough=.9, bump=(8, .2), bruma=True, var=.10); W.nube_mat = MA = mat('algodon', (.93, .93, .95), rough=1, bump=(3.2, .30), transl=.35, bruma=True)
    # suelo
    xs = np.linspace(-15, 15, 151); ys = np.linspace(-15, 13, 141); X, Y = np.meshgrid(xs, ys); Z = alto(X, Y); V = np.stack([X, Y, Z], -1).reshape(-1, 3); nx = len(xs)
    F = np.array([(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(ys) - 1) for i in range(nx - 1)]); k = np.clip(.5 + .5 * ruido(V[:, 0], V[:, 1], 3), 0, 1)[:, None]; obj('suelo', malla('suelo', V, F, MP, np.array(G1) * .8 * (1 - k) + np.array(G2) * .8 * k))
    # pasto: 70 mil hojitas en una sola malla
    n = 70000; x = RG.uniform(-9, 9, n); y = RG.uniform(-12.5, 6.5, n); cam = np.abs(x - camino(y)) > .62; cab = ~((np.abs(x) < 3.12) & (y > -2.06) & (y < 3.4)); x, y = x[cam & cab], y[cam & cab]; n = len(x); z = alto(x, y); a = RG.uniform(0, TAU, n); h = RG.uniform(.07, .17, n); w = .012; ix, iy = RG.normal(0, .045, n), RG.normal(0, .045, n)
    P0 = np.stack([x - np.cos(a) * w, y - np.sin(a) * w, z - .01], -1); P1 = np.stack([x + np.cos(a) * w, y + np.sin(a) * w, z - .01], -1); P2 = np.stack([x + ix, y + iy, z + h], -1); V = np.stack([P0, P1, P2], 1).reshape(-1, 3); k = np.clip(.5 + .5 * ruido(x, y, 3) + RG.normal(0, .18, n), 0, 1)[:, None]; c = np.array(G1) * (1 - k) + np.array(G3) * k; c = np.stack([c * .55, c * .55, c * 1.1], 1).reshape(-1, 3)
    obj('hojitas', malla('hojitas', V, np.arange(n * 3).reshape(-1, 3), MP, c))
    # camino de placas
    J = Junta()
    for i in range(12):
        y = -2.75 - i * .72; V, F = caja((1.0 + RG.uniform(-.06, .06), .54, .12), .05); g = RG.uniform(.85, 1.1); J.mas(V, F, np.array(lin('#cfc4b0')) * g, M((camino(y), y, float(alto(camino(y), y)) + .03), (RG.uniform(-.02, .02) - .06, 0, RG.uniform(-.07, .07))))
    obj('camino', J.cerrar('camino', MC))
    cabana(W, MW, MC, MV, MO); montes(W, MM); pinos(W, MPI); flores(W, MO, MV); gordo(W, MF); bichos(W, MO); letras(W); nubes(W, MA); cielo(W); ciudad(W)
    return W
def camino(y): return .0 + .55 * np.sin((np.asarray(y) + 2.4) * .42)

# ------------------------------------------------------------------ cabaña, copiada de las fotos de la casa: lámina inclinada (sube hacia la derecha), puerta casi al centro, dos vitrinas alargadas, letrero colgado
A, HI, HD = 2.75, 3.32, 4.02                                                                # medio ancho, alto de pared izquierda y derecha
PX0, PX1, PZ = -.86, .46, 3.0                                                               # puerta
VENT = [(-2.52, -1.02, 1.72, 2.56), (.66, 2.52, 1.80, 2.74)]                                # vitrinas (x0, x1, z0, z1)
techo_z = lambda x: HI + (HD - HI) * (np.asarray(x) + A) / (2 * A)
def cabana(W, MW, MC, MV, MO):
    R1, R2 = np.array(lin('#6f3118')), np.array(lin('#9c4c27')); J = Junta(); f = 0.0; inc = math.atan2(HD - HI, 2 * A)
    def tabla(x0, x1, z, h=.19, y=f, d=.09):
        if x1 - x0 < .03: return
        V, F = caja((x1 - x0, d, h - .012), .014); k = RG.uniform(0, 1) ** 1.3; J.mas(V, F, R1 * (1 - k) + R2 * k, M(((x0 + x1) / 2, y + RG.uniform(-.005, .005), z + h / 2)))
    z = .30
    while z < HD:
        x_ini = -A if z + .19 <= HI + .04 else min(A, -A + (z + .19 - HI) / (HD - HI) * 2 * A); tr = [(x_ini, A)]
        def quita(a, b):
            n = []
            for p, q in tr: n += [(p, min(q, a)), (max(p, b), q)]
            tr[:] = [t for t in n if t[1] - t[0] > .02]
        if z + .1 < PZ: quita(PX0, PX1)
        for a, b, v0, v1 in VENT:
            if z + .12 > v0 and z + .06 < v1: quita(a, b)
        for a, b in tr: tabla(a, b, z)
        z += .19
    for s in (-1, 1):
        z = .30
        while z < (HI if s < 0 else HD) - .05: V, F = caja((.09, 2.7, .176), .014); k = RG.uniform(); J.mas(V, F, (R1 * (1 - k) + R2 * k) * .9, M((s * A, 1.38, z + .095))); z += .19
    V, F = caja((2 * A, .1, HI - .3), .01); J.mas(V, F, R1 * .8, M((0, 2.72, (HI + .3) / 2)))
    CL = np.array(lin('#8f4522'))
    for a, b, v0, v1 in VENT:
        zm = (v0 + v1) / 2 + .02
        for (cx, cz, dx, dz) in [((a + b) / 2, v0, b - a + .16, .10), ((a + b) / 2, v1, b - a + .16, .10), (a, (v0 + v1) / 2, .10, v1 - v0 + .10), (b, (v0 + v1) / 2, .10, v1 - v0 + .10), ((a + b) / 2, zm, b - a, .07)]: V, F = caja((dx, .15 + (.012 if dz > dx else 0), dz), .02); J.mas(V, F, CL * RG.uniform(.94, 1.06), M((cx, f - .03, cz)))
        for zz in (zm + .015, v0 + .03): V, F = caja((b - a, .36, .045), .01); J.mas(V, F, CL * 1.25, M(((a + b) / 2, f + .16, zz)))
    for x in (PX0, PX1): V, F = caja((.12, .17, PZ - .28), .02); J.mas(V, F, CL, M((x, f - .03, (PZ + .28) / 2)))
    V, F = caja((PX1 - PX0 + .24, .182, .12), .02); J.mas(V, F, CL, M(((PX0 + PX1) / 2, f - .03, PZ)))
    # techo: vigas a la vista, borde de madera y lámina ondulada oscura
    ct = float(techo_z(0)); rot = (rad(-3), -inc, 0)
    for i in range(13): x = -A - .62 + i * (2 * A + 1.24) / 12; V, F = caja((.10, 4.5, .15), .02); J.mas(V, F, np.array(lin('#8a5230')) * RG.uniform(.85, 1.1), M((x, .80, float(techo_z(x)) + .10), (rad(-3), 0, 0)))
    V, F = caja(((2 * A + 1.5) / math.cos(inc), 4.5, .04), .01); J.mas(V, F, lin('#a86a3e'), M((0, .80, ct + .20), rot))
    V, F = caja(((2 * A + 1.54) / math.cos(inc), .07, .20), .02); J.mas(V, F, lin('#6d3b22'), M((0, -1.50, ct + .28), rot))
    nxl, nyl = 241, 6; X = np.linspace(-1, 1, nxl) * (A + .92) / math.cos(inc); Y = np.linspace(-2.42, 2.35, nyl); XX, YY = np.meshgrid(X, Y); V = np.stack([XX, YY, .035 * np.sin(XX * 26)], -1).reshape(-1, 3); V = np.vstack([V, V + (0, 0, .025)]); n = nxl * nyl; F = np.array([(j * nxl + i, j * nxl + i + 1, (j + 1) * nxl + i + 1, (j + 1) * nxl + i) for j in range(nyl - 1) for i in range(nxl - 1)]); bor = np.array([(i, i + 1, i + 1 + n, i + n) for i in range(nxl - 1)]); K = Junta(); K.mas(V, np.vstack([F[:, ::-1], F + n, bor]), lin('#59463f')); obj('lamina', K.cerrar('lamina', mat('lamina', attr='Col', rough=.42, bump=(6, .05))), (0, .82, ct + .30), rot)
    # tarima y escalón
    for i in range(12): V, F = caja((2 * A + .7, .165, .07), .015); k = RG.uniform(.85, 1.12); J.mas(V, F, np.array(lin('#a9683c')) * k, M((0, .02 - i * .177, .27)))
    V, F = caja((2 * A + .6, 2.04, .20), .02); J.mas(V, F, lin('#6f4326'), M((0, -1.0, .13)))
    obj('cabana', J.cerrar('cabana', MW, liso=False))
    # interior cálido
    W.luz_int = []; K = Junta(); V, F = caja((2 * A - .2, .04, 3.0), .01); K.mas(V, F, lin('#f0dfc4'), M((0, 2.3, 1.78))); V, F = caja((2 * A - .2, 2.4, .05), .01); K.mas(V, F, lin('#a9713f'), M((0, 1.2, .29))); V, F = caja((2 * A - .1, 2.6, .05), .01); K.mas(V, F, lin('#8a5a34'), M((0, 1.35, HI - .02)))
    rr = np.random.default_rng(14); pa = [lin(c) for c in ('#e8573f', '#f2b134', '#2f7f79', '#f3a7b5', '#3c5fa8', '#f7efe2', '#7a4b9a')]
    for (cx, cz, dx, dz) in [(-.62, 1.95, .46, .62), (-.06, 2.12, .52, .40), (-.04, 1.55, .36, .46), (-.60, 1.32, .38, .38), (-1.9, 2.05, .8, .8), (1.6, 2.1, .9, .8)]:
        V, F = caja((dx, .05, dz), .01); K.mas(V, F, lin('#4a2f20'), M((cx, 2.25, cz))); V, F = caja((dx - .06, .05, dz - .06), .005); K.mas(V, F, lin('#fbf4e6'), M((cx, 2.24, cz))); V0, F0 = esf(18, 10)
        for q in range(4): e = rr.uniform(.10, .26) * min(dx, dz); K.mas(V0 * [e, .012, e * rr.uniform(.6, 1.2)], F0, pa[int(rr.integers(0, 7))], M((cx + rr.uniform(-.25, .25) * (dx - .1), 2.21 - q * .006, cz + rr.uniform(-.25, .25) * (dz - .1))))
    V, F = caja((.34, .34, .62), .02); K.mas(V, F, lin('#f7f0e4'), M((.10, 1.55, .62))); V, F = torno([(0, 0), (.07, 0), (.13, .12), (.10, .26), (.035, .34), (.055, .40), (0, .39)], 24); K.mas(V, F, lin('#e8573f'), M((.10, 1.55, .93)))
    obj('galeria', K.cerrar('galeria', MC)); ml, W.lamp = emisor('lampara', lin('#ffd59a'), 1); V, F = torno([(.0, .0), (.10, .02), (.15, .10), (.12, .20), (.04, .26), (0, .26)], 24); obj('lampara', malla('lampara', V, F, ml), (-.2, 1.1, 2.62))
    for x, y, e in ((-1.7, .85, 1), (1.6, .85, 1), (-.2, .8, 1.3)):
        l = bpy.data.lights.new('int', 'POINT'); l.color = (1, .60, .30); l.shadow_soft_size = .25; o = bpy.data.objects.new('int', l); W.sc.collection.objects.link(o); o.location = (x, y, 2.5); W.luz_int.append((l, 55 * e))
    # cositas en las repisas: materas blancas con suculentas, jarrones, libros y la lámpara de hongo
    W.cositas = []; K = Junta(); S_ = esf(14, 10); mats = ['#f4efe6', '#f4efe6', '#e8b04b', '#5f9e8f', '#d97a5b', '#f4efe6', '#c9d8c5', '#e9c7c2']
    pot = torno([(.0, 0), (.055, 0), (.075, .05), (.08, .11), (.072, .11), (.0, .10)], 18)
    def matera(x, y, z, s, c, planta=True, K=None):
        K.mas(*pot, lin(c), M((x, y, z), (0, 0, 0), s))
        if planta:
            for k in range(11): a = k * 2.4; r = .02 + .004 * k; V, F = petalo(.075, .022, .55, .5, 4, 3); K.mas(V, F, np.array(lin('#6fa35a')) * RG.uniform(.8, 1.35), M((x, y, z + .10 * s), (0, -.9 + .07 * k, a), s))
    HX = 1.05; vz0 = VENT[1][2]
    for a, b, v0, v1 in VENT:
        for zz in (v0 + .053, (v0 + v1) / 2 + .058):
            x = a + .16; fila = 0
            while x < b - .12:
                t = RG.uniform(); s = RG.uniform(.95, 1.35)
                if a > 0 and zz < 2.0 and abs(x - HX) < .2: x += .12; continue
                if zz > (v0 + v1) / 2: s *= .92
                K = Junta(); x0 = x
                if t < .62: matera(0, 0, 0, s, mats[int(RG.integers(0, len(mats)))], K=K)
                elif t < .8: V, F = torno([(0, 0), (.05, 0), (.075, .08), (.03, .17), (.04, .21), (0, .2)], 18); K.mas(V, F, lin(mats[int(RG.integers(2, len(mats)))]), M((0, 0, 0), (0, 0, 0), s))
                else:
                    for q in range(3): V, F = caja((.035, .12, .17 + .02 * q), .005); K.mas(V, F, lin(['#c8553d', '#2f6f73', '#e8c468'][q]), M((-.04 + .04 * q, 0, .09 + .01 * q)))
                W.cositas.append((obj('cosita', K.cerrar('cosita', MC), (x0, f + .06, zz)), x0, zz))
                x += RG.uniform(.17, .25)
    K = Junta(); V, F = torno([(0, 0), (.09, 0), (.10, .03), (.05, .08), (.045, .2), (.06, .24), (0, .24)], 20); K.mas(V, F, lin('#fbeee4'), M((HX, f + .04, vz0 + .053)))
    obj('repisas', K.cerrar('repisas', MC))
    mh, W.hongo = emisor('hongo', lin('#ff3b2f'), 1); V, F = torno([(.0, .02), (.13, .0), (.165, .02), (.15, .08), (.09, .14), (.0, .165)], 24); obj('hongo', malla('hongo', V, F, mh), (HX, f + .04, vz0 + .278))
    P = Junta(); [P.mas(S_[0] * .017, S_[1], (1, 1, 1), M((HX + .125 * math.cos(q), f + .04 + .125 * math.sin(q), vz0 + .278 + h))) for q, h in [(-2.4, .09), (-1.7, .07), (-1.0, .1), (-.4, .06), (-2.9, .05), (-1.4, .125)]]; mp, W.pinta = emisor('pinta', (1, .9, .8), 1); obj('pintas', P.cerrar('pintas', mp))
    # letrero colgado de cadenas, tallado con el logo original (letrero-tallado.png sale de logo-trazo-cafe.png)
    lw, lh = 1.40, .56; V, F = caja((lw, .06, lh), .02); m = mat('letrero', lin('#dfae6c'), rough=.6, bump=(5, .12), var=.12, estira=(.5, 3, 7)); W.letrero = obj('letrero', malla('letrero', V, F, m, liso=False), (-.20, -.20, 3.40), (rad(3), 0, 0))
    mt = bpy.data.materials.new('tallado'); mt.use_nodes = True; N, L = mt.node_tree.nodes, mt.node_tree.links; t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(ASSETS, 'letrero-tallado.png')); t.image.colorspace_settings.name = 'Non-Color'; q = N['Principled BSDF']; q.inputs['Base Color'].default_value = (*lin('#4a2412'), 1); q.inputs['Roughness'].default_value = .8; L.new(t.outputs[0], q.inputs['Alpha'])
    me = malla('tallado', [(-lw / 2, 0, -lh / 2), (lw / 2, 0, -lh / 2), (lw / 2, 0, lh / 2), (-lw / 2, 0, lh / 2)], [(0, 1, 2, 3)], mt, liso=False); u = me.uv_layers.new(name='UV'); u.data.foreach_set('uv', np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32)); obj('tallado', me, (0, -.033, 0), padre=W.letrero)
    K = Junta()
    for x in (-.45, .45):
        for k in range(5): V, F = torno([(.016, -.022), (.020, 0), (.016, .022)], 10); K.mas(V, F, lin('#8d8a86'), M((x, 0, lh / 2 + .02 + k * .045), (0, 0, 0)))
    obj('cadenas', K.cerrar('cadenas', MC), padre=W.letrero)
    # poste con el logo grande
    J = Junta(); V, F = torno([(.0, 0), (.05, 0), (.045, 2.35), (0, 2.35)], 14); J.mas(V, F, lin('#6d3f25')); W.poste = obj('poste', J.cerrar('poste', MW), (-2.75, -3.5, float(alto(-2.75, -3.5)))); logo(W, .52, (0, -.07, 2.45), W.poste, True, MW)
    # guirnalda
    q = np.linspace(0, 1, 97); x = -A - .55 + (2 * A + 1.1) * q; z = techo_z(x) + .12 - .24 * np.abs(np.sin(math.pi * q * 4)) ** .85; cu = bpy.data.curves.new('cable', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .008; sp = cu.splines.new('POLY'); sp.points.add(96)
    for p, a, b in zip(sp.points, x, z): p.co = (a, -1.40, b, 1)
    cu.materials.append(mat('cable', (.03, .02, .02))); obj('cable', cu); W.bomb = []; V, F = esf(12, 8)
    for i in range(21):
        k = int(round((i + .5) / 21 * 96)); m, e = emisor('bomb%d' % i, lin('#ffd08a'), 1); o = obj('bomb', malla('bomb', V * [.045, .045, .058], F, m), (x[k], -1.40, z[k] - .06)); l = None
        if i % 3 == 1: l = bpy.data.lights.new('gb', 'POINT'); l.color = (1, .62, .3); l.shadow_soft_size = .08; ol = bpy.data.objects.new('gb', l); W.sc.collection.objects.link(ol); ol.location = (x[k], -1.55, z[k] - .18)
        W.bomb.append((e, l, i))
    l = bpy.data.lights.new('tarima', 'AREA'); l.shape = 'RECTANGLE'; l.size = 5.2; l.size_y = .5; l.color = (1, .60, .28); o = bpy.data.objects.new('tarima', l); W.sc.collection.objects.link(o); o.location = (0, -2.1, 3.3); o.rotation_euler = (rad(22), 0, 0); W.tarima = l
    # materas de la entrada como en la foto: gris cuadrada con hojas anchas a la izquierda, negra grande con hojas largas a la derecha, y varas de guadua
    K = Junta(); H_ = Junta(); vd = lambda c: np.array(lin(c)) * RG.uniform(.7, 1.4)
    V, F = caja((.52, .52, .46), .03); V = V * np.where(V[:, 2:] < 0, [[.8, .8, 1]], [[1, 1, 1]]); K.mas(V, F, lin('#9a8f86'), M((-2.42, -.95, .55)))
    V, F = torno([(0, 0), (.24, 0), (.33, .50), (.36, .50), (.36, .56), (.29, .56), (0, .48)], 28); K.mas(V, F, lin('#2b2a2c'), M((2.78, -.98, .305)))
    for k in range(15): a = k * 2.4; V, F = petalo(RG.uniform(.55, 1.0), RG.uniform(.13, .2), 1.35 - k * .05, -.9, 9, 5); H_.mas(V, F, vd('#4f9444'), M((-2.42, -.95, .76), (0, 0, a)))
    for k in range(30): a = k * 2.4; V, F = petalo(RG.uniform(.7, 1.25), .055, 1.9 - k * .04, -1.7, 9, 3); H_.mas(V, F, vd('#6aa548'), M((2.78, -.98, .82), (0, 0, a)))
    for (px_, py_, s, c, d) in [(-1.72, -1.28, .72, '#3b3a3c', 34), (.98, -.42, .62, '#f1ece2', 14), (3.35, -1.75, .8, '#c9705a', 22)]:
        V, F = torno([(0, 0), (.15, 0), (.2, .3), (.215, .33), (.18, .33), (0, .28)], 24); K.mas(V, F, lin(c), M((px_, py_, .305 if abs(px_) < 3 else float(alto(px_, py_))), (0, 0, 0), s))
        for k in range(d): a = k * 2.4; V, F = petalo(RG.uniform(.4, .75), .035 if d > 30 else .085, 1.4 - k * .03, -1.5 if d > 30 else -.6, 8, 3); H_.mas(V, F, vd('#7db455' if d > 30 else '#5f9a45'), M((px_, py_, (.305 if abs(px_) < 3 else float(alto(px_, py_))) + .27 * s), (0, 0, a), s))
    for (x, y, h) in [(3.28, -.35, 3.2), (3.42, -.15, 2.9)]:
        for k in range(int(h / .42)): V, F = torno([(.0, 0), (.065, 0), (.058, .03), (.058, .39), (.066, .42), (0, .42)], 14); K.mas(V, F, np.array(lin('#c9b45f')) * RG.uniform(.85, 1.1), M((x, y, k * .42)))
    obj('materas', K.cerrar('materas', MC)); obj('matas', H_.cerrar('matas', MV))
    # tronquito
    V, F = torno([(0, 0), (.22, 0), (.2, .3), (.19, .33), (0, .33)], 22); K = Junta(); K.mas(V, F, lin('#c79a63')); obj('tronco', K.cerrar('tronco', MW), (1.55, -2.55, .0))
def logo(W, r, loc, padre, marco=False, MW=None):
    seg = 64; a = np.linspace(0, TAU, seg, endpoint=False); V = np.vstack([[(0, 0, 0)], np.stack([np.cos(a), 0 * a, np.sin(a)], -1)]) * r; F = np.array([(0, i + 1, (i + 1) % seg + 1) for i in range(seg)]); m = bpy.data.materials.new('logo'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .5
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(ASSETS, 'logo-circulo.png'), check_existing=True); L.new(t.outputs[0], b.inputs['Base Color']); L.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .0; W.logos = getattr(W, 'logos', []) + [b]
    me = malla('logo', V, F, m, liso=False); u = me.uv_layers.new(name='UV'); q = V[F.ravel()] / r; u.data.foreach_set('uv', np.stack([.5 + q[:, 0] * .497, .5 + q[:, 2] * .497], -1).ravel().astype(np.float32)); obj('logo', me, loc, padre=padre)
    if marco: V, F = torno([(0, 0), (r * 1.06, 0), (r * 1.09, .03), (r * 1.06, .06), (0, .06)], 48); K = Junta(); K.mas(V, F, lin('#6d3f25'), M((0, 0, 0), (rad(90), 0, 0))); obj('marco', K.cerrar('marco', MW), (loc[0], loc[1] + .065, loc[2]), padre=padre)

# ------------------------------------------------------------------ montañas, pinos, nubes de algodón, ciudad
def montes(W, MM):
    for i, (y, h, c, s, z0) in enumerate([(26, 6.2, '#4f8a55', 21, -4.2), (38, 11.0, '#4c8b7c', 22, -4.0), (54, 17.5, '#5d8fa6', 23, -4.0)]):
        n, m = 150, 26; q = np.linspace(-1, 1, n) * (17 + i * 7); u = np.linspace(0, 1, m); X, U = np.meshgrid(q, u); per = .62 + .30 * ruido(q * (.23 - .045 * i), 0 * q, s) + .10 * ruido(q * .9, 0 * q, s + 4); Z = z0 + per[None] * h * np.sin(U * math.pi / 2) ** 1.15; Y = y - 7 * (1 - U) * (1 + .2 * i) + 1.1 * ruido(X * .5, U * 5, s + 9) * (1 - U * .6); Z = Z + .35 * ruido(X * 1.1, U * 7, s + 12) * U * (1.1 - U) * 1.6
        V = np.stack([X, Y, Z], -1).reshape(-1, 3); F = np.array([(j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k) for j in range(m - 1) for k in range(n - 1)]); t = np.clip(.5 + .5 * ruido(V[:, 0] * .6, V[:, 2] * .9, s + 3), 0, 1)[:, None]; W.laderas = getattr(W, 'laderas', []) + [V]; obj('monte%d' % i, malla('monte', V, F, MM, np.array(lin(c)) * (.75 + .5 * t)))
    V = np.array([(-60, 9, -4.6), (60, 9, -4.6), (60, 60, -4.6), (-60, 60, -4.6)]); obj('valle', malla('valle', V, [(0, 1, 2, 3)], MM, lin('#6f9f86')))
def pinos(W, MPI):
    ms = []
    for v in range(3):
        J = Junta(); r = np.random.default_rng(v); V, F = torno([(0, 0), (.07, 0), (.05, .5), (0, .5)], 10); J.mas(V, F, lin('#6b4a30')); L = 8; seg = 22
        for k in range(L):                                                                  # faldas de fieltro recortado en picos
            u = k / (L - 1); z = .32 + u * 1.75; R = (.62 - .50 * u) * r.uniform(.94, 1.06); a = np.linspace(0, TAU, seg * 2, endpoint=False) + r.uniform(0, 1); pic = np.where(np.arange(seg * 2) % 2 == 0, 1.0, .74); P0 = np.stack([.03 * np.cos(a), .03 * np.sin(a), 0 * a + z + .42 - .1 * u], -1); P1 = np.stack([R * .55 * np.cos(a), R * .55 * np.sin(a), 0 * a + z + .15], -1); P2 = np.stack([R * pic * np.cos(a), R * pic * np.sin(a), z - .05 - .06 * (pic > .9)], -1); V = np.vstack([P0, P1, P2]); n = seg * 2; F = np.array([(q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i) for q in range(2) for i in range(n)]); c = np.array(lin('#2f6b45')) * (1 - u) + np.array(lin('#5f9a55')) * u; C = np.vstack([np.tile(c * .55, (n, 1)), np.tile(c * .85, (n, 1)), np.tile(c * 1.25, (n, 1))]); J.V.append(V); J.F.append(F + J.n); J.C.append(C); J.n += len(V)
        ms.append(J.cerrar('pino%d' % v, MPI))
    W.pinos = []; W.pino_ms = ms; r = np.random.default_rng(3)
    if getattr(W, 'solo_mallas', False): return
    pos = [(-4.3, 2.0, 1.75), (-5.1, .2, 1.45), (4.3, 2.3, 1.95), (5.2, .9, 1.5), (-3.5, 4.3, 1.9), (3.3, 4.6, 1.8), (-5.4, 3.7, 2.1), (5.6, 3.6, 2.0), (-1.9, 5.1, 1.55), (1.5, 5.3, 1.65), (4.75, -1.4, 1.1), (-4.7, -1.7, 1.15)]
    for i in range(46): pos.append((r.uniform(-11, 11), r.uniform(7.5, 14), r.uniform(1.2, 1.9)))
    for x, y, s in pos: W.pinos.append((obj('pino', ms[int(r.integers(0, 3))], (x, y, max(float(alto(x, y)), -4.0) - .05), (0, 0, r.uniform(0, 6)), s * r.uniform(.92, 1.05)), r.uniform(0, TAU)))
def nubes(W, MA):
    from gordo5 import mallar, sd_elip, smin
    ms = []
    for v in range(4):
        r = np.random.default_rng(20 + v); B = [((x_ + r.uniform(-.06, .06), r.uniform(-.2, .2), (.20 + .34 * math.cos(x_ * 1.35)) * r.uniform(.35, .85)), (.22 + .24 * math.cos(x_ * 1.35)) * r.uniform(.85, 1.15)) for x_ in list(np.linspace(-1.08, 1.08, 8)) + [-.4, .1, .45]]
        def f(P):
            d = None
            for c, q in B: e = sd_elip(P, c, (q * 1.05, q * .92, q * .92)); d = e if d is None else smin(d, e, .07)
            d = -smin(-d, P[:, 2] + .12, .10)
            return d + .012 * np.sin(P[:, 0] * 17 + v) * np.sin(P[:, 1] * 19) * np.sin(P[:, 2] * 18 + 1) + .008 * np.sin(P[:, 0] * 41) * np.sin(P[:, 2] * 39)
        V, F = mallar(f, (-1.8, -1.0, -.4), (1.8, 1.0, 1.25), .045); ms.append(malla('nube%d' % v, V, F, MA))
    W.nubes = []; W.nube_ms = ms; r = np.random.default_rng(8)
    if getattr(W, 'solo_mallas', False): return
    for i in range(34): y = r.uniform(12.5, 34); x = r.uniform(-1, 1) * (6 + y * .32); W.nubes.append((obj('nube', ms[i % 4], (x, y, 0), (0, 0, r.uniform(-.3, .3))), x, y, -.9 + (y - 12) * .10 + r.uniform(-.3, .4), r.uniform(1.5, 2.8) * (1 + (y - 12) * .018), r.uniform(.05, .16), r.uniform(0, TAU)))
    W.frente = [(obj('frente', ms[i % 4], (0, 0, 0), (0, 0, r.uniform(-.25, .25))), x, y, z, e, r.uniform(0, TAU)) for i, (x, y, z, e) in enumerate([(-3.2, -4.6, .5, 1.35), (-1.2, -5.4, .1, 1.45), (1.0, -5.0, .25, 1.5), (3.0, -4.7, .55, 1.4), (-2.3, -3.4, 1.55, 1.15), (.1, -3.7, 1.35, 1.3), (2.3, -3.3, 1.7, 1.2), (-4.2, -6.6, -.5, 1.3), (-2.0, -7.6, -.75, 1.35), (.2, -8.0, -.7, 1.45), (2.3, -7.4, -.65, 1.4), (4.2, -6.7, -.4, 1.3), (-1.1, -9.8, -1.2, 1.3), (1.4, -9.9, -1.15, 1.35)])]
    W.cielos = [(obj('nubecita', ms[k], loc, (0, 0, .1), 1), Vector(loc), e, v) for k, loc, e, v in [(0, (-7.6, 40, 15.2), 2.1, .10), (2, (8.2, 42, 12.0), 1.8, -.07), (1, (5.6, 44, 21.0), 1.5, .06)]]
def ciudad(W):                                                                              # Medellín de noche: puntitos de luz en el valle
    r = np.random.default_rng(5); J = [Junta(), Junta()]; V0, F0 = esf(5, 3)
    for i in range(5200):
        k = int(r.random() < .62); V = W.laderas[k]; u = .15 + .60 * r.random() ** (1.0 if k else 1.4); j = int(u * 25) * 150 + int(np.clip(r.normal(75, 24), 2, 147)); q = V[j] + r.uniform(-.25, .25, 3) + (0, -.35, .15); J[int(r.random() < .3)].mas(V0 * r.uniform(.013, .032) * (1 + .4 * k), F0, M=M(q))
    W.ciudad = []; 
    for j, c in zip(J, ('#ffc873', '#fff0d2')): m, e = emisor('ciudad', lin(c), 0); W.ciudad.append((e, obj('ciudad', j.cerrar('ciudad', m))))

# ------------------------------------------------------------------ flores de silleta
def flores(W, MO, MV):
    r = np.random.default_rng(2); fl = {}
    J = Junta(); V, F = petalo(.115, .052, .10, .5, 4, 3)                                    # hortensia
    for i in range(120):
        z = 1 - 1.25 * (i + .5) / 120; a = i * 2.39996; q = math.sqrt(max(0, 1 - z * z)); d = Vector((q * math.cos(a), q * math.sin(a), z)); Q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); g = r.uniform(.8, 1.12); t = r.uniform(0, 1.5)
        for k in range(4): J.mas(V, F, np.array((1, 1, 1)) * g, np.array(Matrix.Translation(d * (.44 + r.uniform(-.02, .02))) @ Q @ Matrix.Rotation(t + k * math.pi / 2, 4, 'Z')))
    s = esf(14, 10); J.mas(s[0] * .43, s[1], (.45, .5, .45)); fl['hortensia'] = J.cerrar('hortensia', MO)
    J = Junta()                                                                              # girasol: dos filas de pétalos y centro
    for fila, (l, al, n) in enumerate([(.36, .10, 17), (.31, .32, 15)]):
        V, F = petalo(l, .062, al, .25, 6, 5)
        for k in range(n): J.mas(V, F, np.array((1, 1, 1)) * r.uniform(.82, 1.05) * (1 - .08 * fila), M((0, 0, 0), (0, 0, k / n * TAU + fila * .2)) @ M((.13, 0, .01 * fila)))
    fl['girasol'] = J.cerrar('girasol', MO); J = Junta(); s = esf(20, 10); J.mas(s[0] * [.17, .17, .07], s[1], lin('#4a2a17'), M((0, 0, .03))); p = esf(6, 4)
    for i in range(150): a = i * 2.39996; q = .165 * math.sqrt(i / 150); J.mas(p[0] * .0125, p[1], np.array(lin('#7a4a22' if i < 60 else '#3a2113')) * r.uniform(.8, 1.3), M((q * math.cos(a), q * math.sin(a), .03 + .07 * math.sqrt(max(0, 1 - (q / .172) ** 2)))))
    fl['centro'] = J.cerrar('centro', MV); J = Junta()                                       # clavel: volantes apretados
    for i in range(46): u = i / 45; V, F = petalo(.10 + .20 * u, .05 + .07 * u, 1.9 - 1.75 * u, .1, 5, 5); V[:, 2] += .012 * np.sin(V[:, 1] * 90) * (V[:, 0] / (.3)); J.mas(V, F, np.array((1, 1, 1)) * r.uniform(.78, 1.12), M((0, 0, -.12 * u), (0, 0, i * 2.39996)))
    fl['clavel'] = J.cerrar('clavel', MO); J = Junta(); V, F = petalo(.13, .035, .35, .6, 4, 3)          # agapanto
    for i in range(60): z = 1 - 1.5 * (i + .5) / 60; a = i * 2.39996; q = math.sqrt(max(0, 1 - z * z)); d = Vector((q * math.cos(a), q * math.sin(a), z)); Q = d.to_track_quat('X', 'Z').to_matrix().to_4x4(); [J.mas(V, F, np.array((1, 1, 1)) * r.uniform(.75, 1.15), np.array(Matrix.Translation(d * .13) @ Q @ Matrix.Rotation(w, 4, 'X'))) for w in (0, 2.1, 4.2)]
    fl['agapanto'] = J.cerrar('agapanto', MO); J = Junta()                                     # margarita
    for k in range(15): V, F = petalo(.20, .036, .06, .15, 5, 3); J.mas(V, F, (1, 1, 1), M((0, 0, 0), (0, 0, k / 15 * TAU)) @ M((.05, 0, 0)))
    fl['margarita'] = J.cerrar('margarita', MO); J = Junta(); s = esf(14, 8); J.mas(s[0] * [.07, .07, .045], s[1], lin('#f2b632'), M((0, 0, .015))); fl['boton'] = J.cerrar('boton', MV)
    pal = dict(hortensia=['#f07fb0', '#f7a8c9', '#8f8fe8', '#b79bf0', '#f3d7ea', '#6f9be8'], girasol=['#ffc21f', '#ffb000', '#ffd44d'], clavel=['#e8354a', '#ff6f91', '#ffffff', '#ff8a3d', '#f0508c'], agapanto=['#8a80ee', '#7d97ee', '#b49cf2'], margarita=['#fffaf0', '#fffaf0', '#ffd9e8'])
    W.flores = []; W.fl, W.pal, hoja, puesto = fl, pal, petalo(.42, .11, .5, .2, 6, 5), []
    if getattr(W, 'solo_mallas', False): return
    def sembrar(x, y, tipo, s, h):
        z = float(alto(x, y)); inc = Euler((rad(r.uniform(18, 46)) if tipo in ('girasol', 'margarita', 'clavel') else rad(r.uniform(4, 20)), rad(r.uniform(-16, 16)), r.uniform(-.4, .4))); c = pal[tipo][int(r.integers(0, len(pal[tipo])))]; o = obj(tipo, fl[tipo], (x, y, z + h), inc, s, lin(c)); w = None
        if tipo == 'girasol': w = obj('centro', fl['centro'], padre=o)
        if tipo == 'margarita': w = obj('boton', fl['boton'], padre=o)
        TA = Junta(); V, F = torno([(.022, -.05), (.018, h)], 7); TA.mas(V, F, lin('#4f8a3c'))
        for k in range(int(3 + h * 3)): TA.mas(*hoja, np.array(lin('#5b9645')) * r.uniform(.65, 1.35), M((0, 0, r.uniform(.0, max(.05, h * .75))), (0, r.uniform(-.5, .3), r.uniform(0, TAU)), r.uniform(.6, 1.15)))
        W.flores.append((o, obj('tallo', TA.cerrar('tallo', MV), (x, y, z)), s, x, y, z, h, r.uniform(0, TAU)))
    n = 0
    for _ in range(16000):                                                                    # guirnalda al frente: tupida abajo y a los lados
        if n >= 210: break
        y = r.uniform(-11.6, -3.4); x = r.uniform(-5.2, 5.2); ancho = .84 + .055 * (-y - 3.4); borde = np.clip((-y - 8.4) / 1.2, 0, 1)
        if abs(x - camino(y)) < ancho * (1 - borde) + .15 * borde or (y > -4.7 and abs(x) < 2.5): continue
        s = r.uniform(.62, 1.0); d = .40 * s + .16
        if any((x - a) ** 2 + (y - b) ** 2 < (d + e) ** 2 * .40 for a, b, e in puesto): continue
        puesto.append((x, y, d)); t = r.choice(['hortensia', 'girasol', 'clavel', 'agapanto', 'margarita'], p=[.36, .17, .20, .13, .14]); sembrar(x, y, t, s * dict(hortensia=.92, girasol=1.0, clavel=.95, agapanto=1.35, margarita=1.0)[t], r.uniform(.32, .62) + (.28 if t in ('girasol', 'agapanto') else 0)); n += 1
    print('flores', n)

# ------------------------------------------------------------------ Gordo de fieltro
def gordo(W, MF):
    from gordo5 import mallar, sd_elip, sd_cono, smin; fino = getattr(W, 'gordo_fino', False)               # fino: para verlo de cerca (lomo degradado, patas con deditos)
    N0, N1, BL, CR = np.array(lin('#3b3a3f')), np.array(lin('#5a585c')), np.array(lin('#fbf7f0')), np.array(lin('#e9ddcf')); r = np.random.default_rng(4)
    def pelo(V, F, C, dens, largo, flujo, nombre, padre, libre=None):                                      # fieltro: miles de fibras que nacen de la piel
        A, B, D = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; n = np.cross(B - A, D - A); ar = np.linalg.norm(n, axis=1) + 1e-12; n = n / ar[:, None]; ar = ar * (libre(V[F].mean(1)) if libre else 1); k = r.choice(len(F), dens, p=ar / ar.sum()); u, v = r.random((2, dens, 1)); P = A[k] * (1 - u) + B[k] * u; P = P * (1 - v * .5) + D[k] * v * .5; nn = n[k]; f = flujo(P); f = f - nn * (f * nn).sum(1, keepdims=True); f /= np.linalg.norm(f, axis=1, keepdims=True) + 1e-6
        d = nn * .30 + f * 1.0 + r.normal(0, .13, (dens, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); L = (largo(P)[:, None] if callable(largo) else largo) * r.uniform(.6, 1.25, (dens, 1)); t = np.cross(d, r.normal(size=(dens, 3))); t = t / np.linalg.norm(t, axis=1, keepdims=True) * .0034; q = r.random((dens, 1)); c = C[F[k, 0]] * (.82 + .36 * q)
        VV = np.stack([P - t, P + t, P + d * L * .6 + t * .6 + nn * .004, P + d * L], 1).reshape(-1, 3); i = np.arange(dens)[:, None] * 4; FF = np.vstack([i + [0, 1, 2], i + [0, 2, 3]]); obj(nombre, malla(nombre, VV, FF, MF, np.repeat(c, 4, 0)), padre=padre)
    W.pelo = pelo
    def cuerpo(P):
        d = sd_elip(P, (0, .02, .25), (.52, .27, .245))
        for q, k in [(sd_elip(P, (-.40, .02, .23), (.29, .30, .24)), .08), (sd_elip(P, (.36, -.03, .35), (.27, .26, .33)), .09), (sd_elip(P, (.38, -.08, .52), (.19, .19, .20)), .08), (sd_cono(P, (.24, -.16, .14), (.20, -.56, .075), .095, .078), .05), (sd_cono(P, (.50, -.14, .14), (.52, -.57, .075), .095, .078), .05), (sd_cono(P, (-.36, -.18, .1), (-.16, -.42, .07), .10, .075), .05)]: d = smin(d, q, k)
        if fino:
            for px, py in ((.20, -.60), (.52, -.61)):
                for e in (-.050, 0, .050): d = smin(d, sd_elip(P, (px + e, py - .018 * (e == 0), .062), (.034, .056, .046)), .012)
        return np.maximum(d, -P[:, 2] + .0)
    g = W.gordo = obj('gordo', None, (1.58, -1.22, .305), (0, 0, rad(-6)), 1.16); V, F = mallar(cuerpo, (-.8, -.75, -.03), (.75, .42, .8), .02); k = np.clip((V[:, 2] - .22 - .10 * np.clip(V[:, 0], 0, 1) + .22 * np.clip(-V[:, 1] - .12, 0, 1) * -1 + .02 * np.sin(V[:, 0] * 31)) / .06, 0, 1) * np.clip((V[:, 1] + .10) / .05, 0, 1); g_ = np.clip(.5 + .5 * np.sin(V[:, 0] * 23 + V[:, 1] * 17) * np.sin(V[:, 2] * 29), 0, 1)[:, None]; C = BL * (1 - k[:, None]) + (N0 * (1 - g_) + np.array(lin('#8d867f')) * g_) * k[:, None]
    if fino:                                                                                 # manto de malamute: lomo oscuro que se aclara hacia los costados, borde irregular
        ru_ = lambda a, b, s_: np.clip(ruido(a, b, s_), -1, 1); al = V[:, 2] - .22 - .10 * np.clip(V[:, 0], 0, 1) + .035 * ru_(V[:, 0] * 13, V[:, 1] * 9 + V[:, 2] * 5, 31); k = np.clip(al / .07, 0, 1) * np.clip((V[:, 1] + .10 + .02 * ru_(V[:, 2] * 14, V[:, 0] * 11, 32)) / .06, 0, 1); g_ = np.clip(1.05 - al / .19 + .22 * ru_(V[:, 0] * 7, V[:, 1] * 8 + V[:, 2] * 10, 33), 0, 1)[:, None] * .85; C = BL * (1 - k[:, None]) + (N0 * (1 - g_) + np.array(lin('#8d867f')) * g_) * k[:, None]
        pata = lambda P: np.clip((-P[:, 1] - .24) / .14, 0, 1); J = Junta(); E0, FE0 = esf(8, 6); neg0 = mat('una', (.05, .04, .04), rough=.5, bump=(5, 0))
        for px, py in ((.20, -.60), (.52, -.61)):
            for e in (-.0255, .0255):
                for a in np.linspace(0, 1, 9): J.mas(E0 * .0062, FE0, (.03, .025, .025), M((px + e, py - .036 - .028 * math.sin(a * 2.2), .100 - .070 * a)))
        obj('deditos', J.cerrar('deditos', neg0), padre=g)
    obj('piel', malla('piel', V, F, MF, C * .9), padre=g); pelo(V, F, C, 64000 if fino else 52000, (lambda P: .040 * (1 - .74 * pata(P))) if fino else .042, (lambda P: np.stack([-1 + pata(P), -1.0 * pata(P), -.55 + .25 * pata(P)], -1)) if fino else (lambda P: np.stack([-np.ones(len(P)), .0 * P[:, 0], -.55 * np.ones(len(P))], -1)), 'pelo', g)
    def cab(P):
        d = sd_elip(P, (0, 0, 0), (.235, .215, .205))
        for q, k in [(sd_elip(P, (-.13, -.07, -.075), (.12, .12, .11)), .05), (sd_elip(P, (.13, -.07, -.075), (.12, .12, .11)), .05), (sd_elip(P, (0, -.235, -.075), (.088, .145, .072)), .045), (sd_elip(P, (0, .05, -.12), (.2, .17, .16)), .06)]: d = smin(d, q, k)
        for s in (-1, 1): d = smin(d, sd_cono(P, (s * .128, .02, .13), (s * .162, .03, .315), .070, .014), .03)
        return d
    h = W.cabeza = obj('cabeza', None, (.385, -.18, .745), padre=g, esc=1.14); V, F = mallar(cab, (-.32, -.42, -.32), (.32, .28, .38), .0135); x, y, z = V.T; ax = np.abs(x); cap = np.clip((z - .078 + .55 * np.clip(.075 - ax, 0, 1) * (y < -.05)) / .022, 0, 1); ceja = np.exp(-((ax - .07) / .030) ** 2 - ((z - .098) / .020) ** 2) * (y < 0); at = np.clip((y - .02) / .05, 0, 1) * np.clip((z + .12) / .05, 0, 1); linea = np.exp(-(ax / .022) ** 2) * np.clip((z - .01) / .03, 0, 1) * (y < 0); k = np.clip(np.maximum(cap, at) - 1.2 * ceja, 0, 1); k = np.maximum(k, linea * .8)[:, None]; C = BL * (1 - k) + (N0 * .7 + N1 * .3) * k; oreja = ((z > .185) & (y < .005) & (np.abs(ax - .15) < .038) & (z < .29))[:, None]; C = np.where(oreja, C * .4 + np.array(lin('#c79a8a')) * .6, C)
    obj('piel_c', malla('piel_c', V, F, MF, C * .92), padre=h); ojo_ = lambda P: np.minimum.reduce([np.linalg.norm(P - np.array(c), axis=1) / q for c, q in (((-.088, -.19, .03), .046), ((.088, -.19, .03), .046), ((0, -.372, -.045), .05), ((0, -.30, -.13), .045))]) > 1; pelo(V, F, C, 46000, .026, lambda P: np.stack([P[:, 0] * 2.2, .55 + 0 * P[:, 0], -.25 + P[:, 2] * 1.8], -1), 'pelo_c', h, ojo_)
    neg = mat('nariz', (.012, .011, .012), rough=.22, bump=(5, 0)); oj = mat('ojo', (.045, .02, .01), rough=.08, bump=(5, 0)); bl, _ = emisor('brillo', (1, 1, 1), 1.0); len_ = mat('lengua', lin('#e8798a'), rough=.4); E, FE = esf(20, 14); W.ojos = []
    obj('nariz', malla('nariz', E * [.040, .030, .030], FE, neg), (0, -.372, -.045), padre=h); obj('lengua', malla('lengua', E * [.036, .030, .062], FE, len_), (0, -.278, -.165), (rad(-14), 0, 0), padre=h)
    J = Junta()
    for s in (-1, 1):
        o = obj('ojo', malla('ojo', E * [.034, .024, .037], FE, oj), (s * .086, -.193, .026), padre=h); W.ojos.append(o); obj('brillo', malla('brillo', E * .009, FE, bl), (s * .086 + .011, -.2175, .041), padre=o.parent)
        t = np.linspace(0, 1, 9)
        for a in t: J.mas(E * .0075, FE, (.02, .02, .02), M((s * .062 * a, -.325 + .06 * a * a, -.118 - .020 * math.sin(a * math.pi) + .012 * a)))
    obj('boca', J.cerrar('boca', neg), padre=h)
    def col(P):
        d = None; q = np.linspace(0, 1, 7)
        for a in q: c = (-.02 - .22 * math.sin(a * 2.6), .0, .30 * a + .02); e = sd_elip(P, c, (.085 + .03 * math.sin(a * 3), .08, .085)); d = e if d is None else smin(d, e, .05)
        return d
    c = W.cola = obj('cola', None, (-.62, .06, .24), padre=g); V, F = mallar(col, (-.45, -.18, -.12), (.2, .18, .48), .02); k = np.clip((V[:, 0] + .14) / .08, 0, 1)[:, None]; C = BL * (1 - k) + N1 * k; obj('piel_k', malla('piel_k', V, F, MF, C * .9), padre=c); pelo(V, F, C, 16000, .062, lambda P: np.stack([-.4 + 0 * P[:, 0], 0 * P[:, 0], np.ones(len(P))], -1), 'pelo_k', c)

# ------------------------------------------------------------------ mariposas de papel y luciérnagas
def bichos(W, MO):
    W.mari = []; a = np.linspace(0, TAU, 25)[:-1]; r = np.random.default_rng(6)
    ala = lambda cx, cy, rx, ry, g: np.stack([cx + rx * np.cos(a) * math.cos(g) - ry * np.sin(a) * math.sin(g), cy + rx * np.cos(a) * math.sin(g) + ry * np.sin(a) * math.cos(g), 0 * a], -1)
    for n, c in enumerate(('#ffb02e', '#ff7fa8', '#7fb2ff', '#fff1b8')):
        g = obj('mariposa', None); al = []
        for s in (-1, 1):
            J = Junta()
            for (cx, cy, rx, ry, gi, br) in [(.085, .035, .085, .055, .5, 1), (.065, -.045, .06, .045, -.6, .8)]:
                for e, z, k in ((1, 0, .45), (.72, .003, 1), (.72, -.003, 1)): V = np.vstack([[(cx, cy, z)], ala(cx, cy, rx * e, ry * e, gi) + (0, 0, z)]); J.mas(V * [s, 1, 1], np.array([(0, i + 1, (i + 1) % 24 + 1) for i in range(24)]), np.array((1, 1, 1)) * br * k)
            al.append(obj('ala', J.cerrar('ala', MO), color=lin(c), padre=g))
        V, F = esf(10, 8); J = Junta(); J.mas(V * [.012, .07, .012], F, (.05, .03, .02)); obj('cuerpo', J.cerrar('cuerpo', MO), padre=g); W.mari.append((g, al, n))
    V, F = esf(8, 6); m, W.luci = emisor('luci', lin('#ffe27a'), 0); W.lucis = [(obj('luci', malla('luci', V * .024, F, m)), Vector((r.uniform(-4.2, 4.2), r.uniform(-9.5, -1.6), r.uniform(.3, 2.3))), r.uniform(0, TAU), r.uniform(.6, 1.3)) for _ in range(46)]
    for q in W.lucis: q[0].visible_shadow = False
# ------------------------------------------------------------------ letras gigantes detrás de los pinos
def letras(W):
    f = bpy.data.fonts.load(FUENTE); m = mat('letras', lin('#ffe867'), rough=.6, bump=(24, .04)); W.letra_mat = m.node_tree.nodes['Principled BSDF']; W.letra_mat.inputs['Emission Color'].default_value = (*lin('#ffe45c'), 1); mc = mat('canto', lin('#d9603a'), rough=.6, bump=(24, .04)); W.letras = []
    for linea, txt, z in ((0, 'Santa', 12.55), (1, 'Elena', 9.15)):
        an = []
        for ch in txt:
            c = bpy.data.curves.new('l', 'FONT'); c.body = ch; c.font = f; c.size = 4.25; c.extrude = .45; c.bevel_depth = .10; c.bevel_resolution = 4; tmp = obj('tmp', c); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(tmp); me.materials.clear(); me.materials.append(m); me.materials.append(mc); no = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('normal', no); me.polygons.foreach_set('material_index', (np.abs(no[2::3]) < .93).astype(np.int32)); o = obj('letra', me, rot=(rad(90), 0, 0)); an.append(o)
        bpy.context.view_layer.update(); ws = [o.dimensions.x for o in an]; tot = sum(ws) + .17 * (len(an) - 1); x = -tot / 2
        for i, (o, w) in enumerate(zip(an, ws)): bb = min(v[0] for v in o.bound_box); W.letras.append((o, x - bb, 13.0, z, linea * 5 + i)); x += w + .17

# ------------------------------------------------------------------ cielo, sol y luna
def cielo(W):
    sc = W.sc; w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links; bg = N['Background']; tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); cr = N.new('ShaderNodeValToRGB'); W.rampa = cr.color_ramp; W.rampa.interpolation = 'B_SPLINE'
    for p in (.35, .55, .75): W.rampa.elements.new(p)
    L.new(tc.outputs['Generated'], sx.inputs[0]); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.04; mr.inputs[2].default_value = .42; L.new(sx.outputs['Z'], mr.inputs[0]); L.new(mr.outputs[0], cr.inputs['Fac']); bc = N.new('ShaderNodeBackground'); W.cielo_f = bc.inputs[1]; st = N.new('ShaderNodeTexVoronoi'); st.inputs['Scale'].default_value = 95; L.new(tc.outputs['Generated'], st.inputs['Vector']); ms = N.new('ShaderNodeMapRange'); ms.inputs[1].default_value = .075; ms.inputs[2].default_value = .02; ms.inputs[3].default_value = 0; ms.inputs[4].default_value = 1; L.new(st.outputs['Distance'], ms.inputs[0]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 0; L.new(ms.outputs[0], mu.inputs[0]); W.estrellas = mu.inputs[1]
    ad = N.new('ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs[0].default_value = 1; cm = N.new('ShaderNodeCombineColor'); [L.new(mu.outputs[0], cm.inputs[i]) for i in range(3)]; L.new(cr.outputs[0], ad.inputs[6]); L.new(cm.outputs[0], ad.inputs[7]); L.new(ad.outputs[2], bc.inputs[0]); lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(bg.outputs[0], mx.inputs[1]); L.new(bc.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['World Output'].inputs[0]); W.amb = bg
    l = bpy.data.lights.new('sol', 'SUN'); l.angle = rad(4); W.sol = bpy.data.objects.new('sol', l); sc.collection.objects.link(W.sol); l = bpy.data.lights.new('rell', 'AREA'); l.size = 9; l.color = (1, .82, .62); W.rell = bpy.data.objects.new('rell', l); sc.collection.objects.link(W.rell); W.rell.location = (-5, -14, 9); W.rell.rotation_euler = (Vector((0, -1, 1)) - W.rell.location).to_track_quat('-Z', 'Y').to_euler()
    E, F = esf(40, 24); m, W.disco = emisor('disco', (1, 1, 1), 1); W.disco_o = obj('disco', malla('disco', E * 2.1, F, m), (0, 62, 0)); m, W.luna = emisor('luna', lin('#fff2cf'), 1); W.luna_o = obj('luna', malla('luna', E * 2.2, F, m), (0, 62, 0))
    for o in (W.disco_o, W.luna_o): o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    c = bpy.data.cameras.new('cam'); W.cam = bpy.data.objects.new('cam', c); sc.collection.objects.link(W.cam); sc.camera = W.cam; c.dof.use_dof = True; c.dof.aperture_blades = 7; W.mira = Vector((0, 0, 2))

# ------------------------------------------------------------------ hora del día
HORAS = {  # cielo de abajo a arriba (5), sol: color, fuerza, altura, giro; ambiente: color, fuerza; bruma: color, inicio, fin; relleno, lámparas, estrellas, letras
    'alba':   (['#ffe3c4', '#fbdcc4', '#dfe3dc', '#a9cdd4', '#7fb3c4'], '#ffd9ae', 3.0, 17, 52, '#c4dbe6', .80, '#eee6da', 17, 62, 130, 0.12, 0, .16),
    'manana': (['#fff0cf', '#e6efe6', '#b5dce6', '#7fc3e0', '#4fa3d2'], '#ffe9c4', 4.6, 36, 38, '#bfdcf2', .80, '#d3e6ea', 22, 85, 120, 0.05, 0, .06),
    'dia':    (['#eaf6ee', '#c9eaf0', '#93d2ee', '#5cb4e6', '#3a92d4'], '#fff3dc', 5.2, 52, -8, '#c4e2fa', .85, '#c6e2ee', 26, 110, 110, 0, 0, .04),
    'tarde':  (['#ffb35c', '#ffc27d', '#fbc9a6', '#c9b6c6', '#8fa9cf'], '#ffb066', 5.2, 15, -58, '#f0c4a4', .62, '#ffc387', 20, 78, 150, .25, 0, .22),
    'ocaso':  (['#ff7a4d', '#ff8f6a', '#f58a94', '#b574b8', '#6f63b0'], '#ff7d4a', 2.6, 6, -70, '#c79cc4', .55, '#f29a8c', 19, 74, 120, .85, 0, .50),
    'noche':  (['#5f74c4', '#4a62b4', '#3650a0', '#27408a', '#1d3174'], '#a9bcff', .85, 42, 34, '#5a74c8', .55, '#4460b0', 20, 90, 60, 1.0, 1.0, .75),
}
def hora(plan, t):
    k = max(i for i, p in enumerate(plan) if p[0] <= t) if t >= plan[0][0] else 0; a = plan[k]; b = plan[min(k + 1, len(plan) - 1)]; u = sm((t - a[0]) / max(1e-6, b[0] - a[0])) if b is not a else 0; A, B = HORAS[a[1]], HORAS[b[1]]; mz = lambda x, y: tuple(np.array(x) * (1 - u) + np.array(y) * u)
    return [[mz(lin(x), lin(y)) for x, y in zip(A[0], B[0])]] + [mz(lin(x), lin(y)) if isinstance(x, str) else x * (1 - u) + y * u for x, y in zip(A[1:], B[1:])]
def poner_hora(W, H, lamp=None):
    ram, sc, sf, sal, sgi, ac, af, hc, h0, h1, rel, lam, est, let = H
    for e, p, c in zip(W.rampa.elements, (0, .22, .45, .72, 1), ram): e.position = p; e.color = (*c, 1)
    W.cielo_f.default_value = 1.0; W.amb.inputs[0].default_value = (*ac, 1); W.amb.inputs[1].default_value = af; W.sol.data.color = sc; W.sol.data.energy = sf; W.sol.rotation_euler = (rad(90 - sal), 0, rad(sgi)); W.rell.data.energy = rel * 3; W.estrellas.default_value = est * 1.3
    for e, mr in HAZE: e.inputs[0].default_value = (*hc, 1); mr.inputs[1].default_value = h0; mr.inputs[2].default_value = h1; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = .66
    L = lam if lamp is None else lamp; W.lamp.inputs[1].default_value = 1.0 + 3.2 * L
    for l, e in W.luz_int: l.energy = e * (.22 + .62 * L)
    W.hongo.inputs[1].default_value = .5 + 1.6 * L; W.pinta.inputs[1].default_value = .7 + 1.8 * L; W.letra_mat.inputs['Emission Strength'].default_value = let
    for b in W.logos: b.inputs['Emission Strength'].default_value = .35 * L
    for e, o in W.ciudad: e.inputs[1].default_value = 3.6 * est; o.hide_render = est < .02
def bombillos(W, f):
    W.tarima.energy = 95 * sum(f(i) for i in range(21)) / 21                                                                        # f(i) = 0..1 encendido de cada bombillo
    for e, l, i in W.bomb:
        v = f(i); e.inputs[1].default_value = .55 + 11 * v
        if l: l.energy = 9 * v

def camara(W, pos, mira, lente=50, f=2.8, foco=None):
    W.cam.location = pos; W.cam.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); c = W.cam.data; c.lens = lente; c.dof.focus_distance = foco if foco else (Vector(mira) - Vector(pos)).length; c.dof.aperture_fstop = f
def vida(W, t):                                                                             # lo que se mueve siempre: viento, cola, cabeza, nubes
    for o, p in W.pinos: o.rotation_euler[0] = .016 * math.sin(1.7 * t + p); o.rotation_euler[1] = .020 * math.sin(1.3 * t + p * 2)
    for o, x, y, z, s, v, p in W.nubes: o.location = (x + v * 3.0 * t, y, z + .12 * math.sin(.9 * t + p))
    for o, l, e, v in W.cielos: o.location = l + Vector((v * 5 * t, 0, 0)); o.scale = (e, e, e)
    W.cola.rotation_euler = (0, .10 * math.sin(7 * t), .42 * math.sin(8.4 * t)); W.cabeza.rotation_euler = (.03 * math.sin(2.1 * t), .10 * math.sin(1.05 * t + .4), .16 * math.sin(.8 * t)); W.gordo.scale = (1.16, 1.16, 1.16 * (1 + .012 * math.sin(2.6 * t)))
def mariposas(W, t, donde):                                                                 # donde = [(centro, radio, fase)] por mariposa
    for (g, al, n), (c, q, f) in zip(W.mari, donde):
        a = 1.5 * t + f; g.location = (c[0] + q * math.cos(a), c[1] + q * .6 * math.sin(a), c[2] + .16 * math.sin(3.1 * t + f)); g.rotation_euler = (.5, .2 * math.sin(2 * t + f), a + (0 if n % 2 else math.pi)); b = .35 + .95 * abs(math.sin(9.5 * t + f)); al[0].rotation_euler = (0, b, 0); al[1].rotation_euler = (0, -b, 0)
def luciernagas(W, t, k):
    W.luci.inputs[1].default_value = 9
    for o, l, p, v in W.lucis: q = k * max(0, math.sin(2.1 * v * t + p)) ** .7; o.scale = (max(q, 1e-4),) * 3; o.location = l + Vector((.35 * math.sin(.8 * v * t + p), .2 * math.cos(.7 * t + p), .25 * math.sin(1.1 * v * t + 2 * p)))
def ajustes(W, w, h, m, umbral=.04):
    sc = W.sc; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = m; cy.use_adaptive_sampling = True; cy.adaptive_threshold = umbral; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.max_bounces = 5; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.transmission_bounces = 3; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 4; cy.seed = 3
    r = sc.render; r.use_persistent_data = True; r.resolution_x, r.resolution_y = w, h; r.resolution_percentage = 100; r.image_settings.file_format = 'PNG'; r.image_settings.compression = 20; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = float(os.environ.get('EXPO', '0')); r.film_transparent = False

if __name__ == '__main__':
    out, w, h, m, q = sys.argv[1], *map(int, sys.argv[2:5]), sys.argv[5]; t0 = time.time(); W = construir(); print('armado en %.1f s' % (time.time() - t0), len(bpy.data.objects), 'objetos', flush=True); ajustes(W, w, h, m); os.makedirs(out, exist_ok=True)
    for n in q.split(','):                                                                  # prueba: nombre de hora
        vida(W, 1.0); poner_hora(W, hora([(0, n)], 0)); bombillos(W, lambda i: 1.0 if n in ('noche', 'ocaso') else 0.0); W.disco_o.location = {'alba': (8.0, 62, 10), 'tarde': (-8.5, 62, 10), 'ocaso': (-8.5, 62, 6)}.get(n, (0, 62, -30)); W.disco.inputs[0].default_value = (*lin('#ffe9b0' if n == 'alba' else '#ff9a4d'), 1); W.disco.inputs[1].default_value = 1.6; W.luna_o.location = (8.6, 62, 10.5) if n == 'noche' else (0, 62, -30)
        mariposas(W, 1, [((-1.2, -9.4, .9), .3, 0), ((1.4, -8, 1.0), .3, 2), ((-2.0, -5, 1.2), .4, 4), ((2.6, -6, 1.3), .4, 1)]); luciernagas(W, 1, 1.0 if n == 'noche' else 0)
        for o, x, y, z, i in W.letras: o.location = (x, y, z)
        for o, x, y, z, s, v, p in W.nubes: e = s * {'alba': 1, 'manana': .7, 'dia': .0001}.get(n, .45); o.scale = (e, e * .8, e * .55)
        a = sys.argv[6] if len(sys.argv) > 6 else 'poster'
        if a == 'poster': camara(W, (0, -25.0, 5.0), (0, 0, 5.15), 50, 2.8, 23.5)
        elif a == 'cabana': camara(W, (.4, -11.6, 2.3), (.05, 0, 2.0), 50, 2.0)
        elif a == 'gordo': camara(W, (2.75, -5.6, 1.6), (1.85, -1.2, 1.12), 58, 1.3)
        elif a == 'ventana': camara(W, (1.35, -3.6, 2.45), (1.55, 0, 2.28), 55, 1.3)
        elif a == 'flores': camara(W, (-1.6, -14.2, .55), (-1.2, -9.6, .05), 60, .9)
        W.sc.render.filepath = f'{out}/{a}-{n}.png'; t0 = time.time(); bpy.ops.render.render(write_still=True); print(a, n, '%.1f s' % (time.time() - t0), flush=True)
