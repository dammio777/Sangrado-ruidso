# Escena «cabana»: Gordo narra «La cabaña escondida» (ca-escondida.html). Usa las mismas animaciones del muestrario
# en los mismos momentos que la página, y la boca sigue a la voz (cabana_plan.json, de cabana_plan.py): todo sigue a la voz,
# que va entera y seguida. Para pruebas: CABANA_PLAN=/ruta/cabana_plan.json usa otro plan sin tocar el del proyecto.
import os, json
import gordo3d as G
import escenas as E
from escenas import clamp, ease, add

PLAN = json.load(open(os.environ.get('CABANA_PLAN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cabana_plan.json')))
SEG = {nombre: (d, fn) for nombre, d, fn in E.Animaciones.SEG}
NOM = dict(parado='Parado', saluda='Saluda', sorpresa='Sorpresa', feliz='Feliz', piensa='Piensa', guino='Guiño')


def _anim(name, tt):
    d, fn = SEG[NOM[name]]                              # si el tramo dura más que la animación, Gordo sigue vivo en esa pose (no se congela)
    return G.full(fn(tt, clamp(tt / d, 0, 1)))


class Cabana:
    DUR = PLAN['dur']
    CAM = E.Animaciones.CAM
    FADE = 0.22

    def pose(self, t):
        T = PLAN['tramos']
        i = max(k for k, s in enumerate(T) if t >= s[0] or k == 0)
        a, name = T[i]; tt = t - a
        p = _anim(name, tt)
        if i > 0 and tt < self.FADE:
            pa, pn = T[i - 1]
            p = G.mix(_anim(pn, t - pa), p, ease(tt / self.FADE))
        f = min(len(PLAN['boca']) - 1, int(round(t * PLAN['fps'])))
        if PLAN['habla'][f]:
            b = PLAN['boca'][f]
            p['mouth'] = 'open'; p['open'] = 0.10 + 0.90 * b
            add(p, 'head', (0, -2.2 * b, 0))
            p['squash'] += 0.006 * b
        return p


E.ESCENAS['cabana'] = Cabana
