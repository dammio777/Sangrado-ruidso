# 5 · «Cosas que solo encuentras subiendo a Santa Elena» — una cosa por compás, cada una con su nota
from ritmo import *
MUS_OFF, p = rejilla('lovely', 122.0, 2); MUSICA = CAN + 'lovely.src'; D = p(34); FADE = 1.4
FRASE = ['Cosas que solo', 'encuentras subiendo', 'a Santa Elena']; LINEAS = [-1, p(1), p(2)]; TAM = 108; FRASE_FIN = p(20); FIN = p(29); Y = 300; YNOTA = 660; TAMNOTA = 62
NOTAS = [dict(t=['(un silletero con suculentas)'], a=p(3), b=p(6)), dict(t=['(una matera que se estira)'], a=p(6), b=p(9)), dict(t=['(un dragón muy tranquilo)'], a=p(9), b=p(12)), dict(t=['(tu mascota, a lápiz)'], a=p(12), b=p(16)), dict(t=['(café de la montaña)'], a=p(16), b=p(20)), dict(t=['(y un malamute', 'que te recibe)'], a=p(20), b=FIN, y=360)]
SHOTS = [
    dict(a=0, b=p(6), clip='seg2/sille.mp4', u0=.1, v=.85, dy=.2, z=(1.0, 1.05), g=dict(e=1.2, w=.2, s=1.08, fondo=(104, 66, 40))),
    dict(a=p(6), b=p(9), foto='gato', z=(1.03, 1.09), p=(22, 4)),
    dict(a=p(9), b=p(12), foto='dragon', z=(1.09, 1.03), p=(-22, 4)),
    dict(a=p(12), b=p(16), foto='pug', z=(1.03, 1.09), p=(18, 4), g=dict(e=1.12, w=.2)),
    dict(a=p(16), b=p(20), foto='cafe', z=(1.08, 1.03), p=(-20, 4)),
    dict(a=p(20), b=D + .1, clip='seg2/g_llega.mp4', u0=.05, v=.8, dy=.12, z=(1.0, 1.03), g=dict(e=1.08, w=.1, s=1.05, lift=.03)),
]
