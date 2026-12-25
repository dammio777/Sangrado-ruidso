# Casa Amiga · montaje «casero» (22 dic 2026): tomas reales y fotos con profundidad, cortes secos al ritmo de la canción,
# una frase en amarillo y nada más. Vertical 1080x1920 a 30 fps, música a −14 LUFS.
# Uso: python3 casero.py guiones/<c1..c5>.py <salida.mp4> [t1,t2,...]   (con tiempos: solo saca una hoja de control en .jpg)
import sys, os, json, subprocess as sp, importlib.util, numpy as np, cv2, tempfile
GUION, OUT = sys.argv[1:3]; HOJA = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, 'guiones'))
spec = importlib.util.spec_from_file_location('g', GUION); G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
FPS, W, H, D = 30, 1080, 1920, G.D; cv2.setNumThreads(2)
sm = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, x)))
class Clip:
    def __init__(s, ruta, u0):
        q = json.loads(sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,avg_frame_rate', '-of', 'json', ruta], capture_output=True, text=True).stdout)['streams'][0]
        s.w, s.h = q['width'], q['height']; a, b = q['avg_frame_rate'].split('/'); s.fps = float(a) / float(b); s.u0 = u0; s.n = -1; s.fr = s.pr = None
        s.p = sp.Popen(['ffmpeg', '-v', 'error', '-ss', f'{u0:.4f}', '-i', ruta, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE, bufsize=s.w * s.h * 3)
    def get(s, u):                                       # mezcla los dos cuadros vecinos cuando va en cámara lenta
        k = (u - s.u0) * s.fps; i = int(k + 1e-6); fr = k - i
        while s.n < i + 1:
            b = s.p.stdout.read(s.w * s.h * 3); s.n += 1; s.pr = s.fr
            if len(b) == s.w * s.h * 3: s.fr = np.frombuffer(b, np.uint8).reshape(s.h, s.w, 3)
        a = s.pr if s.pr is not None else s.fr
        return cv2.addWeighted(a, 1 - fr, s.fr, fr, 0) if fr > .04 else a
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); FOT = {}; CL = {}
def mano(t, k=1.0):                                      # pulso de cámara en mano, muy leve
    return float(k * (2.6 * np.sin(1.7 * t + .4) + 1.5 * np.sin(3.1 * t + 2))), float(k * (2.2 * np.sin(1.35 * t + 1.1) + 1.3 * np.sin(2.7 * t)))
def bajar(im, dy, banda=.07):                            # corre la toma hacia abajo y completa arriba con su propio fondo desenfocado
    h, w = im.shape[:2]; n = int(dy * h); ba = int(banda * h); tira = np.vstack([im[:ba], im[:ba][::-1]]); r = np.vstack([np.tile(tira, (n // (2 * ba) + 2, 1, 1))[-n:], im[:h - n]])
    b = cv2.resize(cv2.GaussianBlur(cv2.resize(r, (w // 16, h // 16), interpolation=cv2.INTER_AREA), (0, 0), 7), (w, h), interpolation=cv2.INTER_CUBIC); k = np.clip((n + .05 * h - np.arange(h)) / (.09 * h), 0, 1)[:, None, None]; k = (k * k * (3 - 2 * k)).astype(np.float32)
    return (r * (1 - k) + b * k).astype(np.uint8)
def color(f, g):
    f = f * g.get('e', 1.0)
    if g.get('gam', 1) != 1: f = 255 * np.power(np.clip(f, 0, 255) / 255, g['gam'])
    w, l, s, c = g.get('w', 0), g.get('lift', 0), g.get('s', 1), g.get('c', 0)
    if l: f = f + l * (255 - f) * (1 - f / 255)
    if w: f = f * np.float32([1 - .10 * w, 1 + .015 * w, 1 + .11 * w])
    if g.get('fondo'): k = np.clip(1 - cv2.GaussianBlur(f.max(2), (0, 0), .9) / 125, 0, 1)[..., None]; f = f + k * np.float32(g['fondo'][::-1])   # calienta el fondo negro
    if g.get('cielo'): mx = f.max(2); k = np.clip((mx - 135) / 60, 0, 1) * np.clip(1 - (mx - f.min(2)) / 60, 0, 1) * np.clip(1.25 - 1.5 * yy / H, 0, 1); f = f + g['cielo'] * cv2.GaussianBlur(k, (0, 0), 2)[..., None] * np.float32([16, -4, -34])   # azul suave al cielo nublado
    if s != 1: gr = f.mean(2, keepdims=True); f = gr + (f - gr) * s
    if c: f = 128 + (f - 128) * (1 + c)
    return f
def toma(i, s, t):
    lt = t - s['a']; x = min(1, max(0, lt / (s['b'] - s['a']))); x = sm(x) * .35 + x * .65
    z = s.get('z', (1.02, 1.07)); z = z[0] + (z[1] - z[0]) * x; c0 = s.get('c', (.5, .5)); c1 = s.get('c1', c0); cx, cy = [a + (b - a) * x for a, b in zip(c0, c1)]
    if 'clip' in s:
        if i not in CL: CL[i] = Clip(os.path.join(G.S, s['clip']), s.get('u0', 0))
        im = CL[i].get(s.get('u0', 0) + s.get('v', 1.0) * lt)
        if s.get('dy'): im = bajar(im, s['dy'])
        h, w = im.shape[:2]; e = max(W / w, H / h) * z; mx, my = 0, 0; hw, hh = W / 2 / e, H / 2 / e; px, py = min(max(cx * w, hw), w - hw), min(max(cy * h, hh), h - hh)
        f = cv2.warpAffine(im, np.float32([[e, 0, W / 2 - e * px], [0, e, H / 2 - e * py]]), (W, H), flags=cv2.INTER_CUBIC if e > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
    else:
        if s['foto'] not in FOT:
            r = os.path.join(G.V, s['foto']); im = cv2.imread(r + '.jpg'); d = cv2.imread(r + '-prof.png', 0).astype(np.float32) / 255; FOT[s['foto']] = (im, cv2.resize(d, (im.shape[1] // 4, im.shape[0] // 4), interpolation=cv2.INTER_CUBIC))
        im, d = FOT[s['foto']]; h, w = im.shape[:2]; e = max(W / w, H / h) * max(z, 1.035); mx, my = mano(t + i * 1.7, s.get('pulso', 1)); hw, hh = W / 2 / e + 9, H / 2 / e + 9
        px, py = min(max(cx * w, hw), w - hw), min(max(cy * h, hh), h - hh); X = (xx - W / 2) / e + px + mx; Y = (yy - H / 2) / e + py + my
        dd = cv2.remap(d, X / 4, Y / 4, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - s.get('eje', .5); p = s.get('p', (16, 4)); k = x - .5   # paralaje: lo cercano se mueve más que lo lejano
        ac = s.get('ac', .022) * x                       # y la cámara entra: lo cercano crece más
        f = cv2.remap(im, X - dd * p[0] * k * 2 - (xx - W / 2) / e * dd * ac, Y - dd * p[1] * k * 2 - (yy - H / 2) / e * dd * ac, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return color(f.astype(np.float32), s.get('g', {}))
TMP = tempfile.mkdtemp(); json.dump(dict(frase=G.FRASE, notas=[dict(t=n['t'], **({'y': n['y']} if 'y' in n else {})) for n in G.NOTAS], y=G.Y, yNota=getattr(G, 'YNOTA', G.Y), tam=getattr(G, 'TAM', 124), tamNota=getattr(G, 'TAMNOTA', 68), cierre=getattr(G, 'CIERRE', None)), open(TMP + '/c.json', 'w'))
sp.run(['node', os.path.join(B, 'capas-texto.js'), TMP + '/c.json', TMP], check=True)
def png(n):
    im = cv2.imread(f'{TMP}/{n}.png', cv2.IMREAD_UNCHANGED).astype(np.float32); ys, xs = np.where(im[..., 3] > 0); a, b, c, d = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; q = im[a:b, c:d]; return a, b, c, d, q[..., :3] * q[..., 3:] / 255, q[..., 3:] / 255
def pegar(f, L, o):
    if o > .003: a, b, c, d, q, m = L; f[a:b, c:d] = f[a:b, c:d] * (1 - m * o) + q * o
FR = [png(f'frase{i}') for i in range(len(G.FRASE))]; NT = [png(f'nota{i}') for i in range(len(G.NOTAS))]; AR, FI = png('arroba'), png('fin')
VI = (1 - .085 * np.clip(((xx / W - .5) ** 2 + (yy / H - .5) ** 2) / .5, 0, 1) ** 1.4)[..., None]; rg = np.random.default_rng(5)
GR = [cv2.GaussianBlur(rg.standard_normal((H, W)).astype(np.float32), (0, 0), .8)[..., None] * 3.0 for _ in range(7)]
yt = getattr(G, 'SOMBRA', (G.Y + 260, 420, .26)); SO = np.exp(-((yy - yt[0]) / yt[1]) ** 2 / 2)[..., None] * yt[2]                     # sombra suave detrás del texto
def cuadro(k):
    t = k / FPS; i = max(j for j, s in enumerate(G.SHOTS) if s['a'] <= t + 1e-6); f = toma(i, G.SHOTS[i], t); cz = sm((t - G.FIN) / .5)
    q = cv2.resize(f, (W // 8, H // 8), interpolation=cv2.INTER_AREA); q = cv2.GaussianBlur(np.maximum(q - 185, 0), (0, 0), 7) * np.float32([.75, .92, 1.1]); f += cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR) * .42   # halo cálido de película
    f = np.where(f > 215, 215 + 40 * np.tanh((f - 215) / 46), f)
    if cz > 0: b = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), .1 + 4 * cz), (W, H), interpolation=cv2.INTER_CUBIC); f = f * (1 - cz) + b * cz; f = f * (1 - .42 * cz) + np.float32([14, 30, 52]) * .42 * cz
    f = f * VI * (1 - SO * (1 - cz)) + GR[(k * 3) % 7]
    for j, L in enumerate(FR): pegar(f, L, min(1, max(0, (t - G.LINEAS[j]) / .1 + .34)) * min(1, max(0, (G.FRASE_FIN - t) / .07)))
    for L, n in zip(NT, G.NOTAS): pegar(f, L, (min(1, max(0, (t - n['a']) / .1 + .34)) if t >= n['a'] - 1e-6 else 0) * min(1, max(0, (n['b'] - t) / .07)))
    pegar(f, AR, 1 - cz); pegar(f, FI, sm((t - G.FIN - .12) / .4)); return np.clip(f, 0, 255).astype(np.uint8)
if HOJA:
    fs = [cv2.resize(cuadro(int(t * FPS)), (360, 640), interpolation=cv2.INTER_AREA) for t in HOJA]; n = 5
    while len(fs) % n: fs.append(np.zeros_like(fs[0]))
    cv2.imwrite(OUT, np.vstack([np.hstack(fs[i:i + n]) for i in range(0, len(fs), n)]), [cv2.IMWRITE_JPEG_QUALITY, 88]); sys.exit()
wav = TMP + '/m.wav'; fa = f'afade=t=in:d=0.03,afade=t=out:st={D - G.FADE:.3f}:d={G.FADE:.3f}:curve=qsin'
base = ['ffmpeg', '-v', 'info', '-hide_banner', '-nostats', '-y', '-ss', f'{G.MUS_OFF:.3f}', '-t', f'{D:.3f}', '-i', G.MUSICA, '-vn']
r = sp.run(base + ['-af', fa + ',loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
sp.run(base + ['-af', fa + f",loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", '-ar', '48000', '-ac', '2', wav], capture_output=True, check=True)
P = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', OUT + '.tmp.mp4'], stdin=sp.PIPE)
for k in range(round(D * FPS)): P.stdin.write(cuadro(k).tobytes())
P.stdin.close(); assert P.wait() == 0; os.replace(OUT + '.tmp.mp4', OUT); print('listo', OUT)
