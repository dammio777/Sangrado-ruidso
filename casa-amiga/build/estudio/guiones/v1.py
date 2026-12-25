# Video 1 · «Un plan de montaña sin salir de Medellín» (turismo, guardable). Capa: v1-plan-montana.html
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from comun import *



PAGE = 'v1-plan-montana.html'
D = 23.6
MUSICA = A + 'voz-ca/musica-eleven-historia.mp3'; MUS_OFF = 0.9
GRADO = dict(w=.30, s=1.05, c=.05)
def ramp(segs):
    # segs: [(duración, velocidad)...] → U(l) continuo
    def U(l, u0=0):
        u = u0
        for d, v in segs:
            if l <= d: return u + l * v
            u += d * v; l -= d
        return u + l * segs[-1][1]
    return U
bl_mapa = lambda t: 22 * min(1, max(0, (t - 3.2) / .5)) * min(1, max(0, (7.0 - t) / .3))
SHOTS = [
    # gancho: carretera con montañas (desde el cuadro 0), luego el mapa encima con fondo desenfocado
    dict(a=0, b=6.95, clip='road.mp4', U=ramp([(3.2, 1.0), (3.75, .8)]), z=(1.42, 1.28), c=(.42, .34), c1=(.48, .36), g=dict(e=1.09, lift=.05, w=.38, s=1.12, c=.04), bl=bl_mapa),
    # letrero de Casa Amiga
    dict(a=6.95, b=9.65, clip='sign.mp4', u0=.6, v=1.0, z=(1.0, 1.12), c=(.5, .45), g=dict(e=1.08, lift=.05, w=.38, s=1.12, c=.04)),
    # el camino entre bambú hasta la cabaña: rampa de velocidad (lento → rápido con desenfoque real → lento al llegar)
    dict(a=9.65, b=16.65, clip='path.mp4', U=ramp([(1.2, 1.0), (4.3, 3.2), (1.5, 1.0)]), mb=True, z=(1.04, 1.0), c=(.5, .5), g=dict(e=1.08, lift=.05, w=.38, s=1.12, c=.04)),
    # arte, diseño y marcas locales
    dict(a=16.65, b=17.25, foto=M + 'fotos-1/01-cafe-montana-frio-1.webp', z=(1.12, 1.04), c=(.3, .55), c1=(.3, .5), g=dict(e=1.25, lift=.08, w=.1)),
    dict(a=17.25, b=17.85, foto=M + 'fotos-7-drive-dic/20261206_180248.jpg', z=(1.08, 1.16), c=(.42, .5), g=dict(w=.1)),
    dict(a=17.85, b=18.45, foto=M + 'fotos-7-drive-dic/IMG-20261119-WA0065(1).jpg', z=(1.10, 1.03), c=(.5, .45), g=dict(e=1.05, w=.15)),
    # Gordo en la puerta
    dict(a=18.45, b=21.2, foto=A + 'fotos-4k/gordo-sonrie.jpg', z=(1.22, 1.06), c=(.5, .48), c1=(.5, .5), g=dict(w=.1)),
    # cierre sobre la cabaña iluminada al atardecer (fundido)
    dict(a=20.75, b=D + .1, foto=A + 'fotos-4k/cabana-atardecer.jpg', z=(1.10, 1.0), c=(.5, .5), g=dict(e=1.08, lift=.05, w=.1),
         bl=lambda t: 12 * min(1, max(0, (t - 20.8) / .6))),
]
WHIP = {6.95: 1, 9.65: 'arriba'}
PUNCH = [16.65, 17.25, 17.85, 18.45]
FLASH = [16.65]
LEAKS = [(0, 2.5, .25), (9.5, 11, .15), (18.4, 20, .2), (20.8, D, .25)]
SFX = [('whoosh', 6.95), ('whoosh', 9.65, .5, .22), ('pop', 3.4), ('tap', 6.1), ('ding', 6.15, .06),
       ('golpe', 16.65, .22), ('tap', 17.25, .08), ('tap', 17.85, .08), ('golpe', 18.45, .18), ('campana', 20.5, .07)]
