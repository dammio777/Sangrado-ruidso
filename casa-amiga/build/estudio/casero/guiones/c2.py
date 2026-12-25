# 2 · «Necesitaba aire de montaña y un poquito de arte (y lo encontré en una cabaña de madera)»
from ritmo import *
MUS_OFF, p = rejilla('historia', 10.1, 0); MUSICA = VC + 'musica-eleven-historia.mp3'; D = p(32); FADE = 1.5
FRASE = ['Necesitaba', 'aire de montaña', 'y un poquito', 'de arte']; LINEAS = [-1, p(1), p(4), p(5)]; FRASE_FIN = p(14); FIN = p(26)
NOTAS = [dict(t=['(y lo encontré en una', 'cabaña de madera)'], a=p(14), b=FIN)]; Y = 1080; YNOTA = 1290; TAMNOTA = 74; SOMBRA = (1320, 330, .30)
SHOTS = [
    dict(a=0, b=p(4), foto='bambu', z=(1.03, 1.11), c=(.5, .6), p=(26, 4), ac=.05, g=dict(e=.97, cielo=1.1)),
    dict(a=p(4), b=p(9), clip='seg2/gatito.mp4', u0=0, v=.6, z=(1.3, 1.38), c=(.36, .74), g=dict(e=1.06, s=.98)),
    dict(a=p(9), b=p(14), clip='seg2/gatito.mp4', u0=1.0, v=.6, z=(1.72, 1.82), c=(.46, .7), g=dict(e=1.06, s=.98)),
    dict(a=p(14), b=D + .1, foto='noche', z=(1.12, 1.34), c=(.56, .36), c1=(.54, .41), p=(18, 6), ac=.04),
]
