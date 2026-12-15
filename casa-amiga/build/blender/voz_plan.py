# Arma la pista de voz de «Gordo se presenta» y el plan de tiempos que usan la animación 3D y la página.
# Uso: python3 voz_plan.py <voz.mp3> <voz.json (alineación de ElevenLabs)> <salida.wav>
# La voz se genera en UNA sola pasada; aquí solo se acomodan los silencios entre frases para que Gordo
# tenga tiempo de actuar (dar la vuelta, aullar, bailar, dormir). No se toca el sonido de la voz.
# Deja: blender/voz_gordo.json y assets/gordo3d-voz-data.js (lo mismo, para la página).
import sys, os, re, json, subprocess
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
SR, FPS = 44100, 60
ENTRADA = 1.62          # Gordo entra caminando antes de hablar
COLA = 2.15             # cierre con el logo
PAUSA = 0.32            # silencio normal entre frases
# silencio (s) ANTES de la frase que empieza así
PAUSAS = {'Yo soy': 0.24, '¡Mírame': 0.12,
          'Aquí te muestro': 1.35,     # da la vuelta completa
          'Me pongo feliz': 0.30, 'Me sorprendo': 0.34,
          'A veces me quedo': 0.34, 'A veces me da': 0.38, 'Y me pongo triste': 0.38, 'Pero se me pasa': 0.50,
          'También bailo': 1.85,       # aúlla
          'Me siento': 1.05,           # baila
          'Y hago': 0.42,
          '¿Vienes': 1.90,             # duerme
          'Te espero': 0.42}
CLAVES = ['el anfitrión', 'arte', 'diseño', 'marcas', 'siesta', 'en Santa Elena']

mp3, jal, out = sys.argv[1:4]
al = json.load(open(jal))['alignment']
ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
text = ''.join(ch)
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                 capture_output=True, check=True).stdout, dtype=np.float32).astype(np.float64)

frases = []
for m in re.finditer(r'[^.!?]+[.!?]+', text):
    s, e = m.start(), m.end()
    while text[s] == ' ':
        s += 1
    frases.append(dict(texto=text[s:e], c0=s, c1=e - 1))

# dónde suena de verdad cada frase (por volumen), para poder acomodar los silencios sin cortar la voz
HOP = int(0.005 * SR)
W = int(0.02 * SR)
env = np.array([np.sqrt(np.mean(x[i:i + W] ** 2)) for i in range(0, len(x) - W, HOP)])
UMBRAL = max(0.008, 0.05 * np.percentile(env, 95))


def suena(a, b):
    """Primer y último instante (s) con voz entre a y b."""
    i0, i1 = max(0, int(a * SR / HOP)), min(len(env), int(b * SR / HOP))
    on = np.nonzero(env[i0:i1] > UMBRAL)[0]
    return (i0 + on[0]) * HOP / SR, (i0 + on[-1]) * HOP / SR + W / SR


for k, f in enumerate(frases):
    a = (en[frases[k - 1]['c1']] + st[f['c0']]) / 2 if k else 0.0
    b = (en[f['c1']] + st[frases[k + 1]['c0']]) / 2 if k + 1 < len(frases) else len(x) / SR
    if k and st[f['c0']] - en[frases[k - 1]['c1']] < 0.2:        # frases pegadas: se corta en el punto más callado
        lo, hi = int((en[frases[k - 1]['c1']] - 0.08) * SR / HOP), int((st[f['c0']] + 0.08) * SR / HOP)
        a = (lo + int(np.argmin(env[lo:hi]))) * HOP / SR + W / SR / 2
        frases[k - 1]['lim1'] = a
    f['lim0'], f['lim1'] = a, b
for f in frases:
    f['v0'], f['v1'] = suena(f['lim0'], f['lim1'])
    f['a'] = max(f['lim0'], f['v0'] - 0.05)                      # trozo de audio que se usa
    f['b'] = min(f['lim1'], f['v1'] + 0.10)

t = ENTRADA
for k, f in enumerate(frases):
    if k:
        t = frases[k - 1]['t1'] + next((p for ini, p in PAUSAS.items() if f['texto'].startswith(ini)), PAUSA)
    f['t0'] = round(t, 3)
    f['t1'] = round(t + f['v1'] - f['v0'], 3)
    f['p'] = f['t0'] - (f['v0'] - f['a'])                         # dónde va el trozo en la línea de tiempo
dur = np.ceil((frases[-1]['t1'] + COLA) * 20) / 20

claves = {}
for c in CLAVES:
    i = text.find(c)
    assert i >= 0, c
    f = next(f for f in frases if f['c0'] <= i <= f['c1'])
    claves[c] = round(float(f['p'] + st[i] - f['a']), 3)

y = np.zeros(int(dur * SR))
fade = int(0.008 * SR)
for f in frases:
    p = x[int(f['a'] * SR):int(f['b'] * SR)].copy()
    p[:fade] *= np.linspace(0, 1, fade); p[-fade:] *= np.linspace(1, 0, fade)
    i = int(f['p'] * SR)
    y[i:i + len(p)] += p[:len(y) - i]
pcm = (np.clip(y, -1, 1) * 32767).astype('<i2').tobytes()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', out], input=pcm, check=True)

# boca: qué tan abierta en cada cuadro (0..1), según el volumen de la voz
n = int(round(dur * FPS))
w = int(SR / FPS)
rms = np.array([np.sqrt(np.mean(y[max(0, int((f + .5) / FPS * SR) - w // 2):int((f + .5) / FPS * SR) + w // 2] ** 2) + 1e-12) for f in range(n)])
ref = np.percentile(rms[rms > UMBRAL], 96)
raw = np.clip((np.clip(rms / ref, 0, 1) ** 0.8 - 0.10) / 0.90, 0, 1)     # con contraste: se cierra entre sílabas
boca = np.zeros(n)
for f in range(1, n):
    k = 0.70 if raw[f] > boca[f - 1] else 0.50             # abre rápido, cierra un poco más suave
    boca[f] = boca[f - 1] + (raw[f] - boca[f - 1]) * k
habla = np.zeros(n, dtype=int)
for f in frases:
    habla[int((f['t0'] - 0.03) * FPS):int((f['t1'] + 0.06) * FPS) + 1] = 1
boca *= habla


def fr(ini):
    return next(f for f in frases if f['texto'].startswith(ini))


# tramos de animación: cada uno empieza un pelito antes de su frase y dura hasta el siguiente
tramos = [('entra', 0.0), ('saluda', fr('¡Hola')['t0'] - 0.12), ('yo', claves['el anfitrión'] - 0.05),
          ('vuelta', fr('¡Mírame')['t0'] - 0.05), ('muestra', fr('Aquí te muestro')['t0'] - 0.12), ('senala', claves['diseño'] + 0.15),
          ('feliz', fr('Me pongo feliz')['t0'] - 0.12), ('sorpresa', fr('Me sorprendo')['t0'] - 0.10),
          ('piensa', fr('A veces me quedo')['t0'] - 0.08), ('timido', fr('A veces me da')['t0'] - 0.08),
          ('triste', fr('Y me pongo triste')['t0'] - 0.08), ('anima', fr('Pero se me pasa')['t0'] - 0.10),
          ('aullido', fr('Pero se me pasa')['t1'] - 0.12), ('baila', fr('También bailo')['t0'] - 0.15),
          ('sentado', fr('Me siento')['t0'] - 0.12), ('dormido', fr('Y hago')['t1'] - 0.22),
          ('guino', fr('¿Vienes')['t0'] - 0.30), ('final', fr('Te espero')['t0'] - 0.12)]
tramos = [dict(n=n, t0=round(t0, 3), t1=round(t1, 3)) for (n, t0), (_, t1) in zip(tramos, tramos[1:] + [('fin', float(dur))])]

plan = dict(dur=float(dur), fps=FPS, frases=[dict(texto=f['texto'], t0=f['t0'], t1=f['t1']) for f in frases], claves=claves, tramos=tramos,
            boca=[round(float(v), 3) for v in boca], habla=[int(v) for v in habla])
json.dump(plan, open(os.path.join(AQUI, 'voz_gordo.json'), 'w'), ensure_ascii=False)
open(os.path.join(AQUI, '..', 'assets', 'gordo3d-voz-data.js'), 'w').write('window.VOZ=' + json.dumps(plan, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('duración', dur, 's ·', n, 'cuadros · umbral %.4f' % UMBRAL)
for f in frases:
    print(' %6.2f - %6.2f  voz %.2f-%.2f (alineación %.2f-%.2f)  %s' % (f['t0'], f['t1'], f['v0'], f['v1'], st[f['c0']], en[f['c1']], f['texto']))
print(claves)
print(' '.join('%s %.2f' % (t['n'], t['t0']) for t in tramos))
