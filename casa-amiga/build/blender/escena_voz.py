# Escena «Gordo se presenta» (con voz). Los tiempos salen de voz_gordo.json, que arma voz_plan.py a partir de la voz:
# cada frase tiene su animación y la boca se abre según el volumen de la voz en cada cuadro.
# La voz va seguida (sin silencios metidos): Gordo actúa mientras habla y cada tramo dura lo que dure la voz.
import os, json, math
import gordo3d as G
import escenas as E
from escenas import clamp, ease, back, add, alive, jump

PLAN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voz_gordo.json')))


def _fr(ini):
    """La frase del plan que empieza así."""
    return next(f for f in PLAN['frases'] if f['texto'].startswith(ini))


def _entra(tt, d, t):
    NC, AMP, YAW = 3.25, 1.3, 56.0
    u = clamp((tt - 0.12) / (d - 0.12), 0, 1)
    p = G.full(G.walk(u * NC, AMP))
    dist = NC * 0.80 * AMP * (1 - u)
    a = math.radians(YAW)
    p.update(x=-math.sin(a) * dist, y=math.cos(a) * dist, yaw=YAW)
    add(p, 'head', (-26, 0, 0)); p['look'] = (-0.5, 0)
    return p


def _saluda(tt, d, t):
    p = alive(G.pose('saluda'), t, wave='R')
    k = clamp(tt / 0.45, 0, 1)                       # gira hacia la cámara y rebota al frenar
    p['yaw'] = 56.0 * (1 - back(k))
    if k < 1:
        p['squash'] += 0.07 * math.sin(k * math.pi)
    return p


def _yo(tt, d, t):
    p = alive(G.pose('yo'), t)
    k = ease(clamp((t - _fr('Soy un malamute')['t0'] + 0.1) / 0.3, 0, 1))      # «Soy un malamute de Alaska»: saca pecho
    p['lean'] += -5 * k; p['squash'] += -0.025 * k
    add(p, 'head', (0, -4 * k, 9 * k)); p['brow'] = (0.5 + 0.4 * k, 0)
    add(p, 'tail', (12 * math.sin(t * 11) * k, 0))
    return p


def _vuelta(tt, d, t):
    p = alive(G.pose('quieto'), t)
    p['yaw'] = -360 * ease(clamp((tt - 0.12) / (d - 0.50), 0, 1))
    p['mouth'] = 'open'; p['open'] = 0.6; p['brow'] = (0.6, 0)
    k = math.sin(math.pi * clamp((tt - 0.05) / (d - 0.3), 0, 1))
    add(p, 'handL', (-0.16 * k, 0, 0.16 * k)); add(p, 'handR', (0.16 * k, 0, 0.16 * k))
    return p


def _muestra(tt, d, t):
    return alive(G.pose('muestra'), t)


def _senala(tt, d, t):
    p = alive(G.pose('senala'), t)
    add(p, 'handR', (0.03 * math.sin(tt * 9), 0, 0))
    return p


def _anima(tt, d, t):
    p = alive(G.pose('quieto'), t)
    p['brow'] = (0.7, 0); p['eyes'] = 'happy'
    add(p, 'head', (0, -5, 6 * math.sin(tt * 3)))
    add(p, 'tail', (16 * math.sin(t * 12), 0))
    return p


def _guino(tt, d, t):
    f = _fr('¿Vienes')                               # «¿Vienes a conocerme?»
    p = alive(G.pose('guino'), t)
    if not (f['t1'] - 0.30 < t < f['t1'] + 0.45):
        p['eyeR'] = None
    if tt < 0.28:
        p['eyes'] = 'wide'                           # despierta de un brinco
    p = jump(p, tt / 0.5, 0.24)
    add(p, 'tail', (14 * math.sin(t * 12), 0))
    return p


def _final(tt, d, t):
    f = _fr('Te espero')
    k = back(clamp((t - f['t1'] - 0.12) / 0.34, 0, 1))
    p = G.mix(alive(G.pose('saluda'), t, wave='R'), alive(G.pose('amor'), t), k)
    add(p, 'tail', (16 * math.sin(t * 11), 0))
    add(p, 'head', (0, 0, 3 * math.sin((t - f['t1']) * 2.4) * clamp(k, 0, 1)))
    return p


def _saludo(tt, d, t):
    """«Me encanta que me saluden»: saluda contento con la mano y mueve la cola."""
    p = alive(G.pose('saluda'), t, wave='R')
    p['eyes'] = 'happy'; p['brow'] = (0.6, 0)
    add(p, 'tail', (18 * math.sin(t * 13), 0))
    return p


def _pancita(tt, d, t):
    """«Y amo que me rasquen la pancita»: se soba la barriga feliz, con la lengua afuera y meneándose."""
    p = alive(G.pose('lengua'), t)
    s = math.sin(tt * 7)
    p['handL'] = (-0.30, -0.50, 0.72 + 0.04 * s); p['handR'] = (0.30, -0.50, 0.72 - 0.04 * s)
    p['twist'] = p.get('twist', 0) + 7 * math.sin(tt * 3.5)
    add(p, 'head', (0, 0, 7 * math.sin(tt * 3.5)))
    add(p, 'tail', (20 * math.sin(t * 14), 0))
    return p


def _de(fn, nec=0.0):
    """nec: segundos que necesita la animación completa; si la voz deja el tramo más corto, se acelera para que alcance."""
    return lambda tt, d, t: fn(tt * max(1.0, nec / d), clamp(tt / d, 0, 1))


FN = dict(entra=_entra, saluda=_saluda, yo=_yo, vuelta=_vuelta, muestra=_muestra, senala=_senala,
          feliz=_de(E._feliz, 1.80), sorpresa=_de(E._sorpresa), saludo=_saludo, timido=_de(E._timido), pancita=_pancita,
          anima=_anima, aullido=_de(E._aullido), baila=_de(E._baila), sentado=_de(E._sentado), dormido=_de(E._dormido),
          guino=_guino, final=_final)


class Voz:
    DUR = PLAN['dur']
    CAM = E.Presentacion.CAM
    FADE = 0.24
    PARPADEA = PLAN['parpadeos']                     # amarrados a palabras de la voz (voz_plan.py)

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
        if PLAN['habla'][f]:                         # habla: la boca sigue a la voz
            b = PLAN['boca'][f]
            p['mouth'] = 'open'; p['open'] = 0.10 + 0.90 * b
            add(p, 'head', (0, -2.2 * b, 0))
            p['squash'] += 0.006 * b
        if p['eyes'] == 'open' and p['eyeL'] is None and p['eyeR'] is None:
            for b in self.PARPADEA:
                if b <= t < b + 0.12:
                    p['eyes'] = 'blink'
        return p


E.ESCENAS['voz'] = Voz
