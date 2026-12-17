# Arma la pista de voz de «Gordo se presenta» y el plan de tiempos que usan la animación 3D y la página.
# Uso: python3 voz_plan.py <voz.mp3> <voz.json (alineación de ElevenLabs)> <salida.wav>
# La voz va ENTERA y seguida, tal como salió de ElevenLabs (voz_natural.py): no se parte en frases ni se le
# meten silencios. Es Gordo el que sigue a la voz: actúa MIENTRAS habla. Solo se estiran un pelito tres
# silencios (aullido, baile, siesta) y se recortan los que pasen de MAX_PAUSA.
# Todo se ubica por PALABRAS (no por signos ni por segundos): sirve con cualquier toma que diga lo mismo.
# Deja: blender/voz_gordo.json y assets/gordo3d-voz-data.js (lo mismo, para la página).
import sys, os, json
import numpy as np
from voz_natural import cargar, buscar, tiempo, norm, palabras_de, boca_habla, guardar_wav, SR, FPS, HOP, WIN

AQUI = os.path.dirname(os.path.abspath(__file__))
ENTRADA = 1.62          # Gordo entra caminando antes de hablar
COLA = 2.15             # cierre con el logo (desde que termina la voz)
MAX_PAUSA = 0.55        # ningún silencio natural queda más largo que esto
# los tres momentos de «show»: silencio (s) que queda ANTES de la frase (máximo 0.9)
AJUSTES = {'También bailo': 0.75,           # aúlla
           'Me siento a esperarte': 0.75,   # sigue bailando
           '¿Vienes a conocerme?': 0.80}    # duerme
# guion: lo que sale en los globos. La toma debe decir estas mismas palabras, en este orden (los signos no importan)
FRASES = ['¡Hola!', 'Yo soy Gordo, el anfitrión de Casa Amiga.', 'Soy un malamute de Alaska.', '¡Mírame bien!',
          'Aquí te muestro arte, diseño y marcas locales.', 'Me pongo feliz cuando llegas.', 'Me sorprendo con cada pieza nueva.',
          'A veces me quedo pensando...', 'A veces me da pena.', 'Y me pongo triste cuando te vas.', 'Pero se me pasa cantando.',
          'También bailo.', 'Me siento a esperarte.', 'Y hago mi siesta.', '¿Vienes a conocerme?',
          'Te espero en Casa Amiga, en Santa Elena.']
CLAVES = ['el anfitrión', 'arte', 'diseño', 'marcas', 'siesta', 'en Santa Elena']
VUELTA = 1.70           # lo que dura la vuelta completa si la voz no da para más
# lo mínimo que debe durar cada tramo para que su animación se entienda
MINIMO = dict(saluda=1.0, yo=1.6, vuelta=1.4, muestra=0.6, senala=0.8, feliz=1.3, sorpresa=0.9, piensa=0.9, timido=0.9, triste=0.9,
              anima=0.45, aullido=0.9, baila=1.2, sentado=1.0, dormido=0.9, guino=0.9)

mp3, jal, out = sys.argv[1:4]
assert all(0 < s <= 0.9 for s in AJUSTES.values()) and len(AJUSTES) <= 3, 'solo se pueden estirar tres silencios, y máximo a 0.9 s'

# ---- cada frase del guion, ubicada por sus palabras (se revisa antes de tocar el audio, para avisar claro si la toma dice otra cosa)
_al = json.load(open(jal))
P = palabras_de(_al.get('alignment', _al))
frases, i = [], 0
for texto in FRASES:
    n = len([p for p in texto.split() if norm(p)])
    try:
        j = buscar(P, texto, i)
    except KeyError:
        j = -1
    assert j == i, 'la voz no dice el guion: se esperaba «%s» y viene «%s»' % (texto, ' '.join(p[0] for p in P[i:i + n]))
    frases.append(dict(texto=texto, i=i, n=n))
    i += n
assert i == len(P), 'a la voz le sobran palabras al final: ' + ' '.join(p[0] for p in P[i:])

v = cargar(mp3, jal, entrada=ENTRADA, cola=COLA - 0.15, max_pausa=MAX_PAUSA, ajustes=AJUSTES)   # cargar ya deja 0.15 s tras la voz
P, pausas = v['palabras'], v['pausas']                          # las mismas palabras, ya con los tiempos de la pista final
dur = float(np.ceil(v['dur'] * 20 - 1e-6) / 20)                 # se redondea hacia arriba con silencio al final
y = np.concatenate([v['y'], np.zeros(max(0, int(round(dur * SR)) - len(v['y'])))])

# dónde suena de verdad cada frase (por volumen): la alineación de ElevenLabs a veces se corre hacia el silencio
env = np.array([np.sqrt(np.mean(y[k:k + WIN] ** 2)) for k in range(0, len(y) - WIN, HOP)])
voz = env > v['umbral']
ix = lambda t: int(min(len(voz) - 1, max(0, round((t - WIN / SR / 2) * SR / HOP))))


def empieza(t0, t1):
    """Primer instante con voz de una palabra que según la alineación va de t0 a t1."""
    k = ix(t0)
    if voz[k]:                                   # ya suena: se devuelve un pelito, hasta donde empezó (si empezó ahí cerca)
        j = k
        while j > 0 and voz[j - 1] and (k - j) * HOP / SR < 0.08:
            j -= 1
        return j * HOP / SR if (j == 0 or not voz[j - 1]) else t0
    on = np.nonzero(voz[k:ix(t1) + 1])[0]
    return (k + on[0]) * HOP / SR if len(on) else t0


def termina(t0, t1):
    """Último instante con voz de una palabra que según la alineación va de t0 a t1."""
    k = ix(t1)
    if voz[k]:                                   # todavía suena: se sigue un pelito, hasta donde calle
        j = k
        while j + 1 < len(voz) and voz[j + 1] and (j - k) * HOP / SR < 0.15:
            j += 1
        return j * HOP / SR + WIN / SR if (j + 1 == len(voz) or not voz[j + 1]) else t1
    on = np.nonzero(voz[ix(t0):k + 1])[0]
    return (ix(t0) + on[-1]) * HOP / SR + WIN / SR if len(on) else t1


for k, f in enumerate(frases):
    a, b = P[f['i']], P[f['i'] + f['n'] - 1]
    f['t0'] = round(max(empieza(a[1], a[2]), frases[k - 1]['t1'] if k else 0.0), 3)
    f['t1'] = round(max(termina(b[1], b[2]), f['t0'] + 0.05), 3)


def fr(ini):
    return next(f for f in frases if f['texto'].startswith(ini))


def tw(frase, fin=False):
    """Segundo en que empieza (o termina) una palabra o grupo de palabras."""
    return tiempo(P, frase, fin=fin)


claves = {c: round(tw(c), 3) for c in CLAVES}

# ---- boca: qué tan abierta en cada cuadro (0..1) según el volumen; habla: 1 mientras dice una frase (como siempre)
# entre frase y frase la boca es la de la animación (aullido, sueño...); en las comas de una frase se queda cerrada
boca, _ = boca_habla(y, dur, P)
habla = [0] * len(boca)
for f in frases:
    for q in range(max(0, int((f['t0'] - 0.03) * FPS)), min(len(habla), int((f['t1'] + 0.06) * FPS) + 1)):
        habla[q] = 1
boca = [b * h for b, h in zip(boca, habla)]

# ---- tramos de animación: cada uno empieza con (o un pelito antes de) las palabras que lo nombran y dura hasta el siguiente
t_vuelta = fr('¡Mírame')['t0'] - 0.05            # da la vuelta mientras dice «¡Mírame bien!» y en el silencio que sigue
t_muestra = min(max(tw('muestro') - 0.10, t_vuelta + VUELTA), claves['arte'] - 0.08)
tramos = [('entra', 0.0), ('saluda', fr('¡Hola')['t0'] - 0.12), ('yo', claves['el anfitrión'] - 0.05),
          ('vuelta', t_vuelta), ('muestra', t_muestra), ('senala', claves['diseño'] + 0.15),
          ('feliz', fr('Me pongo feliz')['t0'] - 0.12), ('sorpresa', fr('Me sorprendo')['t0'] - 0.10),
          ('piensa', fr('A veces me quedo')['t0'] - 0.08), ('timido', fr('A veces me da')['t0'] - 0.08),
          ('triste', fr('Y me pongo triste')['t0'] - 0.08), ('anima', fr('Pero se me pasa')['t0'] - 0.10),
          ('aullido', max(tw('cantando') - 0.05, fr('Pero se me pasa')['t1'] - 0.40)),   # levanta la cabeza terminando de decir «cantando» y aúlla en el silencio
          ('baila', fr('También bailo')['t0'] - 0.15),      # baila mientras lo dice y sigue en el silencio
          ('sentado', fr('Me siento')['t0'] - 0.12),
          ('dormido', claves['siesta'] + 0.10),             # se queda dormido diciendo «siesta»
          ('guino', fr('¿Vienes')['t0'] - 0.20),            # despierta de un brinco y pregunta
          ('final', fr('Te espero')['t0'] - 0.12)]
tramos = [dict(n=n, t0=round(t0, 3), t1=round(t1, 3)) for (n, t0), (_, t1) in zip(tramos, tramos[1:] + [('fin', dur)])]
for s in tramos:
    assert s['t1'] - s['t0'] >= MINIMO.get(s['n'], 0.3), \
        'el tramo «%s» queda de %.2f s y necesita %.2f: la voz va muy rápido ahí' % (s['n'], s['t1'] - s['t0'], MINIMO.get(s['n'], 0.3))
tr = {s['n']: s for s in tramos}
# los tres momentos de «show» necesitan su ratico sin voz
for nombre, frase, falta in (('aullido', 'Pero se me pasa', 0.50), ('baila', 'También bailo', 0.45), ('dormido', 'Y hago', 0.50)):
    libre = tr[nombre]['t1'] - fr(frase)['t1']
    assert libre >= falta, 'a «%s» le quedan %.2f s sin voz y necesita %.2f: revisar AJUSTES' % (nombre, libre, falta)
for a, b in pausas[:]:
    assert b - a <= 0.9 + 1e-3, 'quedó un silencio de %.2f s en %.2f' % (b - a, a)

# parpadeos (solo se ven con los ojos abiertos), amarrados a palabras
parpadeos = [round(t, 3) for t in (tw('Casa Amiga') - 0.03, tw('malamute') + 0.20, claves['arte'] - 0.15, claves['marcas'] + 0.05,
                                   tw('Te espero', fin=True) + 0.05)]

guardar_wav(y, out)
plan = dict(dur=dur, fps=FPS, frases=[dict(texto=f['texto'], t0=f['t0'], t1=f['t1']) for f in frases], claves=claves, tramos=tramos,
            parpadeos=parpadeos, boca=boca, habla=habla)
json.dump(plan, open(os.path.join(AQUI, 'voz_gordo.json'), 'w'), ensure_ascii=False)
open(os.path.join(AQUI, '..', 'assets', 'gordo3d-voz-data.js'), 'w').write('window.VOZ=' + json.dumps(plan, ensure_ascii=False, separators=(',', ':')) + ';\n')

print('duración %.2f s · %d cuadros · umbral %.4f' % (dur, len(boca), v['umbral']))
for k, f in enumerate(frases):
    print(' %6.2f - %6.2f  %s%s' % (f['t0'], f['t1'], f['texto'], '   (silencio antes: %.2f)' % (f['t0'] - frases[k - 1]['t1']) if k else ''))
print('silencios (>= 0.12 s):', ' '.join('%.2f@%.2f' % (b - a, a) for a, b in pausas),
      '· total %.1f s de %.1f s de voz' % (sum(b - a for a, b in pausas), frases[-1]['t1'] - frases[0]['t0']))
print(claves)
print(' '.join('%s %.2f(%.2f)' % (t['n'], t['t0'], t['t1'] - t['t0']) for t in tramos))
print('parpadeos', parpadeos)
