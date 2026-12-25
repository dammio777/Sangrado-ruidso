# 1 · «Mi terapia de fin de semana es subir a Santa Elena (y terminar en Casa Amiga)» — caricias, camino verde, plantas y la puerta abierta
from ritmo import *
MUS_OFF, p = rejilla('rainbow', 161.5, 3); MUSICA = CAN + 'rainbow.src'; D = p(36); FADE = 1.3
FRASE = ['Mi terapia de', 'fin de semana', 'es subir a', 'Santa Elena']; LINEAS = [-1, p(1), p(2), p(3)]; FRASE_FIN = p(16); FIN = p(29)
NOTAS = [dict(t=['(y terminar en Casa Amiga)'], a=p(16), b=FIN)]; Y = 330; YNOTA = 400; TAMNOTA = 74
SHOTS = [
    dict(a=0, b=p(4), clip='seg/pet.mp4', u0=.35, v=.8, dy=.0, z=(1.05, 1.1), c=(.5, .6), g=dict(e=1.1, w=.35, s=1.06, lift=.04)),
    dict(a=p(4), b=p(8), clip='seg2/camino.mp4', u0=.5, v=1.0, z=(1.42, 1.5), c=(.5, .36), g=dict(e=1.16, w=.6, s=1.3, c=.06, cielo=1.0)),
    dict(a=p(8), b=p(12), foto='hocico', z=(1.03, 1.08), p=(22, 2)),
    dict(a=p(12), b=p(16), foto='hocico', z=(1.5, 1.42), c=(.5, .62), p=(-24, 4)),
    dict(a=p(16), b=D + .1, foto='puerta', z=(1.02, 1.16), c=(.5, .6), p=(14, 6), ac=.035),
]
