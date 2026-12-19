# Escena «Gordo se presenta» (con voz) para el Gordo en cuatro patas (gordo4.py).
# Mismos tiempos que la versión anterior (voz_gordo.json: frases, tramos, boca y parpadeos) y la misma «física»:
# respiración, aplastón y estirón, rebote al frenar (back), saltos con aterrizaje, cola, orejas y parpadeos.
# Cada tramo de la voz tiene su actuación de perro: entra trotando y se sienta, saluda con la pata, saca pecho,
# da la vuelta, señala, brinca de felicidad, se sorprende, pide que le rasquen la pancita, aúlla, baila, se acuesta
# a dormir, se despierta de un brinco y se despide.
import os, json, math
import gordo4 as G
from escenas import clamp, ease, back

PLAN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voz_gordo.json')))
CORTE = 1.30          # el video final arranca aquí (gancho: Gordo ya está en cuadro cuando dice «¡Hola!»)


def _fr(ini):
    return next(f for f in PLAN['frases'] if f['texto'].startswith(ini))


def add(p, key, d):
    v = p[key]
    p[key] = tuple(a + b for a, b in zip(v, d)) if isinstance(v, tuple) else v + d


def alive(p, t, breath=1.0, cola=1.0):
    """Vida: respira (el pecho sube y baja), menea la cola, ladea la cabeza y mueve las orejas."""
    p = G.full(p)
    r = math.sin(t * 3.1)
    add(p, 'chest', (0, 0, 0.010 * r * breath))
    p['squash'] += 0.008 * math.sin(t * 3.1 + 1.2) * breath
    add(p, 'tail', (14 * math.sin(t * 7.0) * cola, 0))
    add(p, 'head', (1.5 * math.sin(t * 0.9), 0, 1.6 * math.sin(t * 1.7)))
    tw = max(0.0, math.sin(t * 2.3 + 0.7)) ** 12                      # de vez en cuando una oreja se mueve sola
    p['earL'] += 9 * tw; p['earR'] += 4 * tw
    return p


def onda(p, t, lado='FL', amp=1.0):
    """Saluda con la pata levantada: va y viene."""
    w = math.sin(t * 11.0)
    add(p, 'paw' + lado, (0.09 * w * amp, 0, 0.035 * math.cos(t * 11.0) * amp))
    add(p, 'pawRot' + lado, (0, 0, 14 * w * amp))
    return p


def jump(p, u, h):
    """Salto con estirón en el aire y aplastón al despegar y al caer (u de 0 a 1); las patas se recogen."""
    p = G.full(p)
    if 0 <= u <= 1:
        p['z'] += h * 4 * u * (1 - u)
        p['squash'] += -0.07 * math.sin(u * math.pi) + (0.10 * (1 - u / 0.12) if u < 0.12 else 0) \
            + (0.10 * (u - 0.88) / 0.12 if u > 0.88 else 0)
        k = math.sin(u * math.pi)
        for s in ('FL', 'FR'):
            add(p, 'paw' + s, (0, -0.04 * k, 0.10 * k)); add(p, 'pawRot' + s, (0, -30 * k, 0))
        for s in ('BL', 'BR'):
            add(p, 'paw' + s, (0, 0.06 * k, 0.08 * k)); add(p, 'pawRot' + s, (0, 30 * k, 0))
        add(p, 'earL', 10 * k); add(p, 'earR', 10 * k)
    return p


def frena(p, k, fuerza=0.07):
    """Aplastón al llegar a una pose (k de 0 a 1)."""
    if k < 1:
        p['squash'] += fuerza * math.sin(k * math.pi)
    return p


SEN = G.pose('sentado')
PAR = G.pose('parado')


# ------------------------------------------------------------------ tramos (tt: segundos dentro del tramo, d: duración, t: tiempo)
def _entra(tt, d, t):
    """Entra trotando desde la derecha, gira hacia la cámara y se sienta de un golpe."""
    T1 = d - 0.42                                    # termina de trotar
    if tt < T1:
        NC, AMP = 2.4, 1.2
        u = tt / T1
        p = G.full(G.walk(u * NC, AMP))
        p['x'] = NC * G.WALK_STEP * AMP * (1 - u)
        p['yaw'] = -90.0
        add(p, 'head', (-28, -4, 0)); p['look'] = (-0.6, 0)
        p['eyes'] = 'happy'
        return p
    k = clamp((tt - T1) / 0.42, 0, 1)
    p = G.mix(dict(PAR, yaw=-90.0), SEN, ease(k))
    p['yaw'] = -90.0 * (1 - back(k))
    return alive(frena(p, k, 0.10), t)


def _saluda(tt, d, t):
    p = alive(G.pose('saluda'), t)
    k = clamp(tt / 0.40, 0, 1)
    p = G.mix(SEN, p, back(k))
    p = onda(p, t, amp=clamp(k * 1.5, 0, 1))
    f = _fr('¡Hola!')
    if f['t0'] - 0.1 < t < f['t1'] + 0.25:
        p['eyes'] = 'happy'
    add(p, 'head', (0, 0, -6 * ease(k)))
    return p


def _yo(tt, d, t):
    """«Yo soy Gordo… Soy un malamute de Alaska»: orgulloso, saca pecho y levanta la cabeza."""
    p = alive(SEN, t)
    k = ease(clamp((t - _fr('Soy un malamute')['t0'] + 0.1) / 0.35, 0, 1))
    add(p, 'chest', (0, 0.02 * k, 0.05 * k)); p['squash'] += -0.03 * k
    add(p, 'head', (0, -9 * k, 8 * k)); p['brow'] = (0.4 + 0.5 * k, 0)
    p['eyes'] = 'happy' if 0.25 < k and t < _fr('Soy un malamute')['t1'] else 'open'
    add(p, 'tail', (14 * math.sin(t * 11) * k, 0))
    return p


def _vuelta(tt, d, t):
    """«¡Mírame bien!»: se para y da una vuelta completa dando pasitos (no patina)."""
    a = clamp(tt / 0.30, 0, 1)
    g = ease(clamp((tt - 0.20) / (d - 0.55), 0, 1))
    p = G.full(G.walk(tt * 2.6, 0.45 * math.sin(math.pi * g) ** 0.6))
    p = G.mix(SEN, p, ease(a)) if a < 1 else p
    p['x'] = p['y'] = 0.0
    p['yaw'] = -360 * g
    p['mouth'] = 'open'; p['open'] = 0.6; p['brow'] = (0.6, 0)
    add(p, 'tail', (10 * math.sin(t * 9), 0))
    return p


def _muestra(tt, d, t):
    """«Aquí te muestro arte, diseño…»: parado, mira hacia un lado como presentando la galería."""
    p = alive(PAR, t)
    k = back(clamp(tt / 0.45, 0, 1))
    add(p, 'head', (-24 * k, -3 * k, 6 * k)); p['look'] = (-0.6 * k, 0.1)
    p['brow'] = (0.5, 0)
    return p


def _senala(tt, d, t):
    """«…y marcas locales»: se sienta y señala con la pata."""
    p = alive(G.pose('senala'), t)
    add(p, 'pawFR', (0.03 * math.sin(tt * 9), 0, 0.02 * math.sin(tt * 9)))
    return frena(p, clamp(tt / 0.35, 0, 1), 0.06)


def _feliz(tt, d, t):
    """«Me pongo feliz cuando llegas»: brinca dos veces de felicidad moviendo la cola."""
    p = alive(dict(PAR, eyes='happy', mouth='open', open=0.8, tail=(0, -6)), t, cola=2.0)
    for t0, dur, h in ((0.25, 0.55, 0.32), (0.95, 0.60, 0.42)):
        if t0 <= tt <= t0 + dur:
            p = jump(p, (tt - t0) / dur, h)
    return p


def _sorpresa(tt, d, t):
    """«Me sorprendo con cada pieza nueva»: da un respingo hacia atrás, ojos grandes y orejas paradas."""
    k = clamp(tt / 0.30, 0, 1)
    p = alive(G.pose('sorpresa'), t, cola=0.4)
    add(p, 'chest', (0, 0.05 * math.sin(k * math.pi), 0.04 * math.sin(k * math.pi)))
    p['squash'] += -0.06 * math.sin(k * math.pi)
    if tt > 1.2:                                      # después de la sorpresa, contento
        z = ease(clamp((tt - 1.2) / 0.4, 0, 1))
        p = G.mix(p, alive(dict(SEN, brow=(0.6, 0)), t), z)
    return p


def _saludo(tt, d, t):
    """«Me encanta que me saluden»: saluda contento con la pata y mueve la cola."""
    p = alive(G.pose('saluda', eyes='happy', brow=(0.6, 0)), t, cola=2.0)
    return onda(p, t)


def _timido(tt, d, t):
    """«¡Y que me consientan!»: tímido y coqueto, se mece."""
    p = alive(G.pose('timido'), t)
    add(p, 'head', (0, 0, 5 * math.sin(tt * 3.2)))
    add(p, 'chest', (0.02 * math.sin(tt * 3.2), 0, 0))
    return p


def _pancita(tt, d, t):
    """«Y amo que me rasquen la pancita»: se sienta derechito con las patitas arriba, enseña la pancita y se menea."""
    k = back(clamp(tt / 0.45, 0, 1))
    s = math.sin(tt * 7)
    q = dict(SEN, chest=(0, -0.04, 0.94), neck=(0, -0.08, 0.55), mouth='tongue', eyes='happy',
             pawFL=(-0.17, -0.50, 0.70 + 0.04 * s), pawFR=(0.17, -0.50, 0.70 - 0.04 * s),
             pawRotFL=(0, -70, 0), pawRotFR=(0, -70, 0), elbowL=(-0.3, 0, -0.6), elbowR=(0.3, 0, -0.6))
    p = G.mix(SEN, q, k)
    p = alive(p, t, cola=2.2)
    add(p, 'chest', (0.025 * math.sin(tt * 3.5), 0, 0))
    add(p, 'head', (0, 0, 7 * math.sin(tt * 3.5)))
    return p


def _anima(tt, d, t):
    """«¡Y de tanta felicidad, canto!»: rebota contento con la cabeza."""
    p = alive(dict(SEN, eyes='happy', brow=(0.7, 0)), t, cola=2.0)
    b = abs(math.sin(tt * 5.0))
    add(p, 'chest', (0, 0, 0.03 * b)); p['squash'] += -0.02 * b
    add(p, 'head', (0, -5, 7 * math.sin(tt * 2.5)))
    return p


def _aullido(tt, d, t):
    k = back(clamp(tt / 0.35, 0, 1))
    p = G.mix(SEN, G.pose('aullido'), k)
    p = alive(p, t, cola=0.5)
    add(p, 'head', (0, 2 * math.sin(tt * 9), 0))
    return p


def _baila(tt, d, t):
    """«También bailo»: parado, zapatea con las patas de adelante, se mece y menea la cola."""
    p = G.full(G.walk(tt * 2.2, 0.55))
    for s in ('FL', 'FR', 'BL', 'BR'):                 # en el sitio: las patas suben y bajan sin avanzar
        b = G.DEF['paw' + s]
        p['paw' + s] = (b[0], b[1], p['paw' + s][2] * 1.3)
    p['yaw'] = 14 * math.sin(tt * 4.4)
    add(p, 'chest', (0.03 * math.sin(tt * 4.4), 0, 0))
    add(p, 'head', (0, 0, 9 * math.sin(tt * 4.4 + 0.6)))
    p['eyes'] = 'happy'; p['mouth'] = 'open'; p['open'] = 0.8
    add(p, 'tail', (22 * math.sin(t * 13), 0))
    return p


def _sentado(tt, d, t):
    """«Me siento a esperarte»: se sienta con rebote y mira tranquilo."""
    k = clamp(tt / 0.45, 0, 1)
    p = G.mix(PAR, SEN, back(k))
    p = alive(frena(p, k, 0.08), t)
    p['brow'] = (0.3, 0); p['look'] = (0, -0.2)
    return p


def _dormido(tt, d, t):
    """«Y hago mi siesta»: se acuesta y se duerme."""
    k = ease(clamp(tt / 0.55, 0, 1))
    p = G.mix(SEN, G.pose('dormido'), k)
    return alive(p, t, breath=1.6, cola=0.2)


def _guino(tt, d, t):
    """«¿Vienes a conocerme?»: se despierta de un brinco, cae sentado y hace un guiño."""
    f = _fr('¿Vienes')
    if tt < 0.55:
        u = tt / 0.55
        p = G.mix(G.pose('dormido'), SEN, ease(clamp(u * 1.6, 0, 1)))
        p['eyes'] = 'wide'
        p = jump(p, u, 0.30)
    else:
        p = alive(SEN, t, cola=1.8)
        p = frena(p, clamp((tt - 0.55) / 0.3, 0, 1), 0.07)
        if f['t1'] - 0.30 < t < f['t1'] + 0.45:
            p['eyeR'] = 'wink'
        add(p, 'head', (0, 0, 6))
    return p


def _final(tt, d, t):
    """«Te espero en Casa Amiga, en Santa Elena»: se despide con la pata y termina feliz."""
    f = _fr('Te espero')
    k = back(clamp((t - f['t1'] - 0.12) / 0.34, 0, 1))
    a = onda(alive(G.pose('saluda'), t, cola=2.0), t)
    b = alive(G.pose('feliz'), t, cola=2.2)
    p = G.mix(a, b, k)
    add(p, 'head', (0, 0, 4 * math.sin((t - f['t1']) * 2.4) * clamp(k, 0, 1)))
    return p


FN = dict(entra=_entra, saluda=_saluda, yo=_yo, vuelta=_vuelta, muestra=_muestra, senala=_senala, feliz=_feliz,
          sorpresa=_sorpresa, saludo=_saludo, timido=_timido, pancita=_pancita, anima=_anima, aullido=_aullido,
          baila=_baila, sentado=_sentado, dormido=_dormido, guino=_guino, final=_final)


class Voz:
    DUR = PLAN['dur']
    CAM = ((0, -11.0, 1.95), (0, 0, 1.22), 85)
    FADE = 0.28
    PARPADEA = PLAN['parpadeos']

    def pose(self, t):
        T = PLAN['tramos']
        i = max(k for k, s in enumerate(T) if t >= s['t0'] or k == 0)
        s = T[i]
        tt, d = t - s['t0'], s['t1'] - s['t0']
        p = G.full(FN[s['n']](tt, d, t))
        if i > 1 and tt < self.FADE:                 # pasa suave desde la animación anterior (que sigue moviéndose)
            a = T[i - 1]
            prev = G.full(FN[a['n']](t - a['t0'], a['t1'] - a['t0'], t))
            prev['yaw'] = (prev['yaw'] + 180) % 360 - 180
            p = G.mix(prev, p, ease(tt / self.FADE))
        f = min(len(PLAN['boca']) - 1, int(round(t * PLAN['fps'])))
        if PLAN['habla'][f]:                         # habla: la boca sigue a la voz (el hocico de arriba acompaña)
            b = PLAN['boca'][f]
            if p['mouth'] != 'o':
                p['mouth'] = 'open'; p['open'] = 0.10 + 0.90 * b
            add(p, 'head', (0, -2.2 * b, 0))
            p['squash'] += 0.006 * b
        if p['eyes'] == 'open' and p['eyeL'] is None and p['eyeR'] is None:
            for b in self.PARPADEA:
                if b <= t < b + 0.12:
                    p['eyes'] = 'blink'
        return p


ESCENAS = {'voz': Voz}


# ------------------------------------------------------------------ «Animaciones»: catálogo corto de lo que sabe hacer Gordo
# Sistema de 4 pasos: abre con lo más llamativo (baila), tramos cortos (ritmo) y cierra saludando (llamada a comentar).
def _a_baila(tt, u):
    return _baila(tt, 1.6, tt)


def _a_camina(tt, u):
    p = G.full(G.walk(tt * 1.6, 1.0))
    p['x'] = 0.0; p['yaw'] = -62.0
    add(p, 'head', (-30, 0, 0)); p['look'] = (-0.5, 0)
    return alive(p, tt, breath=0.3)


def _a_saluda(tt, u):
    k = back(clamp(tt / 0.40, 0, 1))
    return onda(alive(G.mix(SEN, G.pose('saluda', eyes='happy'), k), tt), tt, amp=clamp(k, 0, 1))


def _a_feliz(tt, u):
    return _feliz(tt, 1.5, tt)


def _a_sorpresa(tt, u):
    return _sorpresa(tt, 1.3, tt)


def _a_guino(tt, u):
    p = alive(SEN, tt, cola=1.8)
    if 0.35 < tt < 1.05:
        p['eyeR'] = 'wink'; add(p, 'head', (0, 0, 8)); p['mouth'] = 'open'; p['open'] = 0.6
    return p


def _a_timido(tt, u):
    return _timido(tt, 1.4, tt)


def _a_aulla(tt, u):
    return _aullido(tt, 1.5, tt)


def _a_pancita(tt, u):
    return _pancita(tt, 1.5, tt)


def _a_sentado(tt, u):
    return _sentado(tt, 1.3, tt)


def _a_dormido(tt, u):
    return _dormido(tt, 1.6, tt)


def _a_vuelta(tt, u):
    return _vuelta(tt, 1.8, tt)


def _a_final(tt, u):
    p = onda(alive(G.pose('saluda', eyes='happy'), tt, cola=2.0), tt)
    return frena(p, clamp(tt / 0.35, 0, 1), 0.06)


class Animaciones:
    CAM = Voz.CAM
    SEG = [('Baila', 1.6, _a_baila), ('Camina', 1.6, _a_camina), ('Saluda', 1.4, _a_saluda), ('Brinca', 1.5, _a_feliz),
           ('Sorpresa', 1.3, _a_sorpresa), ('Guiño', 1.3, _a_guino), ('Tímido', 1.4, _a_timido), ('Aúlla', 1.5, _a_aulla),
           ('Pancita', 1.5, _a_pancita), ('Sentado', 1.3, _a_sentado), ('Dormido', 1.6, _a_dormido),
           ('Vuelta completa', 1.8, _a_vuelta), ('', 2.4, _a_final)]
    FADE = 0.20
    DUR = round(sum(s[1] for s in SEG), 3)

    def pose(self, t):
        a = 0.0
        for i, (name, d, fn) in enumerate(self.SEG):
            if t < a + d or i == len(self.SEG) - 1:
                break
            a += d
        tt = t - a
        p = G.full(fn(tt, clamp(tt / d, 0, 1)))
        if i > 0 and tt < self.FADE:
            pn, pd, pf = self.SEG[i - 1]
            prev = G.full(pf(pd + tt, 1.0))
            prev['yaw'] = (prev['yaw'] + 180) % 360 - 180
            p = G.mix(prev, p, ease(tt / self.FADE))
        if p['eyes'] == 'open' and p['eyeL'] is None and p['eyeR'] is None and (t % 2.7) < 0.12:
            p['eyes'] = 'blink'
        return p


ESCENAS['animaciones'] = Animaciones
