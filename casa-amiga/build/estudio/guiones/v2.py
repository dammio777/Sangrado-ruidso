# Video 2 · «Así cae la tarde en Santa Elena». Capa: v2-tarde.html
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from comun import *
PAGE = 'v2-tarde.html'
D = 21.0
MUSICA = A + 'voz-ca/musica-eleven-regalo-calma.mp3'; MUS_OFF = 0.0; MUS_FADE = 2.4
GRADO = dict(w=.25, s=1.04, c=.03)
DUSK = dict(e=1.28, gam=.88, lift=.10, w=.35, s=1.05)
BASE_LEAK = .14
SHOTS = [
    # camino de bambú al atardecer, la cabaña al fondo (desde el cuadro 0)
    dict(a=0, b=4.0, clip='duskpath.mp4', u0=8.5, v=.75, z=(1.18, 1.06), c=(.58, .46), g=DUSK),
    # la vía con el poste de luz encendido
    dict(a=3.5, b=7.6, clip='duskroad.mp4', u0=4.5, v=.8, z=(1.0, 1.08), c=(.5, .42), g=DUSK),
    # caminando hacia la cabaña iluminada: rampa suave hasta la ventana
    dict(a=7.1, b=11.0, clip='duskpath.mp4', u0=12.0, v=1.0, z=(1.0, 1.06), c=(.5, .5), g=DUSK),
    # la ventana iluminada y la puerta abierta (fundido)
    dict(a=10.6, b=14.6, clip='duskpath.mp4', u0=21.5, v=.68, z=(1.08, 1.0), c=(.5, .5), g=DUSK),
    # la cabaña de noche con Gordo en la entrada (foto en tarjeta)
    dict(a=14.1, b=17.6, foto=A + 'fotos-4k/cabana-atardecer.jpg', modo='tarjeta', z=(1.0, 1.05), c=(.5, .47), g=dict(e=1.06, lift=.05, w=.1)),
    # cierre sobre Gordo en la puerta, de noche
    dict(a=17.1, b=D + .1, foto=A + 'fotos-4k/gordo-noche.jpg', z=(1.15, 1.04), c=(.5, .6), g=dict(e=1.12, lift=.06, w=.2),
         bl=sube(17.3, 18.1, 9)),
]
LEAKS = [(0, 3.5, .2), (7.5, 9.5, .12), (14.2, 16, .15), (17.4, D, .25)]
SFX = [('campana', 4.0, .05, 987.77), ('campana', 7.5, .05, 1174.66), ('campana', 11.2, .05, 1318.5), ('campana', 14.6, .05, 1567.98), ('campana', 17.9, .07)]
