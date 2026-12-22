# Video 4 · «Gordo, el anfitrión de la montaña» (chat). Capa: v4-gordo-chat.html
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from comun import *
PAGE = 'v4-gordo-chat.html'
D = 23.6
MUSICA = A + 'voz-ca/musica-eleven-gordo.mp3'; MUS_OFF = 0.7
GRADO = dict(w=.28, s=1.05, c=.04)
DIA = dict(e=1.08, lift=.05, w=.38, s=1.12, c=.04)
SHOTS = [
    # gancho: Gordo en la puerta (foto 4K, Ken Burns); la cara queda en el tercio de arriba, libre del chat
    dict(a=0, b=5.6, foto=A + 'fotos-4k/gordo-puerta.jpg', z=(1.55, 1.30), c=(.52, .60), c1=(.5, .62), g=dict(w=.1)),
    # «vivo en una cabaña de madera»
    dict(a=5.6, b=8.4, foto=A + 'fotos-4k/cabana-atardecer.jpg', modo='tarjeta', z=(1.0, 1.06), c=(.5, .47), g=dict(e=1.06, lift=.05, w=.1)),
    # «¿cómo llego?» → la vía
    dict(a=8.4, b=10.7, clip='road.mp4', u0=4.0, v=1.0, z=(1.32, 1.42), c=(.45, .35), g=DIA),
    # el letrero
    dict(a=10.7, b=13.7, clip='sign.mp4', u0=.5, v=1.0, z=(1.0, 1.1), c=(.5, .45), g=DIA),
    # el sendero de bambú
    dict(a=13.7, b=16.4, clip='path.mp4', U=ramp([(.8, 1.0), (1.9, 2.6)], u0=6.0), mb=True, z=(1.0, 1.04), c=(.5, .5), g=DIA),
    # Gordo en la puerta
    dict(a=16.4, b=D + .1, foto=A + 'fotos-4k/gordo-sonrie.jpg', z=(1.45, 1.25), c=(.5, .64), c1=(.5, .62), g=dict(w=.1),
         bl=sube(19.6, 20.3, 9)),
]
WHIP = {8.4: 1, 10.7: -1, 13.7: 'arriba', 16.4: 1}
FLASH = [5.6]
LEAKS = [(0, 3, .25), (5.6, 7, .15), (16.4, 18, .15), (19.6, D, .25)]
SFX = [('ding', .15, .12), ('pop', 3.6), ('pop', 5.9), ('pop', 8.6, .12, 1200), ('pop', 10.9), ('pop', 13.9), ('pop', 16.6),
       ('whoosh', 5.6, .5, .18), ('whoosh', 8.4, .5, .2), ('whoosh', 10.7, .5, .2), ('whoosh', 13.7, .5, .2), ('whoosh', 16.4, .5, .2),
       ('campana', 19.8, .07)]
