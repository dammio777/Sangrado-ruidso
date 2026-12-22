# «Santa Elena en miniatura» · animación completa (44 pulsos de «Be Like a Woman», 11 compases, 24 cuadros por segundo, queda en bucle).
# Uso: python3.11 maqueta_video.py <carpeta> <ancho> <alto> <muestras> <cuadros: ini:fin:paso[,ini:fin:paso…]>
# A 0-8 amanecer: nubes de algodón que se abren · B 8-16 camino de flores que brotan · C 16-22 vitrina · D 22-28 Gordo y la mariposa · E 28-44 atardecer, bombillos, noche y vuelta al amanecer
import sys, os, math, time, numpy as np, bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import maqueta as Q
from maqueta import sm, rebote, lin, camino, TAU
PULSO, FPS, N = .37121, 24, 392
CORTES = (0, 8, 16, 22, 28, 44)
mz = lambda a, b, u: tuple(np.array(a, float) * (1 - u) + np.array(b, float) * u)
ent = lambda b, a, c: min(1.0, max(0.0, (b - a) / (c - a)))
POS, MIRA = (0, -25.0, 5.0), (0, 0, 5.15)                                                  # cuadro «afiche»: principio y final del bucle

def cuadro(W, n):
    b = (n / FPS) / PULSO; b = b % 44; t = n / FPS; toma = max(i for i in range(5) if b >= CORTES[i])
    dia = [(0, 'alba'), (3, 'alba'), (9, 'manana'), (14, 'dia'), (16, 'dia'), (16.01, 'tarde'), (28, 'tarde'), (30, 'ocaso'), (33.5, 'noche'), (41.6, 'noche'), (43.7, 'alba')]
    lamp = [None, None, .15 + .75 * rebote(ent(b, 18, 18.7)), .30, None][toma]; Q.vida(W, t); H = Q.hora(dia, b); Q.poner_hora(W, H, lamp)
    # bombillos uno por uno (28.6 a 33) y se apagan al amanecer
    Q.bombillos(W, lambda i: (rebote(ent(b, 28.6 + i * .21, 29.1 + i * .21)) * (1 - sm(ent(b, 41.8, 43.2)))) if toma == 4 else (.35 if toma == 3 else 0))
    # sol y luna
    sol = {0: (12.6, 62, 8.2 + .55 * b), 3: (-30, 62, 5)}.get(toma, (0, 62, -40))
    if toma == 4: sol = (-9.5, 62, 10.5 - 3.6 * (b - 28)) if b < 36 else (12.6, 62, 8.2 - 11 * (1 - sm(ent(b, 42.0, 44))))
    W.disco_o.location = sol; W.disco.inputs[0].default_value = (*lin('#ffe9a8' if (toma == 0 or b > 40) else '#ff8a4a'), 1); W.disco.inputs[1].default_value = 1.5
    W.luna_o.location = (12.6, 62, -6 + 17.4 * sm(ent(b, 33.0, 37.5)) - 22 * sm(ent(b, 41.8, 43.4))) if toma == 4 else (0, 62, -40)
    # letras: brincan en ola con el pulso; de noche salen de detrás de la casa
    for o, x, y, z, i in W.letras:
        if toma == 4:
            u = rebote(ent(b, 34.0 + i * .28, 35.3 + i * .28)); z0 = z - 22 * (1 - u); h = ent(b, 38 + i * .5, 38.9 + i * .5); g = 0
        else: h = ent(b, .5 + i * .5, 1.4 + i * .5); z0 = z
        s = math.sin(math.pi * h) if 0 < h < 1 else 0; ap = .10 * math.sin(math.pi * 2 * h) * (0 < h < 1); o.location = (x, y, z0 + .85 * s); o.rotation_euler = (math.pi / 2 - .16 * s, 0, .05 * math.sin(h * TAU) * (0 < h < 1)); o.scale = (1 - ap * .5, 1 + ap, 1)
        o.hide_render = toma in (1, 2, 3)
    # neblina de fondo y nubes de frente que se abren
    nb = {'0': 1 - .35 * sm(ent(b, 3, 8)), '1': .55 - .35 * sm(ent(b, 8, 13)), '2': .3, '3': .45}.get(str(toma), .45 * (1 - sm(ent(b, 29, 33))) + sm(ent(b, 41.8, 43.8)))
    for o, x, y, z, s, v, p in W.nubes: e = max(1e-3, s * nb); o.scale = (e, e * .8, e * .62)
    ab = sm(ent(b, 1.0, 6.2)) if toma == 0 else (1 - sm(ent(b, 41.4, 43.9)) if toma == 4 else 1)
    for k, (o, x, y, z, e, p) in enumerate(W.frente):
        lado = 1 if x + .001 * k > 0.05 else -1; q = min(1.0, max(0.0, ab * 1.25 - .02 * (k % 7))); o.location = (x + lado * 9.5 * q ** 1.3 + .10 * math.sin(.9 * t + p), y, z + .06 * math.sin(1.2 * t + p) + .5 * q); o.scale = (e, e * .85, e * .85); o.hide_render = ab > .995
    # flores: brotan cuando pasa la cámara
    cy = -17.2 + 5.4 * (.35 * ent(b, 8, 16) + .65 * sm(ent(b, 7.6, 16.4)))
    for o, tl, s, x, y, z, h, p in W.flores:
        k = 1.0
        if toma == 1: ini = 7.9 + max(0, (y + 11.8)) * .58 + .9 * abs(math.sin(p * 7)); k = max(.001, rebote(ent(b, ini, ini + 1.7)))
        o.scale = (s * (.25 + .75 * k) if k > .05 else .001,) * 3; tl.scale = (k, k, k); o.location = (x + .012 * math.sin(1.9 * t + p), y, z + h * k); o.rotation_euler[1] = o.get('r1', None) if o.get('r1') is not None else o.rotation_euler[1]
        if o.get('r1') is None: o['r1'] = o.rotation_euler[1]
        o.rotation_euler[1] = o['r1'] + .045 * math.sin(1.9 * t + p)
    # vitrina: las piezas aparecen a medio pulso
    for k, (o, x, zz) in enumerate(W.cositas):
        u = 1.0
        if toma == 2 and x > .5: ini = 16.05 + (x - .7) * 1.55 + (.35 if zz < 2.2 else 0); u = max(.001, rebote(ent(b, ini, ini + .8)))
        o.scale = (u,) * 3; o.rotation_euler[2] = 1.6 * (1 - u)
    # mariposas y Gordo
    d = [((-1.3, -9.4, 1.0), .35, 0), ((1.5, -8.2, 1.1), .35, 2), ((-2.0, -5.2, 1.4), .4, 4), ((2.6, -6.2, 1.5), .4, 1)]
    if toma == 1: d = [((-.55, cy + 5.2, 1.75), .3, 0), ((.75, cy + 6.4, 1.55), .35, 2), d[2], d[3]]
    W.mari[0][0].scale = (1, 1, 1); Q.mariposas(W, t, d); W.gordo.rotation_euler[2] = Q.rad(-6)
    if toma == 3:
        lad = .20 * sm(ent(b, 25.0, 25.6)) - .34 * sm(ent(b, 26.4, 27.0)); W.cabeza.rotation_euler = (.05 - .06 * sm(ent(b, 24, 25)) + .015 * math.sin(3 * t), lad, .10 - .22 * sm(ent(b, 22.5, 24.2)) + .02 * math.sin(2 * t)); W.sc.view_layers[0].update()
        nz = W.cabeza.matrix_world @ Vector((0, -.392, -.012)); u = sm(ent(b, 22.0, 24.6)); g, al, _ = W.mari[0]; ini = Vector((3.4, -2.6, 2.25)); g.location = ini.lerp(nz, u) + Vector((.22 * math.sin(5 * u * 2) * (1 - u), 0, .34 * math.sin(math.pi * u))); g.scale = (1 - .42 * u,) * 3; g.rotation_euler = (.55 * (1 - u) + 1.05 * u, 0, 2.6 * (1 - u) + .15); a = .25 + (1.0 * abs(math.sin(10 * t)) if u < .98 else .55 + .5 * math.sin(4.2 * t)); al[0].rotation_euler = (0, a, 0); al[1].rotation_euler = (0, -a, 0)
    cierra = 1.0
    for q in ((22.9, 27.2) if toma == 3 else (3.1, 30.5, 38.2)): x = abs(b - q) / .28; cierra = min(cierra, max(.08, min(1, x)))
    for o in W.ojos: o.scale = (1, 1, cierra)
    Q.luciernagas(W, t, sm(ent(b, 34, 36.5)) * (1 - sm(ent(b, 41.4, 42.8))) if toma == 4 else 0)
    # cámara
    if toma == 0: u = sm(ent(b, 0, 9.5)); Q.camara(W, mz(POS, (0, -22.6, 4.45), u), mz(MIRA, (0, 0, 4.75), u), 50, 2.8, 23.5 - 2.4 * u)
    elif toma == 1: u = sm(ent(b, 7.6, 16.4)); v = sm(ent(b, 10.5, 16)); Q.camara(W, (.75 - .65 * u, cy, 1.50 + .35 * v), (.12 - .1 * u, cy + 9.5, 1.30 + .75 * v), 46, 2.0, 6.2 + 3.6 * v)
    elif toma == 2: u = ent(b, 16, 22); Q.camara(W, (1.02 + .72 * u, -2.75 + .12 * u, 2.50), (1.20 + .72 * u, 0, 2.36), 48, 1.5, 2.62)
    elif toma == 3: u = sm(ent(b, 21.5, 28.5)); Q.camara(W, mz((2.75, -5.35, 1.75), (2.45, -4.55, 1.55), u), mz((1.82, -1.3, 1.74), (1.90, -1.45, 1.60), u), 50, 1.6, None)
    else: u = sm(ent(b, 32.0, 37.6)); v = sm(ent(b, 28, 33)); Q.camara(W, mz(mz((1.3, -11.6, 2.0), (.7, -12.0, 2.1), v), POS, u), mz((.05, 0, 2.55), MIRA, u), 50, 2.4 + .4 * u, 11.0 + 12.5 * u)

if __name__ == '__main__':
    out, w, h, m, q = sys.argv[1], *map(int, sys.argv[2:5]), sys.argv[5]; os.makedirs(out, exist_ok=True); W = Q.construir(); Q.ajustes(W, w, h, m, .05); t0 = time.time(); k = 0
    for tr in q.split(','):
        a = [int(x) for x in tr.split(':')]; a = a if len(a) == 3 else [a[0], a[0] + 1, 1]
        for n in range(*a):
            f = f'{out}/c_{n:04d}.png'
            if os.path.exists(f): continue
            cuadro(W, n); W.sc.render.filepath = f + '.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(f + '.tmp.png', f); k += 1; print('cuadro', n, '%.1f s' % ((time.time() - t0) / k), flush=True)
