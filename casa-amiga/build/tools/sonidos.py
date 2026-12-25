# Banda sonora de un anuncio: la canción desde un pulso fuerte + efectos sintetizados clavados a la animación. Todo hecho aquí, sin servicios externos.
# Uso: python3 tools/sonidos.py <guion.json> <salida.wav>    (el guion trae cancion: [nombre, segundo] y efectos: [[t, nombre, volumen, parámetro?], …])
import sys, json, subprocess, numpy as np, wave
from scipy import signal
SR = 48000; G = json.load(open(sys.argv[1])); MUS = '/tmp/claude-0/s/793906176791/scratchpad/mus/'; R = np.random.default_rng(11); D = G['dur']; N = int(D * SR)
T = lambda d: np.arange(int(d * SR)) / SR
def filt(x, a, b=None, tipo='band', o=2): return signal.sosfilt(signal.butter(o, [a, b] if b else a, tipo, fs=SR, output='sos'), x)
def nota(f, d, r, arm=(1, .3, .1), a=.004, f1=None, c=1.0): t = T(d); q = f + ((f1 or f) - f) * (t / d) ** c; ph = 2 * np.pi * np.cumsum(q) / SR; return sum(k * np.sin(ph * (i + 1)) for i, k in enumerate(arm)) * np.minimum(1, t / a) * np.exp(-t / r)
def junta(L, d): y = np.zeros(int(d * SR)); [y.__setitem__(slice(int(t * SR), int(t * SR) + len(s)), y[int(t * SR):int(t * SR) + len(s)] + s[:max(0, len(y) - int(t * SR))]) for t, s in L]; return y
barrido = lambda d, f0, f1, an=.45: sum(filt(R.standard_normal(int(d * SR)), f0 * (f1 / f0) ** (k / 11) * (1 - an / 2), f0 * (f1 / f0) ** (k / 11) * (1 + an / 2)) * np.exp(-((T(d) / d - k / 11) / .11) ** 2) for k in range(12)) * np.sin(np.pi * T(d) / d) ** .7
CAM = lambda f, d=.9: nota(f, d, d / 3.6, (1, 0, .22, 0, .07)); ESC = [523, 587, 659, 784, 880, 1047, 1175, 1319, 1568]
def pop(k=0): f = 1 + .12 * k; return junta([(0, nota(320 * f, .10, .035, (1, .25), f1=980 * f, c=.5)), (.004, .35 * filt(R.standard_normal(int(.012 * SR)), 1800, 6000) * np.exp(-T(.012) / .004))], .16)
def boing(k=0): t = T(.6); f = 170 + 130 * np.exp(-t * 5) * np.sin(2 * np.pi * 13 * t) + 70 * t; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .2) * np.minimum(1, t / .004)
def brillo(k=0): return junta([(i * .055, CAM(f, .7) * .5) for i, f in enumerate((1568, 1976, 2349, 3136, 3951))], 1.1)
def campanitas(k=0): return junta([(i * .11, CAM(f * 2, .9) * .5) for i, f in enumerate((523, 659, 784, 1047, 784, 1047, 1319))], 1.9)
def golpe(k=0): return junta([(0, nota(150, .28, .07, (1, .3), .002, 58, .4)), (0, .5 * filt(R.standard_normal(int(.06 * SR)), 250, 2200) * np.exp(-T(.06) / .012))], .32)
def clac(k=0): return junta([(0, filt(R.standard_normal(int(.03 * SR)), 1500, 7000) * np.exp(-T(.03) / .004)), (.0, .6 * nota(1250, .05, .012, (1, .4))), (.055, .7 * filt(R.standard_normal(int(.03 * SR)), 900, 5000) * np.exp(-T(.03) / .006))], .12)
def tijera(k=0): return junta([(a, filt(R.standard_normal(int(.05 * SR)), 3500, 11000) * np.sin(np.pi * T(.05) / .05) ** 2 + .25 * nota(4200, .05, .02, (1,))) for a in (0, .10)], .2)
def whoosh(d=.5): d = d or .5; return barrido(d, 350, 3200)
def viento(d=2): return filt(R.standard_normal(int(d * SR)), 250, 900) * np.sin(np.pi * T(d) / d) * (1 + .4 * np.sin(2 * np.pi * .9 * T(d)))
def fiesta(k=0): return junta([(0, golpe() * .8), (.0, 1.1 * filt(R.standard_normal(int(.10 * SR)), 1200, 9000) * np.exp(-T(.10) / .02))] + [(.12 + .9 * R.random() ** 1.3, .16 * R.uniform(.4, 1) * filt(R.standard_normal(int(.018 * SR)), 3000, 9000) * np.exp(-T(.018) / .004)) for _ in range(46)] + [(.10 + .06 * i, .22 * CAM(f, .6)) for i, f in enumerate((1047, 1319, 1568, 2093))], 1.3)
def motor(d=1): d = d or 1; t = T(d); f = 95 + 14 * np.sin(2 * np.pi * 3 * t) + 40 * t / d; x = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) + .6 * signal.square(2 * np.pi * np.cumsum(f * 2.01) / SR); return filt(x, 160, 1400) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .07)
def silba(k=0): t = T(.42); f = 1500 * (.42) ** (t / .42); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / .02) * np.minimum(1, (.42 - t) / .06)
def subida(k=0): t = T(.7); f = 420 * 2.6 ** (t / .7); return np.sin(2 * np.pi * np.cumsum(f) / SR + 2 * np.sin(2 * np.pi * 7 * t)) * np.minimum(1, t / .03) * np.minimum(1, (.7 - t) / .1)
def traqueteo(k=0): return junta([(i * .062, golpe()[:int(.09 * SR)] * (.6 + .4 * (i % 2))) for i in range(5)], .45)
def plop(k=0): return junta([(0, nota(210, .14, .05, (1, .2), f1=620, c=.7)), (.05, .5 * filt(R.standard_normal(int(.07 * SR)), 500, 2600) * np.exp(-T(.07) / .015)), (.02, .7 * golpe()[:int(.15 * SR)])], .25)
def bump(k=0): f = ESC[(k or 0) * 2] ; return junta([(0, nota(f, .30, .09, (1, .5, .35, .2))), (0, .9 * golpe()[:int(.1 * SR)]), (.045, .6 * nota(f * 1.5, .28, .09, (1, .4, .2)))], .4)
def premio(k=0): return junta([(i * .07, nota(f, .22, .07, (1, .5, .3))) for i, f in enumerate((784, 988, 1175, 1568, 1175, 1568, 1976))], .8)
def papel(k=0): return junta([(0, barrido(.22, 1200, 6500, .9)), (.19, .8 * filt(R.standard_normal(int(.03 * SR)), 900, 5000) * np.exp(-T(.03) / .006))], .26)
def lapiz(d=3.6): t = T(d); e = np.abs(np.sin(2 * np.pi * 3.1 * t + 1.2 * np.sin(2 * np.pi * .7 * t))) ** .6; return filt(R.standard_normal(len(t)), 2200, 7500) * e * (.6 + .4 * filt(np.abs(R.standard_normal(len(t))), 40, None, 'low') * 1.2) * np.minimum(1, (d - t) / .15)
def bocina(k=0): a, b, d = ((392, 494, .30), (523, 659, .18), (311, 392, .26))[(k or 0) % 3]; t = T(d); x = sum(signal.sawtooth(2 * np.pi * f * t) for f in (a, b)); return filt(x, 300, 2600) * np.minimum(1, t / .012) * np.minimum(1, (d - t) / .04)
def fuego(d=1.2): t = T(d); return filt(R.standard_normal(len(t)), 120, 1100) * np.minimum(1, t / .08) * np.minimum(1, (d - t) / .4) * (1 + .3 * filt(R.standard_normal(len(t)), 9, None, 'low') * 20)
def fichas(k): tf = G['_tf']; n = G['_n']; return junta([(i * tf / n + .03, (.55 + .45 * R.random()) * junta([(0, nota(900 + 380 * i / n + 60 * R.random(), .05, .012, (1, .5, .3))), (0, .8 * filt(R.standard_normal(int(.02 * SR)), 1200, 6000) * np.exp(-T(.02) / .003))], .06)) for i in range(n)], tf + .3)
can, ini = G['cancion']; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(max(0, ini - .012)), '-t', f'{D + .2:.3f}', '-i', MUS + can + '.src', '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)[:N].astype(float)
m = np.zeros((N, 2)); m[:len(x)] = x; m *= 10 ** (-17 / 20) / np.sqrt((m ** 2).mean()); fx = np.zeros((N, 2)); duck = np.ones(N); G['_tf'], G['_n'] = G.get('tf', 3), G.get('fichas', 44)
for e in G['efectos']:
    t, n, v = e[:3]; p = e[3] if len(e) > 3 else 0; t = eval(t, {'tf': G['_tf']}) if isinstance(t, str) else t; s = globals()[n](p); s = s / (np.abs(s).max() + 1e-9) * v * .62; i = int(max(0, t) * SR); s = s[:max(0, N - i)]; pan = .5 + .18 * np.sin(t * 5.1); fx[i:i + len(s), 0] += s * np.sqrt(1 - pan) * 1.41; fx[i:i + len(s), 1] += s * np.sqrt(pan) * 1.41
    if v >= .5 and n not in ('lapiz', 'fichas'): k = np.arange(N) / SR - max(0, t); duck *= 1 - .28 * np.clip(k / .012, 0, 1) * np.exp(-np.clip(k, 0, None) / .16) * (k > 0)
y = m * duck[:, None] + fx; y = np.tanh(y * 1.05) / 1.05; print(sys.argv[1].split('/')[-1], 'canción', round(20 * np.log10(np.sqrt((m ** 2).mean())), 1), 'efectos pico', round(np.abs(fx).max(), 2), 'mezcla pico', round(np.abs(y).max(), 2))
w = wave.open(sys.argv[2], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32000).astype(np.int16).tobytes()); w.close()
