# Casa Amiga · montaje orgánico 2027 (ver casa-amiga/DESIGN.md): tomas reales, cortes secos, una frase por toma y nada más. 1080x1920 a 30 fps, −14 LUFS.
# Uso: python3 organico.py guiones/<guion>.py <salida.mp4> [t1,t2,...]   (con tiempos: solo saca una hoja de control .jpg)
import sys, os, json, re, subprocess as sp, importlib.util, tempfile, numpy as np, cv2
GU, OUT = sys.argv[1:3]; HOJA = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None; B = os.path.dirname(os.path.abspath(__file__))
sp_ = importlib.util.spec_from_file_location('g', GU); G = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(G); FPS, W, H = 30, 1080, 1920; cv2.setNumThreads(3)
b = np.array(json.load(open(G.REJILLA[0]))); i = np.arange(len(b)); ok = (b >= G.REJILLA[1] - .5) & (b < G.REJILLA[1] + 22); m, c = np.polyfit(i[ok], b[ok], 1); k0 = next(j for j in i if j % 4 == G.REJILLA[2] and b[j] >= G.REJILLA[1] - .25)
MUS0 = max(0, m * k0 + c - .02); p = lambda n: round(n * m * FPS) / FPS; D = p(G.TOMAS[-1]['h']); a = 0
for s in G.TOMAS: s['a'], s['b'] = a, p(s['h']); a = s['b']
sm = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, x))); DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
class Toma:                                             # lee solo el pedazo que se usa, ya recortado a 9:16, y crea los cuadros intermedios con flujo óptico
    def __init__(s, q):
        r = json.loads(sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,avg_frame_rate', '-of', 'json', q['clip']], capture_output=True, text=True).stdout)['streams'][0]; w, h = r['width'], r['height']; n, d = map(float, r['avg_frame_rate'].split('/')); fps = n / d
        u1 = q.get('u1', q['u0'] + (q['b'] - q['a']) * q['v'] + .15); vf = []
        if 'corte' in q: vf.append('crop=' + q['corte']); w, h = map(int, q['corte'].split(':')[:2])
        cx, y0, al = q['rec']; ch = al * h; cw = ch * 9 / 16; x0 = min(max(cx * w - cw / 2, 0), w - cw); vf += [f'crop={int(cw)}:{int(ch)}:{int(x0)}:{int(y0 * h)}', f'scale={W}:{H}:flags=lanczos']
        if 'pts' in q: P = np.array(json.load(open(q['pts']))); sel = np.arange(len(P)); s.t = P; args = ['-i', q['clip']]
        else: args = ['-ss', str(q['u0']), '-t', str(u1 - q['u0']), '-i', q['clip']]; s.t = None
        if s.t is None and fps > 50 and q['v'] >= .99: vf.insert(0, 'fps=30'); fps = 30
        raw = sp.run(['ffmpeg', '-v', 'error'] + args + ['-fps_mode', 'passthrough', '-vf', ','.join(vf), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE).stdout; s.F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
        if s.t is None: s.t = q['u0'] + np.arange(len(s.F)) / fps
        s.t = s.t[:len(s.F)]; s.last = None
    def get(s, u):
        u = min(u, s.t[-1] - 1e-4); j = max(0, min(int(np.searchsorted(s.t, u, 'right')) - 1, len(s.F) - 2)); r = float(np.clip((u - s.t[j]) / (s.t[j + 1] - s.t[j]), 0, 1))
        if r < .04: return s.F[j]
        if r > .96: return s.F[j + 1]
        if s.last != j:
            g = [cv2.resize(cv2.cvtColor(s.F[q], cv2.COLOR_BGR2GRAY), (W // 2, H // 2), interpolation=cv2.INTER_AREA) for q in (j, j + 1)]; up = lambda f: cv2.resize(cv2.GaussianBlur(f, (0, 0), 2), (W, H)) * 2; s.f1, s.f0 = up(DIS.calc(g[0], g[1], None)), up(DIS.calc(g[1], g[0], None)); s.last = j
        x = cv2.remap(s.F[j], xx - s.f1[..., 0] * r, yy - s.f1[..., 1] * r, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); y = cv2.remap(s.F[j + 1], xx - s.f0[..., 0] * (1 - r), yy - s.f0[..., 1] * (1 - r), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return cv2.addWeighted(x, 1 - r, y, r, 0)
class Foto:                                             # foto quieta con un poquito de profundidad y pulso de mano
    def __init__(s, q): s.z, s.cx = q.get('z', 1.045), q.get('cx', .5); s.im = cv2.imread(q['foto'] + '.jpg'); d = cv2.imread(q['foto'] + '-prof.png', 0).astype(np.float32) / 255; s.d = cv2.resize(d, (s.im.shape[1] // 4, s.im.shape[0] // 4), interpolation=cv2.INTER_CUBIC)
    def get(s, x, t):
        h, w = s.im.shape[:2]; e = max(W / w, H / h) * (s.z + .02 * x); mx, my = 2.4 * np.sin(1.7 * t) + 1.3 * np.sin(3.1 * t + 2), 2.0 * np.sin(1.35 * t + 1) + 1.1 * np.sin(2.7 * t); X = (xx - W / 2) / e + max(s.cx * w, W / 2 / e + 5) + mx; Y = (yy - H / 2) / e + h / 2 + my; X, Y = X.astype(np.float32), Y.astype(np.float32); x = float(x)
        dd = cv2.remap(s.d, X / 4, Y / 4, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - .5; return cv2.remap(s.im, X - dd * 26 * (x - .5), Y - dd * 6 * (x - .5), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def color(f, g):
    f = f.astype(np.float32) * g.get('e', 1); w, s = g.get('w', 0), g.get('s', 1)
    if g.get('gam', 1) != 1: f = 255 * np.power(np.clip(f, 0, 255) / 255, g['gam'])
    if w: f = f * np.float32([1 - .10 * w, 1 + .012 * w, 1 + .10 * w])
    if s != 1: gr = f.mean(2, keepdims=True); f = gr + (f - gr) * s
    return np.where(f > 220, 220 + 35 * np.tanh((f - 220) / 40), f)                  # el pelo blanco no se quema
TMP = tempfile.mkdtemp(); json.dump(G.TEXTOS, open(TMP + '/t.json', 'w')); sp.run(['node', B + '/textos.js', TMP + '/t.json', TMP], check=True); TX = []
for n, t in enumerate(G.TEXTOS):
    im = cv2.imread(f'{TMP}/t{n}.png', -1).astype(np.float32); a_ = im[..., 3:] / 255; ys = np.where(a_[..., 0].max(1) > .5)[0]; y0, y1 = ys[0], ys[-1]
    sh = np.exp(-(np.maximum(np.abs(yy - (y0 + y1) / 2) - (y1 - y0) / 2, 0) / 150) ** 2)[..., None] * t.get('sombra', .24); TX.append((im[..., :3] * a_, a_, sh))      # sombra suave detrás de la frase
ACT = [None, None]
def cuadro(k):
    t = k / FPS; n = max(j for j, s in enumerate(G.TOMAS) if s['a'] <= t + 1e-6); s = G.TOMAS[n]
    if ACT[0] != n: ACT[0], ACT[1] = n, (Toma if 'clip' in s else Foto)(s)
    f = ACT[1].get(s['u0'] + (t - s['a']) * s['v']) if 'clip' in s else ACT[1].get((t - s['a']) / (s['b'] - s['a']), t)
    f = color(f, s.get('g', {})); q, a_, sh = TX[n]; return np.clip(f * (1 - sh) * (1 - a_) + q, 0, 255).astype(np.uint8)
if HOJA:
    fs = [cv2.resize(cuadro(int(round(t * FPS))), (432, 768), interpolation=cv2.INTER_AREA) for t in HOJA]; n = 6
    while len(fs) % n: fs.append(np.zeros_like(fs[0]))
    cv2.imwrite(OUT, np.vstack([np.hstack(fs[i:i + n]) for i in range(0, len(fs), n)]), [cv2.IMWRITE_JPEG_QUALITY, 90]); print('dura', D, [s['a'] for s in G.TOMAS]); sys.exit()
def loud(args, af): r = sp.run(['ffmpeg', '-hide_banner', '-nostats'] + args + ['-vn', '-af', af + ',ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
ent, fil = [], []; ma = ['-ss', f'{MUS0:.3f}', '-t', f'{D:.3f}', '-i', G.MUSICA]; ent += ma; vm = getattr(G, 'VOL_MUSICA', -18) - loud(ma, 'anull'); fil.append(f'[0:a]volume={vm:.2f}dB,aformat=sample_rates=48000:channel_layouts=stereo[a0]')
for j, x in enumerate(G.AUDIO, 1):
    e_ = ['-ss', str(x['u0']), '-t', str(x['d']), '-i', x['f']]; lim = 'highpass=f=300,lowpass=f=7000,afftdn=nr=14:nf=-48,apad=pad_dur=2'; v = min(x['lufs'] - loud(e_, lim), 30); ent += e_
    fil.append(f"[{j}:a]highpass=f=300,lowpass=f=7000,afftdn=nr=14:nf=-48,volume={v:.2f}dB,afade=t=in:d=0.12,afade=t=out:st={x['d'] - .25:.2f}:d=0.25,aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(p(x['p']) * 1000)}:all=1[a{j}]")
fil.append(''.join(f'[a{j}]' for j in range(len(G.AUDIO) + 1)) + f'amix=inputs={len(G.AUDIO) + 1}:normalize=0:duration=longest,atrim=0:{D:.3f},afade=t=in:d=0.02,afade=t=out:st={D - 1.3:.3f}:d=1.3:curve=qsin[m]')
sp.run(['ffmpeg', '-v', 'error', '-y'] + ent + ['-filter_complex', ';'.join(fil), '-map', '[m]', TMP + '/m.wav'], check=True); g = -14 - loud(['-i', TMP + '/m.wav'], 'anull'); sp.run(['ffmpeg', '-v', 'error', '-y', '-i', TMP + '/m.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=.84:level=0:attack=3:release=60', '-ar', '48000', TMP + '/f.wav'], check=True)
P = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', TMP + '/f.wav', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-t', f'{D:.3f}', '-movflags', '+faststart', OUT + '.tmp.mp4'], stdin=sp.PIPE)
for k in range(round(D * FPS)): P.stdin.write(cuadro(k).tobytes())
P.stdin.close(); assert P.wait() == 0; os.replace(OUT + '.tmp.mp4', OUT); print('listo', OUT, D)
