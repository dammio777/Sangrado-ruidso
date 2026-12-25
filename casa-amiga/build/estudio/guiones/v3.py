# Video 3 · «3 razones para subir a Santa Elena». Capa: v3-razones.html
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from comun import *
PAGE = 'v3-razones.html'
D = 24.5
MUSICA = A + 'voz-ca/musica-eleven-gordo3d-voz.mp3'; MUS_OFF = 0.0
GRADO = dict(w=.28, s=1.06, c=.05)
DIA = dict(e=1.08, lift=.05, w=.38, s=1.12, c=.04)
F7 = M + 'fotos-7-drive-dic/'
SHOTS = [
    # gancho: la vía con montañas al fondo
    dict(a=0, b=2.6, clip='road.mp4', u0=1.0, v=1.0, z=(1.45, 1.32), c=(.42, .34), c1=(.48, .36), g=DIA),
    # la vía en Santa Elena (día nublado)
    dict(a=2.6, b=5.0, clip='road2.mp4', u0=2.0, v=1.2, z=(1.0, 1.08), c=(.5, .45), g=DIA),
    # 1 · aire de montaña: bambú y cielo, camino de bambú, paisaje
    dict(a=5.0, b=6.9, foto=M + 'zip-montaje/montaje-03.jpg', z=(1.05, 1.16), c=(.5, .42), g=dict(w=.15, s=1.08)),
    dict(a=6.9, b=8.7, clip='path.mp4', u0=1.0, v=1.4, mb=True, z=(1.0, 1.05), c=(.5, .5), g=DIA),
    dict(a=8.7, b=10.4, foto=M + 'zip-montaje/montaje-17.jpg', modo='tarjeta', z=(1.0, 1.06), c=(.5, .46), g=dict(w=.15, s=1.06)),
    # 2 · arte y diseño local
    dict(a=10.4, b=11.8, foto=M + 'fotos-1/04-retratos-perros-adoptame.webp', z=(1.12, 1.03), c=(.5, .45), g=dict(e=1.04, w=.15)),
    dict(a=11.8, b=13.1, foto=M + 'fotos-1/06-ilustraciones-abeja-orquidea-dientedeleon.jpg', z=(1.04, 1.12), c=(.45, .45), g=dict(e=1.06, w=.15)),
    dict(a=13.1, b=14.5, foto=M + 'fotos-1/01-cafe-montana-frio-1.webp', z=(1.12, 1.04), c=(.3, .5), g=dict(w=.12)),
    dict(a=14.5, b=15.9, foto=F7 + '20261206_180248.jpg', z=(1.04, 1.14), c=(.45, .5), g=dict(w=.12)),
    # 3 · Gordo te recibe
    dict(a=15.9, b=18.4, foto=A + 'fotos-4k/gordo-sonrie.jpg', z=(1.6, 1.4), c=(.5, .5), c1=(.5, .55), g=dict(w=.1)),
    dict(a=18.4, b=20.9, foto=A + 'fotos-4k/gordo-puerta.jpg', z=(1.40, 1.25), c=(.55, .5), g=dict(w=.1)),
    # cierre: la cabaña iluminada
    dict(a=20.5, b=D + .1, clip='duskpath.mp4', u0=22.0, v=.5, z=(1.06, 1.0), c=(.5, .5), g=dict(e=1.28, gam=.88, lift=.10, w=.35, s=1.05),
         bl=sube(20.6, 21.3, 10)),
]
WHIP = {2.6: 1, 6.9: -1, 8.7: 1, 15.9: 'arriba', 18.4: 1}
PUNCH = [5.0, 10.4, 11.8, 13.1, 14.5]
FLASH = [5.0, 10.4, 15.9]
LEAKS = [(0, 2.5, .2), (5, 6.5, .15), (15.9, 17.5, .2), (20.6, D, .25)]
SFX = [('pop', .25, .12), ('whoosh', 2.6), ('pop', 2.75, .1), ('golpe', 5.0, .25), ('whoosh', 6.9, .5, .2), ('whoosh', 8.7, .5, .2),
       ('golpe', 10.4, .25), ('tap', 11.8, .1), ('tap', 13.1, .1), ('tap', 14.5, .1), ('golpe', 15.9, .25), ('whoosh', 15.9, .5, .2),
       ('whoosh', 18.4, .5, .18), ('campana', 20.9, .07)]
