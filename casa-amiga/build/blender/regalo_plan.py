# Arma la voz de Gordo para «El regalo para quien le habla a sus plantas» y el plan de tiempos (frases, boca,
# cambios de matera) que usan la escena 3D «regalo» (escena_regalo.py) y la página ca-regalo-plantas.html.
# La toma de ElevenLabs va ENTERA y seguida, tal como salió (voz_natural.py): no se parte en frases ni se cuadra
# con la música. Es el video el que sigue a la voz: cada matera entra un momentico antes de que Gordo la nombre.
# Lo único que se le hace al audio: silencio de entrada y de cola, tope a las pausas largas (MAX_PAUSA) y, solo en
# los dos cambios de escena (gancho -> materas y materas -> cierre), una pausa mínima (PAUSA_CAMBIO) si quedó más corta.
# Todo se ubica por PALABRAS (no por signos ni por segundos fijos): sirve igual con otra toma del mismo texto.
# Uso: python3 regalo_plan.py [toma.mp3|wav toma.json [carpeta_de_prueba]]      (sin argumentos: assets/voz-ca/gordo-regalo-dude.mp3/.json)
#   -> blender/regalo_plan.json · assets/voz-ca/gordo-regalo-voz.wav · assets/voz-ca/gordo-regalo-data.js (para la página)
#   con carpeta_de_prueba los tres archivos quedan allá y no se toca nada del proyecto.
import os, sys, json, math, subprocess
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__)); VC = os.path.join(AQUI, '..', 'assets', 'voz-ca')
sys.path.insert(0, AQUI)
from voz_natural import cargar, buscar, norm, boca_habla, guardar_wav, SR, FPS

ENTRADA, COLA, MAX_PAUSA = 0.30, 1.20, 0.58   # la cola deja ver el cierre completo (como antes: ~1.3 s después de la voz)
PAUSA_CAMBIO = 0.45                           # pausa mínima antes de «La Virgen…» y de «¿Cuál le regalas?» (0 = no tocar):
#                                               ahí Gordo se va de un sitio de la pantalla y aparece en otro
ANTES = 0.15                                  # la imagen cambia este tanto antes de que suene la primera palabra de su frase
MUSICA = os.path.join(VC, 'musica-eleven-regalo-calma-voz.mp3')

# subtítulos tal como se ven en pantalla (texto fijo); en la voz se ubican por sus palabras
SUB = ['¿Conoces a alguien que le habla a sus plantas?',
       '¡Tengo el regalo perfecto!',
       'La Virgen que cuida tus suculentas.',
       'El gato que se estira para florecer.',
       'Los bigotes más traviesos de la casa.',
       'El oso que abraza a tu cactus.',
       'Y el dragón guardián de tus plantitas.',
       '¿Cuál le regalas?',
       '¡Envíale este video!',
       'Te espero en Casa Amiga.']
MATERAS, CIERRE = range(2, 7), 7              # frases de las 5 materas · frase que abre el cierre

MP3 = sys.argv[1] if len(sys.argv) > 2 else os.path.join(VC, 'gordo-regalo-dude.mp3')
JAL = sys.argv[2] if len(sys.argv) > 2 else os.path.join(VC, 'gordo-regalo-dude.json')
PRUEBA = sys.argv[3] if len(sys.argv) > 3 else None
if PRUEBA: os.makedirs(PRUEBA, exist_ok=True)
sale = lambda carpeta, nombre: os.path.join(PRUEBA or carpeta, nombre)
avisos = []


def ubicar(pal):
    """Índice de la primera palabra de cada subtítulo dentro de la voz: deben ir seguidos y cubrirla toda."""
    idx, i = [], 0
    for s in SUB:
        try:
            k = buscar(pal, s, i)
        except KeyError:
            raise AssertionError('la toma no dice (o no en este orden): «%s». Desde ahí la voz dice: «%s»' % (s, ' '.join(p[0] for p in pal[i:i + 8]))) from None
        assert k == i, 'la toma trae palabras que no están en los subtítulos: «%s», antes de «%s»' % (' '.join(p[0] for p in pal[i:k]), s)
        idx.append(k); i = k + len([p for p in s.split() if norm(p)])
    assert i == len(pal), 'a la toma le sobran palabras al final: «%s»' % ' '.join(p[0] for p in pal[i:])
    return idx


def pausa_antes(v, I, k):
    """(inicio, fin) del silencio que hay justo antes de la frase k; None si Gordo la dice pegada a la anterior."""
    pal = v['palabras']; a, b = pal[I[k] - 1], pal[I[k]]
    c = [q for q in v['pausas'] if q[1] > (a[1] + a[2]) / 2 and q[0] < (b[1] + b[2]) / 2]   # entre la última palabra de la anterior y la primera de esta
    return max(c, key=lambda q: q[1] - q[0]) if c else None


# la toma entera; si en un cambio de escena la pausa natural quedó corta, se repite pidiéndola de PAUSA_CAMBIO
v = cargar(MP3, JAL, entrada=ENTRADA, cola=COLA, max_pausa=MAX_PAUSA)
I = ubicar(v['palabras'])
aj = {}
for k in (MATERAS[0], CIERRE):
    q = pausa_antes(v, I, k)
    if q is None:
        avisos.append('no hay silencio antes de «%s»: ese cambio de escena queda sin respiro' % SUB[k])
    elif PAUSA_CAMBIO and q[1] - q[0] < PAUSA_CAMBIO - 0.02:
        aj[SUB[k]] = PAUSA_CAMBIO
if aj:
    try:
        v = cargar(MP3, JAL, entrada=ENTRADA, cola=COLA, max_pausa=MAX_PAUSA, ajustes=aj)
    except AssertionError as e:
        avisos.append('no se pudo dar la pausa de cambio de escena (%s): quedan las pausas naturales' % e); aj = {}
# la alineación a veces arranca una palabra dentro del silencio de antes (sobre todo con ¿ ¡) o la alarga dentro del de
# después: se acota para que la boca y las burbujas no se adelanten ni se queden pegadas (con esta toma casi no cambia nada)
pal = [list(p) for p in v['palabras']]
for p0, p1 in v['pausas']:
    for w in pal:
        if p0 < w[1] < p1: w[1] = round(max(w[1], p1 - 0.18), 3)
        if p0 < w[2] < p1: w[2] = round(max(w[1], min(w[2], p0 + 0.22)), 3)
v['palabras'] = pal
assert all(a[1] <= a[2] + 1e-6 and a[2] <= b[1] + 0.05 for a, b in zip(pal, pal[1:])), 'la alineación de la toma trae tiempos desordenados'

# duración en cuadros enteros (el silencio que falte se agrega a la cola)
n = int(math.ceil(v['dur'] * FPS - 1e-6)); dur = round(n / FPS, 4)
y = np.concatenate([v['y'], np.zeros(max(0, int(round(dur * SR)) - len(v['y'])))])

# frases: el texto fijo de SUB con el tiempo de cada palabra en la voz (para las burbujas)
frases = []
for sub, i in zip(SUB, I):
    ws = [[w, pal[i + j][1], pal[i + j][2]] for j, w in enumerate(p for p in sub.split() if norm(p))]
    frases.append(dict(texto=sub, t0=ws[0][1], t1=ws[-1][2], palabras=ws))
# suena / calla: cuándo empieza y cuándo acaba de SONAR cada frase (bordes de los silencios; la alineación es menos fina)
pausa = [None] + [pausa_antes(v, I, k) for k in range(1, len(SUB))]
for k, f in enumerate(frases):
    f['suena'] = pausa[k][1] if pausa[k] else f['t0']
    f['calla'] = pausa[k + 1][0] if k + 1 < len(SUB) and pausa[k + 1] else f['t1']


def cambio(k):
    """Cuándo cambia la imagen para la frase k: ANTES s antes de que suene; si la pausa es corta se corre para no pisar
    el final de la frase anterior, pero nunca queda a menos de 0.10 s de la voz."""
    suena, calla = frases[k]['suena'], frases[k - 1]['calla']
    return round(min(suena - 0.10, max(suena - ANTES, calla + 0.15)), 3)


materas = [cambio(k) for k in MATERAS]                # entra cada matera; la primera cierra el gancho
fin = cambio(CIERRE)                                  # entra el cierre
for k in list(MATERAS) + [CIERRE]:
    if frases[k]['suena'] - frases[k - 1]['calla'] < 0.25:
        avisos.append('casi no hay pausa antes de «%s»: la imagen cambia encima de la voz' % SUB[k])

# lo que tiene que caber
assert materas[0] >= 3.0, 'el gancho queda muy corto (%.2f s): el titular no alcanza a leerse antes de la 1.ª matera' % materas[0]
for j, (a, b) in enumerate(zip(materas, materas[1:] + [fin])):
    assert b - a >= 1.2, 'la matera %d queda muy poco en pantalla (%.2f s): «%s»' % (j + 1, b - a, SUB[MATERAS[j]])
assert frases[CIERRE + 1]['t0'] - 0.15 >= fin + 0.3, 'el cierre no cabe: «%s» llega antes de que entre «%s»' % (SUB[CIERRE + 1], SUB[CIERRE])
assert dur >= frases[-1]['t0'] + 0.75 + 0.8, 'el cierre no alcanza a verse completo: falta cola después de «%s»' % SUB[-1]
try:
    dm = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', MUSICA], capture_output=True, text=True).stdout)
    if dur > dm:
        avisos.append('la música (%.2f s) es más corta que el video (%.2f s)' % (dm, dur))
except ValueError:
    avisos.append('no pude medir la música: ' + MUSICA)

# boca: los huecos cortos entre dos palabras seguidas se tapan; si no, la boca da un brinco de 1 a 6 cuadros en mitad de la frase
pb = [list(p) for p in pal]
for a, b in zip(pb, pb[1:]):
    if b[1] - a[2] < 0.25: a[2] = b[1]
boca, habla = boca_habla(y, dur, pb)
assert len(boca) == n
guardar_wav(y, sale(VC, 'gordo-regalo-voz.wav'))
plan = dict(dur=dur, fps=FPS, toma=os.path.basename(MP3), frases=frases, materas=materas, fin=fin,
            pausas=[[a, b] for a, b in v['pausas']])
json.dump(dict(plan, boca=boca, habla=habla), open(sale(AQUI, 'regalo_plan.json'), 'w'), ensure_ascii=False)
open(sale(VC, 'gordo-regalo-data.js'), 'w').write('window.REGALO=' + json.dumps(plan, ensure_ascii=False, separators=(',', ':')) + ';\n')

print('toma', os.path.basename(MP3), '· duración', dur, 's ·', n, 'cuadros · 1.ª matera', materas[0], '· cierre', fin)
print('pausas:', ' '.join('%.2f' % (b - a) for a, b in v['pausas']), '· ajustadas:', ', '.join('«%s» %.2f' % (s, t) for s, t in aj.items()) or 'ninguna')
print(' pausa  cambio   suena  calla  frase      (pausa = silencio antes de la frase · cambio = entra su imagen)')
cam = {k: materas[j] for j, k in enumerate(MATERAS)}; cam[CIERRE] = fin
for k, f in enumerate(frases):
    print('%6s  %6s  %6.2f %6.2f  %s' % ('%.2f' % (pausa[k][1] - pausa[k][0]) if pausa[k] else '-', '%.2f' % cam[k] if k in cam else '',
                                         f['suena'], f['calla'], f['texto']))
print('Gordo 3D: piensa 0.00 · feliz %.2f · muestra %.2f · saluda %.2f' % (frases[1]['t0'] - 0.15, materas[0] - 0.10, fin - 0.05))
for a in avisos: print('AVISO:', a)
