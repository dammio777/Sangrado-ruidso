# Video 5 · «Rincones de Casa Amiga» (POV + fichas). Capa: v5-rincones.html
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from comun import *
PAGE = 'v5-rincones.html'
D = 21.0
MUSICA = A + 'voz-ca/musica-eleven-gordo3d-animaciones.mp3'; MUS_OFF = 0.2
GRADO = dict(w=.25, s=1.06, c=.05)
F7 = M + 'fotos-7-drive-dic/'
def par(a, b, foto, z1, c1, z2, c2, g=dict(w=.12)):
    m = (a + b) / 2
    return [dict(a=a, b=m, foto=foto, z=z1, c=c1, g=g), dict(a=m, b=b, foto=foto, z=z2, c=c2, g=g)]
SHOTS = [
    # gancho: llegando a la cabaña iluminada (la ventana)
    dict(a=0, b=3.3, clip='duskpath.mp4', u0=21.6, v=.65, z=(1.12, 1.0), c=(.5, .5), g=dict(e=1.28, gam=.88, lift=.10, w=.35, s=1.05)),
    *par(3.3, 6.0, M + 'fotos-1/01-cafe-montana-frio-1.webp', (1.05, 1.1), (.5, .5), (1.6, 1.68), (.28, .55), g=dict(e=1.25, lift=.08, w=.1)),
    *par(6.0, 8.8, F7 + '20261206_180248.jpg', (1.0, 1.06), (.5, .5), (1.5, 1.58), (.45, .55)),
    dict(a=8.8, b=10.2, foto=M + 'fotos-1/04-retratos-perros-adoptame.webp', z=(1.08, 1.14), c=(.5, .45), g=dict(e=1.04, w=.12)),
    dict(a=10.2, b=11.6, foto=F7 + 'IMG-20261206-WA0028.jpg', z=(1.06, 1.14), c=(.5, .42), g=dict(w=.12)),
    *par(11.6, 14.3, M + 'fotos-1/06-ilustraciones-abeja-orquidea-dientedeleon.jpg', (1.0, 1.05), (.45, .45), (1.55, 1.6), (.4, .3), g=dict(e=1.05, w=.12)),
    *par(14.3, 17.0, F7 + '20261206_180124.jpg', (1.0, 1.06), (.5, .5), (1.5, 1.6), (.5, .55)),
    # cierre: Gordo en la puerta (desenfocado bajo el logo)
    dict(a=17.0, b=D + .1, foto=A + 'fotos-4k/gordo-sonrie.jpg', z=(1.4, 1.25), c=(.53, .52), g=dict(w=.1), bl=sube(17.0, 17.7, 10)),
]
WHIP = {3.3: 1, 6.0: -1, 8.8: 'arriba', 11.6: 1, 14.3: -1}
PUNCH = [4.65, 7.4, 10.2, 12.95, 15.65]
FLASH = [3.3]
LEAKS = [(0, 3, .25), (8.8, 10, .12), (17, D, .25)]
SFX = [('pop', .1, .12), ('whoosh', 3.3), ('whoosh', 6.0, .5, .2), ('whoosh', 8.8, .5, .2), ('whoosh', 11.6, .5, .2), ('whoosh', 14.3, .5, .2),
       ('tap', 4.65, .1), ('tap', 7.4, .1), ('tap', 10.2, .1), ('tap', 12.95, .1), ('tap', 15.65, .1), ('campana', 17.3, .07)]
