# «Gordo se metió al tinto»: la cabaña y Gordo en miniatura dentro de un pocillo de café. Aspecto hecho a mano, a 24 cuadros por segundo reales (a 12 se sentía trabado).
# Uso: python3.11 cafe.py <carpeta> <ancho> <alto> <muestras> <cuadros: ini:fin:paso[,…]>   (360 cuadros = 15 s)
# 0-3.4 Gordo flota en una dona · 3.4-6.8 la isla con la cabaña sale del café · 6.8-10 vuelta alrededor · 10-15 se aleja: pocillo completo en la mesa al atardecer
import sys, os, math, time, numpy as np, bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import maqueta as Q
from maqueta import sm, rebote, lin, TAU, rad, M, Junta, obj, malla, mat, caja, torno, esf, petalo
Q.HORAS['dorada'] = (['#ffe2b4', '#fde6cc', '#e6e6de', '#b5d6de', '#86bcd4'], '#ffdba6', 4.3, 27, -44, '#e2e2e6', .86, '#f3e2cc', 26, 85, 170, .55, 0, 0)
FPS = int(os.environ.get('FPS', 24)); N = 15 * FPS; RI, RE, CAFE, MESA = 10.0, 10.5, -.55, -14.0; IS = Vector((0, 2.6, 0)); DONA = Vector((-.1, -5.9, CAFE))
mz = lambda a, b, u: tuple(np.array(a, float) * (1 - u) + np.array(b, float) * u); ent = lambda b, a, c: min(1.0, max(0.0, (b - a) / (c - a)))
def vacio(n, loc=(0, 0, 0), padre=None): return obj(n, None, loc, padre=padre)
def armar():
    c0 = Q.cabana
    def cab(W, *a): antes = set(bpy.data.objects); c0(W, *a); W.casa = [o for o in bpy.data.objects if o not in antes and o.parent is None]
    Q.cabana = cab; W = Q.construir(); r = np.random.default_rng(12)
    for o in list(bpy.data.objects):                                                        # se esconde lo que no va en el pocillo
        if o.name.split('.')[0] in ('suelo', 'hojitas', 'camino', 'valle', 'letra', 'ciudad', 'nube', 'luci', 'nubecita'): o.hide_render = o.name != 'valle'
        if o.name == 'valle': o.location = (0, 34, -10.9); o.scale = (3, 1.6, 1)
        if o.name.startswith('monte'): o.location = (0, 62, -9); o.scale = (2.9, 1, 1.6)
    MC = mat('esmalte', attr='Col', rough=.16, bump=(3, .012)); MC.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .5
    # pocillo esmaltado con borde naranja y oreja
    bl, na = np.array(lin('#fbf4e6')), np.array(lin('#f08a1c')); per = [(0, MESA), (8.6, MESA), (8.95, MESA + .15), (9.1, MESA + .6)] + [(9.1 + (RE - 9.1) * u ** .8, MESA + .6 + (13.9) * u) for u in sorted([*np.linspace(.05, .97, 14), .9695, .9702, 1])] + [(RE + .16, .68), (RE + .10, .92), (RE - .16, 1.02), (RI + .02, .88), (RI, .55), (RI, -2.5)]
    V, F = torno(per, 120); C = np.where(((V[:, 2] > MESA + .6 + 13.9 * .97) & (np.hypot(V[:, 0], V[:, 1]) > RI + .01))[:, None], na, bl); obj('pocillo', malla('pocillo', V, F, MC, C))
    P = [Vector(p) for p in [(9.6, 0, -2.6), (11.6, 0, -1.9), (13.9, 0, -2.6), (14.9, 0, -5.0), (14.2, 0, -8.0), (12.2, 0, -10.2), (9.3, 0, -10.9)]]; q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 8, endpoint=False): q.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    q.append(P[-1]); V = []; s = 20
    for i, p in enumerate(q): t = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized(); n = Vector((-t.z, 0, t.x)); V += [tuple(p + n * .52 * math.cos(a) + Vector((0, 1, 0)) * .95 * math.sin(a)) for a in np.linspace(0, TAU, s, endpoint=False)]
    V = np.array(V); F = np.array([(i * s + j, i * s + (j + 1) % s, (i + 1) * s + (j + 1) % s, (i + 1) * s + j) for i in range(len(q) - 1) for j in range(s)]); ore = obj('oreja', malla('oreja', V, F, MC, np.tile(bl, (len(V), 1)))); ore.rotation_euler[2] = rad(-24)
    # logo original pegado a la curva del pocillo
    n, m = 64, 24; a = np.linspace(0, TAU, n, endpoint=False); rr = np.linspace(0, 1, m); RL, z0 = 3.75, -6.6; U = np.array([(k * math.cos(p), k * math.sin(p)) for k in rr for p in a]); rad_z = lambda z: 9.1 + (RE - 9.1) * np.clip((z - MESA - .6) / 13.9, 0, 1) ** .8 + .035
    z = z0 + U[:, 1] * RL; R_ = rad_z(z); an = U[:, 0] * RL / R_; V = np.stack([R_ * np.sin(an), -R_ * np.cos(an), z], -1); F = np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)])[:, ::-1]
    ml = bpy.data.materials.new('logo_p'); ml.use_nodes = True; nt = ml.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(Q.ASSETS, 'logo-circulo.png'), check_existing=True); b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .22; nt.links.new(t.outputs[0], b.inputs['Base Color'])
    me = malla('logo_p', V, F, ml); uv = me.uv_layers.new(name='UV'); w = U[F.ravel()]; uv.data.foreach_set('uv', np.stack([.5 + w[:, 0] * .495, .5 + w[:, 1] * .495], -1).ravel().astype(np.float32)); obj('logo_p', me)
    # café con espuma y ondas
    n, m = 180, 70; a = np.linspace(0, TAU, n, endpoint=False); rr = np.linspace(.02, RI + .01, m); W.cp = V = np.array([(k * math.cos(p), k * math.sin(p), CAFE) for k in rr for p in a]); F = np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)])
    d = np.hypot(V[:, 0], V[:, 1]); di = np.hypot(V[:, 0] - IS.x, (V[:, 1] - IS.y) * 1.02); k = np.clip((d - RI + 1.0 + .5 * Q.ruido(V[:, 0] * 1.4, V[:, 1] * 1.4, 31)) / .5, 0, 1); k = np.maximum(k, .5 * np.clip((Q.ruido(V[:, 0] * .55, V[:, 1] * 1.3, 33) - .42) / .2, 0, 1))[:, None]; C = np.array(lin('#4a2411')) * (1 - k) + np.array(lin('#c98a4e')) * k
    mc = mat('cafe', attr='Col', rough=.10, bump=(2.0, .02)); W.cafe = malla('cafe', V, F, mc, C); obj('cafe', W.cafe)
    # isla: pasto arriba, orilla de panela molida
    W.isla = vacio('isla', IS); n, m = 120, 40; rr = np.linspace(0, 1, m); a = np.linspace(0, TAU, n, endpoint=False); RR, AA = np.meshgrid(rr, a, indexing='ij'); bo = 5.0 + .28 * np.sin(3 * AA + 1) + .2 * np.sin(5 * AA); X, Y = RR * bo * 1.12 * np.cos(AA), RR * bo * np.sin(AA) + .2; h = lambda u: .06 - 2.6 * np.clip((u - .80) / .20, 0, 1) ** 1.35
    Z = h(RR) + .05 * Q.ruido(X, Y, 3) * (RR > .1); V = np.stack([X, Y, Z], -1).reshape(-1, 3); F = np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]); k = np.clip((RR.ravel() - .855) / .03, 0, 1)[:, None]; g = np.clip(.5 + .5 * Q.ruido(V[:, 0], V[:, 1], 3), 0, 1)[:, None]
    MP = bpy.data.materials['pasto']; C = (np.array(lin('#3f7d3a')) * (1 - g) + np.array(lin('#7fae4a')) * g) * .85 * (1 - k) + np.array(lin('#d9a05c')) * k; obj('isla_s', malla('isla_s', V, F, MP, C), padre=W.isla)
    n = 26000; u = np.sqrt(r.uniform(0, .72, n)); p = r.uniform(0, TAU, n); bo = 5.0 + .28 * np.sin(3 * p + 1) + .2 * np.sin(5 * p); x, y = u * bo * 1.12 * np.cos(p), u * bo * np.sin(p) + .2; ok = ~((np.abs(x) < 3.12) & (y > -2.06) & (y < 3.4)); x, y, u = x[ok], y[ok], u[ok]; n = len(x); z = h(u); a = r.uniform(0, TAU, n); hh = r.uniform(.08, .2, n)
    V = np.stack([np.stack([x - np.cos(a) * .014, y - np.sin(a) * .014, z - .01], -1), np.stack([x + np.cos(a) * .014, y + np.sin(a) * .014, z - .01], -1), np.stack([x + r.normal(0, .05, n), y + r.normal(0, .05, n), z + hh], -1)], 1).reshape(-1, 3); g = np.clip(.5 + .5 * Q.ruido(x, y, 3) + r.normal(0, .18, n), 0, 1)[:, None]; c = np.array(lin('#3f7d3a')) * (1 - g) + np.array(lin('#a8c55c')) * g; obj('hojas_i', malla('hojas_i', V, np.arange(n * 3).reshape(-1, 3), MP, np.stack([c * .55, c * .55, c * 1.1], 1).reshape(-1, 3)), padre=W.isla)
    for o in W.casa: o.parent = W.isla
    pos = [(-4.35, 1.6, 1.35), (-3.9, 3.0, 1.75), (4.4, 1.9, 1.45), (4.0, 3.3, 1.8), (-2.4, 4.1, 1.5), (2.3, 4.3, 1.6), (0, 4.5, 1.85), (-4.75, .1, 1.05), (4.85, .3, 1.1)]; W.arb = []
    for i, (o, f) in enumerate(W.pinos):
        if i < len(pos): x, y, s = pos[i]; o.parent = W.isla; o.location = (x, y, -.12); W.arb.append((o, s, i))
        else: o.hide_render = True
    # flores de la isla y ramo sobre la mesa
    W.fl = []; sit = [(-3.9, -2.2), (-3.2, -2.9), (-2.35, -3.35), (-1.5, -3.6), (1.5, -3.6), (2.4, -3.3), (3.2, -2.8), (3.95, -2.1), (-4.7, -1.2), (4.7, -1.1), (-2.9, -2.35), (2.8, -2.3)]
    mesa = [(-11.8, -8.6, 2.6), (-13.8, -6.0, 2.9), (-9.6, -11.4, 2.2), (-14.6, -10.0, 2.4), (-12.0, -13.0, 2.0), (12.6, -9.4, 2.3), (14.6, -7.0, 2.6), (10.6, -12.0, 1.9)]
    for i, (o, tl, s, x, y, z, hq, p) in enumerate(W.flores):
        if i < len(sit): o.parent = tl.parent = W.isla; tl.location = (*sit[i], -.05); o.location = (*sit[i], hq * .8 - .05); W.fl.append((o, tl, s * .72, i, hq * .8 - .05))
        elif i < len(sit) + len(mesa): x, y, e = mesa[i - len(sit)]; tl.hide_render = True; o.location = (x, y, MESA + .55 * e); o.scale = (e * 1.35,) * 3; o.rotation_euler = (rad(38 + 14 * math.sin(i)), rad(16 * math.cos(i * 2)), i)
        else:
            for w in (o, tl, *o.children): w.hide_render = True
    # dona flotante
    W.dona = vacio('dona', DONA); J = Junta(); R1, r1 = 1.62, .66; a = np.linspace(0, TAU, 72, endpoint=False); b = np.linspace(0, TAU, 28, endpoint=False); T = lambda e, on: np.array([((R1 + (r1 + e) * math.cos(q)) * math.cos(p), (R1 + (r1 + e) * math.cos(q)) * math.sin(p), (r1 + e) * .86 * math.sin(q)) for p in a for q in on]); F = lambda k: np.array([(i * k + j, ((i + 1) % 72) * k + j, ((i + 1) % 72) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(72) for j in range(k)])
    J.mas(T(0, b), F(28), lin('#dca05a')); k = 18; V = []
    for i, p in enumerate(a):
        for j in range(k): lo = -.42 - .20 * math.sin(p * 7) - .10 * math.sin(p * 13 + 1); hi = math.pi + .35 + .14 * math.sin(p * 6 + 2); q = lo + (hi - lo) * j / (k - 1); e = .055 * min(1, 5 * min(j, k - 1 - j) / (k - 1) + .05); V.append(((R1 + (r1 + e) * math.cos(q)) * math.cos(p), (R1 + (r1 + e) * math.cos(q)) * math.sin(p), (r1 + e) * .86 * math.sin(q)))
    J.mas(V, np.array([(i * k + j, ((i + 1) % 72) * k + j, ((i + 1) % 72) * k + j + 1, i * k + j + 1) for i in range(72) for j in range(k - 1)]), lin('#f58fb0')); E, EF = esf(8, 6)
    for i in range(110): p, q = r.uniform(0, TAU), r.uniform(.15, math.pi - .1); e = r1 + .07; J.mas(E * [.030, .030, .11], EF, lin(['#fff6e4', '#ffd34e', '#6fc3b4', '#f2643d', '#8a6be0'][i % 5]), M(((R1 + e * math.cos(q)) * math.cos(p), (R1 + e * math.cos(q)) * math.sin(p), e * .86 * math.sin(q)), (r.uniform(1.0, 1.6), 0, r.uniform(0, TAU))))
    obj('dona_m', J.cerrar('dona_m', mat('glase', attr='Col', rough=.28, bump=(10, .03), sss=.12)), padre=W.dona); W.gordo.parent = W.dona; W.gordo.location = (.08, .30, .36)
    # mesa de tablas, granos de café y panela
    J = Junta(); MW = bpy.data.materials['madera']
    for i in range(-9, 10): V, F = caja((5.0, 78, 1.0), .12); g = r.uniform(.85, 1.15); J.mas(V, F, np.array(lin('#c98d55')) * g, M((i * 5.08, 8, MESA - .5 + r.uniform(-.03, .03))))
    obj('mesa', J.cerrar('mesa', MW)); J = Junta(); V, F = esf(22, 16); V = V * [.62, .92, .42]; su = np.exp(-(V[:, 0] / .09) ** 2) * (V[:, 2] > 0); V[:, 2] -= su * .20; V[V[:, 2] < 0, 2] *= .7; C = np.array(lin('#5b2f17')) * (1 - .6 * su[:, None])
    for i in range(74):
        while True:
            x, y = r.uniform(-17, 17), r.uniform(-19, 2)
            if math.hypot(x, y) > 11.0 and not (x > 9 and y > -9): break
        J.mas(V, F, C * r.uniform(.8, 1.35), M((x, y, MESA + .28), (r.uniform(-.25, .25), r.uniform(-.25, .25) + (math.pi if r.random() < .25 else 0), r.uniform(0, TAU)), r.uniform(.8, 1.0)))
    obj('granos', J.cerrar('granos', mat('grano', attr='Col', rough=.38, bump=(4, .05)))); J = Junta()
    for x, y, z, g, s in [(7.6, -13.4, 0, .3, 2.1), (9.9, -14.6, 0, -.4, 1.9), (8.7, -13.9, 1.95, .8, 1.7), (-6.4, -14.6, 0, .5, 1.8)]: V, F = caja((s, s, s * .92), .12); J.mas(V, F, np.array(lin('#b8742f')) * r.uniform(.9, 1.1), M((x, y, MESA + s * .46 + z), (0, 0, g)))
    obj('panela', J.cerrar('panela', mat('panela', attr='Col', rough=.55, bump=(9, .18), sss=.2)))
    W.vapor = [(o, .35 + TAU * i / 14 + .35 * math.sin(i * 5), r.uniform(6.9, 8.6), i / 14 + r.uniform(0, .03), r.uniform(1.0, 1.55)) for i, (o, *_) in enumerate(W.frente)]; W.sol.data.angle = rad(7); return W
def cuadro(W, n):
    t = n / FPS; Q.vida(W, t); H = Q.hora([(0, 'manana'), (6.5, 'dia'), (8.0, 'dia'), (11.4, 'dorada'), (15, 'dorada')], t); Q.poner_hora(W, H, .25 + .7 * sm(ent(t, 10, 12.5)))
    for e, m in Q.HAZE: m.inputs[1].default_value = 80; m.inputs[2].default_value = 190
    Q.bombillos(W, lambda i: rebote(ent(t, 10.4 + i * .10, 10.8 + i * .10))); Q.luciernagas(W, t, 0); W.disco_o.location = (0, 62, -90); W.luna_o.location = (0, 62, -90)
    # la isla sale del café con un rebotico y la casa se mece
    u = ent(t, 3.7, 5.3); s = rebote(u); W.isla.location = IS + Vector((0, 0, -9.5 * (1 - s) + .05 * math.sin(1.6 * t))); W.isla.rotation_euler = (.05 * math.sin(6 * t) * (u > 0) * max(0, 1 - ent(t, 5.0, 6.6)), .045 * math.cos(7 * t) * (u > 0) * max(0, 1 - ent(t, 5.0, 6.6)), 0)
    for o, e, i in W.arb: k = max(.001, rebote(ent(t, 4.5 + i * .13, 5.2 + i * .13))); o.scale = (e * k, e * k, e * k * (1 + .12 * math.sin(math.pi * ent(t, 4.5 + i * .13, 5.4 + i * .13))))
    for o, tl, e, i, z in W.fl: k = max(.001, rebote(ent(t, 5.4 + i * .09, 6.1 + i * .09))); o.scale = (e * k,) * 3; tl.scale = (k * .8,) * 3; o.location[2] = -.05 + (z + .05) * k
    # Gordo flota: sube y baja, y la ola lo empuja cuando sale la isla
    ola = math.exp(-((t - 4.7) / .6) ** 2); W.dona.location = DONA + Vector((.45 * math.sin(.7 * t), .25 * math.sin(.9 * t + 1) - .7 * ola * .8, .33 + .07 * math.sin(2.3 * t) + .34 * ola)); W.dona.rotation_euler = (.05 * math.sin(1.9 * t) - .16 * ola, .05 * math.sin(1.5 * t + 1), .22 * math.sin(.55 * t) + .12)
    W.gordo.scale = (1.95, 1.95, 1.95 * (1 + .012 * math.sin(2.6 * t))); W.gordo.rotation_euler = (0, 0, rad(-14)); mira = sm(ent(t, 4.0, 4.8)) * (1 - sm(ent(t, 6.4, 7.2))); W.cabeza.rotation_euler = (-.10 * mira + .03 * math.sin(2.1 * t), .10 * math.sin(1.05 * t + .4) + .12 * mira, .14 * math.sin(.8 * t) + .55 * mira); cie = 1
    for q in (1.4, 3.2, 7.6, 9.9, 12.2, 13.9): x = abs(t - q) / .13; cie = min(cie, max(.08, min(1, x)))
    for o in W.ojos: o.scale = (1, 1, cie)
    # ondas del café
    V = W.cp.copy(); d1 = np.hypot(V[:, 0] - W.dona.location.x, V[:, 1] - W.dona.location.y); d2 = np.hypot(V[:, 0] - IS.x, V[:, 1] - IS.y); V[:, 2] += .035 * np.sin(5.2 * d1 - 5.5 * t) * np.exp(-np.clip(d1 - 2, 0, 9) * .55) + .02 * np.sin(1.1 * V[:, 0] + 1.4 * t) * np.cos(.9 * V[:, 1] - 1.1 * t) + .22 * np.sin(2.6 * d2 - 9 * t) * np.exp(-((d2 - 5 - 3.5 * max(0, t - 4.2)) / 1.8) ** 2) * (3.7 < t < 6.6) * max(0, 1 - ent(t, 5.0, 6.6)); W.cafe.vertices.foreach_set('co', V.astype(np.float32).ravel()); W.cafe.update()
    # vapor de algodón
    for o, a, R, f, e in W.vapor:
        q = (t / 5.2 + f) % 1; a2 = a + .5 * q; k = math.sin(math.pi * q) ** .7 * e * (.95 + .4 * q); x, y = (R - 1.2 * q) * math.cos(a2), (R - 1.2 * q) * math.sin(a2); fr = 1 if y > -2.5 else (.42 if abs(x) > 4.6 else .001); k = max(.001, k * fr); o.location = (x, y, .1 + 7.5 * q); o.scale = (k, k * .85, k * .95); o.rotation_euler[2] = a + .6 * q
    for i, (g, al, _) in enumerate(W.mari): g.scale = (1.7,) * 3
    Q.mariposas(W, t, [((2.6, -5.2, 2.0), .8, 0), ((-4.2, -1.4, 2.4), .7, 2), ((4.4, -.4, 3.0), .7, 4), ((0, 60, -80), .1, 1)])
    # cámara: una sola toma
    K = [(0, (1.9, -17.6, 5.6), (.15, -5.6, 1.35), 50, .42), (3.2, (1.0, -17.0, 5.9), (.05, -5.5, 1.55), 50, .42), (5.0, (-1.4, -27.0, 11.4), (0, .2, 2.0), 50, .75), (7.0, (-7.6, -24.2, 9.2), (0, .8, 2.1), 50, .7), (9.8, (7.4, -24.4, 8.6), (0, .8, 2.2), 50, .7), (12.4, (1.4, -64.0, 13.6), (2.0, 0, .6), 50, 1.1), (15.1, (.8, -66.0, 13.2), (2.0, 0, 1.0), 50, 1.1)]
    i = max(j for j in range(len(K) - 1) if K[j][0] <= t); a, b = K[i], K[i + 1]; u = sm(ent(t, a[0], b[0])); Q.camara(W, mz(a[1], b[1], u), mz(a[2], b[2], u), a[3], a[4] * (1 - u) + b[4] * u, None if i > 1 else (Vector(mz(a[1], b[1], u)) - Vector((0, -6.9 + 2.4 * u * (i == 1), 1.0))).length)
if __name__ == '__main__':
    out, w, h, m, q = sys.argv[1], *map(int, sys.argv[2:5]), sys.argv[5]; os.makedirs(out, exist_ok=True); W = armar(); Q.ajustes(W, w, h, m, .05); t0 = time.time(); k = 0
    for tr in q.split(','):
        a = [int(x) for x in tr.split(':')]; a = a if len(a) == 3 else [a[0], a[0] + 1, 1]
        for n in range(*a):
            f = f'{out}/c_{n:04d}.png'
            if os.path.exists(f): continue
            cuadro(W, n); W.sc.render.filepath = f + '.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(f + '.tmp.png', f); k += 1; print('cuadro', n, '%.1f s' % ((time.time() - t0) / k), flush=True)
