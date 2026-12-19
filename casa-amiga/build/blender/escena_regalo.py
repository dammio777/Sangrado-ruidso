# Escena «regalo»: Gordo habla en «El regalo para quien le habla a sus plantas» (ca-regalo-plantas.html).
# Tiempos y boca salen de regalo_plan.json (regalo_plan.py): todo sigue a la voz, que va entera y seguida. Misma cámara que el muestrario de animaciones,
# así la página lo ubica igual que los demás cuadros (pies en 540,1418 de 1080x1920).
import os, json, math
import gordo3d as G
import escenas as E
from escenas import clamp, ease, add, alive, jump

PLAN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'regalo_plan.json')))
FR = PLAN['frases']
CARDS = PLAN['materas']                             # cuándo entra cada matera: un momentico antes de que Gordo la nombre
FIN = PLAN['fin']                                   # entra el cierre, justo antes de «¿Cuál le regalas?»


def _piensa(tt, d, t):                              # «¿Conoces a alguien que le habla a sus plantas?»
    p = alive(G.pose('piensa'), t, blink=(1.6,))
    add(p, 'handR', (0, 0, 0.02 * math.sin(t * 5)))
    add(p, 'head', (0, 0, 4 * math.sin(t * 1.6)))
    return p


def _feliz(tt, d, t):                               # «¡Tengo el regalo perfecto!»: un saltico contento
    p = alive(G.pose('feliz'), t)
    p = jump(p, (tt - 0.08) / 0.62, 0.30)
    add(p, 'tail', (14 * math.sin(t * 11), 0))
    return p


def _muestra(tt, d, t):                             # presenta cada matera con la mano, tranquilo
    p = alive(G.pose('muestra'), t, breath=1.3)
    for c in CARDS:
        u = (t - c - 0.05) / 0.55
        if 0 <= u <= 1:
            s = math.sin(u * math.pi)
            add(p, 'handR', (0.03 * s, 0, 0.06 * s)); p['squash'] += 0.025 * s
            add(p, 'head', (0, 0, 5 * s))
    add(p, 'head', (4 * math.sin(t * 0.9), 0, 0))
    return p


def _saluda(tt, d, t):                              # «¿Cuál le regalas? … Te espero en Casa Amiga.»
    p = alive(G.pose('saluda'), t, wave='R')
    return p


FN = dict(piensa=_piensa, feliz=_feliz, muestra=_muestra, saluda=_saluda)


class Regalo:
    DUR = PLAN['dur']
    CAM = E.Animaciones.CAM
    FADE = 0.30
    TR = [dict(n='piensa', t0=0.0), dict(n='feliz', t0=FR[1]['t0'] - 0.15), dict(n='muestra', t0=CARDS[0] - 0.10), dict(n='saluda', t0=FIN - 0.05)]
    PARPADEA = (2.4, 8.3, 11.6, 14.9, 18.2, 21.0, 26.4, 28.9, 32.1, 35.4)

    def pose(self, t):
        T = self.TR
        i = max(k for k, s in enumerate(T) if t >= s['t0'] or k == 0)
        s = T[i]; tt = t - s['t0']; d = (T[i + 1]['t0'] if i + 1 < len(T) else self.DUR) - s['t0']
        p = G.full(FN[s['n']](tt, d, t))
        if i > 0 and tt < self.FADE:                 # pasa suave desde la animación anterior
            a = T[i - 1]
            prev = G.full(FN[a['n']](t - a['t0'], s['t0'] - a['t0'], t))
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


E.ESCENAS['regalo'] = Regalo
