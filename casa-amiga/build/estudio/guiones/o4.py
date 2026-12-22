# Orgánico 4 · «Esa hora en que Santa Elena se pone azul (y la cabaña prende sus luces)»
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from organico import *
PAGE = 'organico.html?v=4'; D = 13.6
AZUL = dict(e=1.14, gam=.95, lift=.05, w=-1.0, s=1.1, c=.05)       # tono de hora azul para las tomas del camino
SHOTS = [
    dict(a=0, b=1.9, clip='duskpath.mp4', u0=2.0, z=(1.06, 1.09), g=AZUL),
    dict(a=1.9, b=3.8, clip='duskpath.mp4', u0=4.8, z=(1.04, 1.07), g=AZUL),
    dict(a=3.8, b=5.8, clip='duskpath.mp4', u0=7.2, z=(1.06, 1.09), c=(.5, .45), g=AZUL),
    # toma principal: la ventana iluminada (desde que ya no se ven raíces ni conos)
    dict(a=5.8, b=D + .1, clip='duskpath.mp4', u0=22.65, v=.34, z=(1.12, 1.04), c=(.52, .46), g=DUSK),
]
