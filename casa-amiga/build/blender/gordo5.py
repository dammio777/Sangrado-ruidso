# Gordo 5 — upgrade del Gordo en cuatro patas (gordo4): cabeza más grande, ojos más expresivos, mejillas blancas esponjadas,
# pechera que baja entre las patas con trazos en V, patas delanteras más gruesas, sentado más compacto, panza y patas blancas.
# (Base: gordo4 — malamute de Alaska en cuatro patas, cartoon en tinta, hecho con Blender + Python.)
# Arquitectura: UNA piel continua (cuerpo, cuello, patas y cola) sacada de un campo de distancias, deformada por un
# esqueleto propio (mezcla lineal de huesos en numpy); mechones de pelo como geometría real que nace de la piel;
# manchas como atributos por vértice definidos en la pose de reposo; contorno de tinta por casco invertido.
# Uso:  import gordo4 as G;  R = G.build();  G.apply(R, G.pose('saluda'));  G.render(R, 'salida.png')
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

AQUI = os.path.dirname(os.path.abspath(__file__))
TH = 0.0125                       # grosor del contorno de tinta
LUZ = np.array((-0.50, -0.58, 0.64)); LUZ = LUZ / np.linalg.norm(LUZ)
rad = math.radians


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def nsmooth(a, b, x):
    """smooth() para arreglos de numpy."""
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-12)


# ------------------------------------------------------------------ campo de distancias y mallado
def sd_elip(P, c, r, M=None):
    """Distancia (aproximada) a un elipsoide de centro c y radios r; M = giro opcional (3x3, local->mundo)."""
    q = P - np.asarray(c, float)
    if M is not None:
        q = q @ M
    r = np.asarray(r, float)
    k0 = np.linalg.norm(q / r, axis=1)
    k1 = np.linalg.norm(q / (r * r), axis=1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


def sd_cono(P, a, b, ra, rb):
    """Distancia a una cápsula de a a b con radios ra, rb."""
    a = np.asarray(a, float); b = np.asarray(b, float)
    ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0.0, 1.0)
    return np.linalg.norm(P - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t)


def smin(a, b, k):
    """Unión suave de dos distancias."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b + (a - b) * h - k * h * (1 - h)


def mallar(f, lo, hi, h):
    """Superficie f = 0 como malla de cuadros (surface nets). f recibe puntos (N,3) y da distancias (N,)."""
    lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    n = np.ceil((hi - lo) / h).astype(int) + 1
    ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
    X, Y, Z = np.meshgrid(ax[0], ax[1], ax[2], indexing='ij')
    P = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    F = np.concatenate([f(P[i:i + 400000]) for i in range(0, len(P), 400000)]).reshape(n)
    S = F < 0
    cx, cy, cz = n - 1
    esq = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    cnt = sum(S[i:cx + i, j:cy + j, k:cz + k].astype(np.int8) for i, j, k in esq)
    act = (cnt > 0) & (cnt < 8)
    ci, cj, ck = np.nonzero(act)
    idx = -np.ones((cx, cy, cz), np.int64)
    idx[ci, cj, ck] = np.arange(len(ci))
    # vértice de cada celda activa: promedio de los cruces por sus aristas
    acc = np.zeros((len(ci), 3)); num = np.zeros(len(ci))
    for a in range(8):
        for b in range(a + 1, 8):
            ea, eb = esq[a], esq[b]
            if sum(abs(ea[q] - eb[q]) for q in range(3)) != 1:
                continue
            Fa = F[ci + ea[0], cj + ea[1], ck + ea[2]]; Fb = F[ci + eb[0], cj + eb[1], ck + eb[2]]
            m = (Fa < 0) != (Fb < 0)
            t = Fa[m] / (Fa[m] - Fb[m])
            pa = np.stack([ci[m] + ea[0], cj[m] + ea[1], ck[m] + ea[2]], 1).astype(float)
            d = np.array(eb, float) - np.array(ea, float)
            acc[m] += pa + t[:, None] * d
            num[m] += 1
    V = lo + h * acc / num[:, None]
    # un cuadro por cada arista de la rejilla que cruza la superficie
    Q = []
    for axis in range(3):
        u, v = [(1, 2), (2, 0), (0, 1)][axis]
        sl = [slice(None)] * 3; sl2 = [slice(None)] * 3
        sl[axis] = slice(0, n[axis] - 1); sl2[axis] = slice(1, n[axis])
        sl[u] = sl2[u] = slice(1, n[u] - 1); sl[v] = sl2[v] = slice(1, n[v] - 1)
        A = S[tuple(sl)]; B = S[tuple(sl2)]
        e = np.nonzero(A != B)
        base = [e[0], e[1], e[2]]
        base[u] = base[u] + 1; base[v] = base[v] + 1

        def cel(du, dv):
            c = [base[0].copy(), base[1].copy(), base[2].copy()]
            c[u] = c[u] + du; c[v] = c[v] + dv
            return idx[c[0], c[1], c[2]]
        q = np.stack([cel(-1, -1), cel(0, -1), cel(0, 0), cel(-1, 0)], 1)
        ins = A[e]
        q[~ins] = q[~ins][:, ::-1]
        Q.append(q)
    return V, np.concatenate(Q)


def gradiente(f, P, e=1e-3):
    g = np.zeros_like(P)
    for i in range(3):
        d = np.zeros(3); d[i] = e
        g[:, i] = (f(P + d) - f(P - d)) / (2 * e)
    return g


def vecinos(nv, Q):
    """Pares de vértices vecinos (aristas) de una malla de cuadros o triángulos."""
    k = Q.shape[1]
    e = np.concatenate([np.stack([Q[:, i], Q[:, (i + 1) % k]], 1) for i in range(k)])
    e = np.unique(np.sort(e, 1), axis=0)
    return e


def suavizar(V, E, it=2, lam=0.5, fijo=None):
    V = V.copy()
    for _ in range(it):
        acc = np.zeros_like(V); num = np.zeros(len(V))
        np.add.at(acc, E[:, 0], V[E[:, 1]]); np.add.at(acc, E[:, 1], V[E[:, 0]])
        np.add.at(num, E[:, 0], 1); np.add.at(num, E[:, 1], 1)
        N = V + lam * (acc / np.maximum(num, 1)[:, None] - V)
        if fijo is not None:
            N[fijo] = V[fijo]
        V = N
    return V


def normales(V, F):
    """Normales por vértice (malla de cuadros o triángulos)."""
    if F.shape[1] == 4:
        fn = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]])
    else:
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N = np.zeros_like(V)
    for i in range(F.shape[1]):
        np.add.at(N, F[:, i], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]


# ------------------------------------------------------------------ materiales
def _mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    return m, nt, nt.nodes.new('ShaderNodeOutputMaterial')


def _zig(u):
    """Onda en zigzag (0..1) con dientes desiguales; la misma cuenta se hace en el material, por píxel."""
    tri = lambda x: np.abs(x - np.floor(x) - 0.5)
    return 1.24 * tri(u) + 0.76 * tri(u * 1.73 + 0.31)


def mat_piel(name, blanco=((1, 1, 1), (0.76, 0.77, 0.80)), negro=((0.040, 0.040, 0.044), (0.018, 0.018, 0.020)),
             gris=(0.27, 0.27, 0.29)):
    """Pelo. 'ink' = distancia con signo al borde de la mancha (> 0 oscuro). El borde se dentea aquí, por píxel:
    se le suma un zigzag sobre 'u' (coordenada que corre a lo largo del borde) con amplitud 'am'. Pegado al borde
    el negro aclara a gris. 'sh' (0..1) pasa de sombra a luz."""
    m, nt, out = _mat(name)
    N = nt.nodes.new

    def rgb(c):
        n = N('ShaderNodeRGB'); n.outputs[0].default_value = (c[0], c[1], c[2], 1); return n.outputs[0]

    def mix(fac, a, b):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'
        nt.links.new(fac, n.inputs[0]); nt.links.new(a, n.inputs[6]); nt.links.new(b, n.inputs[7])
        return n.outputs[2]

    def attr(nm):
        a = N('ShaderNodeAttribute'); a.attribute_name = nm; return a.outputs['Fac']

    def op(o, *args, clamp=False):
        n = N('ShaderNodeMath'); n.operation = o; n.use_clamp = clamp
        for i, a in enumerate(args):
            if isinstance(a, (int, float)):
                n.inputs[i].default_value = a
            else:
                nt.links.new(a, n.inputs[i])
        return n.outputs[0]
    u = attr('u')
    tri = lambda x: op('ABSOLUTE', op('SUBTRACT', op('FRACT', x), 0.5))
    zig = op('ADD', op('MULTIPLY', tri(u), 1.24), op('MULTIPLY', tri(op('MULTIPLY_ADD', u, 1.73, 0.31)), 0.76))
    val = op('MULTIPLY_ADD', attr('am'), op('SUBTRACT', zig, 0.5), attr('ink'))
    sh = attr('sh')
    cb = mix(sh, rgb(blanco[1]), rgb(blanco[0]))
    gr = op('MULTIPLY', op('SUBTRACT', 1.0, op('DIVIDE', val, 0.024), clamp=True), 0.55)
    cn = mix(gr, mix(sh, rgb(negro[1]), rgb(negro[0])), rgb(gris))
    em = N('ShaderNodeEmission')
    nt.links.new(mix(op('GREATER_THAN', val, 0.0), cb, cn), em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


def mat_toon(name, lit, shade, thr=0.02):
    """Sombreado plano a dos tonos según la normal (piezas rígidas pequeñas)."""
    m, nt, out = _mat(name)
    N = nt.nodes.new
    geo = N('ShaderNodeNewGeometry')
    dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = tuple(LUZ)
    nt.links.new(geo.outputs['Normal'], dot.inputs[0])
    gt = N('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = thr
    nt.links.new(dot.outputs['Value'], gt.inputs[0])
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs[6].default_value = (shade[0], shade[1], shade[2], 1); mx.inputs[7].default_value = (lit[0], lit[1], lit[2], 1)
    nt.links.new(gt.outputs[0], mx.inputs[0])
    em = N('ShaderNodeEmission')
    nt.links.new(mx.outputs[2], em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


def mat_flat(name, c):
    m, nt, out = _mat(name)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (c[0], c[1], c[2], 1)
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


def mat_outline(name, c=(0.006, 0.006, 0.006)):
    """Casco invertido: solo se ve la cara de atrás, que asoma como línea de tinta alrededor de la pieza."""
    m, nt, out = _mat(name)
    N = nt.nodes.new
    geo = N('ShaderNodeNewGeometry')
    em = N('ShaderNodeEmission'); em.inputs['Color'].default_value = (c[0], c[1], c[2], 1)
    tr = N('ShaderNodeBsdfTransparent')
    mx = N('ShaderNodeMixShader')
    nt.links.new(geo.outputs['Backfacing'], mx.inputs[0])
    nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m


def mat_shadow(name, alpha=0.30):
    m, nt, out = _mat(name)
    N = nt.nodes.new
    tc = N('ShaderNodeTexCoord')
    ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
    nt.links.new(tc.outputs['Object'], ln.inputs[0])
    mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs[1].default_value = 0.25; mr.inputs[2].default_value = 1.0
    mr.inputs[3].default_value = alpha; mr.inputs[4].default_value = 0.0
    nt.links.new(ln.outputs['Value'], mr.inputs[0])
    em = N('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.02, 0.02, 0.03, 1)
    tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader')
    nt.links.new(mr.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m


# ------------------------------------------------------------------ esqueleto (reposo: parado en cuatro patas, mira a -Y)
# Lados: L = -X, R = +X (como en el modelo anterior: es la izquierda/derecha de quien mira de frente).
PEL0 = np.array((0.0, 0.42, 0.78))        # pelvis
CHE0 = np.array((0.0, -0.26, 0.76))       # pecho
CUE0 = np.array((0.0, -0.38, 0.47))       # del pecho al centro del cráneo
CAB0 = CHE0 + CUE0
NB_L = np.array((0.0, -0.12, 0.14))       # base del cuello (local del pecho)
HOM = np.array((0.20, -0.36, 0.69))       # hombro (+X)
CODO0 = np.array((0.20, -0.25, 0.43))
PF0 = np.array((0.20, -0.36, 0.0))        # apoyo de la pata delantera
MUN_L = np.array((0.0, 0.06, 0.125))      # muñeca, local de la pata
CAD = np.array((0.20, 0.46, 0.70))        # cadera (+X)
ROD0 = np.array((0.215, 0.29, 0.43))
PB0 = np.array((0.215, 0.50, 0.0))        # apoyo de la pata trasera
TOB_L = np.array((0.0, 0.03, 0.075))      # tobillo, local de la pata
LMETA, CORV0 = 0.165, 76.0                # largo del metatarso y su ángulo de reposo sobre el piso
_tc, _tr = np.array((0.0, 0.68, 1.10)), 0.175
COLA0 = [np.array((0.085 * smooth(0.2, 1.0, i / 6), _tc[1] + _tr * math.cos(rad(a)), _tc[2] + _tr * math.sin(rad(a))))
         for i, a in enumerate((-90, -45, 0, 45, 90, 135, 175))]
NCOLA = len(COLA0) - 1
HUESOS = ['pel', 'bar', 'pec', 'cue', 'cab'] + [f'{a}{s}' for s in 'LR' for a in ('f1', 'f2', 'fp')] \
    + [f'{a}{s}' for s in 'LR' for a in ('b1', 'b2', 'b3', 'bp')] + [f'c{i}' for i in range(NCOLA)]
HI = {n: i for i, n in enumerate(HUESOS)}
SX = {'L': -1.0, 'R': 1.0}
HS = 1.14                                  # escala de la cabeza (más grande, como en la referencia)


def rot_zxy(yaw, pitch, roll):
    """Giro = Rz(yaw) · Rx(pitch) · Ry(roll), en grados (igual que la cabeza del modelo anterior)."""
    return np.array(Euler((rad(pitch), rad(roll), rad(yaw)), 'YXZ').to_matrix())


def m4(Rm=None, t=None):
    M = np.eye(4)
    if Rm is not None:
        M[:3, :3] = Rm
    if t is not None:
        M[:3, 3] = t
    return M


def _marco(y, xref):
    """Marco ortonormal con Y a lo largo del hueso y X lo más parecido posible a xref."""
    y = unit(y)
    x = xref - y * (xref @ y)
    if np.linalg.norm(x) < 1e-6:
        x = np.array((1.0, 0, 0)) - y * y[0]
    x = unit(x)
    return np.stack([x, y, np.cross(x, y)], 1)


def ik2(a, c, polo, L1, L2, alt=(1.0, 0.0, 0.0)):
    """Dos huesos de a a c; el codo apunta hacia 'polo'. Si no alcanza, los huesos se estiran (cartoon)."""
    ac = c - a
    d = max(np.linalg.norm(ac), 1e-6)
    u = ac / d
    st = max(1.0, d / ((L1 + L2) * 0.998))
    l1, l2 = L1 * st, L2 * st
    dd = max(d, abs(l1 - l2) + 1e-4)
    x = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd)
    h = math.sqrt(max(l1 * l1 - x * x, 0.0))
    pp = polo - u * (polo @ u)
    if np.linalg.norm(pp) < 1e-4:
        pp = np.asarray(alt, float) - u * (np.asarray(alt, float) @ u)
    pp = unit(pp)
    e = a + u * x + pp * h
    s = unit(np.cross(u, pp))
    M1 = m4(_marco(e - a, s), a); M1[:3, 1] *= st
    M2 = m4(_marco(c - e, s), e); M2[:3, 1] *= st
    return e, M1, M2


def _quat_arco(d0, d1):
    return np.array(Vector(d0).rotation_difference(Vector(d1)).to_matrix())


def esqueleto(P):
    """Pose -> matrices 4x4 de cada hueso (coordenadas de la raíz) y puntos útiles."""
    M = {}
    J = {}
    pel = np.array(P['pelvis'], float); che = np.array(P['chest'], float)
    Rs = _quat_arco(unit(CHE0 - PEL0), unit(che - pel))
    Rp = Rs @ rot_zxy(*P['pelvisRot'])
    Rc = Rs @ rot_zxy(*P['chestRot'])
    M['pel'] = m4(Rp, pel); M['pec'] = m4(Rc, che)
    qb = Matrix(Rp).to_quaternion().slerp(Matrix(Rc).to_quaternion(), 0.5)
    M['bar'] = m4(np.array(qb.to_matrix()), (pel + che) / 2)
    # cabeza y cuello
    cab = che + np.array(P['neck'], float) + np.array(P['headOff'], float)
    Rh = rot_zxy(*P['head'])
    M['cab'] = m4(Rh, cab)
    nb = che + Rc @ NB_L
    L0 = np.linalg.norm(CAB0 - (CHE0 + NB_L))
    Mn = m4(_marco(cab - nb, unit(Rc[:, 0] + Rh[:, 0])), nb)
    Mn[:3, 1] *= np.linalg.norm(cab - nb) / L0
    M['cue'] = Mn
    J['cab'] = cab
    # patas delanteras
    for s, sx in SX.items():
        mir = np.array((sx, 1.0, 1.0))
        hom = che + Rc @ ((HOM - CHE0) * mir)
        Mp = m4(rot_zxy(*P['pawRotF' + s]), np.array(P['pawF' + s], float))
        mun = Mp[:3, :3] @ MUN_L + Mp[:3, 3]
        polo = np.array((0.0, 1.0, 0.0)) + np.array(P['elbow' + s], float)
        e, M1, M2 = ik2(hom, mun, polo, L_F1, L_F2)
        M['f1' + s], M['f2' + s], M['fp' + s] = M1, M2, Mp
        J['hom' + s], J['codo' + s], J['mun' + s] = hom, e, mun
    # patas traseras
    for s, sx in SX.items():
        mir = np.array((sx, 1.0, 1.0))
        cad = pel + Rp @ ((CAD - PEL0) * mir)
        Mp = m4(rot_zxy(*P['pawRotB' + s]), np.array(P['pawB' + s], float))
        a = rad(P['hock' + s])
        tob = Mp[:3, :3] @ TOB_L + Mp[:3, 3]
        cor = tob + Mp[:3, :3] @ np.array((0.0, math.cos(a), math.sin(a))) * LMETA
        polo = np.array((0.0, -1.0, 0.25)) + np.array(P['knee' + s], float)
        k, M1, M2 = ik2(cad, cor, polo, L_B1, L_B2)
        M3 = m4(_marco(tob - cor, Mp[:3, 0]), cor)
        M['b1' + s], M['b2' + s], M['b3' + s], M['bp' + s] = M1, M2, M3, Mp
        J['cad' + s], J['rod' + s], J['cor' + s] = cad, k, cor
    # cola: la base sigue a la pelvis en posición; su orientación va en ejes de la raíz
    wag, curl = P['tail']
    Mb = m4(rot_zxy(*P['tailBase']), pel + Rp @ (COLA0[0] - PEL0))
    for i in range(NCOLA):
        A = COLA_A[i]
        if i == 0:
            Mi = Mb @ m4(Rm=np.array(Euler((0, 0, rad(wag * 0.6))).to_matrix())) @ m4(A[:3, :3])
        else:
            rel = np.linalg.inv(COLA_A[i - 1]) @ A
            Mi = M[f'c{i - 1}'] @ rel @ m4(Rm=np.array(Euler((rad(curl), 0, rad(wag * 0.25))).to_matrix()))
        M[f'c{i}'] = Mi
    return M, J


def _reposo():
    """Longitudes y matrices de reposo (se calculan con la misma función que las poses)."""
    global L_F1, L_F2, L_B1, L_B2, COLA_A, REPOSO, REPOSO_I
    L_F1 = np.linalg.norm(CODO0 - HOM); L_F2 = np.linalg.norm(PF0 + MUN_L - CODO0)
    a = rad(CORV0)
    cor0 = PB0 + TOB_L + np.array((0.0, math.cos(a), math.sin(a))) * LMETA
    L_B1 = np.linalg.norm(ROD0 - CAD); L_B2 = np.linalg.norm(cor0 - ROD0)
    COLA_A = [m4(_marco(COLA0[i + 1] - COLA0[i], np.array((1.0, 0, 0))), COLA0[i]) for i in range(NCOLA)]
    REPOSO, _ = esqueleto(DEF)
    REPOSO_I = {k: np.linalg.inv(v) for k, v in REPOSO.items()}


# ------------------------------------------------------------------ piel: campo de distancias del cuerpo
def _prims():
    """Piezas del cuerpo en reposo: (hueso, tipo, datos, k de unión suave). Se funden en una sola piel."""
    J = esqueleto(DEF)[1]
    L = [('pec', 'e', ((0, -0.25, 0.790), (0.325, 0.340, 0.280)), 0.08),
         ('pec', 'e', ((0, -0.46, 0.77), (0.235, 0.200, 0.235)), 0.10),
         ('bar', 'e', ((0, 0.10, 0.800), (0.265, 0.360, 0.225)), 0.10),
         ('pel', 'e', ((0, 0.44, 0.790), (0.285, 0.300, 0.265)), 0.10),
         ('cue', 'c', ((0, -0.38, 0.93), (0, -0.56, 1.13), 0.365, 0.310), 0.10),
         ('pec', 'e', ((0, -0.31, 0.88), (0.430, 0.310, 0.250)), 0.10),
         ('cab', 'e', (CAB0 + (0, 0.05, -0.03), (0.215, 0.215, 0.215)), 0.08),
         ('pec', 'e', ((0, -0.40, 0.58), (0.255, 0.175, 0.250)), 0.10)]          # pechera esponjada que baja entre las patas
    for s, sx in SX.items():
        m = np.array((sx, 1, 1))
        hom, codo, mun = J['hom' + s], J['codo' + s], J['mun' + s]
        L += [('f1' + s, 'c', (hom + (0, 0, 0.02), codo, 0.192, 0.146), 0.07),
              ('f2' + s, 'c', (codo, mun, 0.128, 0.116), 0.05),
              ('fp' + s, 'e', (PF0 * m + (0, -0.012, 0.078), (0.126, 0.152, 0.086)), 0.03)]
        cad, rod, cor = J['cad' + s], J['rod' + s], J['cor' + s]
        tob = PB0 * m + TOB_L
        L += [('b1' + s, 'c', (cad + (0, -0.02, 0.0), rod, 0.235, 0.165), 0.08),
              ('b2' + s, 'c', (rod, cor, 0.112, 0.076), 0.06),
              ('b3' + s, 'c', (cor, tob, 0.074, 0.072), 0.04),
              ('bp' + s, 'e', (PB0 * m + (0, -0.03, 0.068), (0.100, 0.134, 0.076)), 0.03)]
    rc = [0.125, 0.165, 0.185, 0.185, 0.165, 0.130, 0.075]
    for i in range(NCOLA):
        L.append((f'c{i}', 'c', (COLA0[i], COLA0[i + 1], rc[i], rc[i + 1]), 0.05))
    return L


def _dist_prims(L, P):
    D = []
    for _, tipo, dat, _ in L:
        D.append(sd_elip(P, *dat) if tipo == 'e' else sd_cono(P, *dat))
    return D


def _campo(L, piso=True):
    def f(P):
        D = _dist_prims(L, P)
        d = D[0]
        for (_, _, _, k), di in zip(L[1:], D[1:]):
            d = smin(d, di, k)
        return np.maximum(d, 0.004 - P[:, 2]) if piso else d   # plantas planas sobre el piso
    return f


def _pesos(L, P, tau=0.035, HI=None):
    """Pesos de cada punto: reparto suave según qué pieza del cuerpo lo tiene más adentro."""
    HI = HI or globals()['HI']
    D = np.stack(_dist_prims(L, P), 1)
    D = D - D.min(1, keepdims=True)
    E = np.exp(-D / tau)
    W = np.zeros((len(P), len(HI)))
    for j, (h, _, _, _) in enumerate(L):
        W[:, HI[h]] += E[:, j]
    return W / W.sum(1, keepdims=True)


class Piel:
    """Malla que se deforma con los huesos. Guarda la pose de reposo y escribe los vértices en cada cuadro.
    Los mechones blancos sobre pelo blanco solo se asoman cerca del contorno (según la cámara): así el borde
    queda dentado sin llenar de rayas el interior. V = Vesc + k·D, con k por mechón."""

    def __init__(self, R, name, V, F, W, parent, mat, ink=None, u=None, am=None, NS=None, grosor=None, D=None,
                 mech=None, ao=None, kmin=None):
        n = len(V)
        self.n = n
        self.D = None if D is None else D.astype(np.float32)
        V0 = V if D is None else V - D
        self.V0 = np.concatenate([V0, np.ones((n, 1))], 1).astype(np.float32)
        self.N0 = normales(V, F).astype(np.float32)
        self.NS0 = (self.N0 if NS is None else NS).astype(np.float32)
        self.W = W.astype(np.float32)
        self.gro = (np.ones(n) if grosor is None else grosor).astype(np.float32)[:, None] * TH
        self.ao = None if ao is None else ao.astype(np.float32)
        self.vista = None                            # función(cam) -> factor del grosor del contorno por vértice
        if mech is not None:                         # mech: índice de mechón por vértice (-1 = piel)
            self.es_m = mech >= 0
            self.mi = mech[self.es_m]
            self.raiz = np.array([np.nonzero(mech == t)[0][0] for t in range(mech.max() + 1)])
            self.kmin = np.zeros(len(self.raiz), np.float32) if kmin is None else kmin.astype(np.float32)
        me = bpy.data.meshes.new(name)
        k = F.shape[1]
        FF = np.concatenate([F, F[:, ::-1] + n])
        me.vertices.add(2 * n); me.loops.add(len(FF) * k); me.polygons.add(len(FF))
        me.polygons.foreach_set('loop_start', np.arange(len(FF)) * k)
        me.polygons.foreach_set('loop_total', np.full(len(FF), k))
        me.loops.foreach_set('vertex_index', FF.ravel())
        me.vertices.foreach_set('co', np.concatenate([V, V]).ravel())
        me.update(calc_edges=True)
        me.polygons.foreach_set('use_smooth', np.ones(len(FF), bool))
        me.materials.append(mat); me.materials.append(R.M_OUT)
        me.polygons.foreach_set('material_index', np.concatenate([np.zeros(len(F), int), np.ones(len(F), int)]))
        for nm, val in (('ink', ink), ('u', u), ('am', am), ('sh', None)):
            a = me.attributes.new(nm, 'FLOAT', 'POINT')
            v = np.zeros(n) - (1.0 if nm == 'ink' else 0.0) if val is None else val
            a.data.foreach_set('value', np.concatenate([v, v]).astype(np.float32))
        self.me = me
        self.ob = bpy.data.objects.new(name, me)
        R.col.objects.link(self.ob)
        self.ob.parent = parent
        self.buf = np.zeros((2 * n, 3), np.float32)
        self.sh = np.zeros(2 * n, np.float32)
        R.parts[name] = self.ob

    def deforma(self, K, luz, cam=None, S=None, piso=None, kglobal=None):
        """K: (huesos, 3, 4) matrices de piel; luz y cam (posición de la cámara) en coordenadas locales."""
        B = (self.W @ K.reshape(len(K), 12)).reshape(self.n, 3, 4)
        V0 = self.V0
        gro = self.gro if self.vista is None else self.gro * self.vista(cam)[:, None]
        NS = np.einsum('vab,vb->va', B[:, :, :3], self.NS0)
        NS /= np.maximum(np.linalg.norm(NS, axis=1, keepdims=True), 1e-9)
        if self.D is not None:
            r = self.raiz
            pr = np.einsum('vab,vb->va', B[r], V0[r])
            v = cam.astype(np.float32) - pr
            v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
            c = (NS[r] * v).sum(1)
            t = np.clip((0.80 - c) / 0.32, 0.0, 1.0)
            k = np.maximum(self.kmin, t * t * (3 - 2 * t))
            if kglobal is not None:
                k = k * kglobal
            kv = k[self.mi][:, None]
            V0 = V0.copy(); V0[self.es_m, :3] += kv * self.D[self.es_m]
            gro = gro.copy(); gro[self.es_m] *= np.minimum(1.0, kv * 1.5)
        P = np.einsum('vab,vb->va', B, V0)
        N = np.einsum('vab,vb->va', B[:, :, :3], self.N0)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        H = P + N * gro
        if S is not None:
            P = P * S; H = H * S
        if piso is not None:
            np.maximum(P[:, 2], piso, out=P[:, 2]); np.maximum(H[:, 2], piso - 0.5 * TH, out=H[:, 2])
        self.buf[:self.n] = P; self.buf[self.n:] = H
        self.caja = (self.buf.min(0), self.buf.max(0))
        d = NS @ luz.astype(np.float32)
        t = np.clip((d + 0.60) / 0.55, 0.0, 1.0)
        t = t * t * (3 - 2 * t)
        if self.ao is not None:
            t = t * self.ao
        self.sh[:self.n] = t
        self.me.vertices.foreach_set('co', self.buf.ravel())
        self.me.attributes['sh'].data.foreach_set('value', self.sh)
        self.me.update()
        return P


# ------------------------------------------------------------------ mechones
NR, NSG = 5, 6                                     # anillos y lados de cada mechón
_MS = np.array((0.0, 0.16, 0.36, 0.58, 0.80))       # posición de los anillos a lo largo
_MR = np.array((1.0, 0.94, 0.72, 0.47, 0.22))       # ancho relativo en cada anillo


def siembra(V, radio, rng, mask=None):
    """Elige vértices separados al menos radio[i] entre sí (muestreo de Poisson sobre la malla)."""
    orden = rng.permutation(len(V))
    if mask is not None:
        orden = orden[mask[orden]]
    h = 0.12
    celdas = {}
    ok = []
    for i in orden:
        p = V[i]; r = radio[i]
        c = (int(p[0] // h), int(p[1] // h), int(p[2] // h))
        libre = True
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for j in celdas.get((c[0] + dx, c[1] + dy, c[2] + dz), ()):
                        q = V[j]
                        if (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2 < (0.5 * (r + radio[j])) ** 2:
                            libre = False; break
                    if not libre: break
                if not libre: break
            if not libre: break
        if libre:
            celdas.setdefault(c, []).append(i); ok.append(i)
    return np.array(ok)


def mechones(p, n, f, L, w, alza, curva=0.18, plano=0.36):
    """Mechones puntiagudos: p raíz, n normal de la piel, f dirección del pelo (tangente), L largo, w ancho,
    alza = ángulo sobre la piel (rad). Devuelve vértices (T, NV, 3), caras (de un mechón) y D (para esconderlo)."""
    T = len(p)
    f = f - n * (f * n).sum(1, keepdims=True)
    f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9)
    b = np.cross(n, f)
    ca, sa = np.cos(alza)[:, None], np.sin(alza)[:, None]
    e1 = f * ca + n * sa
    e3 = n * ca - f * sa
    t = (w * plano)[:, None]
    base = p - n * np.minimum(t * 0.6, 0.02) - e1 * (L[:, None] * 0.10)
    ang = 2 * np.pi * np.arange(NSG) / NSG
    V = np.zeros((T, NR * NSG + 1, 3))
    for i in range(NR):
        s = _MS[i]
        c = base + e1 * (L[:, None] * s) - n * (L[:, None] * curva * s * s)
        for j in range(NSG):
            V[:, i * NSG + j] = c + b * (w[:, None] * 0.5 * _MR[i] * math.cos(ang[j])) + e3 * (t * _MR[i] * math.sin(ang[j]))
    V[:, -1] = base + e1 * L[:, None] - n * (L[:, None] * curva)
    F = []
    for i in range(NR - 1):
        for j in range(NSG):
            j2 = (j + 1) % NSG
            F.append((i * NSG + j, i * NSG + j2, (i + 1) * NSG + j2))
            F.append((i * NSG + j, (i + 1) * NSG + j2, (i + 1) * NSG + j))
    for j in range(NSG):
        F.append(((NR - 1) * NSG + j, (NR - 1) * NSG + (j + 1) % NSG, NR * NSG))
    esc = (p - n * 0.035)[:, None, :]
    return V, np.array(F), V - esc


_MGV = np.concatenate([np.repeat((1.0, 1.0, 1.0, 0.9, 0.75), NSG), [0.5]])   # contorno más fino hacia la punta


def _peluda(R, name, V, Q, W, parent, inkf, Lp, flujo, seed, uf, am, dens=0.5, alza=(16, 30), ancho=(0.40, 0.52),
            curva=0.18, grosor=None, ao=None, largo=1.0, fijo=None):
    """Arma una Piel con sus mechones. inkf(P) -> campo de manchas (> 0 oscuro); uf(P) -> coordenada del zigzag del
    borde; am = hondura de los dientes; Lp largo del pelo por vértice; flujo(p, n) -> dirección del pelo.
    Los mechones solo se asoman cerca del contorno (dan la silueta dentada sin rayar el interior)."""
    N = normales(V, Q)
    g = gradiente(inkf, V, 4e-3)
    g = g - N * (g * N).sum(1, keepdims=True)
    ink = np.clip(inkf(V) / np.maximum(np.linalg.norm(g, axis=1), 0.05), -0.3, 0.3)     # ≈ distancia al borde
    u = uf(V)
    rng = np.random.default_rng(seed)
    sel = siembra(V, np.where(Lp > 0.02, Lp * dens, 9.0), rng, mask=Lp > 0.04)
    T = len(sel)
    p, n = V[sel], N[sel]
    fl = flujo(p, n) + rng.normal(0, 0.10, (T, 3))
    wm = Lp[sel] * rng.uniform(ancho[0], ancho[1], T)
    Lm = Lp[sel] * rng.uniform(0.75, 1.30, T) * largo
    al = rng.uniform(alza[0], alza[1], T) - 14.0 * np.maximum(n[:, 2], 0)     # más echados sobre el lomo
    if fijo is not None:
        al = al - 12.0 * fijo(p)                                             # y sobre la pechera
    MV, MF, MD = mechones(p, n, fl, Lm, wm, np.radians(al), curva, plano=0.5)
    nv = MV.shape[1]
    Ft = (MF[None] + (np.arange(T) * nv)[:, None, None]).reshape(-1, 3) + len(V)
    Fq = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    inkm = np.where(ink[sel] + am[sel] * (_zig(u[sel]) - 0.5) > 0, 1.0, -1.0)      # el mechón toma el color de su raíz
    g0 = np.ones(len(V)) if grosor is None else grosor
    z = np.zeros(T * nv)
    pl = Piel(R, name, np.concatenate([V, MV.reshape(-1, 3)]), np.concatenate([Fq, Ft]),
              np.concatenate([W, np.repeat(W[sel], nv, 0)]), parent, R.M_FUR,
              ink=np.concatenate([ink, np.repeat(inkm, nv)]), u=np.concatenate([u, z]), am=np.concatenate([am, z]),
              NS=np.concatenate([N, np.repeat(n, nv, 0)]), D=np.concatenate([np.zeros_like(V), MD.reshape(-1, 3)]),
              mech=np.concatenate([np.full(len(V), -1), np.repeat(np.arange(T), nv)]),
              grosor=np.concatenate([g0, np.tile(_MGV, T)]),
              kmin=None if fijo is None else np.where((inkm < 0) & (rng.random(T) < fijo(p)), 0.85, 0.0),
              ao=None if ao is None else np.concatenate([ao, np.repeat(ao[sel], nv)]))
    print(name, len(V), 'vértices,', T, 'mechones')
    return pl, N, sel


# ------------------------------------------------------------------ piezas rígidas (ojos, nariz, orejas, almohadillas…)
class Rig:
    pass


def empty(R, name, parent, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    R.col.objects.link(e)
    e.parent = parent
    e.location = loc
    R.parts[name] = e
    return e


def _finish(R, name, bm, mat, parent, loc=(0, 0, 0), q=None, outline=TH):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    R.col.objects.link(ob)
    me.materials.append(mat)
    ob.parent = parent
    ob.location = loc
    ob.rotation_mode = 'QUATERNION'
    if q is not None:
        ob.rotation_quaternion = q
    if outline:
        me.materials.append(R.M_OUT)
        md = ob.modifiers.new('tinta', 'SOLIDIFY')
        md.thickness = outline; md.offset = 1.0; md.use_rim = False
        md.use_flip_normals = True; md.material_offset = 1; md.use_quality_normals = True
    R.parts[name] = ob
    return ob


def ellipsoid(R, name, radii, mat, parent, loc=(0, 0, 0), q=None, seg=32, ring=16, shape=None, **kw):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2]))
        if shape:
            v.co = shape(v.co)
    return _finish(R, name, bm, mat, parent, loc, q, **kw)


def lathe(R, name, prof, L, mat, parent, loc=(0, 0, 0), q=None, flat=1.0, bend=0.0, n=18, seg=20, hueco=0.0, **kw):
    """Sólido de revolución sobre Z local (orejas, mechoncitos). prof(t)->radio, t en 0..1.
    hueco > 0 aplana la cara de adelante (-Y), como el pabellón de una oreja."""
    bm = bmesh.new()
    rings = []
    for i in range(n + 1):
        t = i / n
        r = max(prof(t), 1e-4)
        z = L * t
        bx = bend * L * t * t
        if i == 0 or i == n:
            rings.append([bm.verts.new((bx, 0, z))])
        else:
            ring = []
            for k in range(seg):
                a = 2 * math.pi * k / seg
                y = flat * r * math.sin(a)
                if hueco and y < 0:
                    y *= 1 - hueco * (1 - abs(math.cos(a)))
                ring.append(bm.verts.new((bx + r * math.cos(a), y, z)))
            rings.append(ring)
    for i in range(n):
        a, b = rings[i], rings[i + 1]
        for k in range(seg):
            k2 = (k + 1) % seg
            if len(a) == 1:
                bm.faces.new((a[0], b[k2], b[k]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[k2], b[0]))
            else:
                bm.faces.new((a[k], a[k2], b[k2], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(R, name, bm, mat, parent, loc, q, **kw)


def aim(d, up='Y'):
    return Vector(d).normalized().to_track_quat('Z', up)


def line(R, name, pts, r, parent, mat=None, loc=(0, 0, 0), q=None, sub=6, punta=0.55):
    """Trazo de tinta: tubo fino que pasa por los puntos (suavizado Catmull-Rom), más fino en las puntas."""
    P = [Vector(p) for p in pts]
    P = [P[0]] + P + [P[-1]]
    cur = []
    for i in range(1, len(P) - 2):
        for s in range(sub):
            t = s / sub
            a, b, c, d = P[i - 1], P[i], P[i + 1], P[i + 2]
            cur.append(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    cur.append(P[-2])
    seg = 8
    bm = bmesh.new()
    rings = []
    u = None
    for i, p in enumerate(cur):
        T = (cur[min(i + 1, len(cur) - 1)] - cur[max(i - 1, 0)]).normalized()
        if u is None:
            ref = Vector((0, 0, 1)) if abs(T.z) < 0.9 else Vector((1, 0, 0))
            u = (ref - T * ref.dot(T)).normalized()
        u = (u - T * u.dot(T)).normalized()
        w = T.cross(u)
        k = i / (len(cur) - 1)
        rr = r * (punta + (1 - punta) * math.sin(math.pi * min(1, max(0, k))) ** 0.5)
        rings.append([bm.verts.new(p + rr * (math.cos(2 * math.pi * j / seg) * u + math.sin(2 * math.pi * j / seg) * w))
                      for j in range(seg)])
    c0 = bm.verts.new(cur[0]); c1 = bm.verts.new(cur[-1])
    for i in range(len(rings) - 1):
        for j in range(seg):
            j2 = (j + 1) % seg
            bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
    for j in range(seg):
        j2 = (j + 1) % seg
        bm.faces.new((c0, rings[0][j2], rings[0][j])); bm.faces.new((c1, rings[-1][j], rings[-1][j2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(R, name, bm, mat or R.M_INK, parent, loc, q, outline=0)


def sobre(f, x, z, out=0.0, y0=-0.75, y1=0.3):
    """Primer punto de la superficie f = 0 entrando de frente (desde -Y) por (x, z), y su normal."""
    ys = np.linspace(y0, y1, 106)
    P = np.stack([np.full_like(ys, x), ys, np.full_like(ys, z)], 1)
    d = f(P)
    i = int(np.argmax(d < 0))
    a, b = (ys[i - 1], ys[i]) if i > 0 else (y0, y0)
    for _ in range(18):
        m = 0.5 * (a + b)
        if f(np.array([[x, m, z]]))[0] < 0:
            b = m
        else:
            a = m
    p = np.array([x, 0.5 * (a + b), z])
    n = unit(gradiente(f, p[None])[0])
    return Vector(p + n * out), Vector(n)


# ------------------------------------------------------------------ cuerpo: manchas, pelo y piel
def _bulto(x, c, w):
    return np.exp(-((x - c) / w) ** 2)


def ink_cuerpo(P):
    """Manchas del cuerpo en reposo (> 0 = pelo oscuro): lomo y hombros negros, pechera, panza y patas blancas,
    muslo oscuro por fuera y cola negra por encima."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    ax = np.abs(x)
    # lomo: por encima de una línea que baja en el hombro y en el muslo
    zb = 0.705 - 0.13 * _bulto(y, -0.33, 0.13) - 0.28 * _bulto(y, 0.50, 0.16) * nsmooth(0.13, 0.23, ax)
    lomo = z - zb
    # pecho y cuello, en ángulos alrededor del centro del pecho (acimut 0 = frente, elevación + = arriba)
    v = P - np.array((0.0, -0.26, 0.76))
    fi = np.degrees(np.arctan2(ax, -v[:, 1]))
    el = np.degrees(np.arctan2(v[:, 2], np.hypot(x, v[:, 1])))
    es = -27.0 + 130.0 * nsmooth(62.0, 22.0, fi) ** 1.5         # borde del negro: sube hacia el frente (garganta blanca)
    frente = (el - es) / 60.0
    ec = -26.0 + 1.15 * (fi - 8.0)                           # galón en V: punta cerca del centro, sube hacia los hombros
    atras = (y + 0.38) * 0.79 + (z - 0.90) * 0.62          # detrás del eje del cuello: nuca y lados oscuros
    pecho = np.maximum(frente, (atras - 0.03) * 3.0)
    k = nsmooth(-0.02, -0.22, y)                                 # del lomo (atrás) al pecho (adelante)
    f = lomo * (1 - k) + pecho * k
    # patas blancas de la mitad para abajo; pantalón blanco por detrás del muslo
    f = np.minimum(f, (z - 0.50) * 2.0)
    f = np.where((y > 0.30) & (z < 0.95), np.minimum(f, 0.62 - y + 0.5 * (z - 0.6)), f)
    # cola: negra por el lado de afuera del rizo, blanca por dentro y en la punta
    c = P - np.array((0.0, _tc[1], _tc[2]))
    rr = np.hypot(c[:, 1], c[:, 2])
    ang = np.degrees(np.arctan2(c[:, 2], c[:, 1]))               # -90 en la base, 90 arriba, 180 punta
    cola = (_tr + 0.035 - rr) * 6.0 - 1.5 * nsmooth(120.0, 165.0, np.where(ang < -120, ang + 360, ang))
    kc = _kcola(P)
    return f * (1 - kc) + cola * kc


def _pelo_cuerpo(V, N, W):
    """Largo del pelo en cada punto de la piel (0 = sin mechones)."""
    w = lambda *hs: sum(W[:, HI[h]] for h in hs)
    L = np.full(len(V), 0.15)
    L = L + 0.07 * w('cue') + 0.04 * w('pec') * nsmooth(0.0, -0.6, N[:, 1])
    L = L + 0.05 * w('b1L', 'b1R') * nsmooth(-0.2, 0.5, N[:, 1])
    f2 = w('f2L', 'f2R'); b2 = w('b2L', 'b2R')
    L = L * (1 - f2) + f2 * 0.12 * nsmooth(0.1, 0.6, N[:, 1])
    L = L * (1 - b2) + b2 * 0.12 * nsmooth(0.0, 0.6, N[:, 1])
    L = L * (1 - nsmooth(0.3, 0.6, w('fpL', 'fpR', 'bpL', 'bpR', 'b3L', 'b3R')))
    cola = w(*[f'c{i}' for i in range(NCOLA)])
    L = L * (1 - cola) + cola * 0.19
    L = L * (1 - nsmooth(0.4, 0.8, W[:, HI['cab']]))
    L[V[:, 2] < 0.10] = 0
    return L


def _kcola(P):
    k = nsmooth(0.62, 0.74, P[:, 1]) * nsmooth(0.86, 0.96, P[:, 2]) + nsmooth(1.00, 1.08, P[:, 2]) * nsmooth(0.30, 0.45, P[:, 1])
    return np.clip(k, 0, 1)


def u_cuerpo(P):
    """Coordenada del zigzag: constante a lo largo del pelo (que cae hacia atrás), así los dientes siguen al pelo."""
    u = ((P[:, 1] + 0.5 * P[:, 2]) / 1.118 + 0.8 * np.abs(P[:, 0])) / 0.058
    c = P - np.array((0.0, _tc[1], _tc[2]))
    ang = np.degrees(np.arctan2(c[:, 2], c[:, 1]))
    kc = _kcola(P)
    return u * (1 - kc) + np.where(ang < -120, ang + 360, ang) / 15.0 * kc


def _hacer_cuerpo(R):
    L = _prims()
    f = _campo(L)
    V, Q = mallar(f, (-0.64, -1.00, -0.04), (0.64, 1.08, 1.62), 0.02)
    E = vecinos(len(V), Q)
    V = suavizar(V, E, 2, 0.5)
    for _ in range(2):                                  # vuelve a pegar los vértices a la superficie
        d = f(V); g = gradiente(f, V)
        V = V - g * (d / np.maximum((g * g).sum(1), 1e-9))[:, None]
    W = _pesos(L, V)
    W = suavizar(W, E, 3, 0.5)
    W /= W.sum(1, keepdims=True)
    N = normales(V, Q)
    Lp = _pelo_cuerpo(V, N, W)
    cola = sum(W[:, HI[f'c{i}']] for i in range(NCOLA))

    def flujo(p, n):
        fl = np.tile(np.array((0.0, 0.5, -1.0)), (len(p), 1))
        c = p - np.array((0.0, _tc[1], _tc[2]))                  # en la cola el pelo va hacia la punta y hacia afuera
        a = np.arctan2(c[:, 2], c[:, 1])
        tg = np.stack([np.sign(p[:, 0] - 0.04) * 0.25, -np.sin(a), np.cos(a)], 1) + 0.6 * n
        kc = _kcola(p)[:, None]
        return fl * (1 - kc) + tg * kc
    am = 0.30 * np.clip(_pelo_cuerpo(V, N, W), 0.05, 0.20)
    R.piel, N, sel = _peluda(R, 'piel', V, Q, W, R.root, ink_cuerpo, Lp, flujo, 7, u_cuerpo, am, dens=0.42, alza=(26, 42),
                             curva=0.18, ancho=(0.56, 0.72), largo=0.78,
                             fijo=lambda p: 0.45 * nsmooth(-0.45, -0.58, p[:, 1]) * nsmooth(0.50, 0.60, p[:, 2]) * nsmooth(1.05, 0.95, p[:, 2]))
    R.cuerpo = dict(V=V, Q=Q, E=E, W=W, f=f, N=N, L=L, sel=sel)


def sigue(R, h):
    """Vacío que sigue a un hueso: lo que cuelgue de él se define en coordenadas de reposo."""
    if h not in R.sig:
        R.sig[h] = empty(R, 'sig_' + h, R.root)
    return R.sig[h]


def _pegar(f, P, out=0.0):
    """Lleva los puntos a la superficie f = 0 y los separa 'out' hacia afuera."""
    P = np.array(P, float)
    for _ in range(4):
        d = f(P); g = gradiente(f, P)
        P = P - g * (d / np.maximum((g * g).sum(1), 1e-9))[:, None]
    g = gradiente(f, P)
    return P + g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9) * out


def _hacer_patas(R):
    """Rayitas de los dedos y almohadillas negras (piezas rígidas que siguen al hueso de cada pata)."""
    f = R.cuerpo['f']
    R.pads = {}
    for s, sx in SX.items():
        for pre, base, off, rd, k in (('f', PF0, (0, -0.012, 0.076), (0.118, 0.148, 0.084), 1.06),
                                      ('b', PB0, (0, -0.03, 0.068), (0.100, 0.134, 0.076), 0.93)):
            e = sigue(R, pre + 'p' + s)
            c = base * np.array((sx, 1, 1)) + np.array(off)
            for j, dx in enumerate((-0.037, 0.037)):
                kx = math.sqrt(1 - (dx / rd[0]) ** 2)
                pts = [c + np.array((dx * (1 + 0.3 * math.sin(rad(el))), -rd[1] * kx * math.cos(rad(el)), rd[2] * kx * math.sin(rad(el))))
                       for el in (-30, -4, 24, 50)]
                line(R, f'dedo_{pre}{s}{j}', [tuple(p) for p in _pegar(f, pts, 0.002)], 0.0065, e, punta=0.4)
            obs = []
            for j, (px, py, rx, ry) in enumerate(((0, 0.030, 0.046, 0.040), (-0.026, -0.058, 0.020, 0.026), (0.026, -0.058, 0.020, 0.026),
                                                  (-0.062, -0.018, 0.018, 0.024), (0.062, -0.018, 0.018, 0.024))):
                px, py, rx, ry = px * k, py * k, rx * k, ry * k
                z = c[2] - rd[2] * math.sqrt(max(1 - (px / rd[0]) ** 2 - (py / rd[1]) ** 2, 0.05))
                n = Vector((px / rd[0] ** 2, py / rd[1] ** 2, (z - c[2]) / rd[2] ** 2)).normalized()
                obs.append(ellipsoid(R, f'pad_{pre}{s}{j}', (rx, ry, 0.008), R.M_EYE, e, (c[0] + px, c[1] + py, max(z, 0.004) - 0.002),
                                     n.to_track_quat('-Z', 'Y'), seg=16, ring=8, outline=0))
            R.pads[pre + 'p' + s] = obs


def _hacer_pecho(R):
    """Trazos en V del pelo de la pechera (como en el dibujo de referencia)."""
    f = R.cuerpo['f']
    e = sigue(R, 'pec')
    for j, (z, w) in enumerate(((0.74, 0.085), (0.63, 0.105), (0.52, 0.090))):
        for sx in (-1, 1):
            pts = [sobre(f, sx * x, zz, 0.003)[0] for x, zz in ((w, z + 0.045), (w * 0.55, z + 0.018), (0.012, z - 0.012))]
            line(R, f'pecho_v{j}{sx}', [tuple(p) for p in pts], 0.0058, e, punta=0.45)


def _hacer_sombra(R):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, cap_tris=True, segments=48, radius=1.0)
    R.shadow = _finish(R, 'sombra', bm, R.M_SHD, None, outline=0)
    R.shadow.rotation_mode = 'XYZ'
    R.shd_alfa = [n for n in R.M_SHD.node_tree.nodes if n.type == 'MAP_RANGE'][0].inputs[3]


def mat_panuelo(name, img):
    """Tela blanca con el logo en tinta (la textura se pega con el atributo 'luv')."""
    m, nt, out = _mat(name)
    N = nt.nodes.new
    sh = N('ShaderNodeAttribute'); sh.attribute_name = 'sh'
    mb = N('ShaderNodeMix'); mb.data_type = 'RGBA'
    mb.inputs[6].default_value = (0.76, 0.77, 0.80, 1); mb.inputs[7].default_value = (1, 1, 1, 1)
    nt.links.new(sh.outputs['Fac'], mb.inputs[0])
    col = mb.outputs[2]
    if img is not None:
        at = N('ShaderNodeAttribute'); at.attribute_name = 'luv'
        tex = N('ShaderNodeTexImage'); tex.image = img; tex.extension = 'CLIP'; tex.interpolation = 'Cubic'
        nt.links.new(at.outputs['Vector'], tex.inputs['Vector'])
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (0.012, 0.012, 0.014, 1)
        nt.links.new(tex.outputs['Alpha'], mx.inputs[0]); nt.links.new(col, mx.inputs[6])
        col = mx.outputs[2]
    em = N('ShaderNodeEmission')
    nt.links.new(col, em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


PAN_N, PAN_0 = unit((0.0, -0.342, 0.940)), np.array((0.0, -0.42, 1.07))     # plano inclinado del cuello del pañuelo
PAN_B, PAN_H, PAN_W = 0.045, 0.47, 0.46                                     # media banda, alto y medio ancho del triángulo


def _reg_panuelo(P):
    """> 0 dentro del pañuelo: banda alrededor del cuello y triángulo que cuelga sobre el pecho."""
    h = (P - PAN_0) @ PAN_N
    tri = np.maximum(0, 1 - np.abs(P[:, 0]) / PAN_W) * nsmooth(-0.34, -0.50, P[:, 1])
    return np.minimum(PAN_B - h, h + PAN_B + PAN_H * tri), h


def _hacer_panuelo(R):
    """Pañuelo blanco: cáscara fina sobre la piel (el mismo campo, un poco más afuera), con el logo de Casa Amiga."""
    C = R.cuerpo
    fb = _campo(C['L'], piso=False)
    f = lambda P: np.maximum(np.abs(fb(P) - 0.030) - 0.012, -_reg_panuelo(P)[0])
    V, Q = mallar(f, (-0.56, -0.90, 0.40), (0.56, 0.06, 1.36), 0.013)
    E = vecinos(len(V), Q)
    V = suavizar(V, E, 1, 0.5)
    W = _pesos(C['L'], V, 0.05)
    keep = np.zeros(len(HUESOS)); keep[[HI['pec'], HI['cue']]] = 1
    W = W * keep + 1e-4 * np.eye(len(HUESOS))[HI['pec']]
    W = suavizar(W / W.sum(1, keepdims=True), E, 6, 0.5)
    W /= W.sum(1, keepdims=True)
    ruta = os.path.join(AQUI, 'logo_panuelo.png')
    img = bpy.data.images.load(ruta) if os.path.exists(ruta) else None
    lw = 0.35; lh = lw * (img.size[1] / img.size[0] if img else 0.71)
    R.pan = Piel(R, 'panuelo', V, Q, W, R.root, mat_panuelo('panuelo', img), grosor=np.full(len(V), 0.85))
    h = _reg_panuelo(V)[1]
    uv = np.stack([0.5 + V[:, 0] / lw, 0.5 + (h + PAN_B + 0.025 + lh / 2) / lh, np.zeros(len(V))], 1)
    uv[V[:, 1] > -0.40] = -1                                      # el logo va solo por delante
    a = R.pan.me.attributes.new('luv', 'FLOAT_VECTOR', 'POINT')
    a.data.foreach_set('vector', np.concatenate([uv, uv]).astype(np.float32).ravel())
    # nudo detrás del cuello
    e = sigue(R, 'pec')
    p = _pegar(fb, [(0.0, -0.13, 1.22)], 0.045)[0]
    R.nudo = [ellipsoid(R, 'nudo', (0.042, 0.036, 0.032), R.M_WHTT, e, tuple(p), seg=16, ring=8, outline=0.010)]
    for sx in (-1, 1):
        R.nudo.append(lathe(R, f'nudo_p{sx}', lambda t: 0.050 * math.sin(math.pi * min(1.0, t * 1.15) ** 0.7) + 0.004, 0.17, R.M_WHTT, e,
                            tuple(p + np.array((sx * 0.02, 0.02, -0.01))), aim((sx * 0.75, 0.55, -0.20), 'Y'), flat=0.28, n=10, seg=12, outline=0.010))
    # los mechones del cuerpo que quedan debajo de la tela se esconden
    raiz = C['V'][C['sel']]
    R.bajo_pan = (_reg_panuelo(raiz)[0] > -0.015).astype(np.float32)


# ------------------------------------------------------------------ cabeza (coordenadas de la cabeza: centro del cráneo, mira a -Y)
HC = {'cra': 0, 'hoc': 1}
PIV_HOC = np.array((0.0, -0.16, 0.0))            # eje sobre el que sube el hocico de arriba al hablar
PIV_MAN = np.array((0.0, -0.06, -0.115))         # bisagra de la mandíbula


def _prims_cabeza():
    L = [('cra', 'e', ((0, 0.02, 0.0), (0.275, 0.255, 0.238)), 0.08),
         ('cra', 'e', ((0, 0.0, -0.20), (0.21, 0.19, 0.13)), 0.08),
         ('hoc', 'c', ((0, -0.20, -0.032), (0, -0.385, -0.058), 0.132, 0.090), 0.06)]
    for sx in (-1, 1):
        L += [('cra', 'e', ((sx * 0.165, -0.02, -0.090), (0.180, 0.19, 0.170)), 0.09),
              ('cra', 'e', ((sx * 0.215, 0.06, -0.105), (0.170, 0.19, 0.190)), 0.10),
              ('hoc', 'e', ((sx * 0.060, -0.355, -0.100), (0.080, 0.118, 0.062)), 0.028)]
    return L


def ink_cabeza(P):
    """Manchas de la cabeza (> 0 = pelo oscuro): gorro que baja en punta entre los ojos, cara y mejillas blancas."""
    ax = np.abs(P[:, 0]); y = P[:, 1]; z = P[:, 2]
    zu = 0.112 - 0.088 * np.exp(-(ax / 0.032) ** 2) - 6.0 * np.maximum(ax - 0.13, 0) ** 2
    lado = (ax - 0.300 - 2.2 * np.maximum(0.03 - z, 0)) * 1.3      # mejillas blancas más anchas       # abajo las mejillas blancas llegan hasta el borde
    return np.maximum(z - zu, lado) + 7.0 * np.maximum(y + 0.03 - 0.9 * np.maximum(0.06 - z, 0), 0)


def _pelo_cabeza(V, N):
    """Largo del pelo de la cabeza: nada en la cara ni en el hocico, largo en las mejillas y bajo la quijada."""
    ax = np.abs(V[:, 0]); y = V[:, 1]; z = V[:, 2]
    cara = nsmooth(0.24, 0.17, ax) * nsmooth(0.20, 0.12, z) * nsmooth(-0.12, -0.20, y)
    L = 0.07 + 0.15 * nsmooth(0.12, -0.10, z) * nsmooth(0.12, 0.26, ax + 0.5 * np.maximum(-z - 0.1, 0))
    L = L + 0.05 * nsmooth(-0.15, -0.28, z)
    L = L * (1 - cara)
    L[y < -0.25] = 0
    return L


def _hacer_cabeza(R):
    head = R.head
    L = _prims_cabeza()
    f = _campo(L, piso=False)
    V, Q = mallar(f, (-0.546, -0.56, -0.42), (0.546, 0.36, 0.32), 0.013)
    E = vecinos(len(V), Q)
    V = suavizar(V, E, 2, 0.5)
    for _ in range(2):
        d = f(V); g = gradiente(f, V)
        V = V - g * (d / np.maximum((g * g).sum(1), 1e-9))[:, None]
    W = _pesos(L, V, 0.03, HC)
    W = suavizar(W, E, 4, 0.5)
    W /= W.sum(1, keepdims=True)
    N = normales(V, Q)
    Lp = _pelo_cabeza(V, N)

    def flujo(p, n):
        return np.stack([p[:, 0] * 1.3, np.full(len(p), 0.30), (p[:, 2] - 0.05) * 0.9 - 0.30], 1)
    ax = np.abs(V[:, 0])
    uf = lambda P: np.degrees(np.arctan2(np.abs(P[:, 0]), P[:, 2] + 0.02)) / 13.0     # dientes en abanico desde la cara
    am = 0.020 + 0.022 * nsmooth(0.15, 0.28, ax)
    R.cab, N, sel = _peluda(R, 'cabeza', V, Q, W, head, ink_cabeza, Lp, flujo, 11, uf, am, dens=0.42, alza=(26, 42),
                            curva=0.18, ancho=(0.56, 0.72), largo=0.78)
    R.fh = f
    # el contorno del hocico no se dibuja cuando queda sobre la cara (solo contra el fondo y por debajo, en la boca)
    cb = R.cab
    hoc = np.nonzero(cb.W[:, 1] > 0.02)[0]
    w_h = cb.W[hoc, 1]
    bajo = nsmooth(-0.15, -0.50, cb.N0[hoc, 2])
    Ph = (cb.V0[hoc, :3] + (0 if cb.D is None else cb.D[hoc])).astype(np.float64)
    ec, er = np.array((0.0, 0.02, -0.05)), np.array((0.30, 0.25, 0.27))

    def vista(cam):
        d = Ph - cam
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        o = (Ph - ec) / er; dd = d / er
        t = np.maximum(-(o * dd).sum(1) / (dd * dd).sum(1), 0.0)       # punto del rayo más cercano al centro de la cara
        m = np.linalg.norm(o + dd * t[:, None], axis=1)
        tapa = nsmooth(1.02, 0.86, m)
        g = np.ones(cb.n, np.float32)
        g[hoc] = 1 - w_h * tapa * (1 - bajo)
        return g
    cb.vista = vista

    up = R.up = empty(R, 'hocico_sup', head, PIV_HOC)
    U = Vector(PIV_HOC)
    # nariz grande y negra con brillo
    def nariz(c):
        return Vector((c.x * (1 + 0.30 * c.z / 0.046), c.y, c.z))
    NP = Vector((0, -0.448, -0.026))
    ellipsoid(R, 'nariz', (0.054, 0.042, 0.043), R.M_NOSE, up, NP - U, shape=nariz, outline=0.008)
    ellipsoid(R, 'nariz_b', (0.022, 0.010, 0.011), R.M_WHT, up, NP + Vector((-0.016, -0.036, 0.026)) - U, seg=16, ring=8, outline=0)
    # surco bajo la nariz y comisuras de la sonrisa
    line(R, 'boca_c', [(0, -0.486, -0.070), (0, -0.476, -0.096), (0, -0.459, -0.117)], 0.0075, up, loc=-U)
    R.com = []
    for sx in (-1, 1):
        pts = [sobre(f, sx * x, z, 0.004)[0] for x, z in ((0.118, -0.128), (0.140, -0.112), (0.153, -0.090), (0.156, -0.070))]
        R.com.append(line(R, f'boca_s{sx}', pts, 0.0085, up, loc=-U, punta=0.35))

    # mandíbula: gira hacia abajo; adentro el piso oscuro de la boca y la lengua
    jaw = R.jaw = empty(R, 'mandibula', head, PIV_MAN)
    ellipsoid(R, 'mandibula_m', (0.074, 0.140, 0.044), R.M_WHTT, jaw, (0, -0.196, -0.022), outline=0.011)
    ellipsoid(R, 'boca_piso', (0.064, 0.125, 0.040), R.M_EYE, jaw, (0, -0.185, -0.010), outline=0)
    def cae(c):                                   # la punta de la lengua cae sobre el labio
        t = max(0.0, -c.y - 0.02)
        return Vector((c.x * (1 - 1.5 * t), c.y, c.z - 5.5 * t * t))
    R.lengua = ellipsoid(R, 'lengua', (0.052, 0.104, 0.018), R.M_GRY, jaw, (0, -0.226, 0.030), shape=cae, outline=0.008)
    R.lengua.rotation_mode = 'XYZ'
    line(R, 'lengua_l', [(0, 0.02, 0.021), (0, -0.05, 0.0145), (0, -0.10, -0.023)], 0.004, R.lengua)
    R.boca_o = ellipsoid(R, 'boca_o', (0.045, 0.024, 0.050), R.M_EYE, up, Vector((0, -0.472, -0.136)) - U, seg=24, ring=12, outline=0.008)
    R.fondo = ellipsoid(R, 'boca_fondo', (0.088, 0.120, 1.0), R.M_EYE, up, Vector((0, -0.262, -0.128)) - U, outline=0)

    # ojos: almendra oscura con brillos y línea del párpado; arco feliz; arco de ojo cerrado
    R.eyes = {}
    for sx in (-1, 1):
        p, n = sobre(f, sx * 0.100, 0.066, -0.004)
        e = empty(R, f'ojo{sx}', head, p)
        e.scale = (1.12, 1.12, 1.12)                     # ojos un poco más grandes y expresivos
        e.rotation_mode = 'QUATERNION'
        e.rotation_quaternion = n.to_track_quat('-Y', 'Z') @ Euler((0, rad(sx * 9), 0)).to_quaternion()

        def almendra(c):
            k = 1 - 0.28 * (c.x / 0.039) ** 2
            return Vector((c.x, c.y, c.z * k))
        ball = ellipsoid(R, f'ojo_m{sx}', (0.039, 0.018, 0.038), R.M_EYE, e, shape=almendra, outline=0)
        esc = ellipsoid(R, f'ojo_e{sx}', (0.052, 0.010, 0.054), R.M_WHT, e, (0, -0.002, 0), outline=0.010)
        b1 = ellipsoid(R, f'ojo_b{sx}', (0.0115, 0.006, 0.0125), R.M_WHT, e, (-0.010, -0.0150, 0.012), seg=16, ring=8, outline=0)
        b2 = ellipsoid(R, f'ojo_c{sx}', (0.0055, 0.004, 0.006), R.M_WHT, e, (0.011, -0.0160, -0.010), seg=12, ring=6, outline=0)
        lid = line(R, f'ojo_p{sx}', [(-sx * 0.040, -0.006, 0.002), (-sx * 0.020, -0.014, 0.027), (sx * 0.008, -0.015, 0.031),
                                      (sx * 0.034, -0.008, 0.016), (sx * 0.052, 0.0, 0.006)], 0.0065, e, punta=0.3)
        arc = line(R, f'ojo_f{sx}', [(-0.046, -0.004, -0.012), (-0.026, -0.010, 0.014), (0, -0.012, 0.024), (0.026, -0.010, 0.014),
                                      (0.046, -0.004, -0.012)], 0.0095, e, punta=0.4)
        cer = line(R, f'ojo_z{sx}', [(-0.044, -0.004, 0.006), (-0.024, -0.010, -0.010), (0, -0.012, -0.015), (0.024, -0.010, -0.010),
                                      (0.044, -0.004, 0.006)], 0.0085, e, punta=0.4)
        R.eyes[sx] = dict(piv=e, ball=ball, esc=esc, hi=[b1, b2], lid=lid, arc=arc, cer=cer, base=p.copy())
    # cejas blancas (manchas que suben y se inclinan)
    R.brows = {}
    for sx in (-1, 1):
        p, n = sobre(f, sx * 0.100, 0.152, 0.0)
        b = ellipsoid(R, f'ceja{sx}', (0.034, 0.012, 0.022), R.M_WHT, head, p, n.to_track_quat('-Y', 'Z'), seg=24, ring=12, outline=0)
        R.brows[sx] = dict(ob=b, x=sx * 0.100, z=0.152)

    # orejas erguidas: negras por detrás, blancas por dentro, con mechoncitos en la base
    R.ears = {}
    p_ear = lambda R0: (lambda t: R0 * (1 - t ** 2.2) ** 0.80 * (0.90 + 0.10 * min(1.0, t / 0.15)))
    for sx in (-1, 1):
        e = empty(R, f'oreja{sx}', head, (sx * 0.195, 0.035, 0.140))
        e.rotation_mode = 'QUATERNION'
        R.ears[sx] = e
        ax = aim((sx * 0.30, 0.06, 1), 'X')
        lathe(R, f'oreja_m{sx}', p_ear(0.128), 0.280, R.M_BLK, e, (0, 0, 0), ax, flat=0.62, hueco=0.5)
        lathe(R, f'oreja_i{sx}', p_ear(0.094), 0.220, R.M_EAR, e, (sx * 0.002, -0.036, 0.030), ax, flat=0.36, outline=0.005)
        for j, (dx, dz, ang, sc) in enumerate([(-0.030, 0.035, -24, 1.0), (0.004, 0.030, 4, 1.15), (0.036, 0.040, 28, 0.9)]):
            lathe(R, f'oreja_t{sx}{j}', lambda t: 0.017 * sc * (1 - t) ** 0.8 * min(1, t / 0.2 + 0.4), 0.075 * sc, R.M_EARG, e,
                  (sx * dx + sx * 0.008, -0.046, dz), aim((math.sin(rad(sx * ang)) + sx * 0.2, -0.10, math.cos(rad(ang))), 'Y'),
                  flat=0.5, n=6, seg=8, outline=0)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    R = Rig()
    R.scene = sc
    R.col = sc.collection
    R.parts = {}
    R.sig = {}
    R.M_OUT = mat_outline('tinta')
    R.M_FUR = mat_piel('pelo')
    R.M_SHD = mat_shadow('sombra')
    R.M_BLK = mat_toon('negro', (0.040, 0.040, 0.044), (0.010, 0.010, 0.012))
    R.M_NOSE = mat_toon('nariz', (0.085, 0.085, 0.095), (0.010, 0.010, 0.012), thr=0.62)
    R.M_GRY = mat_toon('gris', (0.60, 0.60, 0.62), (0.44, 0.44, 0.46), thr=-0.2)
    R.M_EAR = mat_toon('oreja', (0.97, 0.97, 0.98), (0.80, 0.80, 0.83), thr=-0.1)
    R.M_EARG = mat_flat('oreja_gris', (0.55, 0.55, 0.58))
    R.M_WHTT = mat_toon('blanco', (1, 1, 1), (0.80, 0.81, 0.84), thr=-0.35)
    R.M_INK = mat_flat('trazo', (0.006, 0.006, 0.006))
    R.M_EYE = mat_flat('ojo', (0.008, 0.008, 0.009))
    R.M_WHT = mat_flat('brillo', (1, 1, 1))
    R.root = empty(R, 'root', None)
    R.head = empty(R, 'head', R.root, CAB0)
    _hacer_cuerpo(R)
    _hacer_patas(R)
    _hacer_pecho(R)
    _hacer_panuelo(R)
    _hacer_sombra(R)
    _hacer_cabeza(R)

    cam = bpy.data.cameras.new('cam'); cam.lens = 85; cam.sensor_width = 36
    R.cam = bpy.data.objects.new('cam', cam); R.col.objects.link(R.cam)
    sc.camera = R.cam
    look_at(R, (0, -11, 1.25), (0, 0, 0.92))
    setup_render(R)
    apply(R, {})
    return R


def look_at(R, pos, target, lens=None):
    R.cam.location = pos
    d = Vector(target) - Vector(pos)
    R.cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if lens:
        R.cam.data.lens = lens


def setup_render(R, w=1080, h=1350, samples=24, threads=0):
    sc = R.scene
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.device = 'CPU'
    cy.samples = samples
    cy.use_adaptive_sampling = False
    cy.use_denoising = False
    cy.max_bounces = 0; cy.diffuse_bounces = 0; cy.glossy_bounces = 0; cy.transmission_bounces = 0
    cy.transparent_max_bounces = 64
    cy.filter_width = 1.3
    sc.render.film_transparent = True
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.compression = 15
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.use_persistent_data = True
    if threads:
        sc.render.threads_mode = 'FIXED'; sc.render.threads = threads
    if sc.world is None:
        sc.world = bpy.data.worlds.new('w')


def _recorte(R, margen=0.015):
    """Solo se calcula el rectángulo del cuadro donde hay algo (lo demás queda transparente): ahorra casi todo el
    tiempo cuando el perro no llena la imagen."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = R.scene
    bpy.context.view_layer.update()
    pieles = {p.ob.name: p for p in (R.piel, R.cab, R.pan)}
    xs, ys = [], []
    for ob in sc.objects:
        if ob.type != 'MESH' or ob.hide_render:
            continue
        if ob.name in pieles:
            lo, hi = pieles[ob.name].caja
            caja = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
        else:
            caja = ob.bound_box
        for c in caja:
            v = world_to_camera_view(sc, R.cam, ob.matrix_world @ Vector(c))
            xs.append(v.x); ys.append(v.y)
    r = sc.render
    r.use_border = True; r.use_crop_to_border = False
    r.border_min_x = max(0.0, min(xs) - margen); r.border_max_x = min(1.0, max(xs) + margen)
    r.border_min_y = max(0.0, min(ys) - margen); r.border_max_y = min(1.0, max(ys) + margen)


def render(R, path):
    _recorte(R)
    R.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------------ poses
# Todos los giros son (yaw, pitch, roll) en grados, como 'head': pitch + = baja el frente; en ejes de la raíz.
DEF = dict(
    x=0.0, y=0.0, z=0.0, yaw=0.0, s=1.0, squash=0.0,
    pelvis=tuple(PEL0), chest=tuple(CHE0),          # posición de la pelvis y del pecho (la columna sale de las dos)
    pelvisRot=(0.0, 0.0, 0.0), chestRot=(0.0, 0.0, 0.0),   # giro extra sobre el que da la columna
    neck=tuple(CUE0),                               # del pecho al centro de la cabeza
    head=(0.0, 0.0, 0.0), headOff=(0.0, 0.0, 0.0),
    pawFL=(-0.20, -0.36, 0.0), pawFR=(0.20, -0.36, 0.0),    # apoyo de cada pata (delanteras F, traseras B)
    pawBL=(-0.215, 0.50, 0.0), pawBR=(0.215, 0.50, 0.0),
    pawRotFL=(0.0, 0.0, 0.0), pawRotFR=(0.0, 0.0, 0.0), pawRotBL=(0.0, 0.0, 0.0), pawRotBR=(0.0, 0.0, 0.0),
    elbowL=(0.0, 0.0, 0.0), elbowR=(0.0, 0.0, 0.0),         # hacia dónde apunta el codo (se suma a "atrás")
    kneeL=(0.0, 0.0, 0.0), kneeR=(0.0, 0.0, 0.0),           # hacia dónde apunta la rodilla (se suma a "adelante")
    hockL=CORV0, hockR=CORV0,                               # ángulo del metatarso sobre el piso (0 = acostado)
    tail=(0.0, 0.0), tailBase=(0.0, 0.0, 0.0),
    earL=0.0, earR=0.0,
    eyes='open', eyeL=None, eyeR=None, look=(0.0, 0.0), eyeS=1.0,
    brow=(0.0, 0.0),
    mouth='smile', open=1.0,
    shadow=1.0, panuelo=0.0,
)
_reposo()


def mixv(a, b, k):
    if a is None or b is None:
        return b if k > 0.5 else a
    if isinstance(a, str) or isinstance(b, str):
        return b if k > 0.5 else a
    if isinstance(a, (tuple, list)):
        return tuple(mixv(x, y, k) for x, y in zip(a, b))
    return a + (b - a) * k


def full(p):
    d = dict(DEF)
    d.update(p or {})
    return d


def mix(a, b, k):
    a, b = full(a), full(b)
    return {key: mixv(a[key], b[key], k) for key in DEF}


def apply(R, p):
    """Pone la pose: resuelve el esqueleto, deforma la piel y acomoda las piezas rígidas. No crea nada nuevo."""
    P = full(p)
    R.root.location = (P['x'], P['y'], P['z'])
    R.root.rotation_euler = (0, 0, rad(P['yaw']))
    R.root.scale = (P['s'],) * 3
    sz = 1 - P['squash']                                  # aplastar: baja y ensancha (mismo volumen), patas en el piso
    sxy = 1 / math.sqrt(max(0.3, sz))
    S = np.array((sxy, sxy, sz), np.float32)
    M, J = esqueleto(P)
    K = np.stack([(M[h] @ REPOSO_I[h])[:3] for h in HUESOS]).astype(np.float32)
    cy, sy = math.cos(rad(P['yaw'])), math.sin(rad(P['yaw']))
    luz = np.array((cy * LUZ[0] + sy * LUZ[1], -sy * LUZ[0] + cy * LUZ[1], LUZ[2]))
    Mr = np.array(R.root.matrix_basis.inverted()) @ np.array((*R.cam.location, 1.0))
    pan = P['panuelo'] >= 0.5
    R.piel.deforma(K, luz, cam=Mr[:3] / S, S=S, piso=0.0, kglobal=(1 - R.bajo_pan) if pan else None)
    R.pan.ob.hide_render = not pan
    for o in R.nudo:
        o.hide_render = not pan
    if pan:
        R.pan.deforma(K, luz, S=S)
    for h, e in R.sig.items():
        Mk = M[h] @ REPOSO_I[h]
        Mk[:3] *= S[:, None]
        e.matrix_basis = Matrix(Mk.tolist())
    for h, obs in R.pads.items():                         # almohadillas: solo cuando la pata se levanta o se voltea
        ver = M[h][2, 3] > 0.05 or M[h][2, 2] < 0.85
        for o in obs:
            o.hide_render = not ver
    Mh = M['cab'].copy(); Mh[:3, :3] *= HS; Mh[:3, 3] *= S
    R.head.matrix_basis = Matrix(Mh.tolist())
    _cara(R, P, np.linalg.inv(Mh) @ np.array((*Mr[:3], 1.0)), Mh[:3, :3].T @ luz)
    # sombra en el piso (en coordenadas del mundo; se achica al saltar)
    pts = np.array([J['cab'], M['pel'][:3, 3], M['pec'][:3, 3]] + [M[k][:3, 3] for k in ('fpL', 'fpR', 'bpL', 'bpR')])
    y0, y1 = pts[:, 1].min(), pts[:, 1].max()
    k = max(0.25, 1 - P['z'] * 0.55) * P['s'] * sxy
    yc = 0.5 * (y0 + y1) * P['s'] * sxy
    R.shadow.location = (P['x'] + sy * yc * -1.0, P['y'] + cy * yc, 0.003)
    R.shadow.rotation_euler = (0, 0, rad(P['yaw']))
    R.shadow.scale = (0.64 * k, (0.5 * (y1 - y0) + 0.24) * k, 1)
    R.shadow.hide_render = P['shadow'] <= 0.01
    R.shd_alfa.default_value = 0.30 * min(1.0, max(0.0, P['shadow']))


def _rot_piv(piv, ang):
    """Matriz 4x4: giro de 'ang' grados sobre el eje X que pasa por piv."""
    return m4(t=piv) @ m4(Rm=np.array(Euler((rad(ang), 0, 0)).to_matrix())) @ m4(t=-piv)


def _cara(R, P, cam, luz):
    """Cara: boca, ojos, cejas y orejas (piezas rígidas colgadas de la cabeza)."""
    m = P['mouth']
    ab = {'smile': 0.0, 'open': max(0.0, min(1.2, P['open'])), 'tongue': 0.55, 'o': 0.16}[m]
    a_man, a_hoc = 21.0 * ab, -6.5 * ab
    R.jaw.rotation_euler = (rad(a_man), 0, 0)
    R.up.rotation_euler = (rad(a_hoc), 0, 0)
    K = np.stack([np.eye(4)[:3], _rot_piv(PIV_HOC, a_hoc)[:3]]).astype(np.float32)
    R.cab.deforma(K, luz, cam=cam[:3])
    R.fondo.scale = (1, 1, 0.010 + 0.105 * ab)
    R.fondo.hide_render = ab < 0.02
    saca = 1.0 if m == 'tongue' else 0.0
    R.lengua.hide_render = ab < 0.03 or m == 'o'
    R.boca_o.hide_render = m != 'o'
    for o in R.com:
        o.hide_render = m == 'o'
    R.lengua.location = (0, -0.226 - 0.05 * saca, 0.030)
    R.lengua.rotation_euler = (rad(-14 * saca), 0, 0)
    R.lengua.scale = (1, 0.55 + 0.45 * min(1.0, ab / 0.35), 1)
    # orejas
    for side, sx in SX.items():
        a = P['ear' + side]
        R.ears[sx].rotation_quaternion = Euler((rad(-a * 0.25), rad(sx * a), 0)).to_quaternion()
    # ojos
    lx, lz = P['look']
    for side, sx in SX.items():
        E = R.eyes[sx]
        mode = P['eye' + side] or P['eyes']
        E['piv'].location = E['base'] + Vector((lx * 0.010, 0, lz * 0.008))
        arc = mode in ('happy', 'wink'); cer = mode == 'blink'
        E['arc'].hide_render = not arc
        E['cer'].hide_render = not cer
        E['ball'].hide_render = arc or cer
        E['lid'].hide_render = arc or cer
        E['esc'].hide_render = mode != 'wide'
        s = P['eyeS']
        if mode == 'wide':
            E['ball'].scale = (0.78 * s, 1.3, 0.84 * s)
        elif mode == 'half':
            E['ball'].scale = (s, 1, 0.60 * s)
        else:
            E['ball'].scale = (s, 1, s)
        E['lid'].location = (0, 0, -0.012 if mode == 'half' else (0.008 if mode == 'wide' else 0.0))
        for h in E['hi']:
            h.hide_render = arc or cer
        E['hi'][0].location.x = -0.010 + lx * 0.005
        E['hi'][1].location.x = 0.011 + lx * 0.003
    # cejas
    up, ang = P['brow']
    for side, sx in SX.items():
        B = R.brows[sx]
        p, n = sobre(R.fh, B['x'], B['z'] + up * 0.030, 0.0)
        B['ob'].location = p
        B['ob'].rotation_quaternion = n.to_track_quat('-Y', 'Z') @ Euler((0, rad(-sx * ang), 0)).to_quaternion()


_SEN = dict(pelvis=(0, 0.22, 0.27), chest=(0, -0.15, 0.72), neck=(0, -0.13, 0.62),
            pawFL=(-0.155, -0.34, 0), pawFR=(0.155, -0.34, 0),
            pawBL=(-0.37, -0.02, 0), pawBR=(0.37, -0.02, 0), pawRotBL=(-14, 0, 0), pawRotBR=(14, 0, 0),
            hockL=6, hockR=6, kneeL=(-0.9, 0, 0.7), kneeR=(0.9, 0, 0.7), tailBase=(-86, 0, 0), tail=(0, -29),
            mouth='open', open=0.70)
_ECH = dict(pelvis=(0, 0.36, 0.25), chest=(0, -0.30, 0.30), neck=(0, -0.22, 0.56),
            pawFL=(-0.22, -0.88, 0), pawFR=(0.22, -0.88, 0), elbowL=(-0.3, 0, -0.6), elbowR=(0.3, 0, -0.6),
            pawBL=(-0.40, 0.14, 0), pawBR=(0.40, 0.14, 0), pawRotBL=(-14, 0, 0), pawRotBR=(14, 0, 0),
            hockL=4, hockR=4, kneeL=(-0.9, 0, 0.6), kneeR=(0.9, 0, 0.6), tailBase=(-82, 0, 0), tail=(0, -22),
            mouth='open', open=0.65)
_MEN = dict(_ECH, neck=(0, -0.42, 0.04), head=(0, 6, 0), pawFL=(-0.15, -0.97, 0), pawFR=(0.15, -0.97, 0),
            earL=14, earR=14, mouth='smile')              # mentón sobre las patas
# El perro mira a -Y. L = -X (a la izquierda de la pantalla visto de frente: es la pata derecha del perro), R = +X.
POSES = {
    'parado': dict(mouth='open', open=0.30),
    'sentado': _SEN,
    'echado': _ECH,
    'saluda': dict(_SEN, pawFL=(-0.52, -0.52, 1.14), pawRotFL=(0, -90, 0), elbowL=(-0.6, -0.9, -1.0),
                   head=(0, 0, -5), open=0.85),
    'senala': dict(_SEN, pawFR=(0.86, -0.42, 0.80), pawRotFR=(90, -15, 0), elbowR=(0.2, -0.4, -1.0), head=(-22, 0, 0)),
    'feliz': dict(_SEN, eyes='happy', open=0.95, tail=(0, -6)),
    'dormido': dict(_MEN, eyes='blink', earL=24, earR=24, head=(0, 9, 0)),
    'descansa': dict(_MEN, look=(0, 0.5), brow=(0.3, 0)),
    'aullido': dict(_SEN, neck=(0, -0.02, 0.55), head=(0, -58, 0), mouth='o', eyes='happy', earL=24, earR=24),
    'sorpresa': dict(_SEN, chest=(0, -0.10, 0.81), neck=(0, -0.07, 0.61), eyes='wide', mouth='o', brow=(1.0, 0),
                     earL=-8, earR=-8),
    'guino': dict(_SEN, eyeR='wink', open=0.6, head=(0, 0, 6)),
    'lengua': dict(_SEN, mouth='tongue', eyes='happy'),
    'timido': dict(_SEN, head=(14, 16, 12), headOff=(0, 0, -0.06), earL=38, earR=38, look=(0, 0.8), brow=(0.4, -12),
                   mouth='smile'),
    'salto': dict(z=0.45, pawFL=(-0.20, -0.56, 0.10), pawFR=(0.20, -0.56, 0.10), pawRotFL=(0, -25, 0), pawRotFR=(0, -25, 0),
                  pawBL=(-0.215, 0.74, 0.12), pawBR=(0.215, 0.74, 0.12), pawRotBL=(0, 35, 0), pawRotBR=(0, 35, 0),
                  eyes='happy', mouth='open', open=0.9, earL=12, earR=12, shadow=0.7),
}


def pose(name, **over):
    d = dict(POSES[name])
    d.update(over)
    return d


WALK_STEP = 0.80          # avance por vuelta con amp = 1 (hacia -Y, que es hacia donde mira)


def walk(ph, amp=1.0):
    """Paso en cuatro patas, ph en vueltas. Trote suave: las patas van por pares en diagonal; cada una apoya algo más
    de media vuelta y mientras apoya retrocede justo lo que el cuerpo avanza (no patina)."""
    apoyo = 0.58
    A = WALK_STEP * apoyo * amp
    d = {}
    for key, f0 in (('FL', 0.0), ('BR', 0.05), ('FR', 0.5), ('BL', 0.55)):
        b = DEF['paw' + key]
        f = (ph + f0) % 1.0
        if f < apoyo:
            y, z, pit = -A / 2 + A * f / apoyo, 0.0, 0.0
        else:
            t = (f - apoyo) / (1 - apoyo)
            y = A / 2 - A * smooth(0, 1, t)
            z = (0.13 if key[0] == 'F' else 0.10) * amp * math.sin(math.pi * t) ** 0.8
            pit = 30 * amp * math.sin(2 * math.pi * t) * (1.0 if t < 0.5 else 0.5)
        d['paw' + key] = (b[0], b[1] + y, z)
        d['pawRot' + key] = (0.0, pit, 0.0)
    w = 2 * math.pi * ph
    bob = 0.018 * amp * math.cos(2 * w)
    d['pelvis'] = (0.010 * amp * math.sin(w), PEL0[1], PEL0[2] - 0.02 * amp - bob)
    d['chest'] = (-0.010 * amp * math.sin(w), CHE0[1], CHE0[2] - 0.02 * amp + bob)
    d['neck'] = (0.0, CUE0[1], CUE0[2] + 0.012 * amp * math.cos(2 * w - 0.9))
    d['head'] = (0.0, 2.5 * amp * math.sin(2 * w), 2.0 * amp * math.sin(w))
    d['tail'] = (16 * amp * math.sin(2 * w), 0.0)
    d['earL'] = d['earR'] = 3 * amp * (1 + math.sin(2 * w - 1.2))
    d['mouth'] = 'open'; d['open'] = 0.40
    return d


CAM_CARA = ((0, -6.0, 1.52), (0, 0, 1.36), 135)
REF6 = [('1 sentado', pose('sentado', yaw=-8), (0, -9.0, 1.05), (0, 0, 0.93), 150),
        ('2 echado', pose('echado', yaw=-14, head=(8, 0, 4)), (0, -9.0, 1.30), (0.05, 0, 0.52), 160),
        ('3 saluda', pose('saluda', yaw=-6, eyes='happy'), (0, -9.0, 1.05), (-0.05, 0, 0.93), 150),
        ('4 parado', pose('parado', yaw=-38, panuelo=1, head=(26, 0, 4), neck=(0.06, -0.36, 0.50), open=0.7), (0, -9.0, 1.20), (0, 0, 0.85), 150),
        ('5 cara', pose('sentado', open=0.85), (0, -6.0, 1.50), (0, 0, 1.36), 150),
        ('6 descansa', pose('descansa', yaw=-10), (0, -6.0, 0.75), (0.02, -0.5, 0.36), 135)]
