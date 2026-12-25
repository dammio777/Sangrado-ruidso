# «El Silletero» · edición especial, versión producida.
# Monta el video 4K ya escalado (up4k.mp4, de silletero.sh) en 8 planos con acercamientos, rampas de velocidad,
# barridos, destellos, luz cálida y brillo; encima pone los textos animados de ca-silletero-pro.html
# (silletero_pro_capas.js) y debajo la música con efectos de sonido en los cortes.
# Uso: python3 silletero_pro.py <carpeta de trabajo> <música.mp3> <salida.mp4> [borrador]
import sys, os, subprocess as sp, struct, math, hashlib
import numpy as np, cv2, soundfile as sf

W_DIR, MUS, OUT = sys.argv[1:4]
PREV = len(sys.argv) > 4 and sys.argv[4] == 'borrador'
B = os.path.dirname(os.path.abspath(__file__))
FPS, D = 60, 21.5
SW, SH = 2160, 3840                       # fuente
K = 0.25 if PREV else 1.0                 # escala de trabajo
OW, OH = int(SW * K), int(SH * K)
MUS_OFF = 3.99                            # la música arranca aquí (antes hay silencio)

ease = lambda x: (lambda x: 4*x*x*x if x < .5 else 1 - (-2*x + 2)**3 / 2)(min(1, max(0, x)))
lerp = lambda a, b, x: a + (b - a) * min(1, max(0, x))

# ---------- plan: (inicio, fin, U(t local) en s del up4k, zoom(t local), centro en px de la fuente, desenfoque de movimiento)
def ramp(lt):                              # 16→21 s en 2 s: velocidad 1 → 4 → 1
    return 16 + lt + 1.5 * (lt - math.sin(math.pi * lt) / math.pi)
PLAN = [
    dict(n='A', a=0.0,  b=3.0,  U=lambda l: 0.0 + l,          z=lambda l: lerp(1.00, 1.07, l / 3),    c=(1000, 1900)),
    dict(n='B', a=3.0,  b=4.0,  U=lambda l: 6.0 + .5 * l,     z=lambda l: lerp(1.85, 1.97, l),        c=(860, 1420)),
    dict(n='C', a=4.0,  b=5.0,  U=lambda l: 20.6 + .5 * l,    z=lambda l: lerp(1.75, 1.86, l),        c=(1250, 1330)),
    dict(n='D', a=5.0,  b=6.0,  U=lambda l: 9.4 + .5 * l,     z=lambda l: lerp(1.50, 1.60, l),        c=(830, 2050)),
    dict(n='E', a=6.0,  b=11.0, U=lambda l: 11.0 + l,         z=lambda l: lerp(1.04, 1.10, l / 5),    c=(1000, 1950)),
    dict(n='F', a=11.0, b=13.0, U=ramp,                       z=lambda l: 1.08,                       c=(1060, 1950), mb=True),
    dict(n='G', a=13.0, b=16.3, U=lambda l: 22.0 + l,         z=lambda l: lerp(1.00, 1.10, l / 3.3),  c=(1000, 1750)),
    dict(n='H', a=15.7, b=21.5, U=lambda l: 6.82 + .6 * l,    z=lambda l: lerp(1.00, 1.06, l / 5.8),  c=(950, 1650), bl=lambda t: 22 * ease((t - 16.1) / .8)),
]
WHIP = {3.0: 1, 13.0: -1}                 # barrido lateral (dirección)
FLASH = [4.0, 5.0]                        # destello cálido
PUNCH = 6.0                               # golpe de zoom
DISS = (15.7, 16.3)                       # fundido G → H

class Lector:
    def __init__(s, u0):
        s.i0 = max(0, int(round(u0 * FPS)) - 1)
        vf = [] if K == 1 else ['-vf', f'scale={OW}:{OH}:flags=area']
        s.p = sp.Popen(['ffmpeg', '-v', 'error', '-ss', f'{s.i0 / FPS:.4f}', '-i', os.path.join(W_DIR, 'up4k.mp4'), *vf,
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE, bufsize=OW * OH * 3 * 2)
        s.cur, s.fr, s.hist = s.i0 - 1, None, {}
    def get(s, i):
        i = max(i, s.i0)
        while s.cur < i:
            buf = s.p.stdout.read(OW * OH * 3)
            if len(buf) < OW * OH * 3: break      # fin del archivo: se queda el último cuadro
            s.cur += 1; s.fr = np.frombuffer(buf, np.uint8).reshape(OH, OW, 3)
            s.hist[s.cur] = s.fr
            for k in [k for k in s.hist if k < s.cur - 6]: del s.hist[k]
        return s.hist.get(i, s.fr)
    def close(s): s.p.kill(); s.p.wait()

lectores, ultimo_idx = {}, {}
def plano(sh, t):
    lt = t - sh['a']
    u = sh['U'](lt); i = int(round(u * FPS))
    if sh['n'] not in lectores: lectores[sh['n']] = Lector(sh['U'](0))
    L = lectores[sh['n']]
    if sh.get('mb') and sh['n'] in ultimo_idx and i - ultimo_idx[sh['n']] > 1:   # mezcla de cuadros saltados = desenfoque real
        fs = [L.get(j).astype(np.float32) for j in range(ultimo_idx[sh['n']] + 1, i + 1)]
        f = (sum(fs) / len(fs)).astype(np.uint8)
    else:
        f = L.get(i)
    ultimo_idx[sh['n']] = i
    z = sh['z'](lt); cx, cy = sh['c'][0] * K, sh['c'][1] * K
    w2, h2 = OW / (2 * z), OH / (2 * z)
    cx = min(max(cx, w2), OW - w2); cy = min(max(cy, h2), OH - h2)
    M = np.float32([[z, 0, OW / 2 - z * cx], [0, z, OH / 2 - z * cy]])
    f = cv2.warpAffine(f, M, (OW, OH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if 'bl' in sh: f = blur_g(f, sh['bl'](t) * K)      # fondo desenfocado para el cierre
    return f

def blur_h(f, px):                         # desenfoque horizontal barato (a 1/4 de resolución)
    if px < 2: return f
    s = cv2.resize(f, (OW // 4, OH // 4), interpolation=cv2.INTER_AREA)
    k = max(3, int(px / 4) | 1)
    s = cv2.blur(s, (k, 1))
    return cv2.resize(s, (OW, OH), interpolation=cv2.INTER_LINEAR)
def blur_g(f, sg):
    if sg < .5: return f
    s = cv2.resize(f, (OW // 4, OH // 4), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), sg / 4 + .1)
    return cv2.resize(s, (OW, OH), interpolation=cv2.INTER_LINEAR)
def mover(f, dx):
    M = np.float32([[1, 0, dx], [0, 1, 0]])
    return cv2.warpAffine(f, M, (OW, OH), borderMode=cv2.BORDER_REFLECT)
def escalar(f, s):
    M = cv2.getRotationMatrix2D((OW / 2, OH / 2), 0, s)
    return cv2.warpAffine(f, M, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def activos(t):
    return [p for p in PLAN if p['a'] <= t < p['b']]

def imagen(t):
    act = activos(t)
    # fundido G → H
    if DISS[0] <= t < DISS[1]:
        g = next(p for p in PLAN if p['n'] == 'G'); h = next(p for p in PLAN if p['n'] == 'H')
        x = ease((t - DISS[0]) / (DISS[1] - DISS[0]))
        return cv2.addWeighted(plano(g, t), 1 - x, plano(h, t), x, 0)
    sh = act[0]
    f = plano(sh, t)
    for c, d in WHIP.items():              # barrido: sale acelerando, entra frenando
        w = .16
        if c - w <= t < c:
            p = (t - (c - w)) / w
            f = blur_h(mover(f, -d * OW * .55 * p * p), OW * .5 * p)
        elif c <= t < c + w:
            p = 1 - (t - c) / w
            f = blur_h(mover(f, d * OW * .55 * p * p), OW * .5 * p)
    if PUNCH - .14 <= t < PUNCH:
        p = (t - (PUNCH - .14)) / .14
        f = blur_g(escalar(f, 1 + .18 * p * p), 26 * p)
    elif PUNCH <= t < PUNCH + .22:
        p = 1 - (t - PUNCH) / .22
        f = blur_g(escalar(f, 1 + .14 * p * p), 22 * p)
    return f

# ---------- luz cálida (manchas que se mueven) y brillo
LW, LH = 90, 160
yy, xx = np.mgrid[0:LH, 0:LW].astype(np.float32)
def bump(t, a, b, sube=.35, baja=.6):
    return min(1, max(0, (t - a) / sube)) * min(1, max(0, (b - t) / baja))
def luz(t):
    I = .36 * bump(t, -1, 2.9, .01, 1.4) + .6 * bump(t, 2.8, 3.35, .2, .3) + .5 * bump(t, 12.8, 13.4, .2, .4) \
        + .32 * bump(t, 13.2, 16.0, .6, .8) + .55 * bump(t, 15.5, 16.8, .5, .7) + .12
    if I < .02: return None
    m = np.zeros((LH, LW, 3), np.float32)
    for (x0, y0, vx, vy, r, col, w) in [(-10, 30, 16, 3, 38, (60, 150, 255), 1.0),
                                         (100, 120, -11, -4, 30, (90, 190, 255), .7),
                                         (40, 170, 6, -9, 26, (40, 110, 240), .55)]:
        x, y = x0 + vx * t, y0 + vy * t
        g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r))[..., None]
        m += g * np.float32(col) * w
    return cv2.resize(np.clip(m * I, 0, 255), (OW, OH), interpolation=cv2.INTER_CUBIC)
def destello(t):
    return max([max(0, 1 - abs(t - c) / .11) for c in FLASH] + [0]) * .36

# ---------- capa de textos (PNG por tubería desde Playwright)
capas = sp.Popen(['node', os.path.join(B, 'silletero_pro_capas.js'), str(FPS), str(D), '0.5' if PREV else '2'],
                 stdout=sp.PIPE, bufsize=1 << 24)
cache = {'h': None}
def capa():
    n = struct.unpack('>I', capas.stdout.read(4))[0]; png = capas.stdout.read(n)
    h = hashlib.md5(png).digest()
    if h != cache['h']:
        im = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_UNCHANGED)
        if im.ndim == 2: im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGRA)
        elif im.shape[2] == 3: im = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA)   # cuadro opaco (fundido a negro)
        if im.shape[1] != OW: im = cv2.resize(im, (OW, OH), interpolation=cv2.INTER_AREA)
        a = im[..., 3:4].astype(np.float32) / 255
        cache.update(h=h, ca=im[..., :3].astype(np.float32) * a, ia=1 - a, vacia=bool(a.max() == 0))
    return cache

# ---------- sonido: música + efectos
def audio(ruta):
    sr = 48000
    m = sp.run(['ffmpeg', '-v', 'error', '-ss', str(MUS_OFF), '-t', str(D), '-i', MUS, '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'],
               stdout=sp.PIPE).stdout
    mus = np.frombuffer(m, np.float32).reshape(-1, 2).copy()
    n = int(D * sr); mus = np.pad(mus, ((0, max(0, n - len(mus))), (0, 0)))[:n]
    fo = np.clip((D - np.arange(n) / sr) / 1.3, 0, 1); mus *= fo[:, None] ** 1.5
    fx = np.zeros_like(mus); rng = np.random.default_rng(7)
    def ruido_filtrado(dur, f0, f1):
        k = int(dur * sr); x = rng.standard_normal(k).astype(np.float32)
        X = np.fft.rfft(x); fr = np.fft.rfftfreq(k, 1 / sr)
        c = math.sqrt(f0 * f1); X *= np.exp(-(np.log(fr + 1) - math.log(c)) ** 2 / (2 * .7 ** 2))
        return np.fft.irfft(X, k).astype(np.float32)
    def whoosh(c, dur, gain, f0=300, f1=3500):
        k = int(dur * sr); tt = np.arange(k) / sr
        lo = ruido_filtrado(dur, f0, f0 * 3); hi = ruido_filtrado(dur, f1 / 3, f1)
        mixw = np.clip(tt / dur, 0, 1)                         # el tono sube
        x = lo * (1 - mixw) + hi * mixw
        env = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 2.2
        x = x * env / (np.abs(x).max() + 1e-9) * gain
        pan = np.linspace(-.6, .6, k)
        i0 = int((c - dur / 2) * sr)
        st = np.stack([x * (1 - pan) / 1.6, x * (1 + pan) / 1.6], 1)
        a, b = max(0, i0), min(n, i0 + k); fx[a:b] += st[a - i0:b - i0]
    def golpe(c, gain):
        k = int(.9 * sr); tt = np.arange(k) / sr
        x = np.sin(2 * np.pi * (48 + 40 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 5.5)
        x += ruido_filtrado(.9, 80, 600) / 6 * np.exp(-tt * 14)
        x = x / np.abs(x).max() * gain; i0 = int(c * sr)
        b = min(n, i0 + k); fx[i0:b] += np.stack([x, x], 1)[:b - i0]
    def campana(c, gain, f=1318.5):
        k = int(1.8 * sr); tt = np.arange(k) / sr
        x = sum(a * np.sin(2 * np.pi * f * m * tt) * np.exp(-tt * d) for a, m, d in [(1, 1, 3.2), (.5, 2.01, 4.5), (.25, 3.0, 6), (.35, 1.5, 3.8)])
        x = x / np.abs(x).max() * gain; i0 = int(c * sr)
        b = min(n, i0 + k); fx[i0:b] += np.stack([x * .9, x], 1)[:b - i0]
    campana(.35, .10); campana(.55, .06, 1975.5)        # brillo del título
    whoosh(3.0, .55, .32)                                # barrido A→B
    whoosh(4.0, .30, .14, 900, 7000); whoosh(5.0, .30, .14, 900, 7000)   # destellos
    golpe(6.0, .38); whoosh(5.95, .35, .18)              # golpe de zoom
    whoosh(12.0, 2.0, .26, 200, 2500)                    # giro rápido
    whoosh(13.0, .55, .30)                               # barrido F→G
    whoosh(16.0, 1.2, .16, 200, 1500)                    # fundido al cierre
    golpe(16.8, .30); campana(16.85, .10, 987.8)         # «SILLETERO»
    campana(17.95, .07, 1318.5)                          # logo
    mix = mus + fx
    sf.write(ruta, mix, sr, subtype='FLOAT')

if __name__ == '__main__':
    wav = os.path.join(W_DIR, 'pro_mix.wav'); audio(wav)
    enc = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22'] if PREV else \
          ['-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-level', '5.2']
    ff = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                   '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000',
                   '-map', '0:v', '-map', '1:a', *enc, '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '320k',
                   '-shortest', '-movflags', '+faststart', OUT], stdin=sp.PIPE)
    N = int(round(D * FPS))
    for k in range(N):
        t = k / FPS
        f = imagen(t).astype(np.float32)
        L = luz(t)
        if L is not None: f = 255 - (255 - f) * (255 - L) / 255          # luz en modo pantalla
        q = cv2.resize(f, (OW // 8, OH // 8), interpolation=cv2.INTER_AREA)  # brillo de las altas luces
        q = cv2.GaussianBlur(np.maximum(q - 175, 0), (0, 0), 6)
        f += cv2.resize(q, (OW, OH), interpolation=cv2.INTER_LINEAR) * .55
        d = destello(t)
        if d > 0: f = f * (1 - d) + np.float32([200, 236, 255]) * d
        c = capa()
        if not c['vacia']: f = f * c['ia'] + c['ca']
        ff.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        for n_ in [p['n'] for p in PLAN if p['b'] < t - .05 and p['n'] in lectores]:
            lectores.pop(n_).close()
        if k % 60 == 0: print(f'{k}/{N}', flush=True, file=sys.stderr)
    ff.stdin.close(); ff.wait(); capas.kill()
    for L in lectores.values(): L.close()
    print('listo', OUT)
