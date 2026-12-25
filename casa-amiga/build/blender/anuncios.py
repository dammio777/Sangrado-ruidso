# 15 anuncios 3D de Casa Amiga (8 s a 24 cuadros por segundo). Cada escena es una función que arma su mundo y devuelve (W, cuadro(n), total de cuadros).
# Uso: python3.11 anuncios.py <escena> <carpeta> <ancho> <alto> <muestras> <cuadros: ini:fin:paso | n,n,n>
from comercial import *
AN = {}
def anuncio(f): AN[f.__name__] = f; return f
CONF = ('#ffc62e', '#f29021', '#ff7f6b', '#fff3df', '#7cc7b0', '#f59ac0')
def disco(W, R, h, c, loc=(0, 0, 0), padre=None, m=None, b=.05, seg=96): V, F = torno([(0, h), (R - b, h), (R - b * .3, h - b * .3), (R, h - b), (R, b * .5), (R - b * .3, 0), (0, 0)], seg); return obj('disco', malla('disco', V, F, m or W.BR, np.tile(L_(c), (len(V), 1))), loc, padre=padre)
def bolitas(W, P, r, c, f=3, padre=None): m, e = emisor('foco', lin(c), f); V, F = esf(12, 8); J = Junta(); [J.mas(V * r, F, (1, 1, 1), M(p)) for p in P]; o = obj('focos', J.cerrar('focos', m), padre=padre); return e, o

@anuncio
def peinados():                                                                              # la matera cambia de «peinado» a ritmo
    W = estudio('#bfa8ee', '#ece2ff'); NF = 200; PE = [('cactus', 1.05), ('bonsai', 1.12), ('rosario', 1.0), ('sable', 1.15), ('flores', 1.75)]
    base = vacio('base', (0, 0, 0)); disco(W, 1.02, .22, '#fff3df', padre=base); disco(W, .86, .10, '#f29021', (0, 0, .22), base); g = matera(W, 'bulldog', (0, 0, .32), 0, 1.45, None, padre=base); hx, hy, hz, hr = g['h']; W.pl = [planta(W, n, g, (hx, hy, hz), e) for n, e in PE]
    # espejo de camerino con bombillos
    esp = vacio('esp', (0, 2.3, 2.15)); V, F = torno([(1.60, -.10), (1.60, .08), (1.66, .16), (1.94, .16), (2.02, .06), (1.96, -.10), (1.60, -.10)], 96); T = M((0, 0, 0), (rad(90), 0, 0)); J = Junta(); J.mas(V, F, L_('#f29021'), T); obj('marco', J.cerrar('marco', W.BR), padre=esp); V, F = torno([(0, 0), (1.60, 0)], 96); m = brillante('espejo', .75, 0, None, color=lin('#e6dcf8'), metal=0, bump=(8, 0)); obj('luna', malla('luna', V, F, m), (0, -.02, 0), (rad(90), 0, 0), padre=esp)
    W.fo = [bolitas(W, [(1.80 * math.sin(a), -.20, 1.80 * math.cos(a))], .085, '#fff0c4', 4, esp)[0] for a in np.linspace(0, TAU, 18, endpoint=False)]
    J = Junta()                                                                              # peine y tijeras de juguete a los lados
    V, F = caja((1.3, .10, .26), .04); J.mas(V, F, L_('#4fb0a5'), M((0, 0, .30))); [J.mas(*caja((.035, .08, .34), .012), L_('#4fb0a5'), M((-.60 + i * .075, 0, .06))) for i in range(17)]; W.peine = obj('peine', J.cerrar('peine', W.BR), (-1.55, -.75, .36), (rad(-72), 0, rad(35)))
    J = Junta()
    for s in (-1, 1): V, F = caja((.10, .035, 1.0), .02); J.mas(V, F, L_('#f4efe8'), M((s * .10, s * .02, .42), (0, s * .22, 0))); q = np.linspace(0, TAU, 30); G6.tubo(J, np.stack([-s * .16 + .15 * np.cos(q), 0 * q, -.20 + .19 * np.sin(q)], -1), .05, .05, L_('#ffc62e'), trenza=.0001)
    W.tij = obj('tijera', J.cerrar('tijera', W.BR), (1.42, -.95, .06), (rad(-86), 0, rad(-30))); W.con = [Confeti(W, 14, (0, 0, 1.75), ('#8fc75a', '#ff8fb3', '#ffd23f'), 3.2, 6, .085, 20 + i) for i in range(5)]
    area(W, (-3.5, -4, 4.5), (0, 0, 1.2), 2.5, 150); T0 = [0, 1.485, 2.970, 4.455, 5.940]; W.T0 = T0
    def cuadro(n):
        t = n / FPS; k = max(i for i in range(5) if T0[i] <= t + 1e-6); u = t - T0[k]
        for i, (o, (nm, e)) in enumerate(zip(W.pl, PE)):
            s = 0 if i != k else (golpe(t, T0[k], .42) if k else 1); sal = ent(t, T0[k + 1] - .10, T0[k + 1]) if k < 4 and i == k else 0; q = max(.0001, s * (1 - sal)) * e; o.scale = (q, q, q * (1 + .22 * math.sin(math.pi * min(1, u / .5)) * (u < .5) * (k > 0))); o.rotation_euler = (.05 * math.sin(9 * u) * math.exp(-3 * u), .06 * math.sin(8 * u) * math.exp(-3 * u), 0)
        x = .16 * math.exp(-7 * u) * math.cos(20 * u) * (k > 0); aplasta(g, 1.45, x); base.rotation_euler = (0, 0, rad(16) * math.sin(1.35 * t) + (TAU * sm(ent(t, T0[k] - .0, T0[k] + .55)) if k else 0))
        for i, e in enumerate(W.fo): e.inputs[1].default_value = 2.2 + 5.5 * max(0, math.cos((i - t * 9) * TAU / 6)) ** 2
        for i, c in enumerate(W.con): c.pon(t - T0[i] if i else -1, .02)
        W.tij.rotation_euler[2] = rad(-30) + .03 * math.sin(3 * t); ruta(W, t, [(0, (.35, -9.6, 2.6), (0, 0, 2.12), 50), (5.6, (-.35, -9.9, 2.7), (0, 0, 2.16), 50), (8.4, (0, -10.5, 2.8), (0, 0, 2.10), 50)], 5)
    return W, cuadro, NF

@anuncio
def carrusel():                                                                              # carrusel de feria con las materas de animalitos
    W = estudio('#8fd0c8', '#e9f6e6', fa=.55); NF = 192; g = vacio('giro', (0, 0, 0)); disco(W, 2.75, .18, '#c4622a'); disco(W, 2.55, .16, '#fff3df', (0, 0, .18), g); disco(W, 2.30, .06, '#f29021', (0, 0, .34), g); Z0 = .40
    J = Junta(); V, F = torno([(.42, 0), (.40, .1), (.36, 3.1), (.44, 3.2)], 32); a = np.arctan2(V[:, 1], V[:, 0]); J.mas(V, F, np.where((np.sin(a * 4 + V[:, 2] * 5) > 0)[:, None], L_('#fff3df'), L_('#ff7f6b'))); V, F = torno([(.415, 0), (.415, .01)], 8)
    obj('eje', J.cerrar('eje', W.BR), (0, 0, Z0), padre=g)
    # techo: carpa de gajos naranja y crema con faldón ondulado
    s = 192; pr = [(.02, 4.95), (.30, 4.72), (1.0, 4.36), (1.8, 4.06), (2.72, 3.82), (2.78, 3.74), (2.76, 3.50)]; V, F = torno(pr, s); a = np.arctan2(V[:, 1], V[:, 0]); k = np.floor((a + math.pi) / TAU * 16 - 1e-6).astype(int) % 2; V[-s:, 2] -= .11 * np.abs(np.sin(a[-s:] * 8)); C = np.where(k[:, None] == 0, L_('#f29021'), L_('#fff3df')); obj('carpa', malla('carpa', V, F, W.BR, C), padre=g)
    V, F = torno([(0, 3.80), (2.70, 3.80)], 64); obj('cielor', malla('cielor', V, F, W.C, np.tile(L_('#ffe9c9'), (len(V), 1))), padre=g); E, FE = esf(20, 14); obj('punta', malla('punta', E * .17, FE, W.BR, np.tile(L_('#ffc62e'), (len(E), 1))), (0, 0, 5.05), padre=g)
    W.fo = [bolitas(W, [(2.80 * math.cos(q), 2.80 * math.sin(q), 3.86) for q in np.linspace(0, TAU, 32, endpoint=False)[j::2]], .058, '#fff0c4', 4, g)[0] for j in range(2)]
    W.an = []; A = [('gato', 'roseta3', 1.0, -38), ('elefante', 'cactus', 1.05, 145), ('perrito', 'sable', 1.12, 30), ('ballena', 'roseta', 1.05, 145), ('erizo', 'sable', 1.1, 145), ('dragon', 'roseta2', .95, 145)]; po = brillante('oro', .22, .3, None, color=lin('#f3b43c'), metal=.85)
    for i, (n, p, e, q) in enumerate(A):
        an = (2 - i) / 6 * TAU - math.pi / 2 - .12; R = 1.72; b = vacio('b', (R * math.cos(an), R * math.sin(an), Z0), g, (0, 0, an + rad(90))); V, F = torno([(.032, 0), (.032, 3.42)], 12); obj('tubo', malla('tubo', V, F, po), (0, .40 if n in ('perrito',) else .36, 0), padre=b); m = matera(W, n, (0, 0, .5), rad(q), e, p, padre=b); disco(W, .46, .07, '#ffc62e', (0, 0, -.07), m, seg=40); W.an.append((m, i))
    area(W, (-4, -6, 5), (0, 0, 2), 3, 200)
    def cuadro(n):
        t = n / FPS; g.rotation_euler[2] = .62 * t + .10 * math.sin(.8 * t)
        for m, i in W.an: m.location[2] = .62 + .26 * math.sin(2.6 * t + i * TAU / 3)
        for j, e in enumerate(W.fo): e.inputs[1].default_value = 1.5 + 6 * (.5 + .5 * math.sin(9 * t + j * math.pi)) ** 2
        ruta(W, t, [(0, (.3, -7.8, 1.8), (0, -.8, 2.15), 50), (2.6, (.2, -8.6, 1.9), (0, -.6, 2.1), 50), (5.4, (0, -14.0, 3.0), (0, 0, 2.80), 50), (8.2, (0, -14.4, 3.1), (0, 0, 2.80), 50)], 5)
    return W, cuadro, NF

@anuncio
def ajedrez():                                                                               # la matera torre le hace jaque mate a la rutina
    W = estudio('#86c5fa', '#e6f6ff', sol=(54, -58), amb='#f6f1ea'); NF = 192; J = Junta(); s = 1.0
    for i in range(8):
        for j in range(8): V, F = caja((.985, .985, .20), .03); J.mas(V, F, L_('#fff3df') if (i + j) % 2 else L_('#5fa58a'), M(((i - 3.5) * s, (j - 3.5) * s, -.10)))
    V, F = caja((8.9, 8.9, .30), .08); J.mas(V, F, L_('#a35a2c'), M((0, 0, -.20))); obj('tablero', J.cerrar('tablero', W.C)); W.piso.location[2] = -.36
    J = Junta(); V, F = torno([(0, 0), (.40, 0), (.42, .05), (.38, .14), (.27, .22), (.19, .42), (.155, .85), (.17, 1.10), (.27, 1.16), (.27, 1.22), (.17, 1.26), (.22, 1.42), (.27, 1.62), (.20, 1.70), (.06, 1.76), (0, 1.77)], 56); J.mas(V, F, L_('#4a3128')); [J.mas(*caja(d, .015), L_('#4a3128'), M((0, 0, z))) for d, z in (((.075, .075, .34), 1.92), ((.24, .075, .075), 1.96))]; W.rey = vacio('rey', (.5, .5, 0)); r0 = obj('rey', J.cerrar('rey', W.BR), padre=W.rey)
    pl = vacio('placa', (-.06, -.30, .66), W.rey, (0, 0, rad(-24))); V, F = caja((.86, .05, .25), .03); obj('placa', malla('placa', V, F, W.BR, np.tile(L_('#fff3df'), (len(V), 1))), padre=pl); letrero('LA RUTINA', .150, 'chango', mat('tcaf', lin('#a3341a'), rough=.5), .006, (0, -.030, 0), padre=pl, bisel=.001)
    PG = [obj('hilo', malla('hilo', *torno([(.007, 0), (.007, 1)], 6), W.C, np.tile(L_('#fff3df'), (12, 1))), (x, 0, .11), (0, rad(-x * 60), 0), (1, 1, .34), padre=pl) for x in (-.30, .30)]; W.hijos = [(o, o.location.copy()) for o in W.rey.children]
    W.tor = matera(W, 'torre', (.5, 3.5, 0), 0, 1.02, 'roseta'); W.t2 = matera(W, 'torre', (-3.5, 3.5, 0), 0, .98, 'cactus', '#3a3634'); W.pe = []
    def peon(x, y, c): V, F = torno([(0, 0), (.29, 0), (.30, .05), (.25, .13), (.13, .24), (.10, .46), (.19, .52), (.10, .56), (.17, .66), (.19, .76), (.15, .88), (0, .94)], 40); return obj('peon', _una((id(W), 'peon' + c), lambda: malla('peon', V, F, W.BR, np.tile(L_(c), (len(V), 1)))), (x, y, 0))
    from comercial import _una
    for x, y in ((-1.5, 1.5), (2.5, 2.5), (-2.5, -.5)): W.pe.append(peon(x, y, '#4a3128'))
    for x, y in ((-.5, 2.5), (2.5, -2.5), (-1.5, -2.5), (3.5, .5)): W.pe.append(peon(x, y, '#fff3df'))
    W.am = [(matera(W, 'gato', (-.62, -.75, 0), rad(-50), .92, 'roseta3'), .92, 3.5), (matera(W, 'perrito', (1.72, -.70, 0), rad(-14), .92, 'sable'), .92, 3.9)]; W.co = Confeti(W, 70, (.5, .3, .9), CONF, 6.4, 6.5, .12, 3); area(W, (4, -5, 5), (0, 0, 1), 3, 130, '#e6efff')
    def cuadro(n):
        t = n / FPS; y = 3.5
        for a, b, d in ((.55, 1.0, 1), (1.35, 1.80, 1)): y -= d * sm(ent(t, a, b))
        y -= .85 * sm(ent(t, 2.25, 2.5)) ** 2; z = salto(t, .55, 1.0, .42) + salto(t, 1.35, 1.80, .42) + salto(t, 2.05, 2.5, .10); at = max(0, 1 - abs(t - 1.03) / .12) + max(0, 1 - abs(t - 1.83) / .12); y -= .15 * sm(ent(t, 2.5, 2.9)) + .55 * sm(ent(t, 3.7, 4.2)); W.tor.location = (.5, y, z); W.tor.rotation_euler = (-.22 * sm(ent(t, 2.2, 2.45)) * (1 - sm(ent(t, 2.5, 2.9))), 0, 0); aplasta(W.tor, 1.02, .14 * at)
        u = ent(t, 2.46, 3.05); c = u * u; an = rad(88) * c; k = max(0, t - 3.05); an -= rad(9) * math.exp(-5 * k) * abs(math.sin(13 * k)) * (k > 0); ru = sm(ent(t, 3.25, 4.1)); W.rey.location = (.5 + 4.2 * ru, .5 - .36 - .25 * sm(ent(t, 2.46, 3.2)) + .5 * ru, .04 * c + .16 * ru); W.rey.rotation_euler = (an, 0, .18 * c + .5 * ru); [setattr(o, 'location', l + Vector((0, .36, 0))) for o, l in W.hijos]
        W.co.pon(t - 2.55, .02); j = max(0, t - 3.6); W.tor.location[2] += .22 * abs(math.sin(5.2 * j)) * (j > 0) * (t < 6.0) * math.exp(-.35 * j)
        for g, e, a in W.am: h, k = cae(t, a, a + .42, 5.5); g.location[2] = h; g.scale = (.0001,) * 3 if t < a else g.scale; t >= a and aplasta(g, e, k); baila(g, 0, e, t, 4.9, a)
        for i, p in enumerate(W.pe): p.location[2] = .16 * max(0, math.sin(7 * max(0, t - 3.0) - i * .7)) * (3.0 < t < 6.2)
        ruta(W, t, [(0, (-2.4, -5.4, 1.75), (.35, .9, 1.05), 46), (2.0, (-1.9, -5.3, 1.7), (.45, .5, 1.05), 46), (2.7, (-1.5, -5.6, 2.0), (.5, .2, .95), 46), (4.6, (.4, -8.4, 3.3), (.52, .3, .95), 50), (8.2, (.9, -8.0, 3.0), (.52, .3, .95), 50)], 3.5)
    return W, cuadro, NF

@anuncio
def banda():                                                                                 # banda transportadora: a cada matera le cae su planta
    W = estudio('#ffcf6b', '#fff0c8'); NF = 192; P = 1.485; D = 1.75; J = Junta(); V, F = caja((14, 1.55, .26), .12); J.mas(V, F, L_('#e2602f'), M((0, 0, .75))); [J.mas(*caja((.26, .26, .70), .04), L_('#c74f24'), M((x, y, .32))) for x in (-4.2, -1.4, 1.4, 4.2) for y in (-.5, .5)]; [J.mas(*torno([(0, 0), (.12, 0), (.12, .05), (0, .05)], 24), L_('#ffc62e'), M((x, -.80, .75), (rad(90), 0, 0))) for x in np.arange(-6.3, 6.4, .7)]; obj('mesa', J.cerrar('mesa', W.BR))
    J = Junta(); [J.mas(*caja((.40, 1.30, .05), .02), L_('#4fb0a5') * (1 if i % 2 else .86), M((-8 + i * .4375, 0, .90))) for i in range(38)]; W.ban = obj('ban', J.cerrar('ban', W.C))
    m = vacio('maq', (0, 0, 0)); J = Junta(); V, F = caja((2.0, 1.7, 1.35), .22); J.mas(V, F, L_('#4fb0a5'), M((0, .10, 3.75))); V, F = torno([(.52, 0), (.56, .04), (.52, .10), (.46, .10), (.44, .75), (.46, .75)], 48); J.mas(V, F, L_('#fff3df'), M((0, 0, 2.52))); V, F = torno([(.78, 0), (.82, .05), (.48, .62), (.44, .62)], 48); J.mas(V, F, L_('#ff7f6b'), M((0, .1, 5.05), (rad(180), 0, 0))); [J.mas(*caja((.22, .22, 4.4), .05), L_('#fff3df'), M((x, 1.05, 2.2))) for x in (-.8, .8)]; obj('maq', J.cerrar('maq', W.BR), padre=m); W.maq = m
    Q.logo(W, .46, (0, -.78, 3.78), m); W.fo = [bolitas(W, [((x), -.80, 4.28)], .07, c, 3, m)[0] for x, c in ((-.6, '#ff8f6b'), (0, '#ffe08a'), (.6, '#9be07a'))]
    AN_ = [('perrito', 'sable', 0), ('gato', 'roseta3', -40), ('oso', 'cactus', 0), ('elefante', 'roseta2', 40), ('bulldog', 'flores', 0), ('erizo', 'roseta', 40), ('torre', 'bonsai', 0), ('dragon', 'roseta3', 40), ('perrito', 'cactus', 0)]; W.ma = [(matera(W, n, (0, 0, .93), rad(q), {'gato': .95, 'dragon': .9}.get(n, 1.0), p), n) for n, p, q in AN_]; W.con = [Confeti(W, 9, (0, 0, 1.85), ('#8fc75a', '#ffd23f', '#ff8fb3'), 2.6, 6, .075, 30 + i) for i in range(6)]; area(W, (-4, -5, 6), (0, 0, 1.6), 3, 200)
    def cuadro(n):
        t = n / FPS; paso = t / P; e = math.floor(paso); f = paso - e; av = e + sm(ent(f, .50, 1.0)); W.ban.location[0] = (av * D) % .875
        for i, (g, nm) in enumerate(W.ma):
            x = (av - i + 1) * D; g.location[0] = x; g.hide_render = False; pl = W.plantas[g.name]; hx, hy, hz, hr = g['h']; ti = (i - 1) * P + .171; u = ent(t, ti, ti + .20); vis = t >= ti; z = (1.75) * (1 - u * u); b = max(0, t - ti - .20); pl.location = (hx, hy, hz + z / g.scale[2]); pl.scale = [q * (1 if vis else .0001) for q in [W_e[g.name] * (1 + .30 * math.exp(-9 * b) * math.sin(22 * b) * (b > 0))] * 2 + [W_e[g.name] * (1 - .35 * math.exp(-9 * b) * math.sin(22 * b) * (b > 0) + .25 * (0 < u < 1))]]
            aplasta(g, W_g[g.name], .16 * math.exp(-10 * b) * math.cos(20 * b) * (b > 0) * (b < .6)); g.rotation_euler[0] = 0; g.location[2] = .93
        W.maq.location[2] = -.10 * math.exp(-12 * max(0, f * P - .15)) * (f * P > .11); [setattr(q.inputs[1], 'default_value', 1.2 + 6 * (int(t * 6) % 3 == i)) for i, q in enumerate(W.fo)]
        for i, c in enumerate(W.con): c.pon(t - (i * P + .371), .95)
        ruta(W, t, [(0, (.9, -10.1, 3.4), (.1, 0, 2.68), 50), (4, (-.5, -10.3, 3.3), (0, 0, 2.70), 50), (8, (.4, -10.6, 3.4), (0, 0, 2.72), 50)], 5)
    W_e = {g.name: W.plantas[g.name].scale[0] for g, _ in W.ma}; W_g = {g.name: g.scale[0] for g, _ in W.ma}; return W, cuadro, NF

@anuncio
def domino():                                                                                # fila de dominó que termina prendiendo la casa
    W = estudio('#ffbf9c', '#ffe9da', fa=.45, sol=(54, -50)); NF = 204; u = np.linspace(0, 1, 4000); cx = 2.05 * np.sin(u * TAU * 1.5 + .4) * (1 - .35 * u); cy = -7.6 + 10.6 * u; d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(cx), np.diff(cy)))]); L = d[-1]; nd = int(L / .335); s = np.linspace(0, L, nd); X, Y = np.interp(s, d, cx), np.interp(s, d, cy); A = np.arctan2(np.gradient(Y), np.gradient(X)); W.do = []; V, F = caja((.12, .50, .98), .03); PAL = ['#f29021', '#ffc62e', '#ff7f6b', '#7cc7b0', '#fff3df', '#f59ac0', '#9fc36a']; E, FE = esf(10, 6)
    ms = {}
    for i in range(nd):
        k = (i % 7, i % 5)
        if k not in ms:
            J = Junta(); J.mas(V + [0, 0, .49], F, L_(PAL[i % 7])); pt = [(0, 0)] if k[1] == 0 else [(-.12, .13), (.12, -.13)] if k[1] == 1 else [(-.12, .13), (0, 0), (.12, -.13)] if k[1] == 2 else [(a, b) for a in (-.12, .12) for b in (-.13, .13)] + ([(0, 0)] if k[1] == 4 else [])
            for z0 in (.27, .72): [J.mas(E * [.014, .045, .045], FE, L_('#7a2e17'), M((sx * .060, a, z0 + b))) for a, b in pt for sx in (-1, 1)]
            ms[k] = J.cerrar('ficha', W.BR)
        W.do.append(obj('ficha', ms[k], (X[i], Y[i], 0), (0, 0, A[i])))
    dt = .066; t0 = .05; tf = t0 + dt * nd; W.isla = vacio('isla', (0, 6.7, 0)); disco(W, 2.85, .34, '#a35a2c', padre=W.isla); disco(W, 2.75, .06, '#7fae4a', (0, 0, .33), W.isla); pasto_disco(W, 2.68, (0, 0, .39), W.isla, 6500, .15, lambda x, y: ~((np.abs(x) < 1.62) & (y > -1.05) & (y < 1.7)))
    cabana(W, (0, 0, .36), .52, W.isla, 0); W.arb = bosque(W, [(-2.05, .5, .95, 0), (2.1, .6, 1.0, 1), (-1.75, 1.6, 1.15, 2), (1.8, 1.7, 1.2, 0), (-2.2, -.7, .5, 6), (2.2, -.6, .5, 6)], W.isla); [setattr(o, 'location', (o.location.x, o.location.y, .36)) for o, *_ in W.arb]
    bo = vacio('bo', (X[-1] + .80 * math.cos(A[-1]), Y[-1] + .80 * math.sin(A[-1]), 0)); disco(W, .42, .12, '#fff3df', padre=bo, seg=48); W.bot = disco(W, .31, .20, '#e2402f', (0, 0, .10), bo, seg=48); W.co = Confeti(W, 90, (0, 5.4, 1.2), CONF, 6.0, 5.5, .12, 6, .8); area(W, (4, -6, 6), (0, 0, 1), 3, 120, '#e6efff'); W.am = [(matera(W, n, (x, y, .38), rad(q), e, pl, padre=W.isla), e, tf + a) for n, x, y, q, e, pl, a in (('gato', -1.15, -1.75, -45, .74, 'roseta3', .75), ('dragon', .05, -2.05, 28, .62, 'roseta2', 1.05), ('perrito', 1.30, -1.75, -14, .74, 'sable', 1.35))]; W.tf = tf; print('fichas', nd, 'cae la última en', round(tf, 2))
    def cuadro(n):
        t = n / FPS; lim = rad(68)
        for i, o in enumerate(W.do):
            u = max(0, t - t0 - i * dt); a = min(lim, 2.2 * u * u * 6 + 1.2 * u); a = lim if i < nd - 1 and a >= lim else min(a, rad(88)) if i == nd - 1 else a; T = Matrix.Translation(Vector((X[i], Y[i], 0))) @ Matrix.Rotation(A[i], 4, 'Z') @ Matrix.Translation(Vector((.06, 0, 0))) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Translation(Vector((-.06, 0, 0))); o.matrix_world = T
        k = sm(ent(t, tf + .10, tf + .22)); W.bot.location[2] = .10 - .10 * k; lu = ent(t, tf + .22, tf + .9); luces(W, lu, lambda i: rebote(ent(t, tf + .22 + i * .03, tf + .5 + i * .03))); q = max(.0001, golpe(t, tf + .16, .6)); W.casa.scale = (.52 * q, .52 * q, .52 * q * (1 + .16 * math.sin(math.pi * ent(t, tf + .16, tf + .6)))); [setattr(o, 'scale', [s * max(.0001, golpe(t, tf + .34 + .07 * i, .5))] * 3) for o, s, i in W.arb]; W.co.pon(t - tf - .28, .02)
        for i, (g, e, a) in enumerate(W.am): z, k = cae(t, a, a + .4, 4.5); g.location[2] = .38 + z; g.scale = (.0001,) * 3 if t < a else g.scale; t >= a and aplasta(g, e, k); baila(g, .38, e, t, a + 1.0, .33 * i)
        q = min(nd - 1, max(0, (t - t0) / dt)); fx, fy = float(np.interp(q, np.arange(nd), X)), float(np.interp(q, np.arange(nd), Y)); c = sm(ent(t, tf - .55, tf + .9)); p = mz((fx * .45 + .6, fy - 6.4, 4.2), (-.6, -5.6, 3.7), c); m = mz((fx * .55, fy + .6, .75), (0, 6.2, 1.95), c); c2 = sm(ent(t, tf + .9, 8.8)); p = mz(p, (1.0, -4.6, 3.1), c2); cam(W, p, m, 50, 4)
    return W, cuadro, NF

if __name__ == '__main__':
    esc, out, w, h, m, q = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]), sys.argv[6]; import importlib
    if esc not in AN:
        for x in ('anuncios2', 'anuncios3'):
            if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), x + '.py')): AN.update(importlib.import_module(x).AN)
    os.makedirs(out, exist_ok=True); t0 = time.time(); W, cuadro, NF = AN[esc](); ajustes(W, w, h, m); W.sc.cycles.denoising_prefilter = 'FAST'; print('armado %.1f s, %d cuadros' % (time.time() - t0, NF), flush=True); t0 = time.time(); k = 0
    for tr in q.split(','):
        a = [int(x) if x else NF for x in tr.split(':')]; a = a if len(a) == 3 else [a[0], a[0] + 1, 1]
        for n in range(a[0], min(a[1], NF), a[2]):
            f = f'{out}/c_{n:04d}.png'
            if os.path.exists(f): continue
            cuadro(n); W.sc.render.filepath = f + '.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(f + '.tmp.png', f); k += 1; print('cuadro', n, '%.1f s' % ((time.time() - t0) / k), flush=True)
