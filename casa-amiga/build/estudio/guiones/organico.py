# Base de los videos «orgánicos» (estilo casero): tomas reales con cortes secos, una frase en amarillo y nada más.
# Sin barridos, sin destellos, sin luces de colores, sin música (la música se pone en Instagram).
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from comun import *
MUSICA = None; MUS_OFF = 0
BASE_LEAK = 0; LEAKS = []; WHIP = {}; PUNCH = []; FLASH = []; SFX = []
VINETA = .08
GRADO = dict(w=.18, s=1.03, c=.03)
DUSK = dict(e=1.28, gam=.88, lift=.10, w=.35, s=1.05)
DIA = dict(e=1.08, lift=.05, w=.38, s=1.12, c=.04)
A4 = A + 'fotos-4k/'
F7 = M + 'fotos-7-drive-dic/'
F9 = M + 'fotos-9-materas-azul/'
CABANA = A4 + 'cabana-atardecer.jpg'
