# Escenas animadas de Gordo 3D. Cada escena da la pose para un tiempo t (segundos) y su cámara.
import math
import gordo3d as G


def clamp(v, a, b):
    return max(a, min(b, v))


def ease(k):
    k = clamp(k, 0, 1)
    return k * k * (3 - 2 * k)


def back(k):
    c = 1.9
    k = clamp(k, 0, 1)
    return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2


def keyed(KEYS, t, dur=0.32):
    i = 0
    while i + 1 < len(KEYS) and t >= KEYS[i + 1][0]:
        i += 1
    cur = KEYS[i][1]
    prev = KEYS[i - 1][1] if i > 0 else cur
    return G.mix(prev, cur, back((t - KEYS[i][0]) / dur))


def add(p, key, d):
    v = p[key]
    p[key] = tuple(a + b for a, b in zip(v, d)) if isinstance(v, tuple) else v + d


def alive(p, t, wave=None, blink=(), breath=1.0):
    """Vida: respiración, cola, cabeza, parpadeo y saludo con la mano."""
    p = G.full(p)
    add(p, 'hip', (0, 0, 0.008 * math.sin(t * 3.1) * breath))
    p['squash'] += 0.010 * math.sin(t * 3.1 + 1.2) * breath
    add(p, 'tail', (9 * math.sin(t * 7.0), 0))
    add(p, 'head', (0, 0, 1.3 * math.sin(t * 1.7)))
    for side in ('L', 'R'):
        if wave == side:
            sx = 1 if side == 'R' else -1
            w = math.sin(t * 12.5)
            add(p, 'hand' + side, (0.11 * w, 0, 0.03 * math.cos(t * 12.5) - 0.02))
            p['fing' + side] = (sx * 0.20 + 0.42 * w, 0, 1)
    if p['eyes'] == 'open':
        for b in blink:
            if b <= t < b + 0.12:
                p['eyes'] = 'blink'
    return p


def jump(p, u, h):
    """Salto con estirón y aplastón (u de 0 a 1)."""
    p = G.full(p)
    if 0 <= u <= 1:
        p['z'] += h * 4 * u * (1 - u)
        p['squash'] += -0.07 * math.sin(u * math.pi) + (0.09 * (1 - u / 0.12) if u < 0.12 else 0) + (0.09 * (u - 0.88) / 0.12 if u > 0.88 else 0)
        k = math.sin(u * math.pi)
        add(p, 'footL', (-0.07 * k, -0.03 * k, 0.10 * k)); add(p, 'footR', (0.07 * k, -0.03 * k, 0.10 * k))
        add(p, 'footRotL', (-24 * k, 0, 0)); add(p, 'footRotR', (-24 * k, 0, 0))
    return p


# ------------------------------------------------------------------ escena 1: presentación sobre fondo blanco
class Presentacion:
    DUR = 16.5
    CAM = ((0, -13.65, 2.30), (0, 0, 1.57), 85)
    T0, T1 = 0.35, 2.55
    YAW = 56.0
    NC = 4.25                      # pasos (vueltas del ciclo) de la entrada
    KEYS = [(2.55, G.pose('quieto')), (3.0, G.pose('saluda')), (5.2, G.pose('yo')), (8.0, G.pose('muestra')),
            (9.7, G.pose('senala')), (11.3, G.pose('sorpresa')), (11.75, G.pose('feliz')), (14.25, G.pose('sentado'))]
    JUMPS = [(11.8, 0.62, 0.34, 0), (12.42, 0.66, 0.46, 360), (13.08, 0.62, 0.34, 0)]

    def pose(self, t):
        if t < self.T1:
            u = clamp((t - self.T0) / (self.T1 - self.T0), 0, 1)
            p = G.full(G.walk(u * self.NC))
            dist = self.NC * 0.80 * (1 - u)
            a = math.radians(self.YAW)
            p.update(x=-math.sin(a) * dist, y=math.cos(a) * dist, yaw=self.YAW)
            add(p, 'head', (-26, 0, 0)); p['look'] = (-0.5, 0)
            return alive(p, t, breath=0)
        p = keyed(self.KEYS, t)
        p = alive(p, t, wave='R' if 3.0 < t < 5.15 else None, blink=(4.4, 6.7, 9.2, 10.6))
        k = clamp((t - self.T1) / 0.45, 0, 1)                    # gira hacia la cámara y rebota al frenar
        p['yaw'] = self.YAW * (1 - back(k))
        if k < 1:
            p['squash'] += 0.07 * math.sin(k * math.pi)
        for t0, d, h, spin in self.JUMPS:
            u = (t - t0) / d
            if 0 <= u <= 1:
                p = jump(p, u, h)
                p['yaw'] += spin * ease(u)
        k = (t - 14.25) / 0.5                                    # se sienta de golpe
        if 0 <= k <= 1:
            p['squash'] += 0.08 * math.sin(k * math.pi)
        if t > 14.5:
            add(p, 'tail', (14 * math.sin(t * 11), 0))
            add(p, 'head', (0, 0, 4 * math.sin((t - 14.5) * 2.4)))
        return p


# ------------------------------------------------------------------ escena 2: muestrario de animaciones
def _parado(tt, u):
    p = alive(G.pose('quieto'), tt, blink=(0.85,), breath=1.6)
    p['look'] = (0.9 * math.sin(tt * 2.6), 0)
    add(p, 'head', (9 * math.sin(tt * 2.6), 0, 0))
    e = clamp(1 - abs(tt - 1.45) / 0.14, 0, 1)
    p['earR'] += 16 * e
    return p


def _camina(tt, u):
    p = G.full(G.walk(tt * 1.75))
    p['yaw'] = -58 + 116 * ease(u)
    return p


def _saluda(tt, u):
    return alive(G.pose('saluda'), tt, wave='R', blink=(1.2,))


def _feliz(tt, u):
    p = alive(G.pose('feliz'), tt)
    for t0 in (0.25, 1.05):
        p = jump(p, (tt - t0) / 0.7, 0.42)
    add(p, 'tail', (16 * math.sin(tt * 14), 0))
    return p


def _sorpresa(tt, u):
    p = alive(G.pose('sorpresa'), tt)
    p = jump(p, (tt - 0.05) / 0.42, 0.16)
    add(p, 'hip', (0.012 * math.sin(tt * 38) * clamp(1 - tt / 0.9, 0, 1), 0, 0))
    return p


def _guino(tt, u):
    p = alive(G.pose('guino'), tt)
    if not (0.45 < tt < 1.25):
        p['eyeR'] = None
    return p


def _piensa(tt, u):
    p = alive(G.pose('piensa'), tt, blink=(1.1,))
    add(p, 'handR', (0, 0, 0.025 * math.sin(tt * 9)))
    add(p, 'head', (0, 0, 3 * math.sin(tt * 2.2)))
    return p


def _timido(tt, u):
    p = alive(G.pose('timido'), tt)
    s = math.sin(tt * 3.4)
    p['twist'] += 9 * s
    add(p, 'head', (-6 * s, 0, 0))
    add(p, 'footR', (0, -0.04 - 0.04 * s, 0.03)); add(p, 'footRotR', (-18 - 10 * s, 0, 0))
    return p


def _triste(tt, u):
    p = alive(G.pose('triste'), tt, breath=0.5)
    k = ease(clamp((tt - 0.5) / 0.6, 0, 1)) - ease(clamp((tt - 1.1) / 0.5, 0, 1))
    add(p, 'hip', (0, 0, 0.03 * k)); add(p, 'head', (0, 6 * k, 0))
    return p


def _aullido(tt, u):
    p = alive(G.pose('aullido'), tt, breath=0.4)
    p['yaw'] = 30
    v = math.sin(tt * 26) * clamp((tt - 0.4) / 0.3, 0, 1)
    add(p, 'head', (0, -3 + 1.6 * v, 0))
    p['squash'] += -0.02 * clamp((tt - 0.3) / 0.4, 0, 1)
    return p


def _sentado(tt, u):
    p = alive(G.pose('sentado'), tt, blink=(1.3,))
    k = tt / 0.5
    if 0 <= k <= 1:
        p['squash'] += 0.09 * math.sin(k * math.pi)
    add(p, 'tail', (16 * math.sin(tt * 12), 0))
    add(p, 'head', (0, 0, 7 * math.sin(tt * 2.6)))
    p['yaw'] = -16
    return p


def _dormido(tt, u):
    p = alive(G.pose('dormido'), tt, breath=0)
    b = math.sin(tt * 2.3)
    p['squash'] += 0.022 * b
    add(p, 'head', (0, 2.5 * b, 0))
    p['yaw'] = -16
    return p


def _baila(tt, u):
    w = 2 * math.pi * 1.9 * tt
    s, c = math.sin(w), math.cos(w)
    p = G.full(dict(mouth='open', open=0.8, eyes='happy', brow=(0.7, 0)))
    add(p, 'hip', (0.11 * s, 0, 0.03 * abs(c) - 0.02))
    p['tilt'] = -7 * s; p['twist'] = 8 * s
    p['head'] = (0, -3, 9 * s)
    p['handR'] = (0.80 + 0.06 * s, -0.16, 1.05 + 0.42 * s); p['handL'] = (-0.80 + 0.06 * s, -0.16, 1.05 - 0.42 * s)
    p['elbowR'] = (0.20, 0, -0.10); p['elbowL'] = (-0.20, 0, -0.10)
    p['palmR'] = (0, -1, 0); p['palmL'] = (0, -1, 0)
    p['fingR'] = (0.3, 0, 1); p['fingL'] = (-0.3, 0, 1)
    lf, rf = max(0.0, s), max(0.0, -s)
    add(p, 'footL', (0, 0, 0.10 * lf)); add(p, 'footR', (0, 0, 0.10 * rf))
    add(p, 'footRotL', (14 * lf, 0, 0)); add(p, 'footRotR', (14 * rf, 0, 0))
    p['tail'] = (22 * s, 0)
    return p


def _vuelta(tt, u):
    p = alive(G.pose('quieto'), tt, blink=(0.5,))
    p['yaw'] = -360 * ease(clamp((tt - 0.15) / 2.2, 0, 1))
    p['mouth'] = 'open'; p['open'] = 0.6
    return p


class Animaciones:
    CAM = ((0, -12.15, 1.95), (0, 0, 1.24), 85)
    SEG = [('Parado', 2.0, _parado), ('Camina', 2.4, _camina), ('Saluda', 1.8, _saluda), ('Feliz', 2.0, _feliz),
           ('Sorpresa', 1.6, _sorpresa), ('Guiño', 1.6, _guino), ('Piensa', 1.8, _piensa), ('Tímido', 1.8, _timido),
           ('Triste', 1.6, _triste), ('Aúlla', 2.2, _aullido), ('Sentado', 2.2, _sentado), ('Dormido', 2.2, _dormido),
           ('Baila', 2.4, _baila), ('Vuelta completa', 2.6, _vuelta)]
    FADE = 0.22
    DUR = sum(s[1] for s in SEG)

    def seg_at(self, t):
        a = 0.0
        for i, (name, d, fn) in enumerate(self.SEG):
            if t < a + d or i == len(self.SEG) - 1:
                return i, a
            a += d

    def pose(self, t):
        i, a = self.seg_at(t)
        name, d, fn = self.SEG[i]
        tt = t - a
        p = G.full(fn(tt, clamp(tt / d, 0, 1)))
        if i > 0 and tt < self.FADE:
            pn, pd, pf = self.SEG[i - 1]
            prev = G.full(pf(pd, 1.0))
            # el giro vuelve por el camino corto
            prev['yaw'] = (prev['yaw'] + 180) % 360 - 180
            p = G.mix(prev, p, ease(tt / self.FADE))
        return p


ESCENAS = {'presentacion': Presentacion, 'animaciones': Animaciones}
