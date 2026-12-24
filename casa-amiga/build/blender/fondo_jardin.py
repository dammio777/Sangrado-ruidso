# Fondo desenfocado (jardín de Santa Elena con luz de mañana y bombillitos) para el cuento pop-up. Se pinta una sola vez.
# Uso: python3.11 fondo_jardin.py <salida.png> <ancho> <alto> <muestras>
import sys, os, math, numpy as np, bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import maqueta as Q, lindo as LI
from maqueta import lin, mat, obj, malla, ruido, rad
from lindo import L_
bpy.ops.wm.read_factory_settings(use_empty=True); W = Q.Mundo(); sc = W.sc = bpy.context.scene; W.solo_mallas = True; Q.HAZE.clear(); r = np.random.default_rng(4)
Q.HORAS['j'] = (['#fff0cf', '#d5edf0', '#93d3ec', '#55b4e2', '#2f93d0'], '#ffe0ae', 5.4, 32, -48, '#cfe0ee', 1.0, '#cfeae6', 60, 260, 120, 0, 0, 0)
MH = LI.mat_hoja(); g = mat('suelo', attr='Col', rough=.95, bump=(.6, .2), bruma=True)
for i, (y, h, z0, c, c2) in enumerate([(16, 1.2, -3.2, '#6aa84a', '#b2d96a'), (34, 6, -3, '#4f9c5c', '#8cc672'), (62, 14, -3, '#4f9f8c', '#7cc3a6'), (110, 27, -3, '#6aa9c8', '#93c9dd')]):
    n, m = 160, 24; X, U = np.meshgrid(np.linspace(-1, 1, n) * (24 + i * 24), np.linspace(0, 1, m)); per = .62 + .3 * ruido(X * (.10 - .02 * i), 0 * X, 21 + i); Z = z0 + per * h * np.sin(U * math.pi / 2); V = np.stack([X, y - 15 * (1 - U) * (1 if i else 1.6), Z], -1).reshape(-1, 3); F = np.array([(j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k) for j in range(m - 1) for k in range(n - 1)]); q = np.clip(.5 + .5 * ruido(V[:, 0] * .2, V[:, 2] * .4, 30 + i), 0, 1)[:, None]; obj('s', malla('s', V, F, g, L_(c) * (1 - q) + L_(c2) * q))
P = LI.pinos_ms(MH); A = LI.arboles_ms(MH)
for k in range(150): y = r.uniform(17, 34); x = r.uniform(-1, 1) * (8 + y * .55); s = r.uniform(1.6, 3.0); q = r.random() < .6; obj('a', P[k % 3] if q else A[k % 3], (x, y, -2.6 + (y - 16) * .10), (0, 0, k), s)
for x, y, s, q in ((-8.6, 13, 3.6, 0), (8.8, 13.5, 3.8, 1), (-6.6, 17, 3.2, 3), (6.4, 18, 3.4, 4)): obj('a', P[q] if q < 3 else A[q - 3], (x, y, -3.0), (0, 0, x), s)
N = np.array([(x, y, -2.1 + .05 * y) for x, y in zip(r.uniform(-13, 13, 900), r.uniform(5, 16, 900))]); LI.florecitas(N, np.tile((0, 0, 1.), (900, 1)), None, .26, .25, r=r)
MA = LI.mat_nube(); nm = LI.nubes_ms(MA); [setattr(obj('n', nm[i % 5], l, (0, 0, 0), e), 'visible_shadow', False) for i, (l, e) in enumerate([((-22, 90, 24), 8), ((20, 96, 30), 8.5), ((3, 120, 41), 9), ((-30, 120, 48), 9), ((30, 120, 52), 8)])]
Q.cielo(W); LI.cielo(W); W.disco_o.location = W.luna_o.location = (0, 60, -90); H = Q.hora([(0, 'j'), (9, 'j')], 1); ram, so, sf, sal, sgi, ac, af, hc, h0, h1, *_ = H; W.cielo_f.default_value = 1; W.amb.inputs[0].default_value = (*ac, 1); W.sol.data.color = so; W.sol.data.energy = sf; W.sol.rotation_euler = (rad(90 - sal), 0, rad(sgi)); [setattr(e, 'color', (*c, 1)) for e, c in zip(W.rampa.elements, ram)]; [(e.inputs[0].__setattr__('default_value', (*hc, 1)), mr.inputs[1].__setattr__('default_value', h0), mr.inputs[2].__setattr__('default_value', h1), mr.inputs[3].__setattr__('default_value', 0), mr.inputs[4].__setattr__('default_value', .6)) for e, mr in Q.HAZE]; [setattr(e, 'position', q) for e, q in zip(W.rampa.elements, (0, .16, .34, .62, 1))]
w, h, m = map(int, sys.argv[2:5]); Q.ajustes(W, w, h, m, .03); Q.camara(W, (0, -14, 4.2), (0, 12, 4.6), 34 * h / w, 16, 26); sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
