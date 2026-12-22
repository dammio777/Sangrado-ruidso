# Orgánico 1 · «Mi terapia de fin de semana es subir a Santa Elena (y terminar en Casa Amiga)»
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from organico import *
PAGE = 'organico.html?v=1'; D = 13.4
SHOTS = [
    dict(a=0, b=1.6, clip='duskpath.mp4', u0=8.0, z=(1.06, 1.1), g=DUSK),
    dict(a=1.6, b=3.1, foto=F9 + 'gato.jpg', z=(1.0, 1.04), c=(.42, .5)),
    dict(a=3.1, b=4.6, foto=F9 + 'oso.jpg', z=(1.0, 1.04), c=(.47, .55)),
    dict(a=4.6, b=6.2, clip='duskpath.mp4', u0=22.2, v=.8, z=(1.08, 1.04), g=DUSK),
    # toma principal: la cabaña al atardecer con Gordo en el deck
    dict(a=6.2, b=D + .1, foto=CABANA, z=(1.0, 1.07), c=(.62, .56)),
]
