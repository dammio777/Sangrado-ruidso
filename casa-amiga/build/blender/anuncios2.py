# Anuncios 3D de Casa Amiga, segundo grupo: grúa, caja de regalo, retrato a lápiz, bola de flores y pinball. Se corren con anuncios.py
from anuncios import *; from comercial import _una
AN = {}
def anuncio(f): AN[f.__name__] = f; return f
WEB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'web', 'exposiciones', 'img') + '/'
def orilla(nombre, f=.42):                                                                   # filo blanco del cristal, para que la bola se note sobre un fondo parejo
    m = bpy.data.materials.new(nombre); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); t = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, .96, .90, 1); lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; r = N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHERSTEP'; r.inputs[1].default_value = .52; r.inputs[2].default_value = 1; r.inputs[3].default_value = .02; r.inputs[4].default_value = f * 2; L.new(lw.outputs['Facing'], r.inputs[0]); a = N.new('ShaderNodeMixShader'); L.new(r.outputs[0], a.inputs[0]); L.new(t.outputs[0], a.inputs[1]); L.new(e.outputs[0], a.inputs[2]); L.new(a.outputs[0], N['Material Output'].inputs[0]); return m
def vara(J, a, b, r, c, seg=12): a, b = np.array(a, float), np.array(b, float); d = b - a; V, F = torno([(0, 0), (r, 0), (r, 1), (0, 1)], seg); J.mas(V * [1, 1, np.linalg.norm(d)], F, L_(c), np.array(Matrix.Translation(Vector(a)) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()))

@anuncio
def grua():                                                                                  # máquina de peluches llena de materas: la pinza saca al perrito
    W = estudio('#f7a9c0', '#ffe3ea', fa=.62); NF = 200; X, Y, Z0, Z1 = 1.75, 1.35, 1.75, 5.35; J = Junta(); V, F = caja((2 * X + .3, 2 * Y + .3, Z0), .12); J.mas(V, F, L_('#f29021'), M((0, 0, Z0 / 2))); V, F = caja((2 * X + .36, 2 * Y + .36, .14), .05); J.mas(V, F, L_('#fff3df'), M((0, 0, Z0))); J.mas(V, F, L_('#fff3df'), M((0, 0, Z1)))
    V, F = caja((2 * X + .3, 2 * Y + .3, 1.05), .14); J.mas(V, F, L_('#f29021'), M((0, 0, Z1 + .58))); [J.mas(*caja((.14, .14, Z1 - Z0), .04), L_('#fff3df'), M((sx * X, sy * Y, (Z0 + Z1) / 2))) for sx in (-1, 1) for sy in (-1, 1)]; V, F = caja((2 * X, .06, Z1 - Z0), .01); J.mas(V, F, L_('#ffd9c4'), M((0, Y - .02, (Z0 + Z1) / 2)))
    J.mas(*caja((1.15, .10, .85), .05), L_('#fff3df'), M((-.85, -Y - .13, .80))); J.mas(*caja((.95, .12, .65), .04), L_('#5a2a12'), M((-.85, -Y - .135, .80))); V, F = caja((1.25, .50, .12), .05); J.mas(V, F, L_('#ff7f6b'), M((.85, -Y - .30, 1.45), (rad(18), 0, 0))); obj('mueble', J.cerrar('mueble', W.BR))
    J = Junta(); vara(J, (.55, -Y - .32, 1.45), (.55, -Y - .36, 1.85), .035, '#fff3df'); E, FE = esf(18, 12); J.mas(E * .10, FE, L_('#e2402f'), M((.55, -Y - .36, 1.90))); W.pal = obj('palanca', J.cerrar('palanca', W.BR)); J = Junta(); [J.mas(*torno([(0, 0), (.085, 0), (.08, .06), (0, .07)], 20), L_(c), M((x, -Y - .36, 1.50), (rad(18), 0, 0))) for x, c in ((1.0, '#ffd23f'), (1.25, '#7cc7b0'))]; obj('bot', J.cerrar('bot', W.BR))
    letrero('SIEMPRE GANAS', .36, 'chango', mat('lt', lin('#fff6e4'), rough=.35), .035, (0, -Y - .19, Z1 + .58), bisel=.008); W.fo = [bolitas(W, [((-X + .02) + i * (2 * X - .04) / 11, -Y - .16, Z1 + zz) for i in range(j, 12, 2) for zz in (.17, .99)], .055, '#fff0c4', 4)[0] for j in range(2)]
    gl = vidrio('vid', f=.075); lamina('v1', 2 * X, Z1 - Z0, gl, (0, -Y, (Z0 + Z1) / 2)); lamina('v2', 2 * Y, Z1 - Z0, gl, (-X, 0, (Z0 + Z1) / 2), (0, 0, rad(-90))); lamina('v3', 2 * Y, Z1 - Z0, gl, (X, 0, (Z0 + Z1) / 2), (0, 0, rad(90)))
    r = np.random.default_rng(4); J = Junta(); [J.mas(E * .17, FE, L_(CONF[i % 6]), M((r.uniform(-X + .2, X - .2), r.uniform(-Y + .2, Y - .2), Z0 + .12 + .12 * r.random()))) for i in range(110)]; obj('bolas', J.cerrar('bolas', W.BR))
    for n, x, y, q, e, p in (('gato', 1.05, .55, -50, .92, 'roseta3'), ('elefante', -.95, .62, 40, .85, 'cactus'), ('dragon', .95, -.62, 40, .72, 'roseta'), ('oso', -1.15, -.55, 10, .72, 'roseta2'), ('erizo', .10, .85, 30, .75, 'sable')): matera(W, n, (x, y, Z0 + .24), rad(q), e, p)
    W.pr = matera(W, 'perrito', (0, -.35, Z0 + .22), 0, .95, 'sable'); W.eje = vacio('eje'); J = Junta(); J.mas(*caja((.55, .55, .20), .06), L_('#fff3df')); obj('carro', J.cerrar('carro', W.BR), padre=W.eje); W.cab = obj('cable', _una((id(W), 'cab'), lambda: malla('cable', *torno([(.022, 0), (.022, 1)], 8), W.C, np.tile(L_('#6b5a50'), (16, 1)))))
    met = brillante('met', .20, .4, None, color=lin('#f3b43c'), metal=.8); W.gar = vacio('gar'); V, F = torno([(0, .34), (.10, .34), (.13, .26), (.30, .14), (.33, .04), (.28, 0), (0, 0)], 40); obj('campana', malla('campana', V, F, met), padre=W.gar); W.ded = []
    for i in range(3):
        a = rad(90) + i * TAU / 3; d = vacio('d', (.24 * math.cos(a), .24 * math.sin(a), .04), W.gar, (0, 0, a)); K = Junta(); P = [(0, 0, 0), (.24, 0, -.22), (.32, 0, -.50), (.22, 0, -.78), (.06, 0, -.90)]; [vara(K, P[k], P[k + 1], .042, '#ffffff', 10) for k in range(4)]; [K.mas(E * .046, FE, (1, 1, 1), M(q)) for q in P]; W.ded.append(obj('dedo', K.cerrar('dedo', met), padre=d))
    W.mas = [(matera(W, n, (0, 0, 0), 0, e, p), a, x, y, e, rad(q)) for n, a, x, y, e, q, p in (('gato', 5.05, -1.12, -3.15, .92, -42, 'roseta3'), ('erizo', 5.65, 1.22, -3.05, .95, 150, 'cactus'))]; W.co3 = Confeti(W, 40, (0, -3.0, .6), CONF, 5.0, 6, .10, 18, 1.0)
    W.co = Confeti(W, 60, (-.85, -Y - .5, .9), CONF, 5.2, 6, .10, 8, .9); area(W, (-4, -6, 5), (0, 0, 2.6), 3, 190); l = area(W, (0, 0, Z1 - .1), (0, 0, 0), 2.2, 55, '#ffe9c4', False)
    def cuadro(n):
        t = n / FPS; hz = Z1 - .18; baja = sm(ent(t, .05, 1.0)); sube = sm(ent(t, 1.35, 2.35)); mv = sm(ent(t, 2.35, 3.15)); z = hz - .45 - .95 * baja + .95 * sube + 0; x = -.85 * mv; y = -.35 - .45 * mv; col = .05 * math.sin(8 * (t - 2.35)) * math.exp(-1.6 * max(0, t - 2.35)) * (t > 2.35); z += .0; ab = 1 - sm(ent(t, 1.0, 1.3)) + sm(ent(t, 3.35, 3.5))
        W.eje.location = (x, y, hz); W.gar.location = (x + col, y, z); W.gar.rotation_euler = (0, col * 1.4, .25 * math.sin(1.5 * t)); W.cab.location = (x + col * .5, y, z + .3); W.cab.scale = (1, 1, max(.01, hz - z - .3)); W.cab.rotation_euler = (0, -col, 0)
        for d in W.ded: d.rotation_euler[1] = -rad(34) * ab
        W.pal.rotation_euler = (0, 0, 0); W.pal.location = (.03 * math.sin(9 * t) * (t < 3), 0, 0); g = W.pr; top = Z0 + .22; dz = z + .04 - .92 - .13
        if t < 1.3: g.location = (0, -.35, top); g.rotation_euler = (0, 0, 0)
        elif t < 3.42: g.location = (x + col, y, max(top, top + .95 * sube)); g.rotation_euler = (0, col * 1.6, .25 * math.sin(1.5 * t) - .25 * math.sin(1.95))
        elif t < 3.75: u = ent(t, 3.42, 3.75); g.location = (x, y, top + .95 - u * u * 2.6); g.scale = (.95,) * 3 if u < .55 else (.0001,) * 3
        else:                                                                                # sale por la puerta y llega saltando a la cámara
            u = ent(t, 3.80, 4.75); s = sm(u); e = .75 + .75 * s; g.location = (-.85 * (1 - s) + .0 * s, -Y - .55 - 2.35 * s, .30 * (1 - s) * (1 - u) + 1.15 * abs(math.sin(math.pi * u * 2)) * (1 - u * .45) * (u < 1)); k = .22 * math.exp(-9 * max(0, t - 4.75)) * math.cos(20 * max(0, t - 4.75)) * (t > 4.75); aplasta(g, e, k); g.rotation_euler = (0, 0, TAU * s)
        for g2, a, x1, y1, e, q in W.mas: u = ent(t, a, a + .85); s = sm(u); g2.location = (-.85 + (x1 + .85) * s, -Y - .5 + (y1 + Y + .5) * s, .35 * (1 - u) + 1.25 * 4 * u * (1 - u)); g2.rotation_euler = (0, 0, q + TAU * s); aplasta(g2, e * max(.0001, min(1, u * 5)), .20 * math.exp(-9 * max(0, t - a - .85)) * math.cos(20 * max(0, t - a - .85)) * (u >= 1))
        baila(g, 0, .75 + .75, t, 6.6, 0); [baila(g2, 0, e, t, 6.85, .5 * i) for i, (g2, a, x1, y1, e, q) in enumerate(W.mas)]
        W.co3.pon(t - 6.5, .02); W.co.pon(t - 3.80, .02); [setattr(e.inputs[1], 'default_value', 1.5 + 7 * (int(t * 5) % 2 == j)) for j, e in enumerate(W.fo)]
        ruta(W, t, [(0, (.55, -10.2, 4.3), (0, 0, 4.45), 50), (1.4, (.5, -10.2, 4.3), (0, 0, 4.45), 50), (3.2, (.2, -12.8, 4.0), (0, 0, 4.45), 50), (3.7, (.1, -12.8, 3.8), (0, 0, 4.2), 50), (4.9, (0, -12.2, 2.6), (0, -1.6, 1.75), 50), (8.4, (0, -11.8, 2.5), (0, -1.6, 1.55), 50)], 5, None)
        W.cam.data.dof.focus_distance = (W.cam.location - g.location).length if t > 3.8 else W.cam.data.dof.focus_distance
    return W, cuadro, NF

@anuncio
def regalo():                                                                                # caja de regalo que se abre y suelta la cabaña con todo y montaña
    W = estudio('#8fd6ea', '#e6f8fb', fa=.52); NF = 196; H = 2.3; c1, ci = '#ff6f5e', '#ffc62e'; W.caja = vacio('caja'); W.lad = []
    for i in range(4):
        g = vacio('l', (0, 0, 0), W.caja, (0, 0, i * math.pi / 2)); p = vacio('p', (0, -H / 2, 0), g); J = Junta(); V, F = caja((H, .07, H), .02); J.mas(V, F, L_(c1), M((0, 0, H / 2))); V, F = caja((.42, .10, H + .01), .02); J.mas(V, F, L_(ci), M((0, -.005, H / 2))); [J.mas(*torno([(0, 0), (.085, 0), (.085, .012), (0, .012)], 20), L_('#ff9b8c'), M((x, -.040, z), (rad(90), 0, 0))) for x in (-.92, -.55, .55, .92) for z in (.30, .85, 1.40, 1.95)]; obj('lado', J.cerrar('lado', W.BR), padre=p); W.lad.append(p)
    J = Junta(); J.mas(*caja((H + .22, H + .22, .40), .05), L_(c1), M((0, 0, .20))); J.mas(*caja((.44, H + .26, .42), .03), L_(ci), M((0, 0, .205))); J.mas(*caja((H + .26, .44, .42), .03), L_(ci), M((0, 0, .205)))
    for s in (-1, 1):                                                                        # moño
        q = np.linspace(0, TAU, 40); X = np.stack([s * (.50 - .50 * np.cos(q)) * 1.0, 0 * q, .46 + .34 * np.sin(q) * np.sin(q / 2)], -1); G6.tubo(J, X, .17, .035, L_(ci), giro=np.tile((0, 1., 0), (40, 1)), trenza=.0001)
    E, FE = esf(18, 12); J.mas(E * [.17, .17, .13], FE, L_(ci) * .92, M((0, 0, .50))); W.tapa = obj('tapa', J.cerrar('tapa', W.BR), (0, 0, H), padre=W.caja)
    W.isla = vacio('isla', (0, .3, .05)); disco(W, 2.45, .12, '#7fae4a', (0, 0, 0), W.isla); pasto_disco(W, 2.38, (0, 0, .12), W.isla, 5600, .15, lambda x, y: ~((np.abs(x) < 1.55) & (y > -1.0) & (y < 1.65))); cabana(W, (0, 0, .10), .50, W.isla, .9)
    W.arb = bosque(W, [(-1.75, .55, 1.0, 0), (1.8, .6, 1.05, 1), (-1.35, 1.65, 1.35, 2), (1.35, 1.7, 1.45, 0), (0, 1.95, 1.5, 1), (-1.95, -.55, .5, 6), (1.95, -.5, .5, 6), (-1.2, -1.75, .45, 7), (1.25, -1.7, .45, 7)], W.isla); W.fl = [planta(W, 'flores', W.isla, (x, y, .10), .0001, i) for i, (x, y) in enumerate([(-1.7, -1.25), (1.65, -1.2)])]; W.am = [matera(W, n, (x, -1.85, .12), rad(q), .66, pl, padre=W.isla) for n, x, q, pl in (('gato', -.72, -45, 'roseta3'), ('perrito', .74, -14, 'sable'))]; W.nb = nubes(W, [((-1.7, .9, 3.6), .62), ((1.75, 1.0, 4.1), .58)]); W.co = Confeti(W, 110, (0, 0, 2.0), CONF, 7.6, 5.5, .13, 5, .75)
    [setattr(o, 'visible_shadow', False) for o, _ in W.nb]; area(W, (-4, -5, 6), (0, 0, 1.5), 3, 170)
    def cuadro(n):
        t = n / FPS; T = 1.858; an = (.030 * math.sin(26 * t) * (.4 + .6 * ent(t, 0, T))) * (t < T); sal = .10 * abs(math.sin(8.5 * t)) * (t < T) * ent(t, .1, .5); q = -.13 * math.sin(math.pi * ent(t, T - .30, T)) if t < T else 0; W.caja.location = (0, 0, sal); W.caja.rotation_euler = (0, an, an * .6); W.caja.scale = (1 - q * .5, 1 - q * .5, 1 + q)
        u = max(0, t - T); W.tapa.location = (.9 * u, .8 * u, H + 11 * u - 5.0 * u * u); W.tapa.rotation_euler = (3.2 * u, 1.8 * u, 1.2 * u); W.tapa.hide_render = u > 1.6; a = rebote(ent(t, T + .05, T + .50)); hun = .25 * sm(ent(t, T + .9, T + 1.4))
        for p in W.lad: p.rotation_euler = (rad(88) * a, 0, 0)
        k = max(.0001, golpe(t, T + .02, .70)); W.isla.scale = (k, k, k * (1 + .22 * math.sin(math.pi * ent(t, T, T + .7)))); W.isla.rotation_euler = (0, 0, rad(-50) * (1 - sm(ent(t, T, T + 1.0))) + rad(9) * math.sin(.75 * max(0, t - T - 1)))
        for o, s, i in W.arb: o.scale = (s * max(.0001, golpe(t, T + .30 + .06 * i, .5)),) * 3; o.location[2] = .10
        for i, g in enumerate(W.am): a = T + 1.1 + .35 * i; z, q = cae(t, a, a + .4, 4.5); g.location[2] = .12 + z; g.scale = (.0001,) * 3 if t < a else g.scale; t >= a and aplasta(g, .66, q); baila(g, .12, .66, t, a + 1.1, .5 * i)
        for i, o in enumerate(W.fl): o.scale = (1.35 * max(.0001, golpe(t, T + .8 + .1 * i, .5)),) * 3
        for i, (o, l) in enumerate(W.nb): e = (.62, .58)[i] * max(.0001, golpe(t, T + .55 + .12 * i, .6)); o.scale = (e, e, e); o.location = l + Vector((.10 * math.sin(.9 * t + i), 0, .08 * math.sin(1.3 * t + i * 2)))
        luces(W, .9, lambda i: .5 + .5 * math.sin(5 * t + i) ** 2); W.co.pon(t - T, .02); ruta(W, t, [(0, (1.6, -8.4, 3.7), (0, 0, 1.75), 50), (1.6, (1.5, -7.9, 3.5), (0, 0, 1.75), 50), (2.5, (.6, -11.2, 4.3), (0, 0, 2.15), 50), (8.3, (-.9, -10.2, 3.7), (0, 0, 2.05), 50)], 5)
    return W, cuadro, NF

@anuncio
def retrato():                                                                               # un lápiz dibuja el retrato de verdad (de la galería) y queda enmarcado en la pared
    W = estudio('#a8c3a0', '#d9e6cf', fondo=1.2, fa=.50, sol=(50, -40)); NF = 200; w, h, zc = 2.56, 3.6, 3.2; Yp = 1.0; J = Junta()
    # pared de tablas claras
    xs = np.arange(-7, 7.1, .72); [J.mas(*caja((.70, .10, 9), .02), L_('#b9d0ae') * W.r.uniform(.96, 1.03), M((x, Yp + .12, 4.4))) for x in xs]; obj('pared', J.cerrar('pared', W.C)); J = Junta(); J.mas(*caja((9, 1.5, .16), .04), L_('#b9743f'), M((0, Yp - .70, .55))); obj('repisa', J.cerrar('repisa', LI.madera('mad', 0, 1.0, fuerza=.5)))
    m = bpy.data.materials.new('dibujo'); N, L, b = LI.nodos(m); b.inputs['Roughness'].default_value = .9; ti = N.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(os.path.abspath(WEB + 'pastor.webp')); at = N.new('ShaderNodeAttribute'); at.attribute_name = 'Col'; sp = N.new('ShaderNodeSeparateColor'); L.new(at.outputs['Color'], sp.inputs[0]); va = W.va = N.new('ShaderNodeValue'); tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .10; L.new(nz.outputs[0], ad.inputs[0]); L.new(sp.outputs[0], ad.inputs[2]); mr = N.new('ShaderNodeMapRange'); su = N.new('ShaderNodeMath'); su.operation = 'SUBTRACT'; L.new(va.outputs[0], su.inputs[0]); L.new(ad.outputs[0], su.inputs[1]); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = .05; L.new(su.outputs[0], mr.inputs[0]); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mr.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*lin('#fbf3e6'), 1); L.new(ti.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color'])
    pa = lamina('papel', w, h, m, (0, Yp - .02, zc), nx=110, ny=150); me = pa.data; C0 = (.02, .14); PZ = .30; X, Z = np.meshgrid(np.linspace(-w / 2, w / 2, 111), np.linspace(-h / 2, h / 2, 151)); an = np.arctan2(Z - C0[1], X - C0[0]); ra = np.hypot(X - C0[0], (Z - C0[1]) * .85); T = ((ra / PZ - an / TAU) / 10).ravel(); c = np.ones((len(T), 4), np.float32); c[:, :3] = T[:, None]; ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', c.ravel()); W.Tm = T.max()
    # lápiz
    J = Junta(); V, F = torno([(0, 0), (.022, .05), (.040, .10)], 6); J.mas(V, F, L_('#3a3634')); V, F = torno([(.040, .10), (.13, .42)], 6); J.mas(V, F, L_('#edc696')); V, F = torno([(.13, .42), (.13, 2.55)], 6); J.mas(V, F, L_('#ffb81c')); V, F = torno([(.137, 2.55), (.137, 2.75)], 24); J.mas(V, F, L_('#c9cdd2')); V, F = torno([(.125, 2.75), (.125, 2.95), (.09, 3.02), (0, 3.03)], 24); J.mas(V, F, L_('#ff8f9d')); W.lap = obj('lapiz', J.cerrar('lapiz', W.BR, False))
    def marco(wi, hi, c, loc, mw=None):
        g = vacio('marco', loc); J = Junta(); g1, g2 = .20, .22
        for s in (-1, 1): J.mas(*caja((g1, .16, hi + 2 * (g1 + g2)), .03), L_(c), M((s * (wi / 2 + g2 + g1 / 2), 0, 0))); J.mas(*caja((wi + 2 * g2, .16, g1), .03), L_(c), M((0, 0, s * (hi / 2 + g2 + g1 / 2))))
        obj('madera', J.cerrar('madera', W.mm), padre=g); K = Junta()
        for s in (-1, 1): K.mas(*caja((g2, .05, hi + 2 * g2), .01), L_('#fffaf0'), M((s * (wi / 2 + g2 / 2), .035, 0))); K.mas(*caja((wi, .05, g2), .01), L_('#fffaf0'), M((0, .035, s * (hi / 2 + g2 / 2))))
        obj('paspa', K.cerrar('paspa', W.C), padre=g); return g
    W.mm = LI.madera('mad2', 2, 1.4, fuerza=.45); W.ma = marco(w, h, '#a8642f', (0, 0, zc))
    for n, x, z, e in (('lobita', -3.02, 3.55, .62), ('bulldog', 3.02, 3.55, .62)): q = marco(w * e, h * e, '#8a4a24', (x, Yp - .06, z)); lamina(n, w * e, h * e, imagen(n, WEB + n + '.webp', .9), (x, Yp - .03, z))
    W.am = [matera(W, 'perrito', (-1.75, .1, .63), rad(12), .85, 'sable'), matera(W, 'gato', (1.75, .1, .63), rad(-50), .85, 'roseta3')]; J = Junta(); V, F = torno([(0, 0), (.24, 0), (.25, .03), (.25, .52), (.22, .52), (.22, .06), (0, .06)], 36); J.mas(V, F, L_('#f29021')); r = W.r
    for i, cc in enumerate(('#ff6f5e', '#4fb0a5', '#ffc62e', '#8f74ee', '#5b8fd6')): a = i * 1.26; K = Junta(); vara(J, (.08 * math.cos(a), .08 * math.sin(a), .08), (.20 * math.cos(a), .20 * math.sin(a), .85 + .06 * i), .032, cc, 6)
    obj('vaso', J.cerrar('vaso', W.BR), (0, -.10, .63)); W.co = Confeti(W, 46, (0, .2, 4.9), ('#fff3df', '#ffc62e', '#f29021', '#ff8fb3'), 3.4, 3.2, .10, 7, 1.3, .7); area(W, (-3, -6, 6), (0, 1, 3), 3, 170)
    def esp(q): v = q * 10; R = v * PZ; a = 0; return v
    def cuadro(n):
        t = n / FPS; u = ent(t, -1.1, 3.7); q = (.05 + .95 * u ** 1.25) * W.Tm; W.va.outputs[0].default_value = q * 1.06 + .03; v = q * 10; a = (v % 1) * TAU; ra = None; th = -TAU * 0 + (TAU * (v * 1.0)) ; R = max(.02, PZ * (v - .35)); x = C0[0] + R * math.cos(th * 1.0); z = C0[1] + R * math.sin(th) / .85; x = min(w / 2 - .06, max(-w / 2 + .06, x)); z = min(h / 2 - .06, max(-h / 2 + .06, z)); f = sm(ent(t, 3.65, 4.25)); W.lap.location = (x + 3.6 * f, Yp - .05 - 1.6 * f, zc + z - 2.6 * f); d = Vector((.52, -1.0, .30 + .05 * math.sin(20 * t))).normalized(); W.lap.rotation_euler = (d.to_track_quat('Z', 'Y').to_euler()); W.lap.hide_render = t > 4.3
        m_ = ent(t, 3.95, 4.40); k = rebote(m_); W.ma.location = (0, -3.4 * (1 - k) + (Yp - .08) * k, zc + 1.2 * (1 - k)); W.ma.scale = (1.0 + .5 * (1 - k),) * 3; W.ma.hide_render = False; [setattr(o, 'hide_render', t < 3.9) for o in W.ma.children]; W.co.pon(t - 4.32); [baila(g, .63, .85, t, 4.8, .5 * i) for i, g in enumerate(W.am)]
        ruta(W, t, [(0, (.25, -4.6, 3.55), (.02, Yp, 3.42), 50), (3.4, (0, -7.4, 3.5), (0, Yp, 3.45), 50), (4.6, (0, -8.4, 3.5), (0, Yp, 3.45), 50), (6.4, (0, -11.0, 3.4), (0, Yp, 3.35), 50), (8.4, (0, -11.6, 3.4), (0, Yp, 3.35), 50)], 5)
    return W, cuadro, NF

@anuncio
def bola():                                                                                  # bola de cristal donde llueven flores en vez de nieve
    W = estudio('#ff9f8c', '#ffdccf', fa=.60, sol=(50, -46)); NF = 196; R, zc = 2.25, 3.05; W.b = vacio('b'); V, F = torno([(0, 0), (1.95, 0), (2.02, .06), (1.98, .28), (1.80, .42), (1.72, .92), (1.84, 1.04), (1.86, 1.34), (1.80, 1.42), (1.62, 1.42), (0, 1.40)], 80); C = np.where((V[:, 2] > .40)[:, None], L_('#a35a2c'), L_('#7a3d1c')); obj('base', malla('base', V, F, W.BR, C), padre=W.b); Q.logo(W, .40, (0, -1.84, .66), W.b)
    E, FE = esf(64, 40); g = vidrio('cristal', f=.085); W.v = obj('cristal', malla('cristal', E * R, FE, g), (0, 0, zc), padre=W.b); W.v.visible_shadow = False; W.v2 = obj('orilla', malla('orilla', E * (R + .012), FE, orilla('orilla')), (0, 0, zc), padre=W.b); W.v2.visible_shadow = False; zp = 1.55; rp = math.sqrt(R * R - (zc - zp) ** 2) - .04; disco(W, rp, .10, '#7fae4a', (0, 0, zp - .10), W.b); pasto_disco(W, rp - .08, (0, 0, zp), W.b, 3000, .10, lambda x, y: ~((np.abs(x) < 1.0) & (y > -.66) & (y < 1.1))); cabana(W, (0, .05, zp - .02), .325, W.b, .8); W.arb = bosque(W, [(-1.12, .45, .68, 0), (1.14, .5, .72, 1), (-.75, 1.1, .85, 2), (.75, 1.1, .92, 0), (0, 1.25, .98, 1), (-1.28, -.35, .30, 6), (1.3, -.3, .30, 6)], W.b); [setattr(o, 'location', (o.location.x, o.location.y, zp - .02)) for o, *_ in W.arb]
    [planta(W, 'flores', W.b, (x, y, zp - .02), .62, i) for i, (x, y) in enumerate([(-.95, -.95), (.95, -.95), (-.45, -1.25), (.45, -1.25)])]; r = np.random.default_rng(6); P5 = Junta(); pe = petalo(.5, .20, .25, -.3, 4, 3); [P5.mas(*pe, (1, 1, 1), M((0, 0, 0), (0, 0, k * TAU / 5))) for k in range(5)]; S5 = esf(8, 6); P5.mas(S5[0] * .11, S5[1], L_('#ffc62e') * 1.0, M((0, 0, .04))); mp = mat('petl', attr='obj', rough=.6, bump=(5, 0), transl=.25); fm = P5.cerrar('florl', mp)
    W.fl = [(obj('fl', fm, color=lin(['#ffffff', '#ffe08a', '#ff9fc0', '#ffffff', '#c9b0ff', '#ff8a6b'][i % 6]), padre=W.b), r.uniform(0, 1), r.uniform(.16, .26), r.uniform(0, TAU), r.uniform(.35, 1), r.uniform(.3, .9), r.uniform(-4, 4, 3), r.uniform(.12, .20)) for i in range(120)]
    for i, (n, x, y, q, e, p) in enumerate((('gato', -1.45, -2.25, -50, .72, 'roseta3'), ('perrito', 1.5, -2.25, -14, .72, 'sable'))): W.am = getattr(W, 'am', []) + [matera(W, n, (x, y, 0), rad(q), e, p)]
    area(W, (-4, -5, 7), (0, 0, 2.5), 2.2, 210)
    def cuadro(n):
        t = n / FPS; sac = math.exp(-1.5 * max(0, t - .5)) * (1 if t < .5 else 1); W.b.rotation_euler = (0, .13 * math.sin(17 * t) * sac, .08 * math.sin(.7 * t)); W.b.location = (.10 * math.sin(17 * t) * sac, 0, .12 * abs(math.sin(8.5 * t)) * sac)
        av = t + 1.5 * (1 - math.exp(-1.4 * t))
        for o, f, v, a0, rr, w, g, e in W.fl:
            u = (f + v * av) % 1; z = R * .90 - u * (R * .90 + zc - zp - .04); lim = math.sqrt(max(.01, (R - .16) ** 2 - z * z)); a = a0 + w * av * 1.6; q = rr * lim; x, y = q * math.cos(a), q * math.sin(a)
            if abs(x) < 1.1 and -.70 < y < 1.1 and z < -.35: s = 0
            else: s = min(1, u / .06, (1 - u) / .03)
            o.location = (x, y, zc + z); o.rotation_euler = g * (.4 * av) + np.array((a0, f * 6, 0)); o.scale = (max(.0001, e * s),) * 3
        [baila(g, 0, .72, t, 2.0, .5 * i) for i, g in enumerate(W.am)]
        luces(W, .8, lambda i: .45 + .55 * math.sin(3 * t + i) ** 2); ruta(W, t, [(0, (.5, -7.6, 3.5), (0, 0, 2.95), 50), (2.6, (.2, -9.6, 3.6), (0, 0, 2.9), 50), (8.3, (-.5, -11.8, 3.8), (0, 0, 2.95), 50)], 5)
    return W, cuadro, NF

@anuncio
def pinball():                                                                               # tu semana es un pinball; el fin de semana la bola cae en Casa Amiga
    W = estudio('#9fb4f2', '#dfe6ff', fa=.60, sol=(44, -40)); NF = 200; tab = vacio('tab', (0, 0, 1.2), None, (rad(9), 0, 0)); A, B = 2.45, 4.6; J = Junta(); J.mas(*caja((2 * A, 2 * B, .16), .04), L_('#ffe3b0'), M((0, 0, -.08))); [J.mas(*caja((.24, 2 * B + .48, .72), .08), L_('#f2602f'), M((s * (A + .12), 0, .10))) for s in (-1, 1)]; [J.mas(*caja((2 * A + .4, .24, .72), .08), L_('#f2602f'), M((0, s * (B + .12), .10))) for s in (-1, 1)]
    J.mas(*caja((.10, 6.3, .34), .04), L_('#fff3df'), M((A - .55, -1.25, .17)))
    for i in range(16): a = math.pi / 2 * i / 15; J.mas(*caja((.10, .22, .34), .03), L_('#fff3df'), M((A - 1.45 + 1.40 * math.cos(a), B - 1.45 + 1.40 * math.sin(a), .17), (0, 0, a)))
    for s in (-1, 1): J.mas(*caja((.14, 1.75, .34), .05), L_('#fff3df'), M((-.28 + s * 1.42, -2.72, .17), (0, 0, s * rad(-52) * -1)))
    obj('mueble', J.cerrar('mueble', W.BR), padre=tab); J = Junta(); r = W.r                 # dibujos planos del tablero
    for x, y, q, c in ((-1.2, 2.2, 1.0, '#ffcf87'), (.9, .1, 1.25, '#ffcf87'), (-1.3, -1.2, .8, '#ffcf87')): J.mas(*torno([(0, 0), (q, 0), (q, .006), (0, .006)], 48), L_(c), M((x, y, .0)))
    for i in range(12): a = i * TAU / 12; J.mas(*caja((.10, .42, .008), .002), L_('#ff9f6b'), M((-.28 + 1.0 * math.cos(a), -1.2 * 0 + 3.05 * 0 + .15 + 1.0 * math.sin(a) - 0, .004), (0, 0, a - math.pi / 2)))
    obj('dib', J.cerrar('dib', W.C), padre=tab); W.bu = []; BU = [('LUNES', .85, 1.35, .66, '#f2922e'), ('TRANCÓN', -1.35, .95, .74, '#4fb0a5'), ('REUNIÓN', -.15, -.95, .70, '#8f74ee')]; tb = mat('tb', lin('#fffaf0'), rough=.4)
    for n, x, y, q, c in BU:
        g = vacio('bu', (x, y, 0), tab); K = Junta(); K.mas(*torno([(q * .80, 0), (q * .80, .30), (0, .30)], 48), L_('#fff3df')); K.mas(*torno([(0, .56), (q * .80, .56), (q * .97, .50), (q, .42), (q * .94, .34), (0, .32)], 56), L_(c)); obj('bumper', K.cerrar('bumper', W.BR), padre=g); m, e = emisor('aro', lin('#fff0c4'), 1.2); V, F = torno([(q * .86, .28), (q * .92, .30), (q * .92, .34), (q * .86, .36)], 56); obj('aro', malla('aro', V, F, m), padre=g); letrero(n, .285 if len(n) < 6 else .235, 'chango', tb, .012, (0, 0, .575), (0, 0, 0), g, .003); W.bu.append((g, e))
    W.fli = []
    for s in (-1, 1): g = vacio('fl', (-.28 + s * .92, -3.42, .16), tab); K = Junta(); V, F = torno([(0, 0), (.17, 0), (.17, .24), (0, .24)], 28); K.mas(V, F, L_('#ff6f5e')); K.mas(*caja((.78, .20, .22), .06), L_('#ffc62e'), M((-s * .42, 0, .12))); obj('flip', K.cerrar('flip', W.BR), padre=g); W.fli.append((g, s))
    # la cabaña es el hueco ganador, arriba
    W.isla = vacio('isla', (-.35, 3.35, 0), tab); disco(W, 1.42, .06, '#7fae4a', (0, 0, 0), W.isla); pasto_disco(W, 1.36, (0, 0, .06), W.isla, 2600, .10, lambda x, y: ~((np.abs(x) < 1.02) & (y > -.68) & (y < 1.1)) & (np.abs(x) > .22 * (y < 0))); cabana(W, (0, .1, .05), .33, W.isla, .3); W.arb = bosque(W, [(-1.12, .35, .72, 0), (1.12, .4, .76, 1), (-1.05, -.45, .32, 6), (1.05, -.45, .32, 6)], W.isla); E, FE = esf(28, 20); W.bola = obj('bola', malla('bola', E * .30, FE, brillante('bol', .12, 1, None, color=lin('#ff3f6e'), metal=.25)), padre=tab); W.co = Confeti(W, 90, (-.35, 2.9, 2.3), CONF, 6.4, 5.5, .11, 9, .8); area(W, (-4, -4, 8), (0, 0, 1), 3, 260)
    # recorrido: (t, x, y, golpe) golpe = número de bumper, 'f0'/'f1' aletas, 'c' casa
    R = [(0, .15, 2.15, None), (.32, .62, 2.12, 0), (.78, -.78, 1.55, 1), (1.12, .42, .72, 0), (1.62, -.36, -.06, 2), (2.0, -1.02, .06, 1), (2.42, -.62, -.40, 2), (2.62, -1.75, -.30, None), (3.35, -.98, -3.05, 'f0'), (3.72, .10, -.02, 2) , (4.10, .55, .52, 0), (4.62, .42, -3.02, 'f1'), (5.25, -.35, 2.55, 'c'), (5.42, -.35, 3.2, None)]; R[9] = (3.78, 1.55, -.6, None); W.R = R
    def cuadro(n):
        t = n / FPS; i = max([j for j in range(len(R)) if R[j][0] <= t]); a, b = R[i], R[min(i + 1, len(R) - 1)]; u = ent(t, a[0], b[0]) if b is not a else 1; du = b[0] - a[0]; cur = .55 * du * du * 4 * u * (1 - u) * (1 if b[3] != 'c' else 0); x, y = a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u + cur; W.bola.location = (x, y, .32); W.bola.scale = (max(.0001, 1 - ent(t, 5.30, 5.42)),) * 3; W.bola.rotation_euler = (-y * 4, x * 4, 0)
        for k, (g, e) in enumerate(W.bu): q = max([0] + [math.exp(-7 * (t - p[0])) for p in R if p[3] == k and t >= p[0]] + [(t > 5.6) * .8 * abs(math.sin(math.pi * (t * 2 + k / 3))) ** 6]); g.scale = (1 + .13 * q, 1 + .13 * q, 1 - .10 * q); e.inputs[1].default_value = 1.2 + 14 * q
        for g, s in W.fli: q = max([0] + [max(0, 1 - abs(t - p[0] - .03) / .10) for p in R if p[3] == ('f0' if s < 0 else 'f1')]); g.rotation_euler[2] = s * rad(24) - s * rad(52) * q
        T = 5.28; k = max(0, t - T); lu = .25 + .75 * ent(t, T, T + .3); luces(W, lu, lambda i: (.35 if t < T else .5 + .5 * (int(t * 8 + i) % 2))); s = 1 + .16 * math.exp(-5 * k) * math.cos(16 * k) * (k > 0) + .16 * sm(ent(t, T, T + .5)); W.isla.scale = (s, s, s); W.co.pon(k); [setattr(o, 'rotation_euler', (.04 * math.sin(3 * t + i), .04 * math.sin(2.4 * t + i), i * 1.7)) for o, _, i in W.arb]
        ruta(W, t, [(0, (.35, -9.0, 9.2), (-.05, 1.0, 1.75), 46), (4.9, (-.1, -10.0, 9.9), (0, 1.0, 1.75), 46), (5.35, (-.1, -10.0, 9.9), (0, 1.0, 1.75), 46), (6.4, (-.15, -5.8, 6.0), (-.32, 2.75, 2.35), 46), (8.4, (-.25, -5.1, 5.2), (-.32, 2.75, 2.35), 46)], 6)
    return W, cuadro, NF
