# Efectos de sonido cartoon sintetizados (sin servicios externos) para «Gordo se presenta».
# Lee los tiempos de blender/voz_gordo.json y deja una pista de efectos del largo del video.
# Uso: python3 tools/sfx_gordo.py <salida.wav>
import sys, json, numpy as np, wave
SR = 48000
P = json.load(open('blender/voz_gordo.json'))
T = {x['n']: x for x in P['tramos']}; K = P['claves']; F = P['frases']
fr = lambda s: next(f for f in F if f['texto'].startswith(s))
rng = np.random.default_rng(7)
def env(n, a=0.005, r=0.08):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r); return e
def tono(f0, f1, dur, r=0.08, curva=1.0, armon=(1, .3, .1)):
    n = int(dur * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * (t / dur) ** curva
    ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(a * np.sin(ph * (k + 1)) for k, a in enumerate(armon))
    return y * env(n, 0.003, r)
def pop(): return tono(900, 260, 0.09, r=0.03, curva=0.6)
def bloop(): return tono(300, 700, 0.14, r=0.06, curva=0.5)
def boing():
    n = int(0.6 * SR); t = np.arange(n) / SR; f = 180 + 120 * np.exp(-t * 5) * np.sin(2 * np.pi * 14 * t) + 60 * t
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.22) * np.minimum(1, t / .004)
def campana(f, dur=0.9): return tono(f, f, dur, r=dur / 3.5, armon=(1, .0, .25, 0, .08))
def brillo(base=1568): 
    y = np.zeros(int(0.9 * SR))
    for i, f in enumerate([base, base * 1.26, base * 1.5, base * 2]):
        s = campana(f, 0.5) * .5; o = int(i * 0.07 * SR); y[o:o + len(s)] += s
    return y
def whoosh(dur=0.45, f0=400, f1=2400):
    n = int(dur * SR); x = rng.standard_normal(n); t = np.arange(n) / SR
    y = np.zeros(n); lp = 0; bp = 0
    for i in range(n):          # filtro pasa-banda que barre de f0 a f1
        fc = f0 + (f1 - f0) * (t[i] / dur); g = 2 * np.sin(np.pi * fc / SR)
        hp = x[i] - lp - 0.5 * bp; bp += g * hp; lp += g * bp; y[i] = bp
    return y / (np.abs(y).max() + 1e-9) * np.sin(np.pi * t / dur) ** 2
def silbato(f0, f1, dur): 
    n = int(dur * SR); t = np.arange(n) / SR; f = f0 * (f1 / f0) ** (t / dur) * (1 + .015 * np.sin(2 * np.pi * 6 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / .03) * np.minimum(1, (dur - t) / .08)
def pasitos(n=4, paso=0.16): 
    y = np.zeros(int((n * paso + .2) * SR))
    for i in range(n): s = tono(220 + 40 * (i % 2), 120, 0.07, r=.02, armon=(1, .5)); o = int(i * paso * SR); y[o:o + len(s)] += s
    return y
def nana():
    y = np.zeros(int(1.6 * SR))
    for i, f in enumerate([784, 659, 523]): s = campana(f, 0.8) * .5; o = int(i * 0.32 * SR); y[o:o + len(s)] += s
    return y
EV = [  # (tiempo, sonido, volumen)
    (0.05, pasitos(5), .45),
    (T['saluda']['t0'] + .05, bloop(), .55),
    (T['vuelta']['t0'] + .05, whoosh(.5, 300, 2600), .35),
    (K['arte'] - .02, pop(), .6), (K['diseño'] - .02, pop(), .6), (K['marcas'] - .02, pop(), .6),
    (T['feliz']['t0'] + .05, brillo(1568), .35),
    (T['sorpresa']['t0'] + .02, boing(), .5),
    (T['saludo']['t0'] + .1, brillo(1760), .3),
    (T['timido']['t0'] + .2, bloop(), .35), (T['timido']['t0'] + .5, bloop(), .3),
    (T['pancita']['t0'] + .1, silbato(500, 800, .25), .18), (T['pancita']['t0'] + .55, silbato(500, 800, .25), .16),
    (T['anima']['t0'] + .02, silbato(330, 900, .4), .22),
    (fr('¡Y de tanta')['t1'] + .02, brillo(2093), .3),
    (T['baila']['t0'] + .02, bloop(), .45), (T['baila']['t0'] + .4, bloop(), .4),
    (T['dormido']['t0'] + .1, nana(), .3),
    (T['guino']['t0'] + .45, campana(2637, .5), .35),
] + [(fr('Te espero')['t1'] - .45 + i * .2, pop(), .3) for i in range(0, 9, 2)]
dur = P['dur']; out = np.zeros(int(dur * SR) + SR)
for t0, s, v in EV:
    o = int(max(0, t0) * SR); s = s / (np.abs(s).max() + 1e-9) * v; out[o:o + len(s)] += s[:len(out) - o]
out = out[:int(dur * SR)]; out = out / max(1, np.abs(out).max() / .9)
st = np.stack([out, out], 1); w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close(); print(len(EV), 'efectos', round(dur, 2), 's')
