# «Gordo se metió al tinto», versión mejorada: Gordo de peluche (gordo6) metido en una dona, taza esmaltada con pecas, café con crema y burbujas,
# isla con pasto de verdad, pinos de agujas, luz dorada, vapor suave y mesa de madera con veta.
# Uso: python3.11 tinto.py <carpeta> <ancho> <alto> <muestras> <cuadros: ini:fin:paso[,…]>   (360 cuadros = 15 s a 24 por segundo; misma cámara y tiempos que cafe.py)
import sys, os, math, time, numpy as np, bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import maqueta as Q, lindo as LI, gordo6 as G6
from maqueta import sm, rebote, lin, TAU, rad, M, Junta, obj, malla, mat, caja, torno, esf, petalo, ruido
from lindo import L_, un
FPS, N = 24, 360; CIE = (0, .10, .20, .45, 1); RI, RE, CAFE, MESA = 10.0, 10.5, -.55, -14.0; IS = Vector((0, 2.6, 0)); DONA = Vector((-.1, -5.9, CAFE))
mz = lambda a, b, u: tuple(np.array(a, float) * (1 - u) + np.array(b, float) * u); ent = lambda b, a, c: min(1.0, max(0.0, (b - a) / (c - a)))
Q.HORAS['frio'] = (['#fff3dc', '#e9f3ee', '#aee0f2', '#6cc3ec', '#3aa2dc'], '#ffe2b6', 5.0, 34, -56, '#cfe0ee', .95, '#cfe8ee', 90, 330, 130, .25, 0, 0)
Q.HORAS['miel'] = (['#ffedc9', '#d9ecee', '#9bd5ee', '#66bfe6', '#3f9fd6'], '#ffd7a6', 4.7, 27, -60, '#f0e6d6', .95, '#ffe2bd', 110, 360, 170, .75, 0, 0)
ZR = lambda z: 9.1 + (RE - 9.1) * np.clip((z - MESA - .6) / 13.9, 0, 1) ** .8

def mat_taza():                                                                              # esmalte crema con pecas y brillo
    m = bpy.data.materials.new('esmalte'); N, L, b = LI.nodos(m); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; tc = N.new('ShaderNodeTexCoord'); vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 2.3; L.new(tc.outputs['Object'], vo.inputs['Vector']); sp = N.new('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'], sp.inputs[0]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = .115; L.new(sp.outputs[0], mu.inputs[0]); le = N.new('ShaderNodeMath'); le.operation = 'LESS_THAN'; L.new(vo.outputs['Distance'], le.inputs[0]); L.new(mu.outputs[0], le.inputs[1])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = .72; L.new(le.outputs[0], k.inputs[0]); L.new(k.outputs[0], mx.inputs[0]); L.new(a.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*lin('#8a5a34'), 1); L.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .30; b.inputs['Coat Weight'].default_value = .9; b.inputs['Coat Roughness'].default_value = .05; b.inputs['Subsurface Weight'].default_value = 0
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .9; L.new(tc.outputs['Object'], nz.inputs['Vector']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .10; bp.inputs['Distance'].default_value = .25; L.new(nz.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); L.new(bp.outputs[0], b.inputs['Coat Normal']); return m
def mat_cafe(W):                                                                             # café oscuro con remolinos de crema que se mueven despacio
    m = bpy.data.materials.new('cafe_l'); N, L, b = LI.nodos(m); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; sp = N.new('ShaderNodeSeparateColor'); L.new(a.outputs['Color'], sp.inputs[0]); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs[0]); W.cafe_mp = mp.inputs['Location']; n0 = N.new('ShaderNodeTexNoise'); n0.inputs['Scale'].default_value = .30; n0.inputs['Detail'].default_value = 5; n0.inputs['Distortion'].default_value = 2.6; L.new(mp.outputs[0], n0.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .44; mr.inputs[2].default_value = .70; L.new(n0.outputs[0], mr.inputs[0]); s = N.new('ShaderNodeMath'); s.operation = 'MULTIPLY_ADD'; s.inputs[1].default_value = .55; L.new(mr.outputs[0], s.inputs[0]); L.new(sp.outputs[0], s.inputs[2]); cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = 0; e[0].color = (*lin('#5a2a10'), 1); e[1].position = 1; e[1].color = (*lin('#f0c48a'), 1); q = e.new(.35); q.color = (*lin('#8a4a1e'), 1); q = e.new(.65); q.color = (*lin('#c98a4a'), 1); L.new(s.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .11; b.inputs['Specular IOR Level'].default_value = .32; b.inputs['Specular Tint'].default_value = (1, .80, .60, 1); b.inputs['Coat Weight'].default_value = 0; b.inputs['Coat Roughness'].default_value = .03; return m

def armar():
    bpy.ops.wm.read_factory_settings(use_empty=True); W = Q.Mundo(); sc = W.sc = bpy.context.scene; W.solo_mallas = True; Q.HAZE.clear(); r = np.random.default_rng(12)
    MC = mat('col', attr='Col', rough=.5, var=.05); MO = mat('petalos', attr='obj', rough=.55, bump=(20, .05), transl=.28); MV = mat('verde', attr='Col', rough=.6, transl=.22, var=.08, bump=(6, .1)); MW = LI.madera('madera', 0, 1.6, fuerza=.62); MH = LI.mat_hoja()
    mt = mat_taza()
    # taza: labio redondo, borde naranja que «chorrea» en el esmalte y oreja gorda
    bl, na = L_('#fbf5ea'), L_('#e97c10'); per = [(0, MESA), (8.3, MESA), (8.75, MESA + .10), (9.0, MESA + .35), (9.1, MESA + .6)] + [(9.1 + (RE - 9.1) * u ** .8, MESA + .6 + 13.9 * u) for u in np.concatenate([np.linspace(.03, .90, 50), np.linspace(.905, 1, 46)])] + [(RE + .10, .66), (RE + .14, .82), (RE + .06, 1.00), (RE - .12, 1.10), (RE - .30, 1.08), (RI + .02, .92), (RI - .04, .70), (RI - .06, .3), (RI - .06, -2.6)]
    V, F = torno(per, 420); a = np.arctan2(V[:, 1], V[:, 0]); ch = -.62 + .16 * np.sin(5 * a + 1) + .13 * np.sin(11 * a + .4) + .07 * np.sin(23 * a); k = np.clip((V[:, 2] - ch) / .10, 0, 1) * (np.hypot(V[:, 0], V[:, 1]) > RI - .03); C = bl * (1 - k[:, None]) + na * k[:, None]; obj('pocillo', malla('pocillo', V, F, mt, C))
    P = [Vector(p) for p in [(9.7, 0, -2.4), (11.8, 0, -1.7), (14.0, 0, -2.5), (15.0, 0, -5.0), (14.3, 0, -8.0), (12.3, 0, -10.3), (9.2, 0, -11.1)]]; q = []
    for i in range(len(P) - 1):
        a_, b_, c_, d_ = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False): q.append(.5 * ((2 * b_) + (c_ - a_) * t + (2 * a_ - 5 * b_ + 4 * c_ - d_) * t * t + (3 * b_ - a_ - 3 * c_ + d_) * t ** 3))
    q.append(P[-1]); V = []; s = 28; nq = len(q)
    for i, p in enumerate(q): t = (q[min(i + 1, nq - 1)] - q[max(i - 1, 0)]).normalized(); n = Vector((-t.z, 0, t.x)); g = 1 + .45 * max(0, 1 - i / 7) ** 2 + .45 * max(0, 1 - (nq - 1 - i) / 7) ** 2; V += [tuple(p + n * .62 * g * math.cos(a) + Vector((0, 1, 0)) * 1.0 * g * math.sin(a)) for a in np.linspace(0, TAU, s, endpoint=False)]
    V = np.array(V); F = np.array([(i * s + j, i * s + (j + 1) % s, (i + 1) * s + (j + 1) % s, (i + 1) * s + j) for i in range(nq - 1) for j in range(s)]); ore = obj('oreja', malla('oreja', V, F, mt, np.tile(bl, (len(V), 1)))); ore.rotation_euler[2] = rad(-24)
    # logo original como calcomanía horneada en la taza
    n, m = 96, 30; a = np.linspace(0, TAU, n, endpoint=False); rr = np.linspace(0, 1, m); RL, z0 = 3.75, -6.6; U = np.array([(k * math.cos(p), k * math.sin(p)) for k in rr for p in a]); z = z0 + U[:, 1] * RL; R_ = ZR(z) + .035; an = U[:, 0] * RL / R_; V = np.stack([R_ * np.sin(an), -R_ * np.cos(an), z], -1); F = np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)])[:, ::-1]
    ml = bpy.data.materials.new('logo_p'); Nn, Ll, b = LI.nodos(ml); t = Nn.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(Q.ASSETS, 'logo-circulo.png'), check_existing=True); b.inputs['Roughness'].default_value = .30; b.inputs['Coat Weight'].default_value = .9; b.inputs['Coat Roughness'].default_value = .05; Ll.new(t.outputs[0], b.inputs['Base Color']); me = malla('logo_p', V, F, ml); uv = me.uv_layers.new(name='UV'); w = U[F.ravel()]; uv.data.foreach_set('uv', np.stack([.5 + w[:, 0] * .495, .5 + w[:, 1] * .495], -1).ravel().astype(np.float32)); obj('logo_p', me)
    # café: malla que ondula, crema pegada a la orilla y burbujas
    n, m = 200, 90; a = np.linspace(0, TAU, n, endpoint=False); rr = np.linspace(.02, RI + .01, m); W.cp = V = np.array([(k * math.cos(p), k * math.sin(p), CAFE) for k in rr for p in a]); F = np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]); d = np.hypot(V[:, 0], V[:, 1]); k = np.clip((d - RI + 1.05 + .55 * ruido(V[:, 0] * 1.4, V[:, 1] * 1.4, 31)) / .8, 0, 1) * .75; W.cafe = malla('cafe', V, F, mat_cafe(W), np.repeat(k[:, None], 3, 1)); obj('cafe', W.cafe)
    E, FE = esf(12, 8); J = Junta(); D2 = Junta(); mb = mat('burbuja', attr='Col', rough=.12, bump=(3, 0)); mb.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 1; mb.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .62
    for g in range(80):
        a0 = r.uniform(0, TAU); q0 = r.uniform(.05, .22)
        for _ in range(int(r.integers(5, 16))): e = r.uniform(.025, .085) * (1.6 if r.random() < .10 else 1); a1 = a0 + r.normal(0, .045); R = RI - .10 - abs(r.normal(0, q0)); J.mas(E * e * (1, 1, .72), FE, L_('#fbdcae') * r.uniform(.85, 1.1), M((R * math.cos(a1), R * math.sin(a1), CAFE + .01)))
    obj('burbujas', J.cerrar('burbujas', mb))
    # isla: pasto tupido, orilla de panela, flores y piedras
    W.isla = obj('isla', None, IS); n, m = 160, 46; rr = np.linspace(0, 1, m); a = np.linspace(0, TAU, n, endpoint=False); RR, AA = np.meshgrid(rr, a, indexing='ij'); bor = lambda p: 5.0 + .28 * np.sin(3 * p + 1) + .2 * np.sin(5 * p) + .07 * np.sin(11 * p); bo = bor(AA); X, Y = RR * bo * 1.12 * np.cos(AA), RR * bo * np.sin(AA) + .2; h = lambda u: .06 - 2.6 * np.clip((u - .82) / .18, 0, 1) ** 1.5; Z = h(RR) + .05 * ruido(X, Y, 3) * (RR > .1) + .05 * ruido(X * 5, Y * 5, 9) * (RR > .84)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); F = np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]); k = np.clip((RR.ravel() - .86 - .012 * np.sin(AA.ravel() * 17)) / .03, 0, 1)[:, None]; C = L_('#4c8a36') * (1 - k) + L_('#e0a55c') * k * (1 + .16 * ruido(V[:, 0] * 7, V[:, 1] * 7, 5))[:, None]; obj('isla_s', malla('isla_s', V, F, mat('isla', attr='Col', rough=.9, bump=(16, .25), sss=.05), C), padre=W.isla)
    n = 46000; u = np.sqrt(r.uniform(0, .765, n)); p = r.uniform(0, TAU, n); bo = bor(p); x, y = u * bo * 1.12 * np.cos(p), u * bo * np.sin(p) + .2; cam = np.abs(x + .2 - .25 * np.sin(y * 1.3)) + .5 * (y > -2.0); ok = ~((np.abs(x) < 3.12) & (y > -2.06) & (y < 3.4)); x, y, u = x[ok], y[ok], u[ok]; P3 = np.stack([x, y, h(u)], -1); NO = np.tile((0, 0, 1.), (len(x), 1)); LI.pasto(P3, NO, W.isla, .19, .013, '#3f8034', '#b6da62', r, tono=np.clip(.5 + .5 * ruido(x, y, 3) + .15, 0, 1))
    k = r.choice(len(x), 230, replace=False); k = k[(y[k] < -2.3) | (np.abs(x[k]) > 3.4)]; LI.florecitas(P3[k], NO[k], W.isla, .085, .17, r=r)
    # cabaña con madera de veta
    antes = set(bpy.data.objects); Q.cabana(W, MW, MC, MV, MO); W.casa = [o for o in bpy.data.objects if o not in antes and o.parent is None]
    for o in W.casa: o.parent = W.isla
    ms = LI.pinos_ms(MH); ar = LI.arboles_ms(MH); mt_ = LI.matas_ms(MH); W.arb = []
    for i, (x, y, s, q) in enumerate([(-4.35, 1.6, 1.35, 0), (-3.9, 3.0, 1.80, 1), (4.4, 1.9, 1.45, 2), (4.0, 3.3, 1.85, 0), (-2.4, 4.1, 1.55, 2), (2.3, 4.3, 1.65, 1), (0, 4.5, 1.9, 0), (-4.75, .1, 1.05, 3), (4.85, .3, 1.15, 4)]): W.arb.append((obj('pino', ms[q] if q < 3 else ar[q - 3], (x, y, -.12), (0, 0, i * 1.7), s, padre=W.isla), s * (1.25 if q > 2 else 1), i))
    for i, (x, y, s, q) in enumerate([(-3.55, -1.55, .8, 0), (3.6, -1.6, .75, 0), (-4.3, -.7, .9, 1), (4.35, -.8, .95, 1), (-2.9, -2.75, .7, 1), (3.0, -2.75, .65, 1), (1.05, -3.15, .5, 1)]): W.arb.append((obj('mata', mt_[q], (x, y, .0), (0, 0, i), s, padre=W.isla), s, i + 2))
    Q.flores(W, MO, MV); W.fl = []; sit = [('hortensia', -3.9, -2.2, .74), ('margarita', -3.2, -2.9, .82), ('hortensia', -2.45, -3.30, .80), ('clavel', -1.6, -3.55, .70), ('girasol', 1.55, -3.55, .72), ('hortensia', 2.45, -3.25, .78), ('clavel', 3.2, -2.8, .72), ('hortensia', 3.95, -2.05, .80), ('girasol', -4.75, -1.25, .75), ('margarita', 4.75, -1.15, .85), ('agapanto', -2.95, -2.30, 1.0), ('agapanto', 2.85, -2.25, 1.0), ('margarita', -.9, -3.75, .60), ('hortensia', .85, -3.7, .50)]
    colr = dict(hortensia=['#f58cba', '#8f9bf0', '#c3a4f4', '#f7a8c9', '#7fa8ee'], girasol=['#ffc21f', '#ffb000'], clavel=['#ff6f5e', '#ff8a3d', '#f0508c'], agapanto=['#8a80ee', '#7d97ee'], margarita=['#fffaf0', '#fffaf0'])
    def flor(t, loc, e, c, inc, padre=None): o = obj(t, W.fl_ms[t], loc, inc, e, lin(c), padre); (t == 'girasol' and obj('centro', W.fl_ms['centro'], padre=o)); (t == 'margarita' and obj('boton', W.fl_ms['boton'], padre=o)); return o
    W.fl_ms = {k: v for k, v in W.pal.items()} if False else {o.name.split('.')[0]: o for o in bpy.data.meshes if o.name.split('.')[0] in ('hortensia', 'girasol', 'centro', 'clavel', 'agapanto', 'margarita', 'boton')}
    hoja = petalo(.42, .11, .5, .2, 6, 5)
    for i, (t, x, y, s) in enumerate(sit):
        hq = .34 + .12 * ((i * 7) % 5) / 5 + (.16 if t in ('girasol', 'agapanto') else 0); o = flor(t, (x, y, hq), s, colr[t][i % len(colr[t])], (rad(28 if t != 'hortensia' else 10), rad(12 * math.sin(i)), i * .7), W.isla); TA = Junta(); V, F = torno([(.022, -.05), (.018, hq)], 7); TA.mas(V, F, lin('#4f8a3c')); [TA.mas(*hoja, L_('#5b9645') * r.uniform(.7, 1.35), M((0, 0, r.uniform(0, hq * .6)), (0, r.uniform(-.5, .3), r.uniform(0, TAU)), r.uniform(.55, .95))) for _ in range(5)]; W.fl.append((o, obj('tallo', TA.cerrar('tallo', MV), (x, y, 0), padre=W.isla), s, i, hq))
    # dona: masa dorada con borde claro, glaseado grueso que chorrea y chispitas redondas
    W.dona = obj('dona', None, DONA); J = Junta(); R1, r1 = 1.62, .66; na_, nb = 144, 40; a = np.linspace(0, TAU, na_, endpoint=False); b = np.linspace(0, TAU, nb, endpoint=False); AA, BB = np.meshgrid(a, b, indexing='ij'); an = lambda k, n_: np.array([(i * k + j, ((i + 1) % n_) * k + j, ((i + 1) % n_) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n_) for j in range(k)]); bu = 1 + .012 * np.sin(AA * 5 + 2 * np.sin(BB)); V = np.stack([(R1 + r1 * bu * np.cos(BB)) * np.cos(AA), (R1 + r1 * bu * np.cos(BB)) * np.sin(AA), r1 * .88 * np.sin(BB)], -1).reshape(-1, 3); k = np.exp(-((np.sin(BB) + .12) / .17) ** 2).reshape(-1, 1); obj('masa', malla('masa', V, an(nb, na_), mat('masa', attr='Col', rough=.6, bump=(9, .10), sss=.12), L_('#d8913f') * (1 - k) + L_('#f6d59a') * k), padre=W.dona)
    kn = 30; V = []
    for p in a:
        lo = -.30 - .26 * max(0, math.sin(p * 7 + .4)) ** 1.5 - .16 * max(0, math.sin(p * 11 + 2)) ** 2 - .05 * math.sin(p * 3); hi = math.pi + .30 + .20 * max(0, math.sin(p * 8 + 2)) ** 1.5
        for j in range(kn): v = j / (kn - 1); q = lo + (hi - lo) * v; bd = min(1, 1.0 * (1 - abs(2 * v - 1)) / .10); e = .085 * math.sqrt(max(0, 1 - (1 - bd) ** 2)) + .02 * math.exp(-((1 - abs(2 * v - 1)) / .05 - 1.2) ** 2) - .012; V.append(((R1 + (r1 + e) * math.cos(q)) * math.cos(p), (R1 + (r1 + e) * math.cos(q)) * math.sin(p), (r1 + e) * .88 * math.sin(q)))
    mg = mat('glase', lin('#f77fae'), rough=.22, bump=(3, .02), sss=.22); q = mg.node_tree.nodes['Principled BSDF']; q.inputs['Coat Weight'].default_value = .8; q.inputs['Coat Roughness'].default_value = .06; obj('glase', malla('glase', V, np.array([(i * kn + j, ((i + 1) % na_) * kn + j, ((i + 1) % na_) * kn + j + 1, i * kn + j + 1) for i in range(na_) for j in range(kn - 1)]), mg), padre=W.dona); J = Junta(); cp = torno([(0, -.085), (.022, -.078), (.032, -.058), (.032, .058), (.022, .078), (0, .085)], 10); pu = []
    while len(pu) < 125:
        p, q = r.uniform(0, TAU), r.uniform(-.05, math.pi - .15); e = r1 + .082; X = np.array(((R1 + e * math.cos(q)) * math.cos(p), (R1 + e * math.cos(q)) * math.sin(p), e * .88 * math.sin(q)))
        if any(np.linalg.norm(X - o) < .17 for o in pu) or (X[1] < -.6 and .32 < abs(X[0]) < .88 and X[2] > .25): continue
        pu.append(X); no = Vector((math.cos(q) * math.cos(p), math.cos(q) * math.sin(p), math.sin(q) / .88)).normalized(); tg = no.orthogonal().normalized(); tg.rotate(__import__('mathutils').Quaternion(no, r.uniform(0, TAU))); J.mas(*cp, L_(['#fff8ea', '#ffd23f', '#4fc3b0', '#ff7a3d', '#8f74ee', '#6fb7f5'][len(pu) % 6]), np.array(__import__('mathutils').Matrix.Translation(Vector(X)) @ tg.to_track_quat('Z', 'Y').to_matrix().to_4x4()))
    obj('chispas', J.cerrar('chispas', mat('chispa', attr='Col', rough=.25, bump=(3, 0))), padre=W.dona)
    for g in range(16):
        a0 = g / 16 * TAU + r.uniform(-.1, .1)
        for _ in range(7): e = r.uniform(.022, .062); a1 = a0 + r.normal(0, .06); R = R1 + r1 + .06 + abs(r.normal(0, .07)); D2.mas(E * e * (1, 1, .7), FE, L_('#fbdcae') * r.uniform(.85, 1.1), M((R * math.cos(a1), R * math.sin(a1), 0)))
    W.bur = obj('burb_d', D2.cerrar('burb_d', mb)); G6.gordo(W, None, 'flotador', True, True, 1.15, (0, .10, .46), 0, 2.20); W.gordo.parent = W.dona
    # mesa de tablas con veta, tejido debajo de la taza, granos, panela, canela y flores
    J = Junta(); MM = LI.madera('mesa', 1, .22, (.30, .55), .50, .15)
    for i in range(-7, 8): V, F = caja((6.6, 84, 1.0), .16); g = r.uniform(.86, 1.12); J.mas(V, F, L_('#c98a52') * g * np.array((1, r.uniform(.94, 1.03), r.uniform(.88, 1.05))), M((i * 6.63, 10, MESA - .5 + r.uniform(-.02, .02))))
    obj('mesa', J.cerrar('mesa', MM)); obj('mesa_b', malla('mesa_b', [(-60, -40, MESA - .6), (60, -40, MESA - .6), (60, 50, MESA - .6), (-60, 50, MESA - .6)], [(0, 1, 2, 3)], mat('hueco', lin('#4a2a16'))))
    J = Junta(); am, cr = L_('#ffc62e') * .95, L_('#fff1d8')                                    # portavasos tejido en espiral
    for i in range(9): R = 8.4 + i * .62; a = np.linspace(0, TAU, 260); G6.tubo(J, np.stack([R * np.cos(a), R * np.sin(a), np.full(260, MESA + .16)], -1), .36, .20, am if i % 3 != 1 else cr, trenza=.42)
    for k in range(90): a = k / 90 * TAU; q = np.linspace(0, 1, 8); R = 13.65 + 1.0 * q; G6.tubo(J, np.stack([R * np.cos(a + .03 * np.sin(q * 5 + k)), R * np.sin(a + .03 * np.sin(q * 5 + k)), MESA + .14 - .06 * q], -1), .10, .08, cr, trenza=1)
    obj('tejido', J.cerrar('tejido', G6.mat_lana())); J = Junta(); V, F = esf(28, 20); V = V * [.62, .92, .44]; su = np.exp(-((V[:, 0] + .06 * np.sin(V[:, 1] * 3)) / .085) ** 2) * (V[:, 2] > 0); V[:, 2] -= su * .22; V[V[:, 2] < 0, 2] *= .7; C = L_('#6b3518') * (1 - .72 * su[:, None])
    for i in range(96):
        while True:
            x, y = r.uniform(-19, 19), r.uniform(-24, 4)
            if math.hypot(x, y) > 15.6 and not (4.5 < x < 12.5 and -21 < y < -12): break
        J.mas(V, F, C * r.uniform(.75, 1.4), M((x, y, MESA + .30), (r.uniform(-.25, .25), r.uniform(-.25, .25) + (math.pi if r.random() < .28 else 0), r.uniform(0, TAU)), r.uniform(.85, 1.1)))
    mgr = mat('grano', attr='Col', rough=.30, bump=(4, .06)); mgr.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .35; obj('granos', J.cerrar('granos', mgr)); J = Junta()
    for x, y, z, g, s in [(7.2, -16.4, 0, .3, 2.2), (9.7, -17.4, 0, -.4, 2.0), (8.5, -16.8, 2.0, .8, 1.8), (-9.4, -17.6, 0, .5, 1.9)]: V, F = caja((s, s, s * .92), .16); J.mas(V, F, L_('#c98236') * r.uniform(.9, 1.1), M((x, y, MESA + s * .46 + z), (0, 0, g)))
    obj('panela', J.cerrar('panela', mat('panela', attr='Col', rough=.45, bump=(5, .45), sss=.35))); J = Junta()
    for x, y, g in ((-11.8, -14.6, .5), (-11.2, -13.6, .75), (-12.4, -13.2, .25)):                # astillas de canela enrolladas
        u = np.linspace(0, 1, 60); rr = .16 + .34 * np.abs(np.linspace(-1, 1, 60)); th = np.linspace(-5.2, 5.2, 60); X = np.where(th > 0, .42, -.42) + rr * np.cos(th) * np.where(th > 0, 1, -1); Z = rr * np.sin(np.abs(th)) + .5; V = np.array([(X[i], y0, Z[i]) for y0 in np.linspace(-3.4, 3.4, 12) for i in range(60)]); F = np.array([(j * 60 + i, j * 60 + i + 1, (j + 1) * 60 + i + 1, (j + 1) * 60 + i) for j in range(11) for i in range(59)]); J.mas(V, F, L_('#a35a2a') * r.uniform(.85, 1.15), M((x, y, MESA + .05), (0, 0, g)))
    obj('canela', J.cerrar('canela', LI.madera('canela', 1, .8, (.5, .7), .6)))
    for i, (t, x, y, e, c) in enumerate([('hortensia', -14.6, -7.0, 3.9, '#f58cba'), ('margarita', -13.0, -10.6, 3.6, '#fffaf0'), ('hortensia', -17.0, -11.0, 3.4, '#c3a4f4'), ('girasol', 15.6, -9.6, 3.8, '#ffc21f'), ('hortensia', 14.6, -13.4, 3.6, '#7fa8ee'), ('clavel', 12.6, -11.0, 2.9, '#ff6f5e'), ('margarita', 17.6, -14.6, 3.0, '#fffaf0'), ('clavel', -15.4, -14.6, 2.7, '#ff8a3d'), ('margarita', 3.0, -21.0, 2.3, '#fffaf0')]): flor(t, (x, y, MESA + .42 * e), e, c, (rad(40 + 12 * math.sin(i)), rad(14 * math.cos(i * 2)), i * .9))
    for i, (x, y, z, s) in enumerate([(-15.0, -5.2, .8, 6.2), (16.4, -7.2, .8, 6.0), (-17.4, -8.6, .6, 5), (18.0, -11.8, .6, 5)]): obj('mata', mt_[0], (x, y, MESA + z * .3), (0, 0, i * 1.9), s)
    # montañas de atrás: lomas con bosque, cada vez más azules
    mb_ = mat('loma', attr='Col', rough=.95, bump=(.5, .2), bruma=True); r3 = np.random.default_rng(5)
    for i, (y, h_, z0_, c, c2) in enumerate([(58, 5.0, -16.5, '#6aa84a', '#a3d062'), (82, 8.5, -16.0, '#4f9c5c', '#7fc06c'), (118, 16.0, -16.0, '#4f9f8c', '#74bfa2'), (170, 25.0, -16.0, '#6aa9c8', '#93c9dd')]):
        n, m = 200, 30; X, U = np.meshgrid(np.linspace(-1, 1, n) * (46 + i * 22), np.linspace(0, 1, m)); per = .60 + .30 * ruido(X * (.075 - .012 * i), 0 * X, 41 + i) + .07 * ruido(X * .3, 0 * X, 45 + i); Z = z0_ + per * h_ * np.sin(U * math.pi / 2) ** 1.1; Y = y - 14 * (1 - U); V = np.stack([X, Y, Z + .5 * ruido(X * .3, U * 6, 50 + i)], -1).reshape(-1, 3); F = np.array([(j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k) for j in range(m - 1) for k in range(n - 1)]); q = np.clip(.5 + .5 * ruido(V[:, 0] * .16, V[:, 2] * .3, 60 + i), 0, 1)[:, None]; me = malla('loma', V, F, mb_, L_(c) * (1 - q) + L_(c2) * q); obj('loma', me)
        if i < 2:
            mh = LI.mat_hoja('hoja_b') if i == 0 else mh
            if i == 0: Q.HAZE.append(None); Q.HAZE.pop(); pl = LI.pinos_ms(mh, 2); al = LI.arboles_ms(mh, (('#4f8f3f', '#a6d068'),), 260)
            P_, _ = LI.en_malla(me, 190 if i == 0 else 230, r3, lambda c: (c[:, 2] > z0_ + .6) * (np.abs(c[:, 0]) < 34 + 14 * i))
            for p in P_: q = r3.random() < .72; obj('bosque', pl[int(r3.integers(0, 2))] if q else al[0], tuple(p - (0, 0, .2)), (0, 0, r3.uniform(0, 6)), r3.uniform(1.0, 1.7) * (1.15 if i else 1))
    # nubes de coliflor en el cielo
    MA = LI.mat_nube(); nm = LI.nubes_ms(MA); W.nub = [(obj('nube', nm[i % 5], l, (0, 0, .1 * i), e), Vector(l), v) for i, (l, e, v) in enumerate([((-21, 92, 3.0), 7.0, .20), ((20, 100, 5.5), 8.0, -.16), ((-2, 128, 9.5), 7.0, .12), ((-34, 130, 13.0), 9.0, .12), ((37, 140, 17), 9.0, -.12), ((-15, 150, 24), 8.5, .10), ((17, 150, 27), 7.5, -.10), ((8, 88, -7.5), 5.0, .20), ((-30, 84, -7.0), 5.5, .16), ((30, 86, -8.0), 5.5, -.12)])]
    for o, *_ in W.nub: o.visible_shadow = False
    Q.bichos(W, MO); W.ciudad = []; W.letra_mat = mat('x', (1, 1, 1)).node_tree.nodes['Principled BSDF']; Q.cielo(W); LI.cielo(W); W.disco_o.location = W.luna_o.location = (0, 62, -90)
    for o, *_ in W.lucis: o.hide_render = True
    W.vap = LI.Vapor([(-3.6, -4.6, CAFE), (3.4, -4.4, CAFE), (-6.6, -1.2, CAFE), (6.8, -.8, CAFE), (-1.9, -7.4, CAFE), (2.2, -7.2, CAFE), (-7.4, 3.6, CAFE), (7.4, 3.8, CAFE), (0, 8.4, CAFE)], 6.4, 1.15, .42); W.sol.data.angle = rad(9)
    l = bpy.data.lights.new('contra', 'AREA'); l.size = 16; l.color = (1, .80, .55); W.contra = o = bpy.data.objects.new('contra', l); sc.collection.objects.link(o); o.location = (18, 26, 20); o.visible_glossy = False; o.rotation_euler = (Vector((0, -2, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); return W

def cuadro(W, n):
    t = n / FPS; H = Q.hora([(0, 'frio'), (8.4, 'frio'), (11.6, 'miel'), (15, 'miel')], t); lam = sm(ent(t, 9.8, 12.0)); Q.poner_hora(W, H, .35 + .6 * lam); [setattr(e, 'position', q) for e, q in zip(W.rampa.elements, CIE)]; W.contra.data.energy = 11000
    Q.bombillos(W, lambda i: .55 + .45 * rebote(ent(t, 10.2 + i * .08, 10.6 + i * .08))); W.tarima.energy *= .5; W.rell.location = (-14, -34, 20); W.rell.data.size = 14; W.rell.data.energy *= 9; W.rell.rotation_euler = (Vector((0, -2, -1)) - W.rell.location).to_track_quat('-Z', 'Y').to_euler()
    u = ent(t, 3.7, 5.3); s = rebote(u); W.isla.location = IS + Vector((0, 0, -9.5 * (1 - s) + .05 * math.sin(1.6 * t))); W.isla.rotation_euler = (.05 * math.sin(6 * t) * (u > 0) * max(0, 1 - ent(t, 5.0, 6.6)), .045 * math.cos(7 * t) * (u > 0) * max(0, 1 - ent(t, 5.0, 6.6)), 0)
    for o, e, i in W.arb: k = max(.001, rebote(ent(t, 4.5 + i * .13, 5.2 + i * .13))); o.scale = (e * k, e * k, e * k * (1 + .12 * math.sin(math.pi * ent(t, 4.5 + i * .13, 5.4 + i * .13)))); o.rotation_euler[0] = .014 * math.sin(1.7 * t + i); o.rotation_euler[1] = .018 * math.sin(1.3 * t + i * 2)
    for o, tl, e, i, z in W.fl: k = max(.001, rebote(ent(t, 5.3 + i * .08, 6.0 + i * .08))); o.scale = (e * k,) * 3; tl.scale = (k,) * 3; o.location[2] = z * k
    # Gordo flota
    ola = math.exp(-((t - 4.7) / .6) ** 2); W.dona.location = DONA + Vector((.45 * math.sin(.7 * t), .25 * math.sin(.9 * t + 1) - .7 * ola * .8, .33 + .07 * math.sin(2.3 * t) + .34 * ola)); W.dona.rotation_euler = (.05 * math.sin(1.9 * t) - .16 * ola, .05 * math.sin(1.5 * t + 1), .16 * math.sin(.55 * t) + .10); W.bur.location = (W.dona.location.x, W.dona.location.y, CAFE + .03)
    mira = sm(ent(t, 4.0, 4.8)) * (1 - sm(ent(t, 6.2, 7.0))); W.gordo.scale = (2.20, 2.20, 2.20 * (1 + .010 * math.sin(2.6 * t))); W.cabeza.rotation_euler = (-.12 * mira + .035 * math.sin(2.1 * t), .10 * math.sin(1.05 * t + .4) + .10 * mira, .16 * math.sin(.8 * t + .3) + .75 * mira); W.cola.rotation_euler = (0, .25 * math.sin(7 * t), 0); cie = 1
    if getattr(W, 'lengua', None): W.lengua.rotation_euler = (.10 * math.sin(9 * t), 0, 0)
    for q in (1.4, 3.2, 7.6, 9.9, 12.2, 13.9): x = abs(t - q) / .13; cie = min(cie, max(.10, min(1, x)))
    for o in W.ojos: o.scale = (1, 1, cie)
    # ondas y crema
    V = W.cp.copy(); d1 = np.hypot(V[:, 0] - W.dona.location.x, V[:, 1] - W.dona.location.y); d2 = np.hypot(V[:, 0] - IS.x, V[:, 1] - IS.y); V[:, 2] += .035 * np.sin(5.2 * d1 - 5.5 * t) * np.exp(-np.clip(d1 - 2, 0, 9) * .55) + .02 * np.sin(1.1 * V[:, 0] + 1.4 * t) * np.cos(.9 * V[:, 1] - 1.1 * t) + .22 * np.sin(2.6 * d2 - 9 * t) * np.exp(-((d2 - 5 - 3.5 * max(0, t - 4.2)) / 1.8) ** 2) * (3.7 < t < 6.6) * max(0, 1 - ent(t, 5.0, 6.6)); W.cafe.vertices.foreach_set('co', V.astype(np.float32).ravel()); W.cafe.update(); W.cafe_mp.default_value = (.10 * t, .05 * t, .06 * t)
    for o, l, v in W.nub: o.location = l + Vector((v * 2.2 * t, 0, 0))
    for i, (g, al, _) in enumerate(W.mari): g.scale = (1.7,) * 3
    Q.mariposas(W, t, [((2.9, -5.4, 2.2), .8, 0), ((-4.2, -1.4, 2.4), .7, 2), ((4.4, -.4, 3.0), .7, 4), ((0, 60, -80), .1, 1)])
    # cámara: una sola toma (la misma del original, un poco más cerca de Gordo al comienzo)
    K = [(0, (1.7, -16.2, 4.7), (.05, -5.6, 1.15), 50, .60), (3.2, (.8, -15.7, 5.0), (.0, -5.5, 1.35), 50, .60), (5.0, (-1.4, -27.0, 11.4), (0, .2, 2.0), 50, .9), (7.0, (-7.6, -24.2, 9.2), (0, .8, 2.1), 50, .8), (9.8, (7.4, -24.4, 8.6), (0, .8, 2.2), 50, .8), (12.4, (1.4, -64.0, 14.6), (2.0, 0, .2), 50, 1.3), (15.1, (.8, -66.0, 14.2), (2.0, 0, .6), 50, 1.3)]
    i = max(j for j in range(len(K) - 1) if K[j][0] <= t); a, b = K[i], K[i + 1]; u = sm(ent(t, a[0], b[0])); p = mz(a[1], b[1], u); Q.camara(W, p, mz(a[2], b[2], u), a[3], a[4] * (1 - u) + b[4] * u, None if i > 1 else (Vector(p) - Vector((0, -6.9 + 2.4 * u * (i == 1), 1.0))).length); W.vap.pon(t, p, 1 - .25 * sm(ent(t, 10, 12)))

if __name__ == '__main__':
    out, w, h, m, q = sys.argv[1], *map(int, sys.argv[2:5]), sys.argv[5]; os.makedirs(out, exist_ok=True); t0 = time.time(); W = armar(); print('armado %.1f s' % (time.time() - t0), flush=True); Q.ajustes(W, w, h, m, .05); LI.curvas(W.sc); t0 = time.time(); k = 0
    for tr in q.split(','):
        a = [int(x) for x in tr.split(':')]; a = a if len(a) == 3 else [a[0], a[0] + 1, 1]
        for n in range(*a):
            f = f'{out}/c_{n:04d}.png'
            if os.path.exists(f): continue
            cuadro(W, n); W.sc.render.filepath = f + '.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(f + '.tmp.png', f); k += 1; print('cuadro', n, '%.1f s' % ((time.time() - t0) / k), flush=True)
