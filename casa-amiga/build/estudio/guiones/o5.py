# Orgánico 5 · «Cosas que solo encuentras subiendo a Santa Elena (y un malamute que te recibe)»
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from organico import *
PAGE = 'organico.html?v=5'; D = 13.4
SHOTS = [
    dict(a=0, b=1.6, clip='sille.mp4', u0=1.0, z=(1.0, 1.03), g=dict(e=1.12, lift=.05, w=.1)),
    dict(a=1.6, b=3.0, foto=M + 'fotos-1/04-retratos-perros-adoptame.webp', z=(1.06, 1.09), c=(.5, .45), g=dict(e=1.04, w=.12)),
    dict(a=3.0, b=4.4, foto=M + 'fotos-1/06-ilustraciones-abeja-orquidea-dientedeleon.jpg', z=(1.02, 1.05), g=dict(e=1.05, w=.12)),
    dict(a=4.4, b=5.9, foto=F9 + 'dragon.jpg', z=(1.0, 1.04), c=(.5, .5)),
    dict(a=5.9, b=7.4, foto=M + 'fotos-1/01-cafe-montana-frio-1.webp', z=(1.05, 1.08), g=dict(e=1.25, lift=.08, w=.1)),
    dict(a=7.4, b=D + .1, foto=CABANA, z=(1.5, 1.58), c=(.74, .7)),
]
