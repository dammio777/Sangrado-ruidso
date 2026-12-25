# «El que atiende es él» · tomas reales de Gordo en la cabaña. Los tiempos van en pulsos de la canción (p).
import os; S = os.environ.get('TOMAS', '/tmp/claude-0/s/793906176791/scratchpad'); N = S + '/v2/rescate/nit/'; A = S + '/v2/rescate/aud/'
MUSICA, REJILLA = S + '/mus/lovely.src', (S + '/mus/lovely.json', .2, 0)
PUERTA = dict(e=1.06, w=.2, s=1.07)
TOMAS = [   # hasta qué pulso, archivo, rec = centro x, borde de arriba y alto (en fracción), u0 = desde qué segundo, v = velocidad
    dict(h=6,  clip=N + 'gordo-puerta-sonrie-fondo.mp4', pts=N + 'gordo-puerta-sonrie.json', rec=(.425, .150, .82), u0=0, v=.95, g=PUERTA),
    dict(h=11, clip=N + 'gordo-puerta-2-fondo.mp4', pts=N + 'gordo-puerta-2.json', rec=(.450, .0, 1.0), u0=.25, v=1, g=PUERTA),
    dict(h=16, clip=N + 'gordo-bulldog-negro.mp4', pts=N + 'gordo-bulldog-negro.json', rec=(.632, .015, .975), u0=.0, v=1, g=dict(e=1.03, w=.05)),
    dict(h=20, foto=S + '/vivas/gato', g=dict(e=1.02)),
    dict(h=28, clip=S + '/seg/pet.mp4', rec=(.5, 0, 1), u0=.10, v=1, g=dict(e=1.06, w=.22, s=1.08)),
    dict(h=33, clip=S + '/dl/163148.mp4', corte='1125:2000:1090:160', rec=(.5, 0, 1), u0=.0, u1=.95, v=.36, g=dict(e=1.06, w=.22, s=1.08)),
    dict(h=38, clip=N + 'gordo-puerta-1-fondo.mp4', pts=N + 'gordo-puerta-1.json', rec=(.500, .0, 1.0), u0=.1, v=1, g=PUERTA),
    dict(h=45, foto=S + '/vivas/cabana', z=1.02, cx=.0, g=dict(e=1.12, gam=.84, s=.94)),
]
TEXTOS = [
    dict(l=['En esta galería', 'el que atiende es él'], y=300, t=94),
    dict(l=['Te recibe', 'en la puerta'], y=300),
    dict(l=['Te muestra las materas'], y=645, t=80),
    dict(l=['Vende hasta', 'las de gato'], y=300, sombra=.32),
    dict(l=['Y cobra', 'en caricias'], y=300, sombra=.36),
    dict(l=['Eso sí,', 'trabaja durísimo'], y=300),
    dict(l=['Se llama Gordo.', 'Ven a saludarlo'], y=300),
    dict(l=['Casa Amiga'], y=212, t=112, s=['Galería de arte y diseño', 'Vereda El Placer, Santa Elena', 'Guárdalo para cuando subas'], pide=1),
]
AUDIO = [   # sonido real de las tomas (respiración de Gordo y ambiente), sin voces: archivo, desde qué segundo, cuánto dura, en qué pulso entra, volumen
    dict(f=A + 'gordo-puerta-sonrie-48.wav', u0=.25, d=2.4, p=0, lufs=-28), dict(f=A + 'gordo-bulldog-negro-48.wav', u0=.3, d=2.3, p=11, lufs=-24), dict(f=A + 'pet-48.wav', u0=.45, d=3.8, p=20, lufs=-31),
]
