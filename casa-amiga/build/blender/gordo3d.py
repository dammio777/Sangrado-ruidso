# Gordo 3D — personaje cartoon en blanco y negro (malamute de Alaska), hecho con Blender + Python.
# Uso desde otro script:  import gordo3d as G;  R = G.build();  G.apply(R, G.pose('saluda'));  G.render('salida.png')
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix, Euler

TH = 0.017                        # grosor del contorno de tinta
LUZ = Vector((-0.50, -0.58, 0.64)).normalized()
HRX, HRY, HRZ = 0.62, 0.54, 0.52  # radios de la cabeza
BRX, BRY, BRZ = 0.50, 0.43, 0.50  # radios del cuerpo
HIPZ = 0.74                       # altura del centro del cuerpo
NECK = Vector((0, -0.02, 0.50))   # pivote del cuello (en el cuerpo)
HEADC = Vector((0, 0, 0.34))      # centro de la cabeza sobre el cuello
SHO = Vector((0.40, -0.02, 0.28)) # hombro (lado +X)
HIPJ = Vector((0.21, 0.0, -0.34)) # cadera (lado +X)
rad = math.radians


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ materiales
def _mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    return m, nt, nt.nodes.new('ShaderNodeOutputMaterial')


def mat_toon(name, lit, shade, lit_b=None, shade_b=None, thr=0.02, lit_g=None, shade_g=None):
    """Sombreado plano a dos tonos (luz / sombra). Si hay lit_b, el atributo 'ink' > 0 pinta de negro;
    si hay lit_g, el atributo 'gris' > 0 pinta de gris (el negro manda sobre el gris)."""
    m, nt, out = _mat(name)
    N = nt.nodes.new
    geo = N('ShaderNodeNewGeometry')
    dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = LUZ
    nt.links.new(geo.outputs['Normal'], dot.inputs[0])
    gt = N('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = thr
    nt.links.new(dot.outputs['Value'], gt.inputs[0])

    def rgb(c):
        n = N('ShaderNodeRGB'); n.outputs[0].default_value = (c[0], c[1], c[2], 1); return n.outputs[0]

    def mix(fac, a, b):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'
        nt.links.new(fac, n.inputs[0]); nt.links.new(a, n.inputs[6]); nt.links.new(b, n.inputs[7])
        return n.outputs[2]

    col = mix(gt.outputs[0], rgb(shade), rgb(lit))
    if lit_g is not None:
        ag = N('ShaderNodeAttribute'); ag.attribute_name = 'gris'
        g3 = N('ShaderNodeMath'); g3.operation = 'GREATER_THAN'; g3.inputs[1].default_value = 0.0
        nt.links.new(ag.outputs['Fac'], g3.inputs[0])
        col = mix(g3.outputs[0], col, mix(gt.outputs[0], rgb(shade_g), rgb(lit_g)))
    if lit_b is not None:
        at = N('ShaderNodeAttribute'); at.attribute_name = 'ink'
        g2 = N('ShaderNodeMath'); g2.operation = 'GREATER_THAN'; g2.inputs[1].default_value = 0.0
        nt.links.new(at.outputs['Fac'], g2.inputs[0])
        colb = mix(gt.outputs[0], rgb(shade_b), rgb(lit_b))
        col = mix(g2.outputs[0], col, colb)
    em = N('ShaderNodeEmission')
    nt.links.new(col, em.inputs['Color'])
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


# ------------------------------------------------------------------ mallas
class Rig:
    pass


def _finish(R, name, bm, mat, parent, loc=(0, 0, 0), q=None, outline=TH, ink=None, inkM=None, gris=None):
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
    if ink is not None:
        M = Matrix.LocRotScale(Vector(loc), ob.rotation_quaternion, None)
        if inkM is not None:
            M = inkM @ M
        vals = [ink(M @ v.co) if callable(ink) else ink for v in me.vertices]
        me.attributes.new('ink', 'FLOAT', 'POINT').data.foreach_set('value', vals)
    if gris is not None:
        M = Matrix.LocRotScale(Vector(loc), ob.rotation_quaternion, None)
        if inkM is not None:
            M = inkM @ M
        vals = [gris(M @ v.co) if callable(gris) else gris for v in me.vertices]
        me.attributes.new('gris', 'FLOAT', 'POINT').data.foreach_set('value', vals)
    if outline:
        me.materials.append(R.M_OUT)
        md = ob.modifiers.new('tinta', 'SOLIDIFY')
        md.thickness = outline; md.offset = 1.0; md.use_rim = False
        md.use_flip_normals = True; md.material_offset = 1; md.use_quality_normals = True
    R.parts[name] = ob
    return ob


def ellipsoid(R, name, radii, mat, parent, loc=(0, 0, 0), q=None, seg=48, ring=24, shape=None, **kw):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2]))
        if shape:
            v.co = shape(v.co)
    return _finish(R, name, bm, mat, parent, loc, q, **kw)


def lathe(R, name, prof, L, mat, parent, loc=(0, 0, 0), q=None, flat=1.0, bend=0.0, n=18, seg=20, **kw):
    """Sólido de revolución sobre Z local (mechones, orejas). prof(t)->radio, t en 0..1."""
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
            rings.append([bm.verts.new((bx + r * math.cos(a), flat * r * math.sin(a), z))
                          for a in (2 * math.pi * k / seg for k in range(seg))])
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


def p_tuft(R0):
    return lambda t: R0 * (1 - t) ** 0.85 * (1 - (1 - min(t / 0.28, 1.0)) ** 2) ** 0.5 * 1.32


def p_ear(R0):
    return lambda t: R0 * (1 - t ** 2.0) ** 0.72


def aim(d, up='Y'):
    return Vector(d).normalized().to_track_quat('Z', up)


class Tube:
    """Tubo 'manguera' entre dos puntos con un punto de control; se recalcula en cada cuadro."""

    def __init__(self, R, name, mat, parent, n=16, seg=18, outline=TH):
        self.n, self.seg = n, seg
        bm = bmesh.new()
        rings = [[bm.verts.new((math.cos(2 * math.pi * k / seg), math.sin(2 * math.pi * k / seg), i))
                  for k in range(seg)] for i in range(n + 1)]
        c0 = bm.verts.new((0, 0, -0.1)); c1 = bm.verts.new((0, 0, n + 0.1))
        for i in range(n):
            for k in range(seg):
                k2 = (k + 1) % seg
                bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
        for k in range(seg):
            k2 = (k + 1) % seg
            bm.faces.new((c0, rings[0][k2], rings[0][k]))
            bm.faces.new((c1, rings[n][k], rings[n][k2]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self.ob = _finish(R, name, bm, mat, parent, outline=outline)

    def set(self, p0, pc, p1, r0, r1):
        n, seg = self.n, self.seg
        p0, pc, p1 = Vector(p0), Vector(pc), Vector(p1)
        pts, tans = [], []
        for i in range(n + 1):
            t = i / n
            pts.append((1 - t) ** 2 * p0 + 2 * t * (1 - t) * pc + t * t * p1)
            d = 2 * (1 - t) * (pc - p0) + 2 * t * (p1 - pc)
            tans.append(d.normalized() if d.length > 1e-6 else Vector((0, 0, 1)))
        ref = Vector((0, 1, 0))
        if abs(tans[0].dot(ref)) > 0.9:
            ref = Vector((1, 0, 0))
        u = (ref - tans[0] * ref.dot(tans[0])).normalized()
        co = []
        for i in range(n + 1):
            T = tans[i]
            u = (u - T * u.dot(T)).normalized()
            w = T.cross(u)
            r = r0 + (r1 - r0) * (i / n)
            for k in range(seg):
                a = 2 * math.pi * k / seg
                co.extend(pts[i] + r * (math.cos(a) * u + math.sin(a) * w))
        co.extend(pts[0] - tans[0] * r0 * 0.5); co.extend(pts[n] + tans[n] * r1 * 0.5)
        me = self.ob.data
        me.vertices.foreach_set('co', co)
        me.update()


def line(R, name, pts, r, parent, mat=None, loc=(0, 0, 0), q=None, sub=6):
    """Trazo de tinta: tubo fino que pasa por los puntos (suavizado Catmull-Rom)."""
    P = [Vector(p) for p in pts]
    P = [P[0]] + P + [P[-1]]
    cur = []
    for i in range(1, len(P) - 2):
        for s in range(sub):
            t = s / sub
            a, b, c, d = P[i - 1], P[i], P[i + 1], P[i + 2]
            cur.append(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    cur.append(P[-2])
    seg = 10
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
        rr = r * (0.55 + 0.45 * math.sin(math.pi * min(1, max(0, k))) ** 0.5)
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


def empty(R, name, parent, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    R.col.objects.link(e)
    e.parent = parent
    e.location = loc
    R.parts[name] = e
    return e


# ------------------------------------------------------------------ manchas (campo > 0 = pelo negro)
def ink_head(c):
    nx, ny, nz = c.x / HRX, c.y / HRY, c.z / HRZ
    ax = abs(nx)
    bf = 0.41 - 0.50 * math.exp(-(nx / 0.125) ** 2) - 0.30 * smooth(0.62, 1.0, ax)
    k = smooth(0.02, 0.72, ny)
    return nz - (bf * (1 - k) + (-1.6) * k)


def ink_body(c):
    ny, nz = c.y / BRY, c.z / BRZ
    f = ny - (0.29 + 0.07 * math.sin(nz * 9.0 + 0.6))
    return f - 1.4 * smooth(-0.50, -0.95, nz)


def gris_head(c):
    """Franja gris bajo el gorro negro: fina en la frente, ancha en las sienes y detrás de las mejillas."""
    nx, ny, nz = c.x / HRX, c.y / HRY, c.z / HRZ
    ax = abs(nx)
    ancho = 0.085 + 0.30 * smooth(0.50, 0.95, ax) + 0.16 * smooth(-0.25, 0.45, ny)
    ancho *= 1 + 0.22 * math.sin(ax * 23.0 + 0.8)
    return ink_head(c) + ancho


def gris_body(c):
    """Flancos grises entre el lomo negro y la panza blanca (borde ondulado, como mechones)."""
    ny, nz = c.y / BRY, c.z / BRZ
    f = ny - (-0.20 + 0.085 * math.sin(nz * 11.0 + 2.1) + 0.05 * math.sin(c.x / BRX * 9.0))
    return f - 1.4 * smooth(-0.42, -0.90, nz)


def on_head(x, z, out=0.0):
    """Punto sobre la superficie frontal de la cabeza (coordenadas de la cabeza) y su normal."""
    y = -HRY * math.sqrt(max(0.0, 1 - (x / HRX) ** 2 - (z / HRZ) ** 2))
    n = Vector((x / HRX ** 2, y / HRY ** 2, z / HRZ ** 2)).normalized()
    return Vector((x, y, z)) + n * out, n


# ------------------------------------------------------------------ construcción
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    R = Rig()
    R.scene = sc
    R.col = sc.collection
    R.parts = {}
    R.M_OUT = mat_outline('tinta')
    R.M_FUR = mat_toon('pelo', (1, 1, 1), (0.66, 0.67, 0.69), (0.034, 0.034, 0.037), (0.009, 0.009, 0.010),
                       lit_g=(0.47, 0.47, 0.50), shade_g=(0.27, 0.27, 0.30))
    R.M_BLK = mat_toon('negro', (0.034, 0.034, 0.037), (0.009, 0.009, 0.010))
    R.M_NOSE = mat_toon('nariz', (0.10, 0.10, 0.11), (0.012, 0.012, 0.014), thr=0.55)
    R.M_GRY = mat_toon('gris', (0.52, 0.52, 0.54), (0.33, 0.33, 0.35))
    R.M_EAR = mat_toon('oreja', (0.86, 0.86, 0.88), (0.58, 0.58, 0.61))
    R.M_INK = mat_flat('trazo', (0.006, 0.006, 0.006))
    R.M_EYE = mat_flat('ojo', (0.008, 0.008, 0.009))
    R.M_WHT = mat_flat('brillo', (1, 1, 1))
    R.M_SHD = mat_shadow('sombra')

    root = R.root = empty(R, 'root', None)
    hip = R.hip = empty(R, 'hip', root, (0, 0, HIPZ))
    neck = R.neck = empty(R, 'neck', hip, NECK)
    head = R.head = empty(R, 'head', neck, HEADC)

    # --- cuerpo: pera gordita, lomo negro y pecho blanco
    def pear(c):
        k = 1 + 0.11 * (-c.z / BRZ)
        y = c.y * k
        if y < 0:
            y -= 0.045 * math.exp(-((c.z + 0.08) / 0.30) ** 2) * (1 - (c.x / BRX) ** 2)
        return Vector((c.x * k, y, c.z))
    ellipsoid(R, 'cuerpo', (BRX, BRY, BRZ), R.M_FUR, hip, seg=96, ring=48, shape=pear, ink=ink_body, gris=gris_body)

    # collar de pelo alrededor del cuello y pechera
    for i in range(14):
        a = 2 * math.pi * (i + 0.5) / 14
        d = Vector((math.sin(a), -math.cos(a), 0))
        big = 1.0 + 0.25 * max(0.0, -d.y)
        base = Vector((d.x * 0.33, d.y * 0.29 - 0.01, 0.36))
        lathe(R, f'collar{i}', p_tuft(0.125 * big), 0.30 * big, R.M_FUR, hip, base,
              aim((d.x * 0.80, d.y * 0.80, -0.62), 'Y'), flat=0.62, bend=0.10, ink=ink_body, gris=gris_body)
    for i, (x, z, s) in enumerate([(0, 0.20, 1.15), (-0.17, 0.25, 0.95), (0.17, 0.25, 0.95)]):
        lathe(R, f'pechera{i}', p_tuft(0.14 * s), 0.36 * s, R.M_FUR, hip, (x, -0.345, z),
              aim((x * 0.5, -0.42, -1), 'Y'), flat=0.6, ink=-1.0)

    # --- cola: penacho grande en espiral hacia un lado (blanco por delante, negro por detrás, punta blanca)
    K = 1.02
    U = Vector((0.93, 0.37, 0)).normalized(); ZU = Vector((0, 0, 1))
    base = Vector((0.20, 0.33, -0.15))
    radios = [0.19 * K, 0.24 * K, 0.265 * K, 0.235 * K, 0.17 * K]
    largos = [0.30 * K, 0.30 * K, 0.28 * K, 0.24 * K]
    angs = [18, 60, 104, 148, 196]
    Ms, pnt = [], base.copy()
    for i, a in enumerate(angs):
        T = math.cos(rad(a)) * U + math.sin(rad(a)) * ZU
        X = math.sin(rad(a)) * U - math.cos(rad(a)) * ZU
        Y = T.cross(X)
        M = Matrix((X, Y, T)).transposed().to_4x4(); M.translation = pnt
        Ms.append(M)
        if i < len(largos):
            pnt = pnt + T * largos[i]
    R.tail, R.tail_rest = [], []
    par, parM = hip, Matrix.Identity(4)
    for i, r in enumerate(radios):
        loc = parM.inverted() @ Ms[i]
        e = empty(R, f'cola{i}', par)
        e.matrix_basis = loc
        R.tail.append(e); R.tail_rest.append(loc.copy())
        last = i == len(radios) - 1
        inkf = -1.0
        lomo = (lambda c, r=r: c.x - 0.10 * r + 0.16 * r * math.sin(c.z / r * 6.0)) if i < len(radios) - 2 else None
        if last:
            lathe(R, f'cola_m{i}', p_tuft(r * 1.0), 0.50 * K, R.M_FUR, e, (0, 0, -0.10), flat=0.85, bend=-0.10, ink=-1.0)
        else:
            ellipsoid(R, f'cola_m{i}', (r, r * 0.86, r * 1.12), R.M_FUR, e, (0, 0, r * 0.55), seg=32, ring=16, ink=inkf, gris=lomo)
        for j, (ox, oy, s) in enumerate([(1.0, 0.0, 1.0), (0.55, 0.75, 0.8), (0.55, -0.75, 0.8), (-0.9, 0.0, 0.7)]):
            if last and j != 0:
                continue
            dv = Vector((ox * 0.95, oy * 0.8, 0.62))
            lathe(R, f'cola_t{i}_{j}', p_tuft(r * 0.60 * s), r * 1.55 * s, R.M_FUR, e,
                  (ox * r * 0.5, oy * r * 0.42, r * 0.55), aim(dv, 'Y'), flat=0.72, bend=0.08,
                  ink=-1.0, gris=(1.0 if (j == 0 and lomo is not None) else None))
        par, parM = e, Ms[i]

    # --- cabeza
    ellipsoid(R, 'cabeza', (HRX, HRY, HRZ), R.M_FUR, head, seg=128, ring=64, ink=ink_head, gris=gris_head)
    for sx in (-1, 1):
        for i, (bx, bz, d, s) in enumerate([(0.555, -0.02, (1, 0.34, -0.10), 1.02), (0.535, -0.165, (0.9, 0.32, -0.52), 1.14),
                                             (0.455, -0.29, (0.60, 0.22, -1.0), 0.98)]):
            lathe(R, f'mejilla{sx}{i}', p_tuft(0.125 * s), 0.265 * s, R.M_FUR, head, (sx * (bx - 0.02), -0.12, bz),
                  aim((sx * d[0], d[1], d[2]), 'X'), flat=0.66, bend=0.0, ink=-1.0)
    for i, (x, d, s) in enumerate([(0.0, (0.0, -0.45, 1), 1.0), (-0.075, (-0.45, -0.30, 1), 0.78), (0.075, (0.45, -0.30, 1), 0.78)]):
        lathe(R, f'copete{i}', p_tuft(0.062 * s), 0.20 * s, R.M_BLK, head, (x, -0.10, 0.46), aim(d, 'Y'), flat=0.7, bend=0.0)

    # orejas pequeñas y erguidas (pivote en la base)
    R.ears = {}
    for sx in (-1, 1):
        e = empty(R, f'oreja{sx}', head, (sx * 0.385, 0.03, 0.30))
        e.rotation_mode = 'QUATERNION'
        R.ears[sx] = e
        ax = aim((sx * 0.40, 0.05, 1), 'X')
        lathe(R, f'oreja_m{sx}', p_ear(0.200), 0.36, R.M_BLK, e, (0, 0, 0), ax, flat=0.52)
        lathe(R, f'oreja_i{sx}', p_ear(0.120), 0.245, R.M_EAR, e, (sx * 0.012, -0.068, 0.030), ax, flat=0.42, outline=0.008)

    # hocico, nariz
    MC = Vector((0, -0.47, -0.14)); MR = (0.275, 0.265, 0.185)
    R.MC, R.MR = MC, MR
    ellipsoid(R, 'hocico', MR, R.M_FUR, head, MC, seg=48, ring=24, ink=-1.0)

    def on_muz(x, z, out=0.006):
        y = -MR[1] * math.sqrt(max(0.0, 1 - (x / MR[0]) ** 2 - (z / MR[2]) ** 2))
        n = Vector((x / MR[0] ** 2, y / MR[1] ** 2, z / MR[2] ** 2)).normalized()
        return MC + Vector((x, y, z)) + n * out
    R.on_muz = on_muz

    def nariz(c):
        return Vector((c.x * (1 + 0.36 * c.z / 0.068), c.y, c.z))
    NP = on_muz(0, 0.085, -0.018)
    ellipsoid(R, 'nariz', (0.092, 0.064, 0.068), R.M_NOSE, head, NP, seg=32, ring=16, shape=nariz, outline=0.010)
    ellipsoid(R, 'nariz_b', (0.030, 0.012, 0.016), R.M_WHT, head, NP + Vector((-0.030, -0.054, 0.034)), seg=16, ring=8, outline=0)
    for sx in (-1, 1):
        for j, (wx, wz) in enumerate([(0.115, -0.005), (0.165, 0.030), (0.170, -0.040)]):
            ellipsoid(R, f'peca{sx}{j}', (0.011, 0.006, 0.011), R.M_EYE, head, on_muz(sx * wx, wz, 0.002), seg=20, ring=10, outline=0)

    # boca cerrada: sonrisa en "w"
    R.mouth = {}
    sm = [line(R, 'boca_c', [on_muz(0, 0.02), on_muz(0, -0.045)], 0.011, head)]
    for sx in (-1, 1):
        sm.append(line(R, f'boca_s{sx}', [on_muz(0, -0.045), on_muz(sx * 0.06, -0.080), on_muz(sx * 0.125, -0.070),
                                           on_muz(sx * 0.180, -0.032), on_muz(sx * 0.208, 0.006)], 0.012, head))
    R.mouth['line'] = sm
    # boca abierta: mandíbula, cavidad y lengua (pivote atrás, gira hacia abajo)
    jaw = R.jaw = empty(R, 'mandibula', head, MC + Vector((0, 0.12, -0.060)))
    ellipsoid(R, 'boca_fondo', (0.172, 0.225, 0.052), R.M_EYE, jaw, (0, -0.165, -0.046), seg=32, ring=16, outline=0)
    ellipsoid(R, 'mandibula_m', (0.186, 0.245, 0.088), R.M_FUR, jaw, (0, -0.165, -0.082), seg=32, ring=16, ink=-1.0)
    ellipsoid(R, 'lengua_in', (0.108, 0.150, 0.040), R.M_GRY, jaw, (0, -0.222, -0.014), seg=24, ring=12, outline=0.008)
    R.mouth['open'] = [R.parts['boca_fondo'], R.parts['mandibula_m'], R.parts['lengua_in']]
    # lengüita afuera
    tq = Euler((rad(-14), 0, 0)).to_quaternion()
    lg = ellipsoid(R, 'lengua', (0.070, 0.026, 0.105), R.M_GRY, head, on_muz(0, -0.06, -0.012) + Vector((0, -0.010, -0.090)), tq,
                   seg=24, ring=12, outline=0.009)
    lgl = line(R, 'lengua_l', [(0, -0.030, 0.07), (0, -0.031, -0.03)], 0.006, lg)
    R.mouth['tongue'] = [lg, lgl]
    # boca en "o"
    R.mouth['o'] = [ellipsoid(R, 'boca_o', (0.052, 0.03, 0.062), R.M_EYE, head, on_muz(0, -0.095, -0.012), seg=24, ring=12, outline=0)]
    # hocico de arriba: se levanta un poco cuando la mandíbula baja (si no, solo se mueve la parte de abajo y se ve raro)
    UP = MC + Vector((0, 0.17, 0.02))
    up = R.up = empty(R, 'hocico_sup', head, UP)
    techo = ellipsoid(R, 'boca_techo', (0.165, 0.20, 0.050), R.M_EYE, head, MC + Vector((0, -0.01, -0.118)), seg=32, ring=16, outline=0)
    R.mouth['open'].append(techo)
    for n in ['hocico', 'nariz', 'nariz_b', 'boca_c', 'boca_s-1', 'boca_s1', 'boca_techo'] + [f'peca{sx}{j}' for sx in (-1, 1) for j in range(3)]:
        o = R.parts[n]; o.parent = up; o.location = o.location - UP
    # boca abierta pegada a la superficie del hocico, justo debajo de la sonrisa: así la abertura empieza en los labios
    # (antes quedaba una franja de pelo entre la sonrisa y la boca). Crece con una forma clave según 'open'.
    def calca(name, mat, rx, z_top, rz0, rz1, out, outline):
        NA, NR = 40, 6
        def pts(rz):
            P = [(0.0, z_top - rz)]
            for i in range(1, NR + 1):
                r = i / NR
                for k in range(NA):
                    th = 2 * math.pi * k / NA
                    P.append((rx * r * math.cos(th), z_top - rz + rz * r * math.sin(th)))
            return [on_muz(x, z, out) - UP for x, z in P]
        bm = bmesh.new(); V = [bm.verts.new(p) for p in pts(rz0)]
        for k in range(NA):
            bm.faces.new((V[0], V[1 + k], V[1 + (k + 1) % NA]))
        for i in range(NR - 1):
            for k in range(NA):
                a0, a1 = 1 + i * NA + k, 1 + i * NA + (k + 1) % NA
                bm.faces.new((V[a0], V[a1], V[a1 + NA], V[a0 + NA]))
        ob = _finish(R, name, bm, mat, up, (0, 0, 0), outline=outline)
        ob.shape_key_add(name='base'); kk = ob.shape_key_add(name='abre')
        for d, p in zip(kk.data, pts(rz1)):
            d.co = p
        return ob
    bd = calca('boca_dec', R.M_EYE, 0.118, -0.074, 0.006, 0.088, 0.004, 0.009)
    ld = calca('lengua_dec', mat_flat('lengua_plana', (0.30, 0.30, 0.32)), 0.070, -0.118, 0.002, 0.044, 0.007, 0)
    R.mouth['open'] += [bd, ld]; R.boca_dec = [bd, ld]

    # ojos de botón con brillo, párpado feliz y cejas blancas
    R.eyes = {}
    for sx in (-1, 1):
        p, n = on_head(sx * 0.232, 0.035, 0.004)
        q = n.to_track_quat('-Y', 'Z')
        e = empty(R, f'ojo{sx}', head, p)
        e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = q
        ball = ellipsoid(R, f'ojo_m{sx}', (0.079, 0.046, 0.118), R.M_EYE, e, seg=32, ring=16, outline=0)
        b1 = ellipsoid(R, f'ojo_b{sx}', (0.030, 0.014, 0.040), R.M_WHT, e, (-0.022, -0.040, 0.050), seg=28, ring=12, outline=0)
        b2 = ellipsoid(R, f'ojo_c{sx}', (0.013, 0.008, 0.015), R.M_WHT, e, (0.026, -0.043, -0.040), seg=24, ring=10, outline=0)
        arc = line(R, f'ojo_f{sx}', [(-0.085, -0.012, -0.035), (-0.05, -0.022, 0.028), (0, -0.026, 0.052), (0.05, -0.022, 0.028),
                                      (0.085, -0.012, -0.035)], 0.019, e)
        R.eyes[sx] = dict(piv=e, ball=ball, hi=[b1, b2], arc=arc, base=p.copy())
    R.brows = {}
    for sx in (-1, 1):
        p, n = on_head(sx * 0.245, 0.335, 0.012)
        b = ellipsoid(R, f'ceja{sx}', (0.104, 0.030, 0.056), R.M_WHT, head, p, n.to_track_quat('-Y', 'Z'), seg=24, ring=12, outline=0)
        R.brows[sx] = dict(ob=b, x=sx * 0.245, z=0.335)

    # --- brazos y piernas de manguera, manos y patas con almohadillas
    R.arm, R.leg, R.hand, R.foot = {}, {}, {}, {}
    for sx in (-1, 1):
        R.arm[sx] = Tube(R, f'brazo{sx}', R.M_FUR, root)
        R.leg[sx] = Tube(R, f'pierna{sx}', R.M_FUR, root)
        h = empty(R, f'mano{sx}', root)
        ellipsoid(R, f'mano_m{sx}', (0.128, 0.112, 0.145), R.M_FUR, h, (0, 0, 0.055), seg=32, ring=16, ink=-1.0)
        for j, dx in enumerate((-0.045, 0.045)):
            pts = []
            for k in range(6):
                a = rad(8 + 13 * k)
                zz, yy = 0.055 + 0.146 * math.cos(a), -0.113 * math.sin(a)
                xx = dx * math.sqrt(max(0, 1 - (yy / 0.113) ** 2 * 0.3))
                pts.append((xx, yy * math.sqrt(1 - (dx / 0.128) ** 2), 0.055 + (zz - 0.055) * math.sqrt(1 - (dx / 0.128) ** 2)))
            line(R, f'mano_l{sx}{j}', pts, 0.0085, h)
        ellipsoid(R, f'mano_p{sx}', (0.058, 0.016, 0.050), R.M_BLK, h, (0, -0.104, 0.030), seg=32, ring=12, outline=0)
        for j, (dx, dz) in enumerate([(-0.066, 0.108), (0, 0.132), (0.066, 0.108)]):
            ellipsoid(R, f'mano_d{sx}{j}', (0.027, 0.013, 0.030), R.M_BLK, h, (dx, -0.090 + abs(dx) * 0.16, dz), seg=24, ring=10, outline=0)
        R.hand[sx] = h

        f = empty(R, f'pata{sx}', root)

        def suela(c):
            return Vector((c.x, c.y, c.z * 0.72)) if c.z < 0 else c
        ellipsoid(R, f'pata_m{sx}', (0.190, 0.275, 0.125), R.M_FUR, f, (0, 0, 0), seg=32, ring=16, shape=suela, ink=-1.0)
        for j, dx in enumerate((-0.062, 0.062)):
            pts = []
            for k in range(6):
                a = rad(4 + 12 * k)
                yy, zz = -0.276 * math.cos(a), 0.126 * math.sin(a)
                s = math.sqrt(1 - (dx / 0.19) ** 2)
                pts.append((dx, yy * s, zz * s))
            line(R, f'pata_l{sx}{j}', pts, 0.0095, f)
        ellipsoid(R, f'pata_p{sx}', (0.082, 0.085, 0.014), R.M_BLK, f, (0, 0.045, -0.083), seg=36, ring=12, outline=0)
        for j, (dx, dy) in enumerate([(-0.088, -0.105), (0, -0.150), (0.088, -0.105)]):
            ellipsoid(R, f'pata_d{sx}{j}', (0.036, 0.042, 0.013), R.M_BLK, f, (dx, dy, -0.077 + abs(dx) * 0.06), seg=28, ring=10, outline=0)
        R.foot[sx] = f

    # sombra de contacto (mancha suave en el piso)
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=1.0)
    R.shadow = _finish(R, 'sombra', bm, R.M_SHD, None, outline=0)

    # cámara y render
    cam = bpy.data.cameras.new('cam'); cam.lens = 85; cam.sensor_width = 36
    R.cam = bpy.data.objects.new('cam', cam); R.col.objects.link(R.cam)
    sc.camera = R.cam
    look_at(R, (0, -9, 1.45), (0, 0, 1.15))
    setup_render(R)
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
    cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02; cy.adaptive_min_samples = 6
    cy.use_denoising = False
    cy.max_bounces = 0; cy.diffuse_bounces = 0; cy.glossy_bounces = 0; cy.transmission_bounces = 0
    cy.transparent_max_bounces = 64
    cy.filter_width = 1.3
    sc.render.film_transparent = True
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.compression = 30
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.use_persistent_data = True
    if threads:
        sc.render.threads_mode = 'FIXED'; sc.render.threads = threads
    if sc.world is None:
        sc.world = bpy.data.worlds.new('w')


def render(R, path):
    R.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------------ poses
DEF = dict(
    x=0.0, y=0.0, z=0.0, yaw=0.0, s=1.0,
    hip=(0.0, 0.0, 0.0), lean=0.0, tilt=0.0, twist=0.0, squash=0.0,
    head=(0.0, 0.0, 0.0),            # giro (yaw), cabeceo (+ = mira abajo), ladeo (roll)
    headOff=(0.0, 0.0, 0.0),
    earL=0.0, earR=0.0,              # grados hacia afuera / abajo
    eyes='open', eyeL=None, eyeR=None, look=(0.0, 0.0), eyeS=1.0,
    brow=(0.0, 0.0),                 # subir, inclinar (+ = triste, - = decidido)
    mouth='smile', open=1.0,
    handL=(-0.63, -0.05, 0.66), handR=(0.63, -0.05, 0.66),
    elbowL=(-0.10, 0.02, 0.02), elbowR=(0.10, 0.02, 0.02),
    palmL=(0.75, 0.65, 0.0), palmR=(-0.75, 0.65, 0.0),
    fingL=None, fingR=None,
    footL=(-0.235, -0.09, 0.09), footR=(0.235, -0.09, 0.09),
    footRotL=(0.0, 8.0, 0.0), footRotR=(0.0, -8.0, 0.0),   # cabeceo (- = punta arriba), giro, ladeo
    kneeL=(0.0, -0.03, 0.0), kneeR=(0.0, -0.03, 0.0),
    tail=(0.0, 0.0),                 # meneo (grados), enrosque extra
    shadow=1.0,
)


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
    return {key: mixv(a[key], b[key], k) for key in a}


def apply(R, p):
    P = full(p)
    sgn = {'L': -1, 'R': 1}
    R.root.location = (P['x'], P['y'], P['z'])
    R.root.rotation_euler = (0, 0, rad(P['yaw']))
    R.root.scale = (P['s'],) * 3
    q = P['squash']
    sz = 1 - q
    sxy = 1 / math.sqrt(max(0.3, sz))
    hoff = Vector(P['hip']) + Vector((0, 0, -BRZ * q))
    Mh = Matrix.Translation(Vector((0, 0, HIPZ)) + hoff) @ Euler((rad(P['lean']), rad(P['tilt']), rad(P['twist'])), 'XYZ').to_matrix().to_4x4() \
        @ Matrix.Diagonal((sxy, sxy, sz, 1))
    R.hip.matrix_basis = Mh
    hy, hp, hr = P['head']
    R.neck.location = NECK + Vector(P['headOff'])
    R.neck.rotation_euler = Euler((rad(hp), rad(hr), rad(hy)), 'YXZ')
    R.neck.scale = (1 / sxy, 1 / sxy, 1 / sz)

    # orejas
    for side, sx in sgn.items():
        a = P['ear' + side]
        R.ears[sx].rotation_quaternion = Euler((rad(-a * 0.25), rad(sx * a), 0)).to_quaternion()

    # ojos
    lx, lz = P['look']
    for side, sx in sgn.items():
        E = R.eyes[sx]
        mode = P['eye' + side] or P['eyes']
        E['piv'].location = E['base'] + Vector((lx * 0.03, 0, lz * 0.025))
        arc = mode in ('happy', 'wink')
        E['arc'].hide_render = not arc
        E['ball'].hide_render = arc
        s = P['eyeS']
        if mode == 'blink':
            E['ball'].scale = (1.05, 1, 0.10)
        elif mode == 'wide':
            E['ball'].scale = (1.12 * s, 1, 1.16 * s)
        elif mode == 'half':
            E['ball'].scale = (1.0, 1, 0.55)
        else:
            E['ball'].scale = (s, 1, s)
        for h in E['hi']:
            h.hide_render = arc or mode == 'blink'
            h.location.x = abs(h.location.x) * (-1 if h is E['hi'][0] else 1) + 0.0
        E['hi'][0].location.x = -0.022 + lx * 0.012
        E['hi'][1].location.x = 0.026 + lx * 0.008
    # cejas
    up, ang = P['brow']
    for side, sx in sgn.items():
        B = R.brows[sx]
        p, n = on_head(B['x'], B['z'] + up * 0.055, 0.012)
        B['ob'].location = p
        B['ob'].rotation_quaternion = n.to_track_quat('-Y', 'Z') @ Euler((0, rad(-sx * ang), 0)).to_quaternion()

    # boca
    m = P['mouth']
    for k, obs in R.mouth.items():
        vis = (k == 'line') or (k == 'open' and m == 'open') or (k == 'tongue' and m == 'tongue') or (k == 'o' and m == 'o')
        if k == 'line' and m == 'o':
            vis = False
        for o in obs:
            o.hide_render = not vis
    R.jaw.rotation_euler = (rad(4 + 21 * P['open']), 0, 0)
    R.up.rotation_euler = (rad(-8 * P['open']), 0, 0)
    R.boca_dec[0].data.shape_keys.key_blocks['abre'].value = min(1.0, 0.15 + P['open'])
    R.boca_dec[1].data.shape_keys.key_blocks['abre'].value = max(0.0, min(1.0, (P['open'] - 0.35) / 0.6))
    R.boca_dec[1].hide_render = R.boca_dec[1].hide_render or P['open'] < 0.4
    R.up.location.z = R.MC.z + 0.02 + 0.010 * P['open']

    # cola
    wag, curl = P['tail']
    for i, e in enumerate(R.tail):
        if i == 0:
            e.matrix_basis = Matrix.Translation(R.tail_rest[0].translation) @ Euler((0, 0, rad(wag * 0.6)), 'XYZ').to_matrix().to_4x4() \
                @ Matrix.Translation(-R.tail_rest[0].translation) @ R.tail_rest[0]
        else:
            e.matrix_basis = R.tail_rest[i] @ Euler((rad(wag * 0.30), rad(-curl), 0), 'XYZ').to_matrix().to_4x4()

    # brazos
    hoffv = Vector(P['hip'])
    for side, sx in sgn.items():
        sh = Mh @ Vector((sx * SHO.x, SHO.y, SHO.z))
        hand = Vector(P['hand' + side]) + hoffv
        pc = (sh + hand) / 2 + Vector(P['elbow' + side])
        fing = P['fing' + side]
        zd = (Vector(fing).normalized() if fing else (hand - pc).normalized())
        palm = Vector(P['palm' + side])
        yv = -(palm - zd * palm.dot(zd))
        yv = yv.normalized() if yv.length > 1e-5 else Vector((0, 1, 0))
        xv = yv.cross(zd)
        M = Matrix((xv, yv, zd)).transposed().to_4x4()
        M.translation = hand
        R.hand[sx].matrix_basis = M
        R.arm[sx].set(sh, pc, hand + zd * 0.02, 0.092, 0.082)
    # piernas
    for side, sx in sgn.items():
        hj = Mh @ Vector((sx * HIPJ.x, HIPJ.y, HIPJ.z))
        fp = Vector(P['foot' + side])
        pitch, yawf, roll = P['footRot' + side]
        Mf = Matrix.Translation(fp) @ Euler((rad(pitch), rad(roll), rad(yawf)), 'YXZ').to_matrix().to_4x4()
        R.foot[sx].matrix_basis = Mf
        ank = Mf @ Vector((0, 0.11, 0.045))
        pc = (hj + ank) / 2 + Vector(P['knee' + side])
        R.leg[sx].set(hj, pc, ank, 0.135, 0.118)

    # sombra en el piso (en coordenadas del mundo; se achica al saltar)
    k = max(0.25, 1 - P['z'] * 0.55) * P['s']
    R.shadow.location = (P['x'] + hoff.x * P['s'], P['y'] + 0.06, 0.003)
    R.shadow.scale = (0.80 * k, 0.50 * k, 1)
    R.shadow.hide_render = P['shadow'] <= 0


# ------------------------------------------------------------------ biblioteca de poses
POSES = {
    'quieto': {},
    'saluda': dict(handR=(0.86, -0.14, 1.62), elbowR=(0.26, 0.0, -0.16), palmR=(0, -1, 0), fingR=(0.22, 0, 1),
                   head=(0, -3, 7), mouth='open', open=0.8, brow=(0.5, 0), tail=(18, 0), tilt=-3),
    'feliz': dict(handL=(-0.92, -0.12, 1.52), handR=(0.92, -0.12, 1.52), elbowL=(-0.22, 0, -0.18), elbowR=(0.22, 0, -0.18),
                  palmL=(0, -1, 0), palmR=(0, -1, 0), fingL=(-0.35, 0, 1), fingR=(0.35, 0, 1),
                  eyes='happy', mouth='open', open=1.0, brow=(0.9, 0), head=(0, -6, 0), tail=(25, 0)),
    'lengua': dict(mouth='tongue', eyes='happy', head=(0, 0, -9), brow=(0.4, 0), tail=(15, 0)),
    'yo': dict(handR=(0.20, -0.56, 0.98), elbowR=(0.30, -0.12, -0.10), palmR=(0, 1, 0.2), fingR=(-0.75, 0.15, 0.45),
               handL=(-0.50, -0.20, 0.62), elbowL=(-0.26, 0.04, 0.05), palmL=(1, 0.2, 0),
               head=(0, 2, -5), mouth='open', open=0.6, brow=(0.5, 0)),
    'senala': dict(handR=(1.16, -0.16, 1.08), elbowR=(0.0, 0.0, 0.10), palmR=(0, -0.3, -1), fingR=(1, 0, 0.05),
                   head=(22, 0, 4), look=(0.7, 0), mouth='open', open=0.7, twist=6, brow=(0.4, 0)),
    'muestra': dict(handR=(0.99, -0.30, 1.00), elbowR=(0.08, 0.0, -0.16), palmR=(0, -0.2, 1), fingR=(1, -0.2, 0.25),
                    handL=(-0.50, -0.20, 0.62), elbowL=(-0.26, 0.04, 0.05), palmL=(1, 0.2, 0),
                    head=(-10, 0, -4), mouth='open', open=0.6, brow=(0.5, 0), tilt=3),
    'sorpresa': dict(handL=(-0.98, -0.12, 1.08), handR=(0.98, -0.12, 1.08), elbowL=(-0.05, 0, 0.14), elbowR=(0.05, 0, 0.14),
                     palmL=(0, -1, 0), palmR=(0, -1, 0), fingL=(-0.5, 0, 1), fingR=(0.5, 0, 1),
                     eyes='wide', mouth='o', brow=(1.3, 0), lean=-7, head=(0, -6, 0), hip=(0, 0, 0.03), tail=(0, -14)),
    'guino': dict(eyeR='wink', mouth='open', open=0.5, head=(0, 0, 8), brow=(0.4, 0),
                  handR=(0.60, -0.42, 1.02), elbowR=(0.34, -0.05, -0.10), palmR=(-0.3, -1, 0), fingR=(-0.3, 0, 1)),
    'amor': dict(handL=(-0.36, -0.52, 1.20), handR=(0.36, -0.52, 1.20), elbowL=(-0.32, -0.05, -0.14), elbowR=(0.32, -0.05, -0.14),
                 palmL=(0.6, 0.6, 0), palmR=(-0.6, 0.6, 0), fingL=(0.55, 0, 0.8), fingR=(-0.55, 0, 0.8),
                 eyes='happy', mouth='smile', head=(0, 4, 9), brow=(0.6, 6), tail=(20, 0)),
    'piensa': dict(handR=(0.30, -0.62, 1.20), elbowR=(0.32, -0.08, -0.16), palmR=(-0.2, 1, 0.3), fingR=(-0.6, 0.1, 0.75),
                   handL=(-0.40, -0.36, 0.86), elbowL=(-0.30, 0.0, -0.05), palmL=(0.3, 1, 0), fingL=(1, -0.1, 0.1),
                   head=(-8, -5, -9), look=(-0.8, 0.9), mouth='smile', brow=(0.7, -7)),
    'timido': dict(handL=(-0.13, -0.60, 0.60), handR=(0.13, -0.60, 0.60), elbowL=(-0.34, -0.04, 0.0), elbowR=(0.34, -0.04, 0.0),
                   palmL=(0.3, 1, 0), palmR=(-0.3, 1, 0), fingL=(0.7, -0.2, -0.7), fingR=(-0.7, -0.2, -0.7),
                   head=(8, 9, 7), look=(0.4, -0.8), eyes='half', mouth='smile', brow=(0.2, 12), earL=16, earR=16, lean=4),
    'aullido': dict(head=(0, -34, 0), eyes='happy', mouth='o', brow=(0.8, 4), lean=-6,
                    handL=(-0.70, -0.10, 0.74), handR=(0.70, -0.10, 0.74), tail=(0, -8)),
    'triste': dict(head=(0, 12, -5), eyes='half', look=(0, -0.9), mouth='smile', brow=(0.0, 16), earL=24, earR=24, lean=6,
                   handL=(-0.58, -0.10, 0.60), handR=(0.58, -0.10, 0.60), tail=(0, 10)),
    'brinca': dict(z=0.55, handL=(-0.95, -0.10, 1.50), handR=(0.95, -0.10, 1.50), elbowL=(-0.2, 0, -0.15), elbowR=(0.2, 0, -0.15),
                   palmL=(0, -1, 0), palmR=(0, -1, 0), fingL=(-0.45, 0, 1), fingR=(0.45, 0, 1),
                   footL=(-0.34, -0.14, 0.26), footR=(0.34, -0.14, 0.26), footRotL=(-30, 14, 0), footRotR=(-30, -14, 0),
                   kneeL=(-0.10, -0.08, 0), kneeR=(0.10, -0.08, 0),
                   eyes='happy', mouth='open', open=1.0, brow=(1.0, 0), squash=-0.06, tail=(0, -12)),
    'sentado': dict(hip=(0, 0.04, -0.235), lean=-5,
                    footL=(-0.36, -0.66, 0.17), footR=(0.36, -0.66, 0.17), footRotL=(-72, 16, 0), footRotR=(-72, -16, 0),
                    kneeL=(-0.06, -0.10, 0.10), kneeR=(0.06, -0.10, 0.10),
                    handL=(-0.30, -0.50, 0.42), handR=(0.30, -0.50, 0.42), elbowL=(-0.30, 0.02, 0.02), elbowR=(0.30, 0.02, 0.02),
                    palmL=(0.2, 0.2, -1), palmR=(-0.2, 0.2, -1), fingL=(0.3, -1, -0.2), fingR=(-0.3, -1, -0.2),
                    mouth='tongue', head=(0, -2, 5), brow=(0.4, 0), tail=(10, 0)),
    'dormido': dict(hip=(0, 0.04, -0.235), lean=6,
                    footL=(-0.36, -0.66, 0.17), footR=(0.36, -0.66, 0.17), footRotL=(-72, 22, 0), footRotR=(-72, -22, 0),
                    kneeL=(-0.06, -0.10, 0.10), kneeR=(0.06, -0.10, 0.10),
                    handL=(-0.30, -0.50, 0.42), handR=(0.30, -0.50, 0.42), elbowL=(-0.30, 0.02, 0.02), elbowR=(0.30, 0.02, 0.02),
                    palmL=(0.2, 0.2, -1), palmR=(-0.2, 0.2, -1), fingL=(0.3, -1, -0.2), fingR=(-0.3, -1, -0.2),
                    head=(0, 20, 10), eyes='blink', mouth='smile', brow=(-0.2, 8), earL=14, earR=14, tail=(0, 12)),
}


def pose(name, **over):
    d = dict(POSES[name])
    d.update(over)
    return d


def walk(ph, amp=1.0):
    """Ciclo de caminata (ph en vueltas). Avanza 0.80*amp por vuelta en la dirección a la que mira."""
    A = 0.20 * amp

    def foot(p):
        p = p % 1.0
        if p < 0.5:                      # apoyada: va hacia atrás
            k = p / 0.5
            return A - 2 * A * k, 0.0, 0.0
        k = (p - 0.5) / 0.5              # en el aire: vuelve adelante
        return -A + 2 * A * (0.5 - 0.5 * math.cos(math.pi * k)), 0.15 * math.sin(math.pi * k) * amp, 26 * math.sin(2 * math.pi * k)
    fl, fr = foot(ph), foot(ph + 0.5)
    sw = math.sin(2 * math.pi * ph)
    bob = 0.035 * abs(math.cos(2 * math.pi * ph)) * amp
    return dict(
        footL=(-0.235, -0.09 - fl[0], 0.09 + fl[1]), footR=(0.235, -0.09 - fr[0], 0.09 + fr[1]),
        footRotL=(fl[2] * 0.5 - (12 if fl[1] > 0 else 0), 8, 0), footRotR=(fr[2] * 0.5 - (12 if fr[1] > 0 else 0), -8, 0),
        hip=(0, 0, bob - 0.015), tilt=3.0 * sw * amp, twist=5 * sw * amp, lean=4 * amp,
        handL=(-0.62, -0.06 - 0.26 * sw * amp, 0.68 + 0.05 * abs(sw)), handR=(0.62, -0.06 + 0.26 * sw * amp, 0.68 + 0.05 * abs(sw)),
        head=(0, -2 + 1.5 * math.cos(4 * math.pi * ph), -2.5 * sw * amp), tail=(16 * sw, 0),
        mouth='open', open=0.6, brow=(0.3, 0),
    )
