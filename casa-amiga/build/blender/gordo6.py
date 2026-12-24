# Gordo 6: Gordo de peluche fino, copiado de sus fotos (gorro oscuro en forma de corazón, cejas claras, lomo plateado, melena blanca, cola de plumero).
# El pelo es cabello de verdad de Blender (curvas por mechones), no triángulos.
# Uso: import gordo6; gordo6.gordo(W, pose='echado' | 'flotador', gorro=True, bufanda=True, pelo=1.0)   deja W.gordo, W.cabeza, W.cola, W.ojos
import bpy, math, numpy as np
from mathutils import Vector, Euler, Matrix, kdtree
import maqueta as Q
from maqueta import Junta, malla, obj, mat, lin, esf, torno, M, rad, TAU, ruido
from gordo5 import mallar, sd_elip, sd_cono, smin
L_ = lambda h: np.array(lin(h)); BL, CR, PL, GR, NE = L_('#fdfaf5'), L_('#efe5d8'), L_('#b9b7ba'), L_('#77757b'), L_('#34333a')
mezcla = lambda a, b, k: a * (1 - np.asarray(k)[:, None]) + b * np.asarray(k)[:, None]
paso = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
un = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)

def mat_pelo():
    m = bpy.data.materials.get('pelaje')
    if m: return m
    m = bpy.data.materials.new('pelaje'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; L.new(a.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .55; b.inputs['Specular IOR Level'].default_value = .22; b.inputs['Sheen Weight'].default_value = .25; b.inputs['Sheen Roughness'].default_value = .4; return m
def pelo(nombre, V, F, color, largo, flujo, n, padre, r, libre=None, mech=900, k=5, grueso=.0021, junta=.62, alza=.55, cae=.25):
    """n pelos por área. color(P)->RGB, largo(P)->longitud, flujo(P)->hacia dónde peina. mech = cuántos mechones."""
    A, B, D = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; E = V[F[:, 3]] if F.shape[1] > 3 else D; no = np.cross(D - A, E - B); ar = np.linalg.norm(no, axis=1); no = no / (ar[:, None] + 1e-12); cen = V[F].mean(1); LL = largo(cen); w = ar * (LL > .001) * (libre(cen) if libre else 1); w = w / w.sum()
    # normales suaves por vértice
    vn = np.zeros_like(V); [np.add.at(vn, F[:, j], no * ar[:, None]) for j in range(F.shape[1])]; vn = un(vn)
    def siembra(q): f = r.choice(len(F), q, p=w); a, b = r.random((2, q, 1)); P = (A[f] * (1 - a) + B[f] * a) * (1 - b) + (E[f] * (1 - a) + D[f] * a) * b; N_ = un((vn[F[f, 0]] * (1 - a) + vn[F[f, 1]] * a) * (1 - b) + (vn[F[f, 3 if F.shape[1] > 3 else 2]] * (1 - a) + vn[F[f, 2]] * a) * b); return P, N_
    def peina(P, N_, ru): f = flujo(P); f = f - N_ * (f * N_).sum(1, keepdims=True); return un(un(f) + r.normal(0, ru, P.shape))
    P, N_ = siembra(n); T = peina(P, N_, .10); L0 = largo(P) * r.uniform(.72, 1.12, n) * np.where(r.random(n) < .08, 1.22, 1.0); C = color(P) * (r.uniform(.86, 1.10, n))[:, None]
    MP, MN = siembra(mech); MT = peina(MP, MN, .20); ML = largo(MP) * r.uniform(.9, 1.25, mech); punta = MP + MN * ML[:, None] * alza * .75 + MT * ML[:, None] * .95 + np.array((0, 0, -1.)) * ML[:, None] * cae
    kd = kdtree.KDTree(mech); [kd.insert(p, i) for i, p in enumerate(MP)]; kd.balance(); cual = np.array([kd.find(p)[1] for p in P]); u = np.linspace(0, 1, k); X = np.zeros((n, k, 3))
    for j, t in enumerate(u):
        rec = P + N_ * (L0 * alza * (t - .45 * t * t))[:, None] + T * (L0 * (.35 * t + .65 * t * t))[:, None] + np.array((0, 0, -1.)) * (L0 * cae * t * t)[:, None]; g = (junta * t ** 1.5) * np.clip(L0 / (ML[cual] + 1e-6), 0, 1); mp = P + (punta[cual] - MP[cual]) * t * (L0 / (ML[cual] + 1e-6))[:, None]; mp = mp * .45 + (MP[cual] + (punta[cual] - MP[cual]) * t) * .55; X[:, j] = rec * (1 - g[:, None]) + mp * g[:, None]
    h = bpy.data.hair_curves.new(nombre); h.add_curves([k] * n); h.position_data.foreach_set('vector', X.astype(np.float32).ravel()); rr = np.tile(grueso * (1 - .82 * u ** 1.6), n) * np.repeat(r.uniform(.8, 1.25, n), k); a = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', rr.astype(np.float32))
    cc = np.repeat(C, k, 0) * np.tile(.80 + .30 * u, n)[:, None]; c4 = np.ones((n * k, 4), np.float32); c4[:, :3] = np.clip(cc, 0, .97); a = h.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', c4.ravel()); h.set_types(type='CATMULL_ROM'); h.materials.append(mat_pelo()); o = bpy.data.objects.new(nombre, h); bpy.context.scene.collection.objects.link(o); o.parent = padre; return o

# ------------------------------------------------------------------ cabeza
def f_cabeza(P):
    d = sd_elip(P, (0, .03, .015), (.232, .205, .198))
    for s in (-1, 1): d = smin(d, sd_elip(P, (s * .125, -.045, -.085), (.128, .125, .112)), .06)
    d = smin(d, sd_elip(P, (0, -.150, -.035), (.075, .125, .062)), .05); d = smin(d, sd_elip(P, (0, -.232, -.080), (.090, .112, .066)), .035)
    for s in (-1, 1): d = smin(d, sd_elip(P, (s * .040, -.285, -.098), (.050, .062, .044)), .022)
    d = smin(d, sd_elip(P, (0, -.215, -.140), (.058, .088, .034)), .025); d = smin(d, sd_elip(P, (0, .07, -.15), (.20, .17, .15)), .07)
    for s in (-1, 1): d = -smin(-d, sd_elip(P, (s * .083, -.212, .026), (.045, .030, .034)), .018)     # cuenca del ojo
    return d
def f_oreja(P):
    d = None
    for s in (-1, 1): e = sd_cono(P * np.array([1, 1.7, 1]), (s * .126, .04, .12), (s * .166, .045, .288), .090, .026); e = -smin(-e, sd_cono(P * np.array([1, 1.7, 1]), (s * .131, -.095, .13), (s * .166, -.040, .268), .066, .014), .012); d = e if d is None else np.minimum(d, e)
    return d
def color_cabeza(P):
    x, y, z = P.T; ax = np.abs(x); b = np.interp(ax, [0, .022, .050, .085, .125, .165, .205, .26], [.022, .050, .112, .118, .085, .010, -.050, -.075]); b = b - .10 * paso(.02, .10, y); an = .012 + .035 * paso(-.02, .10, y)
    k = paso(-an, an, z - b); C = mezcla(np.broadcast_to(BL, P.shape), np.broadcast_to(NE, P.shape), k * .96); gr = np.exp(-((z - b) / .038) ** 2) * paso(.06, .14, ax) * .62; C = mezcla(C, np.broadcast_to(GR, P.shape), gr)
    lin_ = np.exp(-(ax / .013) ** 2) * paso(-.03, .03, z) * paso(.055, .03, z - .015) * (y < -.05) * .75; C = mezcla(C, np.broadcast_to(GR, P.shape), lin_)      # trazo entre los ojos
    an_ = np.exp(-(((ax - .083) / .052) ** 2 + ((z - .020) / .038) ** 2)) * (y < -.08); C = mezcla(C, np.broadcast_to(GR * .8, P.shape), np.clip(an_ * 1.0 - .52, 0, 1) * 1.1); return mezcla(C, np.broadcast_to(CR, P.shape), paso(-.06, -.14, z) * .35 * (y < -.1))
def largo_cabeza(P):
    x, y, z = P.T; hoc = np.linalg.norm((P - np.array((0, -.30, -.09))) * np.array((1, .9, 1)), axis=1); l = .016 + .030 * paso(.10, .24, hoc) + .055 * paso(.10, .20, np.abs(x)) * paso(.02, -.08, z) + .050 * paso(-.02, .12, y) * paso(0, -.10, z); return np.where(z < -.22, l * .6, l)
def flujo_cabeza(P): d = P - np.array((0, -.36, -.02)); d = un(d) + np.stack([P[:, 0] * 1.5, .5 + 0 * P[:, 0], -.35 + 0 * P[:, 0] + 1.6 * np.clip(P[:, 2], 0, 1)], -1); return d

def mat_iris():
    m = bpy.data.materials.new('iris'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0]); cx = N.new('ShaderNodeCombineXYZ'); L.new(sx.outputs[0], cx.inputs[0]); L.new(sx.outputs[2], cx.inputs[1]); le = N.new('ShaderNodeVectorMath'); le.operation = 'LENGTH'; L.new(cx.outputs[0], le.inputs[0]); cr = N.new('ShaderNodeValToRGB'); mr = N.new('ShaderNodeMapRange'); mr.inputs[2].default_value = .036; L.new(le.outputs['Value'], mr.inputs[0]); L.new(mr.outputs[0], cr.inputs[0]); e = cr.color_ramp.elements; e[0].position = .66; e[0].color = (.006, .004, .003, 1); e[1].position = .74; e[1].color = (.085, .034, .012, 1); q = e.new(.88); q.color = (.050, .020, .008, 1); q = e.new(.93); q.color = (.008, .005, .004, 1); L.new(cr.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .05; b.inputs['Coat Weight'].default_value = 1; b.inputs['Specular IOR Level'].default_value = .5; return m
def cabeza(W, padre, loc, esc, r, dens=1.0, lengua=True, gorro=False):
    h = W.cabeza = obj('cabeza', None, loc, padre=padre, esc=esc); MF = mat('piel6', attr='Col', rough=.9, bump=(30, .05)); V, F = mallar(f_cabeza, (-.34, -.42, -.34), (.34, .32, .26), .0125); C = color_cabeza(V); obj('piel_c', malla('piel_c', V, F, MF, C * .80), padre=h)
    J = Junta(); E, FE = esf(24, 16); ojo_ = lambda P: (np.minimum.reduce([np.linalg.norm((P - np.array(c)) / np.array(q), axis=1) for c, q in (((-.083, -.196, .024), (.044, .06, .036)), ((.083, -.196, .024), (.044, .06, .036)), ((0, -.34, -.045), (.046, .05, .036)), ((0, -.30, -.135), (.045, .07, .020)))]) > 1).astype(float)
    pelo('pelo_c', V, F, color_cabeza, largo_cabeza, flujo_cabeza, int(60000 * dens), h, r, ojo_, 1500, 4, .0019 / dens ** .4, .5, .42, .18)
    V, F = mallar(f_oreja, (-.27, -.08, .05), (.27, .12, .36), .0085); den = lambda P: paso(.010, -.004, P[:, 1]) * paso(.14, .17, P[:, 2]) * paso(.300, .275, P[:, 2]) * paso(.052, .036, np.abs(np.abs(P[:, 0]) - .100 - .25 * P[:, 2] + .012)); co = lambda P: mezcla(np.broadcast_to(NE * 1.05, P.shape), np.broadcast_to(L_('#e9c9bd'), P.shape), den(P)); obj('oreja', malla('oreja', V, F, MF, co(V)), padre=h); pelo('pelo_o', V, F, co, lambda P: .017 + 0 * P[:, 0], lambda P: np.stack([np.sign(P[:, 0]) * .25, .2 + 0 * P[:, 0], 1 + 0 * P[:, 0]], -1), int(9000 * dens), h, r, None, 500, 4, .0017 / dens ** .4, .4, .45, 0)
    neg = mat('nariz6', (.012, .010, .011), rough=.28, bump=(90, .02)); neg.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .4
    fn = lambda P: -smin(-smin(sd_elip(P, (0, -.340, -.044), (.041, .028, .026)), sd_elip(P, (0, -.338, -.062), (.024, .024, .020)), .02), np.minimum(sd_elip(P, (-.022, -.366, -.050), (.009, .012, .007)), sd_elip(P, (.022, -.366, -.050), (.009, .012, .007))), .006); V, F = mallar(fn, (-.06, -.39, -.10), (.06, -.30, -.005), .0045); obj('nariz', malla('nariz', V, F, neg), padre=h)
    W.ojos = []; mi = mat_iris(); bl, _ = Q.emisor('brillo6', (1, 1, 1), 1.3); mo = malla('ojo', E * [.0355, .0355, .0355], FE, mi); pa = mat('parpado', (.014, .012, .014), rough=.45, bump=(60, .02))
    for s in (-1, 1):
        g = obj('ojo', None, (s * .083, -.184, .024), (0, 0, s * rad(12)), padre=h); W.ojos.append(g); obj('ojo', mo, padre=g); obj('brillo', malla('brillo', E * .0088, FE, bl), (.011, -.0340, .013), padre=g); obj('brillo', malla('brillo', E * .0040, FE, bl), (-.011, -.0345, -.010), padre=g); J = Junta()
        for a in np.linspace(rad(-12), rad(192), 22): J.mas(E * (.0055 + .0032 * max(0, math.sin(a))), FE, (1, 1, 1), M((.0375 * math.cos(a), -.018 - .010 * abs(math.sin(a)), .0335 * math.sin(a) + .001)))
        for a in np.linspace(rad(195), rad(345), 14): J.mas(E * .0040, FE, (1, 1, 1), M((.037 * math.cos(a), -.018, .031 * math.sin(a))))
        obj('parpado', J.cerrar('parpado', pa), padre=g); v, f = esf(28, 20); v = v[f].reshape(-1, 4, 3); ok = (v[..., 2].min(1) > .50 - .10 * s * v[..., 0].mean(1) * 0) & (v[..., 1].mean(1) < .5); v = v[ok].reshape(-1, 3); obj('parpado', malla('parpado', v * .0385, np.arange(len(v)).reshape(-1, 4), pa), padre=g)
    J = Junta()
    for s in (-1, 1):
        for a in np.linspace(0, 1, 16): J.mas(E * (.0052 - .002 * a), FE, (1, 1, 1), M((s * .096 * a, -.351 + .108 * a * a, -.126 - .030 * math.sin(a * math.pi) + .052 * a ** 2.2)))
    for a in np.linspace(0, 1, 6): J.mas(E * .0045, FE, (1, 1, 1), M((0, -.349 - .002 * a, -.085 - .040 * a)))
    obj('boca', J.cerrar('boca', pa), padre=h)
    if lengua:
        le = mat('lengua6', L_('#ee7f90'), rough=.32, bump=(60, .03), sss=.25); fl = lambda P: -smin(-smin(sd_elip(P, (0, -.292, -.160), (.032, .034, .030)), sd_elip(P, (0, -.312, -.190), (.031, .017, .036)), .02), np.linalg.norm((P - np.array((0, -.331, -.185))) / np.array((.12, 1, 1.0)), axis=1) * .3 - .0009, .005); V, F = mallar(fl, (-.05, -.34, -.24), (.05, -.24, -.11), .006); W.lengua = obj('lengua', malla('lengua', V, F, le), padre=h)
    if gorro: W.gorro = gorro_lana(h, r)
    return h

# ------------------------------------------------------------------ lana: gorro con pompón y bufanda (tejido de trenza)
def mat_lana(): return bpy.data.materials.get('lana') or mat('lana', attr='Col', rough=.95, bump=(120, .06), var=.05)
def pelusa(nombre, V, F, C, n, l, padre, r): return pelo(nombre, V, F, C, lambda P: l + 0 * P[:, 0], lambda P: r.normal(size=P.shape), n, padre, r, None, max(50, n // 6), 3, .0010, .1, .7, 0)
def gorro_lana(h, r, c1='#f0932b', c2='#fff3df'):
    g = obj('gorro', None, (0, .035, .075), (rad(-7), 0, 0), padre=h); A, B = L_(c1), L_(c2); nt, nz = 288, 60; J = Junta()
    a = np.linspace(0, TAU, nt, endpoint=False); u = np.linspace(0, 1, nz); UU, AA = np.meshgrid(u, a, indexing='ij'); R = .238 * np.cos(UU * math.pi / 2 * .985) ** .62; Z = .030 + .185 * np.sin(UU * math.pi / 2); ca = AA * 24 / TAU * TAU; p = np.sin(ca * .5) ; pun = np.abs(np.sin(AA * 24)) ** .7 * (.5 + .5 * np.abs(np.sin(UU * 46 + np.where(np.sin(AA * 24) > 0, 1, -1) * AA * 24 * .6))) * .0095 * (1 - UU * .4); R = R + pun; V = np.stack([R * np.cos(AA), R * .93 * np.sin(AA), Z + pun * .5], -1).reshape(-1, 3); F = np.array([(i * nt + j, i * nt + (j + 1) % nt, (i + 1) * nt + (j + 1) % nt, (i + 1) * nt + j) for i in range(nz - 1) for j in range(nt)]); fr = ((UU > .34) & (UU < .50)).ravel(); C = np.where(fr[:, None], B, A) * (.72 + 28 * pun.ravel()[:, None]); J.mas(V, F, C)
    m = 28; b = np.linspace(0, TAU, m, endpoint=False); AA, BB = np.meshgrid(a, b, indexing='ij'); re = .0075 * np.abs(np.sin(AA * 36)) ** .8; rr = .036 + re; X = (.238 + rr * np.cos(BB) * .62); V = np.stack([X * np.cos(AA), X * .93 * np.sin(AA), .022 + rr * 1.15 * np.sin(BB)], -1).reshape(-1, 3); F = np.array([(i * m + j, ((i + 1) % nt) * m + j, ((i + 1) % nt) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(nt) for j in range(m)]); J.mas(V, F, B * (.74 + 32 * re.ravel()[:, None])); me = J.cerrar('gorro', mat_lana()); obj('gorro_m', me, padre=g)
    E, FE = esf(24, 16); PO = E * .070; pelo('pompon', PO, FE, lambda P: np.broadcast_to(B, P.shape) * .98, lambda P: .046 + 0 * P[:, 0], lambda P: P + r.normal(0, .02, P.shape), 7000, obj('pom', malla('pom', PO * .9, FE, mat_lana(), np.broadcast_to(B, PO.shape)), (0, 0, .245), padre=g), r, None, 260, 3, .0030, .25, 1.1, 0); return g
def tubo(J, X, w, h, c, giro=0, trenza=26, punta=False):                                      # tira tejida a lo largo de la línea X (n, 3), ancho w, grueso h
    n = len(X); T = un(np.gradient(X, axis=0)); up = np.array((0, 0, 1.)); m = 24; b = np.linspace(0, TAU, m, endpoint=False); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]); V = []; CC = []
    for i in range(n):
        S = np.cross(T[i], up if np.ndim(giro) == 0 else giro[i]); S = S / (np.linalg.norm(S) + 1e-9); U = np.cross(S, T[i]); q = np.abs(np.sin(s[i] * trenza * 8 + 1.2 * np.sin(b * 2))) ** .7; e = 1 + .16 * q * h / h; V.append(X[i] + S * (np.sign(np.cos(b)) * np.abs(np.cos(b)) ** .8 * w * e)[:, None] + U * (np.sign(np.sin(b)) * np.abs(np.sin(b)) ** .8 * h * e)[:, None]); CC.append(np.outer(.72 + .34 * q, c))
    V, CC = np.vstack(V), np.vstack(CC); F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n - 1) for j in range(m)]; J.mas(V, F, CC)

# ------------------------------------------------------------------ cuerpo
def f_echado(P):                                                                              # echado, patas adelante (para la tarima)
    d = sd_elip(P, (-.02, .03, .27), (.56, .29, .26))
    for q, k in [(sd_elip(P, (-.42, .03, .25), (.31, .32, .26)), .08), (sd_elip(P, (.36, -.04, .38), (.29, .28, .35)), .09), (sd_elip(P, (.39, -.12, .52), (.21, .21, .22)), .08), (sd_cono(P, (.23, -.18, .15), (.20, -.60, .078), .105, .082), .05), (sd_cono(P, (.53, -.16, .15), (.55, -.61, .078), .105, .082), .05), (sd_cono(P, (-.38, -.20, .11), (-.14, -.45, .072), .11, .078), .05)]: d = smin(d, q, k)
    for px, py in ((.20, -.64), (.55, -.65)):
        for e in (-.050, 0, .050): d = smin(d, sd_elip(P, (px + e, py - .020 * (e == 0), .062), (.036, .058, .048)), .012)
    return np.maximum(d, -P[:, 2])
def f_flota(P):                                                                               # metido en la dona: pecho afuera y las dos patas apoyadas en el glaseado
    d = sd_elip(P, (0, .10, .10), (.36, .34, .40)); d = smin(d, sd_elip(P, (0, .34, .00), (.33, .32, .30)), .10); d = smin(d, sd_elip(P, (0, .02, .36), (.25, .23, .26)), .09)
    for s in (-1, 1): d = smin(d, sd_cono(P, (s * .24, -.10, .22), (s * .27, -.42, .235), .118, .098), .05); d = smin(d, sd_cono(P, (s * .27, -.42, .235), (s * .255, -.67, .115), .098, .080), .04)
    for s in (-1, 1):
        for e in (-.048, 0, .048): d = smin(d, sd_elip(P, (s * .255 + e, -.715 - .020 * (e == 0), .075 + .008 * (e == 0)), (.036, .058, .046)), .012)
    return d
def gordo(W, MF=None, pose='echado', gorro=False, bufanda=False, dens=1.0, loc=(1.58, -1.22, .305), giro=-6, esc=1.16, semilla=4):
    r = np.random.default_rng(semilla); MP = mat('piel6', attr='Col', rough=.9, bump=(30, .05)); g = W.gordo = obj('gordo', None, loc, (0, 0, rad(giro)), esc); una = mat('una6', (.03, .025, .025), rough=.4, bump=(5, 0)); E, FE = esf(10, 8); J = Junta()
    if pose == 'echado':
        V, F = mallar(f_echado, (-.85, -.80, -.03), (.90, .45, .86), .021); alt = lambda P: P[:, 2] - .30 - .08 * np.clip(P[:, 0], 0, 1) + .030 * np.clip(ruido(P[:, 0] * 9, P[:, 1] * 7 + P[:, 2] * 5, 31), -1, 1); pata = lambda P: paso(-.22, -.38, P[:, 1])
        def col(P): a = alt(P); k = paso(-.02, .10, a) * paso(-.16, -.02, P[:, 1]); osc = paso(.10, .24, a + .03 * ruido(P[:, 0] * 11, P[:, 1] * 9, 33)) * k; C = mezcla(np.broadcast_to(BL, P.shape), np.broadcast_to(PL, P.shape), np.clip(k * 1.05, 0, 1)); C = mezcla(C, np.broadcast_to(GR * .72, P.shape), np.clip(osc, 0, 1) * .85); return mezcla(C, np.broadcast_to(CR, P.shape), .28 * paso(.14, .02, P[:, 2]))
        lar = lambda P: (.062 + .050 * paso(.10, .40, P[:, 0]) * paso(-.05, -.25, P[:, 1]) * paso(.25, .45, P[:, 2]) + .025 * paso(-.2, -.55, P[:, 0])) * (1 - .72 * pata(P)); flu = lambda P: np.stack([-.9 + .9 * pata(P) - .2 * P[:, 0], -.35 * pata(P) - .5 * paso(.1, .5, P[:, 0]) * paso(.0, -.2, P[:, 1]), -.75 + .3 * pata(P)], -1); patas = ((.20, -.64, .062), (.55, -.65, .062)); hl, he, cl = (.395, -.23, .760), 1.18, (-.64, .08, .24)
    else:
        V, F = mallar(f_flota, (-.55, -.85, -.36), (.55, .75, .68), .020); pata = lambda P: paso(-.22, -.40, P[:, 1])
        def col(P): k = paso(-.02, .16, P[:, 1] + .03 * ruido(P[:, 0] * 9, P[:, 2] * 8, 31)); osc = paso(.14, .34, P[:, 1] + .04 * ruido(P[:, 0] * 11, P[:, 2] * 9, 33)); C = mezcla(np.broadcast_to(BL, P.shape), np.broadcast_to(PL, P.shape), k); return mezcla(C, np.broadcast_to(GR * .72, P.shape), osc * .85)
        lar = lambda P: (.055 + .060 * paso(-.02, -.18, P[:, 1]) * paso(.15, .40, P[:, 2]) * paso(.30, .15, np.abs(P[:, 0]))) * (1 - .70 * pata(P)); flu = lambda P: np.stack([.6 * P[:, 0], -.9 * pata(P) + .3 * paso(0, .2, P[:, 1]), -1 + .75 * pata(P)], -1); patas = ((-.255, -.70, .078), (.255, -.70, .078)); hl, he, cl = (0, -.13, .70), 1.20, (.02, .60, .22)
    zb = .455 if pose != 'echado' else .500; sinb = (lambda P: 1 - .97 * np.exp(-((P[:, 2] - zb - .03) / .085) ** 4) * (P[:, 0] > (-.9 if pose != 'echado' else .05))) if bufanda else None
    obj('piel', malla('piel', V, F, MP, col(V) * .82), padre=g); pelo('pelo', V, F, col, lar, flu, int(95000 * dens), g, r, sinb, 2600, 5, .0026 / dens ** .4, .60, .50, .30)
    for px, py, pz in patas:
        for e in (-.0265, .0265):
            for a in np.linspace(0, 1, 9): J.mas(E * .0062, FE, (1, 1, 1), M((px + e, py - .040 - .028 * math.sin(a * 2.2), pz + .040 - .072 * a)))
    obj('deditos', J.cerrar('deditos', una), padre=g); cabeza(W, g, hl, he, r, dens, True, gorro)
    def fc(P):
        d = None
        for a in np.linspace(0, 1, 9): c = ((-.02 - .20 * math.sin(a * 2.7)) if pose == 'echado' else .10 * math.sin(a * 2.7), 0 if pose == 'echado' else .06 * math.sin(a * 2.5), .34 * a + .02); e = sd_elip(P, c, (.082 + .045 * math.sin(a * 2.9), .080 + .03 * math.sin(a * 2.9), .085)); d = e if d is None else smin(d, e, .05)
        return d
    c = W.cola = obj('cola', None, cl, padre=g); V, F = mallar(fc, (-.45, -.20, -.12), (.32, .26, .52), .022); cc = lambda P: mezcla(np.broadcast_to(BL, P.shape), np.broadcast_to(GR * .85, P.shape), paso(.05, -.02, P[:, 0] + .03 * ruido(P[:, 2] * 12, P[:, 1] * 9, 35)) * paso(.40, .25, P[:, 2]) * .8 if pose == 'echado' else paso(.02, .08, P[:, 1]) * .7); obj('piel_k', malla('piel_k', V, F, MP, cc(V) * .82), padre=c); pelo('pelo_k', V, F, cc, lambda P: .105 + 0 * P[:, 0], lambda P: np.stack([-.35 + 0 * P[:, 0], 0 * P[:, 0], 1 + 0 * P[:, 0]], -1), int(22000 * dens), c, r, None, 420, 5, .0030 / dens ** .4, .7, .75, .1)
    if bufanda:                                                                              # bufanda amarilla: vuelta gruesa y dos puntas con flecos
        J = Junta(); am = L_('#ffc62e'); a = np.linspace(0, TAU, 150); cx, cy, cz, R1, R2 = (0, .02, .455, .300, .300) if pose != 'echado' else (.385, -.10, .500, .305, .305)
        for dz, k in ((0, 1.0), (.070, .92)): X = np.stack([cx + R1 * k * np.cos(a), cy + R2 * k * np.sin(a), cz + dz + .035 * np.sin(a) * (1 if pose != 'echado' else .8)], -1); tubo(J, X, .046, .052, am)
        for s, la, y0 in ((.045, .30, -.02), (-.035, .23, -.012)):
            u = np.linspace(0, 1, 40); X = np.stack([cx + s + .10 * (1 if s > 0 else -.5) * u ** 1.3, cy - R2 - .040 + y0 - .045 * np.sin(u * 2.0), cz + .02 - la * u], -1); tubo(J, X, .052, .017, am, giro=np.tile((0, 1., 0), (40, 1)))
            for q in np.linspace(-.045, .045, 7): Y = X[-1] + np.stack([q * np.ones(8) + .004 * np.sin(np.arange(8) + q * 90), np.zeros(8), -np.linspace(0, .060, 8)], -1); tubo(J, Y, .006, .006, am * 1.05)
        J.mas(E * [.060, .042, .056], FE, am * .95, M((cx + .005, cy - R2 - .045, cz + .025))); W.bufanda = obj('bufanda', J.cerrar('bufanda', mat_lana()), padre=g)
    return g

if __name__ == '__main__':                                                                   # prueba: python3.11 gordo6.py <salida.png> <pose> <ancho> <alto> <muestras>
    import sys, time
    out, pose, w, h, m = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); W = Q.Mundo(); W.sc = bpy.context.scene; W.solo_mallas = True
    gordo(W, None, pose, pose != 'echado', True, loc=(0, 0, 0), giro=0, esc=1.0); obj('piso', malla('piso', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], mat('piso', lin('#8fcf9a')))) if pose == 'echado' else None
    wd = bpy.data.worlds.new('w'); W.sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (*lin('#cfe6f5'), 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .8; l = bpy.data.lights.new('s', 'SUN'); l.energy = 4.2; l.angle = rad(8); l.color = (1, .86, .68); o = bpy.data.objects.new('s', l); W.sc.collection.objects.link(o); o.rotation_euler = (rad(50), 0, rad(38)); c = bpy.data.cameras.new('c'); W.cam = bpy.data.objects.new('c', c); W.sc.collection.objects.link(W.cam); W.sc.camera = W.cam
    print('armado %.1f s' % (time.time() - t0)); (Q.camara(W, (1.6, -3.6, 1.15), (.05, -.05, .52), 62, 5) if pose == 'echado' else Q.camara(W, (.55, -3.4, 1.0), (0, 0, .50), 62, 5)); Q.ajustes(W, w, h, m, .05); W.sc.render.filepath = out; t0 = time.time(); bpy.ops.render.render(write_still=True); print('render %.1f s' % (time.time() - t0))
