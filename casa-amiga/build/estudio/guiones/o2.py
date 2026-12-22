# Orgánico 2 · «Necesitaba aire de montaña y un poquito de arte (lo encontré en una cabaña de madera)»
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from organico import *
PAGE = 'organico.html?v=2'; D = 13.4
SHOTS = [
    dict(a=0, b=1.6, clip='duskpath.mp4', u0=2.5, z=(1.06, 1.1), g=DUSK),
    dict(a=1.6, b=3.1, foto=M + 'fotos-1/06-ilustraciones-abeja-orquidea-dientedeleon.jpg', z=(1.02, 1.05), g=dict(e=1.05, w=.12)),
    dict(a=3.1, b=4.6, foto=F7 + 'IMG-20261206-WA0028.jpg', z=(1.04, 1.07), c=(.5, .42), g=dict(w=.12)),
    dict(a=4.6, b=6.2, foto=F9 + 'hocico.jpg', z=(1.0, 1.04), c=(.5, .55)),
    # toma principal: la pared de madera con la ventana de matas y la puerta de vidrio (cuadro del clip 174303)
    dict(a=6.2, b=D + .1, foto=A + 'fotos-org/ventana-lado.jpg', z=(1.0, 1.06), c=(.5, .5), g=DUSK),
]
