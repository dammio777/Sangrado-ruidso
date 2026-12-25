# 4 · «Esa hora en que Santa Elena se pone azul (y la cabaña prende sus luces)»
from ritmo import *
MUS_OFF, p = rejilla('jazz', 88.0, 1); MUSICA = CAN + 'jazz.src'; D = p(24); FADE = 1.6
FRASE = ['Esa hora en que', 'Santa Elena', 'se pone azul']; LINEAS = [-1, p(1), p(2)]; FRASE_FIN = p(8); FIN = p(19.5); Y = 330; YNOTA = 400; TAMNOTA = 74
NOTAS = [dict(t=['(y la cabaña', 'prende sus luces)'], a=p(8), b=FIN)]
SHOTS = [
    dict(a=0, b=p(4), clip='seg2/azul-lenta.mp4', u0=.05, v=1.0, z=(1.12, 1.2), c=(.45, .42), g=dict(e=1.12, w=-.75, s=1.3, c=.05)),
    dict(a=p(4), b=p(8), clip='seg2/azul-lenta.mp4', u0=2.72, v=.93, z=(1.75, 1.85), c=(.66, .4), g=dict(e=1.12, w=-.75, s=1.3, c=.05)),
    dict(a=p(8), b=p(11), foto='ventana', z=(1.46, 1.56), c=(.42, .5), p=(18, 4)),
    dict(a=p(11), b=p(14), foto='lado', z=(1.14, 1.09), c=(.44, .5), p=(-16, 4)),
    dict(a=p(14), b=D + .1, foto='cabana', z=(1.02, 1.1), c=(.5, .6), p=(12, 4)),
]
