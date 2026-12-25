# 3 · «El verdadero jefe de Casa Amiga» — con su oficio en tres notas
from ritmo import *
MUS_OFF, p = rejilla('gordo3d-animaciones', .37, 0); MUSICA = VC + 'musica-eleven-gordo3d-animaciones.mp3'; D = p(30); FADE = 1.2
FRASE = ['El verdadero', 'jefe de', 'Casa Amiga']; LINEAS = [-1, p(1), p(2)]; FRASE_FIN = p(6); FIN = p(25); Y = 320; YNOTA = 400; TAMNOTA = 78; CIERRE = 'Ven a saludarlo'
NOTAS = [dict(t=['(recibe a las visitas)'], a=p(6), b=p(10)), dict(t=['(revisa la mercancía)'], a=p(10), b=p(14), y=1165), dict(t=['(vigila que todos', 'lo consientan)'], a=p(14), b=p(18)), dict(t=['(y toma la siesta', 'en la entrada)'], a=p(18), b=FIN)]
SHOTS = [
    dict(a=0, b=p(6), clip='seg2/g_saluda.mp4', u0=.1, v=1.0, dy=.2, z=(1.0, 1.04), g=dict(e=1.08, w=.15, s=1.05, lift=.05)),
    dict(a=p(6), b=p(10), foto='jefe', z=(1.03, 1.13), c=(.45, .62), p=(18, 5)),
    dict(a=p(10), b=p(14), foto='bulldog', z=(1.07, 1.02), p=(20, 6)),
    dict(a=p(14), b=p(18), clip='seg2/g_mira.mp4', u0=.02, v=.84, dy=.17, z=(1.0, 1.05), g=dict(e=1.08, w=.1, s=1.05, lift=.03)),
    dict(a=p(18), b=D + .1, foto='siesta', z=(1.02, 1.1), p=(14, 5)),
]
