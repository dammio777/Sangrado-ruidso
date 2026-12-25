# Arma la voz de Gordo para «La cabaña escondida» (ca-escondida.html) y el plan de tiempos que usan la escena 3D
# «cabana» (escena_cabana.py: tramos de animación y boca) y la página (palabras, cortes, tomas de video).
# La toma de ElevenLabs va ENTERA y seguida, tal como salió (voz_natural.py): no se parte en frases ni se le quitan
# las pausas. Es el video el que sigue a la voz: cada corte y cada animación de Gordo va amarrado a una PALABRA
# (no a signos ni a segundos fijos), así que sirve igual con otra toma del mismo texto.
# Lo único que se le hace al audio: silencio de entrada y de cola, y tope a las pausas largas (MAX_PAUSA).
# Uso: python3 cabana_plan.py [toma.mp3 toma.json [carpeta_de_prueba]]
#   -> assets/voz-ca/gordo-escondida-voz.wav · blender/cabana_plan.json · assets/voz-ca/gordo-escondida-data.js (para la página)
#   con carpeta_de_prueba los tres archivos quedan allá y no se toca nada del proyecto.
import os, sys, json, math
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__)); VC = os.path.join(AQUI, '..', 'assets', 'voz-ca')
C4 = os.path.join(AQUI, '..', 'assets', 'clips-4k')
sys.path.insert(0, AQUI)
from voz_natural import cargar, buscar, norm, boca_habla, guardar_wav, SR, FPS

ENTRADA, MAX_PAUSA = 0.35, 0.45
COLA = 0.90                                   # video después de la última palabra (como antes: la burbuja se desvanece en esos 0.9 s)

# textos tal como se ven en pantalla (fijos); en la voz se ubican por sus palabras
TITULAR = 'Te llevo a una joya escondida en Santa Elena.'          # la primera frase va como titular grande
SUB = [['Subes por la montaña,', '🌲'], ['sigues el letrero...', ''], ['y al final del camino,', ''], ['lejos del ruido,', '🌿'],
       ['aparece Casa Amiga:', '🏡'], ['una galería de arte y diseño.', '🎨'], ['¡Y aquí te espero yo!', '🐾'],
       ['Guarda este video', '🔖'], ['para tu próximo plan.', '']]   # burbujas: [texto, emoji]
# cortes de la página: nombre, burbuja con la que entra, cuánto antes de su primera palabra
CORTES = [['ruta', 0, .12], ['letrero', 1, .10], ['camino', 2, .12], ['cabana', 4, .05], ['arte', 5, .10], ['gordo', 6, .10], ['fin', 7, .14]]
PILDORA = 8                                   # burbuja con la que sube la 2.ª píldora del cierre («Guárdalo para tu próximo plan»)

# tomas de video (cuadros JPG a 30 por segundo en assets/clips-4k): toma, corte en que entra, corte en que sale,
# cuadro en que se prefiere arrancar, cuadro más temprano en que puede arrancar (ruta-2: antes el letrero se sale del encuadre)
TOMAS = [['llegada-dia', None, 'ruta', 5, 1], ['ruta-1', 'ruta', 'letrero', 8, 1], ['ruta-2', 'letrero', 'camino', 40, 20], ['ruta-3', 'camino', 'cabana', 8, 1]]
XF, TAPA, FPS_TOMA = 0.14, 0.02, 30           # como en la página: cada toma entra XF antes de su corte y la siguiente la tapa del todo TAPA después
VEL_MIN = 0.70                                # una toma corta para su tramo se pasa más lento, pero no menos que esto
MIN_GANCHO, MIN_TOMA, MIN_FOTO, MIN_TRAMO = 2.0, 0.8, 0.5, 0.3

MP3 = sys.argv[1] if len(sys.argv) > 2 else os.path.join(VC, 'gordo-escondida-dude-toma.mp3')
JAL = sys.argv[2] if len(sys.argv) > 2 else os.path.join(VC, 'gordo-escondida-dude-toma.json')
PRUEBA = sys.argv[3] if len(sys.argv) > 3 else None
if PRUEBA: os.makedirs(PRUEBA, exist_ok=True)
sale = lambda carpeta, nombre: os.path.join(PRUEBA or carpeta, nombre)
avisos = []
solo = lambda s: [p for p in s.split() if norm(p)]


def ubicar(pal, frases):
    """Índice de la primera palabra de cada frase dentro de la voz: deben ir seguidas y cubrirla toda."""
    idx, i = [], 0
    for s in frases:
        try:
            k = buscar(pal, s, i)
        except KeyError:
            raise AssertionError('la toma no dice (o no en este orden): «%s». Desde ahí la voz dice: «%s»' % (s, ' '.join(p[0] for p in pal[i:i + 8])))
        assert k == i, 'la toma trae palabras que no están en los textos de pantalla: «%s», antes de «%s»' % (' '.join(p[0] for p in pal[i:k]), s)
        idx.append(k); i = k + len(solo(s))
    assert i == len(pal), 'a la toma le sobran palabras al final: «%s»' % ' '.join(p[0] for p in pal[i:])
    return idx


# la toma entera
v = cargar(MP3, JAL, entrada=ENTRADA, cola=COLA, max_pausa=MAX_PAUSA)
FR = [TITULAR] + [s for s, _ in SUB]
I = ubicar(v['palabras'], FR)
# la alineación a veces arranca una palabra dentro del silencio de antes (sobre todo con ¿ ¡) o la alarga dentro del de
# después: se acota para que los cortes, la boca y las burbujas no se adelanten ni se queden pegados
pal = [list(p) for p in v['palabras']]
for p0, p1 in v['pausas']:
    for w in pal:
        if p0 < w[1] < p1: w[1] = round(max(w[1], p1 - 0.18), 3)
        if p0 < w[2] < p1: w[2] = round(max(w[1], min(w[2], p0 + 0.22)), 3)
assert all(a[1] <= a[2] + 1e-6 and a[2] <= b[1] + 0.05 for a, b in zip(pal, pal[1:])), 'la alineación de la toma trae tiempos desordenados'
# palabras con el texto de pantalla y el tiempo de la voz
W = [[w, pal[i + j][1], pal[i + j][2]] for s, i in zip(FR, I) for j, w in enumerate(solo(s))]
t0 = lambda k: W[I[k + 1]][1]                 # cuándo empieza a sonar la burbuja k

# duración en cuadros enteros: COLA después de la última palabra (el silencio que falte se agrega al final)
n = int(math.ceil(max(v['dur'], W[-1][2] + COLA) * FPS - 1e-6)); dur = round(n / FPS, 4)
y = np.concatenate([v['y'], np.zeros(max(0, int(round(dur * SR)) - len(v['y'])))])

# cortes de la página y tramos de animación de Gordo (los mismos de siempre, amarrados a las mismas palabras)
c = {nombre: round(t0(k) - antes, 3) for nombre, k, antes in CORTES}
foto = (c['gordo'] - c['arte']) / 3            # las tres fotos de la galería se reparten «una galería de arte y diseño»
TR = [[0.0, 'saluda'], [c['ruta'], 'parado'], [c['letrero'] + .15, 'sorpresa'], [c['camino'] + .1, 'parado'], [c['cabana'] + .1, 'feliz'],
      [c['arte'], 'piensa'], [c['arte'] + foto * 2, 'guino'], [c['gordo'], 'saluda'], [c['fin'] + .15, 'saluda']]
TR = [[round(a, 3), s] for a, s in TR]

# lo que tiene que caber
assert c['ruta'] >= MIN_GANCHO, 'el gancho queda muy corto (%.2f s): el titular no alcanza a leerse antes de «%s»' % (c['ruta'], SUB[0][0])
orden = [0.0] + [c[x[0]] for x in CORTES] + [dur]
for (nombre, k, _), a, b in zip(CORTES, orden[1:], orden[2:]):
    assert b - a >= MIN_TOMA, 'la escena que entra con «%s» queda muy poco en pantalla (%.2f s)' % (SUB[k][0], b - a)
assert foto >= MIN_FOTO, 'las tres fotos de la galería pasan muy rápido (%.2f s cada una): «%s» dura muy poco' % (foto, SUB[5][0])
for (a, s), (b, _) in zip(TR, TR[1:]):
    assert b - a >= MIN_TRAMO, 'la animación «%s» de Gordo (%.2f s) no alcanza ni a entrar: dura %.2f s' % (s, a, b - a)
assert dur >= c['fin'] + 1.05 + 0.8, 'el cierre no alcanza a verse completo: solo quedan %.2f s después de «%s»' % (dur - c['fin'], SUB[7][0])
assert dur >= t0(PILDORA) + 0.35 + 0.8, 'la 2.ª píldora del cierre no alcanza a leerse: falta cola después de «%s»' % SUB[PILDORA][0]

# tomas de video: desde qué cuadro arranca cada una (y a qué velocidad) para que no se quede quieta ni se acabe antes de su corte
clips, tabla = {}, []
for toma, ca, cb, f_pref, f_min in TOMAS:
    carpeta = os.path.join(C4, toma)
    assert os.path.isdir(carpeta), 'no encuentro la toma de video: ' + carpeta
    nf = len([f for f in os.listdir(carpeta) if f.endswith('.jpg')])
    ve = c[ca] - XF if ca else 0.0             # se empieza a ver
    seg = c[cb] + TAPA - ve                    # y se ve hasta que la siguiente la tapa del todo
    pide = int(seg * FPS_TOMA) + 1             # cuadros que gasta a velocidad normal
    if f_pref + pide - 1 <= nf: f0, vel = f_pref, 1.0
    elif f_min + pide - 1 <= nf: f0, vel = nf - pide + 1, 1.0          # arranca antes para terminar justo en su último cuadro
    else:
        f0 = f_min; vel = math.floor((nf - f_min + 0.5) / (seg * FPS_TOMA) * 1e4) / 1e4
        assert vel >= VEL_MIN, ('la toma «%s» es muy corta para su tramo: tiene %d cuadros (%.2f s) desde el %d y debe cubrir %.2f s (hasta «%s»); '
                                'habría que pasarla al %d %% de su velocidad' % (toma, nf - f_min + 1, (nf - f_min + 1) / FPS_TOMA, f_min, seg, SUB[dict((x[0], x[1]) for x in CORTES)[cb]][0], vel * 100))
        avisos.append('la toma «%s» no alcanza para su tramo (%.2f s): va al %d %% de su velocidad' % (toma, seg, round(vel * 100)))
    ult = f0 + int(seg * FPS_TOMA * vel)
    assert 1 <= f0 and ult <= nf, 'la toma «%s» se sale de sus cuadros (%d..%d de %d)' % (toma, f0, ult, nf)
    clips[toma] = dict(f0=f0, vel=vel, nf=nf)
    tabla.append('  %-12s %6.2f %6.2f  %5.2f s  pide %3d · hay %3d (desde el %2d) · usa %2d..%2d · velocidad %.2f' % (toma, ve, c[cb] + TAPA, seg, pide, nf - f_min + 1, f_min, f0, ult, vel))

# boca: Gordo habla de corrido entre un silencio y el siguiente (los huequitos entre palabras no le cierran la boca)
# cada silencio parte el habla en UN solo sitio: entre las dos palabras donde más cae (si la alineación adelanta el inicio
# de una palabra, el silencio alcanza a pisarle el centro y antes partía también después de ella: la boca se cerraba 2 cuadros)
med = [(w[1] + w[2]) / 2 for w in W]
cae = lambda q, j: min(q[1], med[j]) - max(q[0], med[j - 1])       # cuánto del silencio q cae entre las palabras j-1 y j
parte = {max(range(1, len(W)), key=lambda j: cae(q, j)) for q in v['pausas'] if max(cae(q, j) for j in range(1, len(W))) > 0}
corr = [[W[0][0], W[0][1], W[0][2]]]
for j in range(1, len(W)):
    if j in parte: corr.append(list(W[j]))
    else: corr[-1][2] = W[j][2]
boca, habla = boca_habla(y, dur, corr)
assert len(boca) == n and len(habla) == n


def guardar(ruta, texto):
    """Se escribe aparte y se cambia de un golpe (otros procesos pueden estar leyendo el archivo)."""
    open(ruta + '.tmp', 'w').write(texto); os.replace(ruta + '.tmp', ruta)


wav = sale(VC, 'gordo-escondida-voz.wav')
guardar_wav(y, wav + '.tmp.wav'); os.replace(wav + '.tmp.wav', wav)
pausas = [[a, b] for a, b in v['pausas']]
guardar(sale(AQUI, 'cabana_plan.json'), json.dumps(dict(dur=dur, fps=FPS, toma=os.path.basename(MP3), tramos=TR, cortes=c, pausas=pausas, boca=boca, habla=habla), ensure_ascii=False))
datos = dict(dur=dur, fps=FPS, toma=os.path.basename(MP3), W=W, caps=[[I[k + 1], I[k + 1] + len(solo(s)), e] for k, (s, e) in enumerate(SUB)],
             cortes=c, pildora=round(t0(PILDORA) - .1, 3), tramos=TR, clips=clips, pausas=pausas)
guardar(sale(VC, 'gordo-escondida-data.js'), 'window.ESCONDIDA=' + json.dumps(datos, ensure_ascii=False, separators=(',', ':')) + ';\n')

print('toma', os.path.basename(MP3), '· duración', dur, 's ·', n, 'cuadros · última palabra termina en %.2f' % W[-1][2])
print('pausas:', ' '.join('%.2f' % (b - a) for a, b in v['pausas']), '· silencio total %.2f s de %.2f' % (sum(b - a for a, b in v['pausas']), W[-1][2] - W[0][1]))
print('  t0     t1    pausa  corte          texto')
cor = {k: (nombre, c[nombre]) for nombre, k, _ in CORTES}
for k, s in enumerate(FR):
    a, b = W[I[k]], W[I[k] + len(solo(s)) - 1]
    q = [p for p in v['pausas'] if I[k] and p[1] > sum(W[I[k] - 1][1:]) / 2 and p[0] < (a[1] + a[2]) / 2]
    print('%6.2f %6.2f  %5s  %-13s  %s' % (a[1], b[2], '%.2f' % max(p[1] - p[0] for p in q) if q else '-',
                                         '%s %.2f' % cor[k - 1] if k - 1 in cor else '', s))
print('Gordo 3D:', ' · '.join('%s %.2f (%.2f s)' % (s, a, b - a) for (a, s), b in zip(TR, [x[0] for x in TR[1:]] + [dur])))
print('fotos de la galería: %.2f s cada una · cierre: %.2f s · 2.ª píldora %.2f' % (foto, dur - c['fin'], datos['pildora']))
print('tomas de video (se ve desde · hasta · tramo · cuadros):'); print('\n'.join(tabla))
for a in avisos: print('AVISO:', a)
