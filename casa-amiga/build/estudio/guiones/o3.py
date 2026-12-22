# Orgánico 3 · «El verdadero jefe de Casa Amiga (trabaja de anfitrión y de siesta)»
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from organico import *
PAGE = 'organico.html?v=3'; D = 12.6
SIESTA = A + 'fotos-org/gordo-siesta.jpg'
SHOTS = [
    dict(a=0, b=2.6, clip='gdeck.mp4', u0=0, v=.42, z=(1.15, 1.19), c=(.4, .75)),
    dict(a=2.6, b=5.6, foto=A4 + 'gordo-sonrie.jpg', z=(2.6, 2.7), c=(.57, .42)),
    # toma principal: la siesta en la entrada
    dict(a=5.6, b=D + .1, foto=SIESTA, z=(1.0, 1.06), c=(.42, .6), g=dict(w=.1)),
]
