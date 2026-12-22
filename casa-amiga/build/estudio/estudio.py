# Casa Amiga · estudio de edición (videos naturales y turísticos).
# Monta un video vertical 1080x1920 a 60 fps a partir de un guion en Python (carpeta guiones/):
#   - planos de video real (ya estabilizados) o fotos, con acercamientos suaves, paneos y rampas de velocidad;
#   - transiciones: fundido (cuando dos planos se cruzan), barrido con desenfoque, destello cálido, golpe de zoom;
#   - color cálido y claro por plano (las tomas del atardecer se levantan), brillo en altas luces, viñeta suave,
#     grano fino y manchas de luz cálida (light leaks) en modo pantalla;
#   - encima, la capa de textos animados de una página HTML (capas.js la fotografía cuadro a cuadro);
#   - debajo, la música con efectos de sonido suaves, normalizada a −14 LUFS.
# Uso: python3 estudio.py guiones/<guion>.py <salida.mp4> [borrador]
import sys, os, subprocess as sp, struct, math, hashlib, importlib.util
import numpy as np, cv2, soundfile as sf

GUION, OUT = sys.argv[1:3]
PREV = len(sys.argv) > 3 and sys.argv[3] == 'borrador'
B = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('guion', GUION); G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)

FPS = 60; D = G.D
K = 0.5 if PREV else 1.0
OW, OH = int(1080 * K), int(1920 * K)
SEG = getattr(G, 'SEG', os.environ.get('SEG', ''))

ease = lambda x: (lambda x: 4*x*x*x if x < .5 else 1 - (-2*x + 2)**3 / 2)(min(1, max(0, x)))
suave = lambda x: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, x)))
lerp = lambda a, b, x: a + (b - a) * x

# ---------------------------------------------------------------- lectura de clips
class Lector:
    def __init__(s, ruta, u0):
        s.ruta = ruta
        pr = sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                     '-of', 'csv=p=0', ruta], capture_output=True, text=True).stdout.split(',')
        s.w, s.h = int(pr[0]), int(pr[1])
        s.i0 = max(0, int(round(u0 * FPS)) - 1)
        s.p = sp.Popen(['ffmpeg', '-v', 'error', '-ss', f'{s.i0 / FPS:.4f}', '-i', ruta,
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE, bufsize=s.w * s.h * 3 * 2)
        s.cur, s.fr, s.hist = s.i0 - 1, None, {}
    def get(s, i):
        i = max(i, s.i0)
        while s.cur < i:
            buf = s.p.stdout.read(s.w * s.h * 3)
            if len(buf) < s.w * s.h * 3: break           # fin del clip: se queda el último cuadro
            s.cur += 1; s.fr = np.frombuffer(buf, np.uint8).reshape(s.h, s.w, 3)
            s.hist[s.cur] = s.fr
            for k in [k for k in s.hist if k < s.cur - 8]: del s.hist[k]
        return s.hist.get(i, s.fr)
    def close(s): s.p.kill(); s.p.wait()

FOTOS = {}
def foto(ruta, modo):
    key = (ruta, modo)
    if key in FOTOS: return FOTOS[key]
    im = cv2.imread(ruta, cv2.IMREAD_COLOR)
    h, w = im.shape[:2]
    if modo == 'tarjeta':                               # foto horizontal: tarjeta grande sobre la misma foto desenfocada
        W2, H2 = int(1440), int(2560)
        s = max(W2 / w, H2 / h); bg = cv2.resize(im, (int(w * s) + 2, int(h * s) + 2), interpolation=cv2.INTER_AREA)
        y0 = (bg.shape[0] - H2) // 2; x0 = (bg.shape[1] - W2) // 2; bg = bg[y0:y0 + H2, x0:x0 + W2]
        bg = cv2.GaussianBlur(cv2.resize(bg, (W2 // 8, H2 // 8), interpolation=cv2.INTER_AREA), (0, 0), 6)
        bg = cv2.resize(bg, (W2, H2), interpolation=cv2.INTER_CUBIC).astype(np.float32) * .78
        cw = int(W2 * .90); s = cw / w; ch = int(h * s)
        card = cv2.resize(im, (cw, ch), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC).astype(np.float32)
        r = 46; m = np.zeros((ch, cw), np.float32)
        cv2.rectangle(m, (r, 0), (cw - r, ch), 1, -1); cv2.rectangle(m, (0, r), (cw, ch - r), 1, -1)
        for cx, cy in [(r, r), (cw - r, r), (r, ch - r), (cw - r, ch - r)]: cv2.circle(m, (cx, cy), r, 1, -1, cv2.LINE_AA)
        cx0 = (W2 - cw) // 2; cy0 = int(H2 * .46 - ch / 2)
        sh = np.zeros((H2, W2), np.float32); sh[cy0 + 30:cy0 + 30 + ch, cx0:cx0 + cw] = m
        sh = cv2.GaussianBlur(sh, (0, 0), 40)[..., None] * .55
        bg = bg * (1 - sh)
        reg = bg[cy0:cy0 + ch, cx0:cx0 + cw]; a = m[..., None]
        bg[cy0:cy0 + ch, cx0:cx0 + cw] = reg * (1 - a) + card * a
        im = np.clip(bg, 0, 255).astype(np.uint8)
    FOTOS[key] = im
    return im

# ---------------------------------------------------------------- color
def graduar(f, g):
    if not g: return f
    e = g.get('e', 1.0)
    if e != 1: f = f * e
    gam = g.get('gam', 1.0)
    if gam != 1: f = 255 * np.power(np.clip(f, 0, 255) / 255, gam)
    l = g.get('lift', 0)
    if l: f = f + l * (255 - f) * (1 - f / 255)
    w = g.get('w', 0)
    if w: f = f * np.float32([1 - .10 * w, 1 + .015 * w, 1 + .11 * w])
    s = g.get('s', 1.0)
    if s != 1:
        gr = f.mean(axis=2, keepdims=True); f = gr + (f - gr) * s
    c = g.get('c', 0)                                    # contraste suave alrededor del gris medio
    if c: f = 128 + (f - 128) * (1 + c)
    return f

# ---------------------------------------------------------------- planos
lectores, ultimo = {}, {}
def transformar(im, z, cx, cy, rot=0):
    h, w = im.shape[:2]
    s0 = max(OW / w, OH / h); s = s0 * z
    hw, hh = OW / (2 * s), OH / (2 * s)
    cx = min(max(cx * w, hw), w - hw); cy = min(max(cy * h, hh), h - hh)
    M = np.float32([[s, 0, OW / 2 - s * cx], [0, s, OH / 2 - s * cy]])
    if rot:
        R = cv2.getRotationMatrix2D((OW / 2, OH / 2), rot, 1.0)
        M = (np.vstack([R, [0, 0, 1]]) @ np.vstack([M, [0, 0, 1]]))[:2].astype(np.float32)
    return cv2.warpAffine(im, M, (OW, OH), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def plano(i, sh, t):
    lt = t - sh['a']; dur = sh['b'] - sh['a']
    x = suave(lt / dur) if sh.get('curva', 'suave') == 'suave' else min(1, max(0, lt / dur))
    z = lerp(*sh.get('z', (1.0, 1.06)), x)
    c0 = sh.get('c', (.5, .5)); c1 = sh.get('c1', c0)
    cx, cy = lerp(c0[0], c1[0], x), lerp(c0[1], c1[1], x)
    rot = lerp(*sh.get('rot', (0, 0)), x)
    if 'clip' in sh:
        U = sh.get('U') or (lambda l, u0=sh.get('u0', 0), v=sh.get('v', 1.0): u0 + v * l)
        u = U(lt); k = int(round(u * FPS))
        if i not in lectores: lectores[i] = Lector(os.path.join(SEG, sh['clip']), U(0))
        L = lectores[i]
        if sh.get('mb') and i in ultimo and k - ultimo[i] > 1:     # mezcla de cuadros saltados = desenfoque de movimiento real
            fs = [L.get(j).astype(np.float32) for j in range(ultimo[i] + 1, k + 1)]
            im = (sum(fs) / len(fs)).astype(np.uint8)
        else:
            im = L.get(k)
        ultimo[i] = k
    else:
        im = foto(sh['foto'], sh.get('modo', 'cubrir'))
    f = transformar(im, z, cx, cy, rot).astype(np.float32)
    f = graduar(f, sh.get('g'))
    if 'bl' in sh:
        sg = sh['bl'](t) * K
        if sg > .5: f = blur_g(f, sg)
    return f

def blur_h(f, px):
    if px < 2: return f
    s = cv2.resize(f, (OW // 4, OH // 4), interpolation=cv2.INTER_AREA)
    s = cv2.blur(s, (max(3, int(px / 4) | 1), 1))
    return cv2.resize(s, (OW, OH), interpolation=cv2.INTER_LINEAR)
def blur_v(f, px):
    if px < 2: return f
    s = cv2.resize(f, (OW // 4, OH // 4), interpolation=cv2.INTER_AREA)
    s = cv2.blur(s, (1, max(3, int(px / 4) | 1)))
    return cv2.resize(s, (OW, OH), interpolation=cv2.INTER_LINEAR)
def blur_g(f, sg):
    if sg < .5: return f
    s = cv2.resize(f, (OW // 4, OH // 4), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), sg / 4 + .1)
    return cv2.resize(s, (OW, OH), interpolation=cv2.INTER_LINEAR)
def mover(f, dx, dy=0):
    return cv2.warpAffine(f, np.float32([[1, 0, dx], [0, 1, dy]]), (OW, OH), borderMode=cv2.BORDER_REFLECT)
def escalar(f, s):
    return cv2.warpAffine(f, cv2.getRotationMatrix2D((OW / 2, OH / 2), 0, s), (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

SHOTS = G.SHOTS
WHIP = getattr(G, 'WHIP', {}); FLASH = getattr(G, 'FLASH', []); PUNCH = getattr(G, 'PUNCH', [])
def imagen(t):
    act = [(i, s) for i, s in enumerate(SHOTS) if s['a'] <= t < s['b']]
    if not act: act = [(len(SHOTS) - 1, SHOTS[-1])]
    if len(act) >= 2:                                   # dos planos a la vez = fundido
        (i0, s0), (i1, s1) = act[-2], act[-1]
        x = ease((t - s1['a']) / max(1e-3, s0['b'] - s1['a']))
        f = plano(i0, s0, t) * (1 - x) + plano(i1, s1, t) * x
    else:
        f = plano(*act[0], t)
    for c, d in WHIP.items():                           # barrido: sale acelerando, entra frenando
        w = .17; vert = d in ('arriba', 'abajo'); sg = -1 if d in (-1, 'arriba') else 1
        if c - w <= t < c + w:
            p = (t - (c - w)) / w if t < c else 1 - (t - c) / w
            off = (-sg if t < c else sg) * (OH if vert else OW) * .5 * p * p
            f = mover(f, 0, off) if vert else mover(f, off)
            f = blur_v(f, OH * .45 * p) if vert else blur_h(f, OW * .5 * p)
    for c in PUNCH:
        if c - .14 <= t < c:
            p = (t - (c - .14)) / .14; f = blur_g(escalar(f, 1 + .16 * p * p), 24 * p * K)
        elif c <= t < c + .22:
            p = 1 - (t - c) / .22; f = blur_g(escalar(f, 1 + .12 * p * p), 20 * p * K)
    return f

# ---------------------------------------------------------------- luz, brillo, viñeta, grano
LW, LH = 90, 160
yy, xx = np.mgrid[0:LH, 0:LW].astype(np.float32)
def bump(t, a, b, sube=.35, baja=.6):
    return min(1, max(0, (t - a) / sube)) * min(1, max(0, (b - t) / baja))
LEAKS = getattr(G, 'LEAKS', [])
BASE_LEAK = getattr(G, 'BASE_LEAK', .10)
def luz(t):
    I = BASE_LEAK + sum(v * bump(t, a, b, .35, .6) for a, b, v in LEAKS)
    if I < .02: return None
    m = np.zeros((LH, LW, 3), np.float32)
    for (x0, y0, vx, vy, r, col, w) in [(-10, 30, 9, 2, 38, (60, 150, 255), 1.0),
                                         (100, 120, -7, -3, 30, (90, 190, 255), .7),
                                         (40, 170, 4, -6, 26, (40, 110, 240), .55)]:
        x, y = x0 + vx * t, y0 + vy * t
        g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r))[..., None]
        m += g * np.float32(col) * w
    return cv2.resize(np.clip(m * I, 0, 255), (OW, OH), interpolation=cv2.INTER_CUBIC)
def destello(t):
    return max([max(0, 1 - abs(t - c) / .11) for c in FLASH] + [0]) * .34

vy, vx = np.mgrid[0:OH, 0:OW].astype(np.float32)
VIG = (1 - getattr(G, 'VINETA', .16) * np.clip(((vx / OW - .5) ** 2 / .25 + (vy / OH - .5) ** 2 / .25 - .35) / .65, 0, 1) ** 1.6)[..., None]
rng = np.random.default_rng(3)
GRANOS = [cv2.GaussianBlur(rng.standard_normal((OH, OW)).astype(np.float32), (0, 0), .7)[..., None] * 3.2 for _ in range(6)]
GRADO = getattr(G, 'GRADO', dict(w=.35, s=1.04, c=.04))

# ---------------------------------------------------------------- capa de textos
capas = sp.Popen(['node', os.path.join(B, 'capas.js'), os.path.join(B, G.PAGE), str(FPS), str(D), '0.5' if PREV else '1'],
                 stdout=sp.PIPE, bufsize=1 << 24)
cache = {'h': None}
def capa():
    n = struct.unpack('>I', capas.stdout.read(4))[0]; png = capas.stdout.read(n)
    h = hashlib.md5(png).digest()
    if h != cache['h']:
        im = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_UNCHANGED)
        if im.ndim == 2: im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGRA)
        elif im.shape[2] == 3: im = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA)
        if im.shape[1] != OW: im = cv2.resize(im, (OW, OH), interpolation=cv2.INTER_AREA)
        a = im[..., 3:4].astype(np.float32) / 255
        cache.update(h=h, ca=im[..., :3].astype(np.float32) * a, ia=1 - a, vacia=bool(a.max() == 0))
    return cache

# ---------------------------------------------------------------- sonido
def audio(ruta):
    sr = 48000; n = int(D * sr)
    m = sp.run(['ffmpeg', '-v', 'error', '-ss', str(G.MUS_OFF), '-t', str(D), '-i', G.MUSICA, '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'],
               stdout=sp.PIPE).stdout if getattr(G, 'MUSICA', None) else b''   # MUSICA = None: video sin música (pista muda)
    mus = np.frombuffer(m, np.float32).reshape(-1, 2).copy()
    mus = np.pad(mus, ((0, max(0, n - len(mus))), (0, 0)))[:n]
    tt = np.arange(n) / sr
    mus *= (np.clip(tt / .25, 0, 1) * np.clip((D - tt) / getattr(G, 'MUS_FADE', 1.6), 0, 1) ** 1.5)[:, None]
    fx = np.zeros_like(mus); r = np.random.default_rng(7)
    def ruido(dur, f0, f1):
        k = int(dur * sr); x = r.standard_normal(k).astype(np.float32)
        X = np.fft.rfft(x); fr = np.fft.rfftfreq(k, 1 / sr)
        X *= np.exp(-(np.log(fr + 1) - math.log(math.sqrt(f0 * f1))) ** 2 / (2 * .7 ** 2))
        return np.fft.irfft(X, k).astype(np.float32)
    def poner(c, x, pan=0.0):
        i0 = int(c * sr); k = len(x); a, b = max(0, i0), min(n, i0 + k)
        if b <= a: return
        st = np.stack([x * (1 - pan) , x * (1 + pan)], 1)
        fx[a:b] += st[a - i0:b - i0]
    def whoosh(c, dur=.55, gain=.28, f0=300, f1=3500):
        k = int(dur * sr); u = np.arange(k) / k
        x = ruido(dur, f0, f0 * 3) * (1 - u) + ruido(dur, f1 / 3, f1) * u
        x = x * np.sin(np.pi * u) ** 2.2; x = x / (np.abs(x).max() + 1e-9) * gain
        i0 = int((c - dur / 2) * sr); pan = np.linspace(-.6, .6, k)
        a, b = max(0, i0), min(n, i0 + k)
        fx[a:b] += np.stack([x * (1 - pan) / 1.6, x * (1 + pan) / 1.6], 1)[a - i0:b - i0]
    def golpe(c, gain=.3):
        k = int(.9 * sr); u = np.arange(k) / sr
        x = np.sin(2 * np.pi * (48 + 40 * np.exp(-u * 18)) * u) * np.exp(-u * 5.5) + ruido(.9, 80, 600) / 6 * np.exp(-u * 14)
        poner(c, x / np.abs(x).max() * gain)
    def campana(c, gain=.08, f=1318.5):
        k = int(1.8 * sr); u = np.arange(k) / sr
        x = sum(a * np.sin(2 * np.pi * f * m_ * u) * np.exp(-u * d) for a, m_, d in [(1, 1, 3.2), (.5, 2.01, 4.5), (.25, 3.0, 6), (.35, 1.5, 3.8)])
        poner(c, x / np.abs(x).max() * gain, .05)
    def pop(c, gain=.12, f=900):                         # burbuja / tarjeta que aparece
        k = int(.12 * sr); u = np.arange(k) / sr
        x = np.sin(2 * np.pi * (f + 900 * u / .12) * u) * np.exp(-u * 38)
        poner(c, x / np.abs(x).max() * gain)
    def tap(c, gain=.10):                                # toque de pantalla
        k = int(.05 * sr); u = np.arange(k) / sr
        x = ruido(.05, 2000, 6000) * np.exp(-u * 120); poner(c, x / (np.abs(x).max() + 1e-9) * gain)
    def ding(c, gain=.10):                               # notificación suave (dos notas)
        campana(c, gain, 1567.98); campana(c + .11, gain * .8, 2093.0)
    for ev in getattr(G, 'SFX', []):
        {'whoosh': whoosh, 'golpe': golpe, 'campana': campana, 'pop': pop, 'tap': tap, 'ding': ding}[ev[0]](*ev[1:])
    sf.write(ruta, (mus * getattr(G, 'MUS_GAIN', 1.0) + fx), sr, subtype='FLOAT')

# ---------------------------------------------------------------- render
if __name__ == '__main__':
    wav = OUT + '.wav'; audio(wav)
    enc = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24'] if PREV else \
          ['-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-level', '4.2']
    ff = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                   '-i', wav, *(['-af', 'loudnorm=I=-14:TP=-1.5:LRA=11'] if getattr(G, 'MUSICA', None) or getattr(G, 'SFX', None) else []), '-ar', '48000',
                   '-map', '0:v', '-map', '1:a', *enc, '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '256k',
                   '-shortest', '-movflags', '+faststart', OUT], stdin=sp.PIPE)
    N = int(round(D * FPS))
    for k in range(N):
        t = k / FPS
        f = imagen(t)
        f = graduar(f, GRADO)
        L = luz(t)
        if L is not None: f = 255 - (255 - np.clip(f, 0, 255)) * (255 - L) / 255
        q = cv2.resize(f, (OW // 8, OH // 8), interpolation=cv2.INTER_AREA)
        q = cv2.GaussianBlur(np.maximum(q - 180, 0), (0, 0), 6)
        f += cv2.resize(q, (OW, OH), interpolation=cv2.INTER_LINEAR) * .5
        f *= VIG
        f += GRANOS[k % len(GRANOS)]
        d = destello(t)
        if d > 0: f = f * (1 - d) + np.float32([200, 236, 255]) * d
        c = capa()
        if not c['vacia']: f = f * c['ia'] + c['ca']
        ff.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        for i in [i for i in list(lectores) if SHOTS[i]['b'] < t - .05]:
            lectores.pop(i).close()
        if k % 120 == 0: print(f'{k}/{N}', flush=True, file=sys.stderr)
    ff.stdin.close(); ff.wait(); capas.kill()
    for L in lectores.values(): L.close()
    os.remove(wav)
    print('listo', OUT)
