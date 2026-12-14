"""Reel producido «Plan para esta noche cerca de Medellín» — Aero Burger.

Edición de creador: tomas nativas HD de noche, movimiento de cámara (push-in + punch-in), transiciones whip con
desenfoque de movimiento y destellos, gradación de color única + viñeta + grano, comida en tarjetas animadas (fotos
enteras), stickers de emojis Apple con rebote, subtítulos palabra por palabra estilo iPhone (Inter Display),
voz ElevenLabs con tiempos por palabra, efectos y ambiente generados en ElevenLabs. Final que empalma con el inicio.

    cd aeroburger/26-reel-producido && python3 src/reel.py out/PlanDeNoche.mp4
    python3 src/reel.py stills 0.5 4 9              # cuadros de revisión en el scratchpad
"""
import os, sys, json, hashlib, base64, re, subprocess, math, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); AB = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(AB, '24-videos-voz', 'src')); import emoji3d
SCR = '/tmp/claude-0/-home-user-Sangrado-ruidso/0b5a8461-eb45-580e-9088-2514990f7124/scratchpad'
CL = os.path.join(AB, '25-biblioteca-hd', 'clips'); SFX = os.path.join(ROOT, 'sfx')
CACHE = os.path.join(ROOT, 'voz_cache'); os.makedirs(CACHE, exist_ok=True)
W, H, FPS = 1080, 1920, 30
FD = '/usr/share/fonts/opentype/inter/'
F_CAP = ImageFont.truetype(FD + 'InterDisplay-Bold.otf', 86)
F_HOOK = ImageFont.truetype(FD + 'InterDisplay-Bold.otf', 76)
F_PILL = ImageFont.truetype(FD + 'InterDisplay-Bold.otf', 58)
F_CHIP = ImageFont.truetype(FD + 'InterDisplay-SemiBold.otf', 44)
F_LOC = ImageFont.truetype(FD + 'InterDisplay-SemiBold.otf', 40)
AMB = (255, 196, 64); WHITE = (255, 255, 255); INK = (17, 17, 17)
R = lambda p: os.path.join(AB, p)
FOTOS = {'patacones': R('19-nuevos/raw/patacones_b.jpg'), 'chuzo': R('19-nuevos/raw/chuzo_a.jpg'),
         'torre': R('19-nuevos/raw/torre_b.jpg'), 'airbus': R('18-regalo/assets/airbus_sr.png')}
VOZ = os.environ.get('VOZ', 'CUpuXTxjB4hhpAJNei6V')   # voz de Aero Burger: «Valentina» (ElevenLabs, la más limpia del casting: 30 ms de eco), fluida (sin pausas largas); se cambia con la variable VOZ

# ---------------- guion ----------------
# shots: ('clip', nombre, inicio_s) | ('card', foto, etiqueta, [chips]) ; trans = transición AL ENTRAR a esa toma
# sticker: emoji grande que salta en la palabra indicada; caps=False oculta subtítulos (la tarjeta lleva el texto)
HOOK = 'Plan para esta noche\ncerca de Medellín 👀'
LINES = [
 dict(say="¿Buscas un plan distinto para esta noche? Mira esto.", sticker=('👀', 'mira'),
      shots=[('clip', 'noche_letrero_recorrido', 0.0, 'cut'), ('clip', 'noche_letrero_recorrido', 4.2, 'flash')], punch='mira'),
 dict(say="En Santa Elena: una terraza al aire libre, iluminada con luces cálidas.", sticker=('✨', 'luces'),
      shots=[('clip', 'noche_terraza', 1.6, 'whip')], loc=True),
 dict(say="Todo el lugar está ambientado en la aviación…", sticker=('✈️', 'aviación'),
      shots=[('clip', 'noche_letrero_recorrido', 6.7, 'whip')]),
 dict(say="cada detalle te hace sentir listo para despegar.", sticker=('🛫', 'despegar'),
      shots=[('clip', 'luna', 1.34, 'flash', dict(dur=0.85, quieto=True)), ('clip', 'noche_lampara_luna', 2.6, 'cut')]),
 dict(say="Y la carta está a la altura.", sticker=('🤤', 'altura'), shots=[('clip', 'noche_letrero_recorrido', 9.6, 'whip')], punch='altura'),
 dict(say="Canasta de patacón…", caps=False, shots=[('card', 'patacones', 'Canasta de patacón', [], 'whip')]),
 dict(say="chuzo con papitas…", caps=False, shots=[('card', 'chuzo', 'Chuzo con papitas', [], 'whip')]),
 dict(say="la Torre de Control…", caps=False, shots=[('card', 'torre', 'Torre de Control', [], 'whip')]),
 dict(say="y la Airbus: doble carne, doble cheddar y tocineta.", caps=False, sticker=('🔥', 'tocineta'),
      shots=[('card', 'airbus', 'Airbus', [('doble carne', 'carne'), ('doble cheddar', 'cheddar'), ('tocineta', 'tocineta')], 'whip')]),
 dict(say="Guárdalo y envíaselo a tu copiloto de esta noche.", sticker=('📌', 'Guárdalo'),
      shots=[('clip', 'noche_letrero_recorrido', 17.2, 'flash')], end=True),
]

# ---------------- voz (ElevenLabs con tiempos por carácter) ----------------
def eleven(text):
    """Voz limpia de ElevenLabs, sin procesar (Turbo v2.5, velocidad 1.1). Los «…» se leen como coma (mismo largo: los índices no cambian)."""
    key = hashlib.md5(f'{VOZ}|v6|{text}'.encode()).hexdigest(); p = f'{CACHE}/{key}.json'
    if not os.path.exists(p):
        body = dict(text=text.replace('…', ','), model_id='eleven_turbo_v2_5', language_code='es', voice_settings=dict(speed=1.1))
        req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOZ}/with-timestamps?output_format=mp3_44100_128',
                                     data=json.dumps(body).encode(), headers={'xi-api-key': 'proxy', 'Content-Type': 'application/json'})
        json.dump(json.loads(urllib.request.urlopen(req, timeout=180).read()), open(p, 'w'))
    r = json.load(open(p)); mp3 = p[:-5] + '.mp3'
    if not os.path.exists(mp3): open(mp3, 'wb').write(base64.b64decode(r['audio_base64']))
    return fluida(mp3, r['alignment'], text, p[:-5] + '_fluida.wav')

def fluida(mp3, al, text, out, dentro=0.10, entre=0.22, margen=0.05):
    """Quita pausas largas cortando SOLO silencio: deja máx. `dentro` s entre palabras y `entre` s tras punto/pregunta.
    Devuelve el audio y la alineación con los tiempos corridos (los subtítulos siguen cuadrados)."""
    SR = 44100
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32)
    cs, ce = al['character_start_times_seconds'], al['character_end_times_seconds']
    words = [(m.start(), m.end() - 1) for m in re.finditer(r'\S+', text)]
    cortes = []   # (inicio, fin) en segundos a eliminar
    for (a0, a1), (b0, b1) in zip(words, words[1:]):
        g0, g1 = ce[a1], cs[b0]; tope = entre if text[a1] in '.?!' else dentro
        if g1 - g0 > tope:
            c0, c1 = g0 + margen, g1 - margen; quitar = (g1 - g0) - tope
            if quitar <= 0 or c1 <= c0: continue
            mid = (c0 + c1) / 2; q0, q1 = max(c0, mid - quitar / 2), min(c1, mid + quitar / 2)
            seg = x[int(q0 * SR):int(q1 * SR)]
            if len(seg) and np.sqrt((seg ** 2).mean()) < 0.02: cortes.append((q0, q1))   # solo si de verdad es silencio
    keep, t = [], 0.0
    for q0, q1 in cortes: keep.append(x[int(t * SR):int(q0 * SR)]); t = q1
    keep.append(x[int(t * SR):]); y = np.concatenate(keep)
    def mover(v): return v - sum(min(q1, v) - q0 for q0, q1 in cortes if v > q0)
    al2 = dict(al, character_start_times_seconds=[mover(v) for v in cs], character_end_times_seconds=[mover(v) for v in ce])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', out], input=y.tobytes(), check=True)
    return out, al2

LEAD = 0.12
FULL = ' '.join(L['say'] for L in LINES)
VOZ_MP3, AL = eleven(FULL)
cs, ce = AL['character_start_times_seconds'], AL['character_end_times_seconds']
pos = 0
for L in LINES:
    i0 = FULL.index(L['say'], pos); i1 = i0 + len(L['say']); pos = i1
    L['t0'] = cs[i0] + LEAD; L['t1'] = ce[i1 - 1] + LEAD
    L['words'] = [(m.group(), cs[i0 + m.start()] + LEAD, ce[i0 + m.end() - 1] + LEAD) for m in re.finditer(r'\S+', L['say'])]
def word_t(L, w):   # inicio de la primera palabra que contiene w
    return next(t0 for txt, t0, t1 in L['words'] if w.lower() in txt.lower())
TAIL = 0.9
DUR = LINES[-1]['t1'] + TAIL
NF = int(round(DUR * FPS))

# ---------------- línea de tiempo de tomas ----------------
SHOTS = []
for i, L in enumerate(LINES):
    a = 0.0 if i == 0 else (LINES[i - 1]['t1'] + L['t0']) / 2 - 0.04
    b = DUR if i == len(LINES) - 1 else (L['t1'] + LINES[i + 1]['t0']) / 2 - 0.04
    opt = [sh[4] if sh[0] == 'clip' and len(sh) > 4 else {} for sh in L['shots']]
    fija = sum(o.get('dur', 0) for o in opt); libres = sum(1 for o in opt if 'dur' not in o)
    x = a
    for sh, o in zip(L['shots'], opt):
        d = o.get('dur', (b - a - fija) / max(1, libres))
        SHOTS.append(dict(a=x, b=x + d, sh=sh[:4] if sh[0] == 'clip' else sh, line=L, trans=sh[3] if sh[0] == 'clip' else sh[-1], quieto=o.get('quieto', False)))
        x += d
PUNCH = [word_t(L, L['punch']) for L in LINES if L.get('punch')]

# ---------------- lectura de video (por toma, en memoria solo lo necesario) ----------------
_mem = {}
def clip_frames(idx):
    if idx not in _mem:
        s = SHOTS[idx]; _, name, st, _t = s['sh']; n = int((s['b'] - s['a']) * FPS) + 8
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{st}', '-i', f'{CL}/{name}.mp4', '-frames:v', str(n),
                              '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        _mem[idx] = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
        for k in [k for k in _mem if k < idx - 1]: del _mem[k]
    return _mem[idx]

def ease_out(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def spring(x, k=9.0, d=5.5):   # 0→1 con rebote
    if x <= 0: return 0.0
    return 1 - math.exp(-d * x) * math.cos(k * x)

def zoom(img, s, cx=0.5, cy=0.5):
    if abs(s - 1) < 1e-3: return img
    w, h = W / s, H / s; x0 = (W - w) * cx; y0 = (H - h) * cy
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

# ---------------- tarjetas de comida ----------------
_card = {}
def card_assets(key):
    if key not in _card:
        im = ImageOps.exif_transpose(Image.open(FOTOS[key])).convert('RGB')
        s = max(W / im.width, H / im.height); bg = im.resize((int(im.width * s) + 2, int(im.height * s) + 2), Image.LANCZOS)
        bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
        bg = Image.blend(bg.filter(ImageFilter.GaussianBlur(45)), Image.new('RGB', (W, H), (12, 8, 6)), 0.45)
        cw, ch = 900, 1120; s = min(cw / im.width, ch / im.height)
        fg = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS).convert('RGBA')
        m = Image.new('L', fg.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, fg.width - 1, fg.height - 1), 44, fill=255); fg.putalpha(m)
        pad = 60; sh = Image.new('RGBA', (fg.width + pad * 2, fg.height + pad * 2), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 18, pad + fg.width, pad + fg.height + 18), 44, fill=(0, 0, 0, 170))
        sh = sh.filter(ImageFilter.GaussianBlur(28)); sh.alpha_composite(fg, (pad, pad))
        _card[key] = (bg, sh)
    return _card[key]

def pill(text, font, fg=INK, bg=(255, 255, 255, 245), padx=34, pady=18):
    segs = emoji3d.split(text); w = sum(font.getlength(s) if k == 't' else font.size * 1.1 for k, s in segs)
    asc, desc = font.getmetrics(); h = asc + desc
    L = Image.new('RGBA', (int(w + padx * 2), int(h + pady * 2)), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, L.width - 1, L.height - 1), L.height // 2, fill=bg); x = padx
    for k, s in segs:
        if k == 't': d.text((x, L.height / 2), s, font=font, fill=fg, anchor='lm'); x += font.getlength(s)
        else: e = emoji3d.get(s, int(font.size)); L.alpha_composite(e, (int(x + 4), int((L.height - e.height) / 2))); x += font.size * 1.1
    return L

def paste_scaled(base, layer, cx, cy, s, rot=0.0, alpha=1.0):
    if s <= 0.01 or alpha <= 0.01: return
    l = layer
    if abs(s - 1) > 1e-3: l = l.resize((max(1, int(l.width * s)), max(1, int(l.height * s))), Image.BICUBIC)
    if abs(rot) > 0.05: l = l.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1: l = l.copy(); l.putalpha(l.getchannel('A').point(lambda v: int(v * alpha)))
    base.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))

def card_frame(s, t):
    _, key, label, chips, _t = s['sh']; bg, cd = card_assets(key); u = t - s['a']; span = s['b'] - s['a']
    base = zoom(bg, 1.04 + 0.03 * u / span).convert('RGBA')
    p = spring(u / 0.55); sc = 0.82 + 0.18 * p; rot = (1 - p) * -5 + 1.2 * math.sin(u * 1.6) * 0.4
    paste_scaled(base, cd, W / 2, 860 - (1 - p) * 140, sc * (1 + 0.025 * u / span), rot)
    lp = spring((u - 0.12) / 0.5); paste_scaled(base, pill(label, F_PILL), W / 2, 1530, 0.7 + 0.3 * lp, (1 - lp) * 6, min(1, lp * 1.4))
    L = s['line']
    cps = [pill(txt, F_CHIP, fg=INK, bg=AMB + (250,), padx=26, pady=14) for txt, w in chips]; gap = 18
    x = W / 2 - (sum(c.width for c in cps) + gap * (len(cps) - 1)) / 2
    for j, ((txt, w), c) in enumerate(zip(chips, cps)):
        tj = word_t(L, w) - 0.05; cp = spring((t - tj) / 0.45)
        if t >= tj: paste_scaled(base, c, x + c.width / 2, 1660, 0.6 + 0.4 * cp, (1 - cp) * 8, min(1, cp * 1.5))
        x += c.width + gap
    return base

# ---------------- gradación, viñeta, grano ----------------
x = np.linspace(0, 1, 256)
curve = np.clip(x + 0.08 * np.sin(2 * np.pi * (x - 0.5)) * (x * (1 - x)) * 4, 0, 1)        # contraste suave en S
LUT = np.stack([np.clip(curve * 1.035 + 0.006, 0, 1), curve, np.clip(curve * 0.955 + 0.012, 0, 1)], 1) * 255
LUT = LUT.astype(np.uint8)
yy, xx = np.mgrid[0:H, 0:W]; vg = ((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2
VIG = (1 - 0.38 * np.clip(vg - 0.25, 0, 1) ** 1.3)[..., None].astype(np.float32)
rng = np.random.default_rng(7); GRAIN = [rng.normal(0, 5.0, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]
def grade(arr, i):
    a = LUT[arr, [0, 1, 2]].astype(np.float32)
    g = a.mean(2, keepdims=True); a = g + (a - g) * 1.08      # saturación
    a *= VIG; gr = GRAIN[i % 6].repeat(2, 0).repeat(2, 1); a += gr
    return np.clip(a, 0, 255).astype(np.uint8)

def hblur(arr, k):
    if k < 2: return arr
    c = np.cumsum(np.pad(arr.astype(np.float32), ((0, 0), (k, k), (0, 0)), mode='edge'), axis=1)
    return ((c[:, 2 * k:] - c[:, :-2 * k]) / (2 * k))[:, :W].astype(np.uint8)

# ---------------- capa base de una toma en el tiempo t ----------------
def shot_img(idx, t):
    s = SHOTS[idx]; u = max(0, t - s['a']); span = s['b'] - s['a']
    if s['sh'][0] == 'card': return card_frame(s, t).convert('RGB')
    fr = clip_frames(idx); im = Image.fromarray(fr[min(int(u * FPS), len(fr) - 1)])
    if s['quieto']: return im                                                # toma sin zoom (tal cual se grabó)
    z = 1.0 + 0.06 * u / max(span, 0.5)                                     # push-in lento
    for tp in PUNCH:                                                          # punch-in en la palabra clave
        if s['a'] <= tp < s['b'] and t >= tp: z *= 1 + 0.09 * ease_out((t - tp) / 0.12)
    return zoom(im, z)

TR = 0.2   # duración de transición (s)
def base_frame(t):
    i = next(k for k, s in enumerate(SHOTS) if s['a'] <= t < s['b'] or k == len(SHOTS) - 1)
    cur = np.asarray(shot_img(i, t))
    # transición de entrada (primera mitad: toma anterior, segunda: actual)
    s = SHOTS[i]
    if i > 0 and s['trans'] in ('whip', 'flash') and t - s['a'] < TR / 2:
        u = (t - s['a']) / (TR / 2)                                          # 0→1 dentro de la toma nueva
        if s['trans'] == 'whip':
            off = int((1 - ease_out(u)) * W * 0.55); cur = np.roll(cur, off, axis=1); cur = hblur(cur, int(70 * (1 - u)) + 2)
        else: cur = np.clip(cur.astype(np.float32) + 210 * (1 - u) ** 2, 0, 255).astype(np.uint8)
    if i + 1 < len(SHOTS) and SHOTS[i + 1]['trans'] in ('whip', 'flash') and SHOTS[i + 1]['a'] - t < TR / 2:
        u = 1 - (SHOTS[i + 1]['a'] - t) / (TR / 2)                         # 0→1 saliendo
        if SHOTS[i + 1]['trans'] == 'whip':
            off = -int(ease_out(u) ** 2 * W * 0.55); cur = np.roll(cur, off, axis=1); cur = hblur(cur, int(70 * u) + 2)
        else: cur = np.clip(cur.astype(np.float32) + 210 * u ** 2, 0, 255).astype(np.uint8)
    # loop: el último cuarto de segundo destella hacia el primer cuadro
    if t > DUR - 0.25:
        u = (t - (DUR - 0.25)) / 0.25; first = np.asarray(shot_img(0, 0.0))
        cur = np.clip((cur * (1 - u) + first * u).astype(np.float32) + 180 * math.sin(math.pi * u), 0, 255).astype(np.uint8)
    return cur

# ---------------- textos ----------------
def rich(layer, cx, cy, segs, font, shadow=True):
    tw = sum(font.getlength(s) for k, s, *_ in segs); x = cx - tw / 2
    if shadow:
        sh = Image.new('RGBA', layer.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); xx = x
        for k, s, c in segs: ds.text((xx, cy + 5), s, font=font, fill=(0, 0, 0, 190), anchor='lm', stroke_width=7, stroke_fill=(0, 0, 0, 190)); xx += font.getlength(s)
        layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(layer)
    for k, s, c in segs: d.text((x, cy), s, font=font, fill=c + (255,), anchor='lm', stroke_width=2, stroke_fill=(0, 0, 0, 90)); x += font.getlength(s)

CAPS = []
for L in LINES:
    if L.get('caps') is False: continue
    g = []
    for j, w in enumerate(L['words']):
        g.append(w)
        if len(g) == 3 or re.search(r'[.,?!…:]$', w[0]) or j == len(L['words']) - 1: CAPS.append(g); g = []
def captions(im, t):
    for gi, g in enumerate(CAPS):
        a = g[0][1]; b = min(CAPS[gi + 1][0][1] if gi + 1 < len(CAPS) else 1e9, g[-1][2] + 0.5)
        if a - 0.03 <= t < b:
            segs = []
            for j, (w, w0, w1) in enumerate(g):
                nxt = g[j + 1][1] if j + 1 < len(g) else b
                segs.append(('t', ('' if j == 0 else ' ') + w.strip('…'), AMB if w0 - 0.03 <= t < nxt else WHITE))
            Lr = Image.new('RGBA', (W, 240), (0, 0, 0, 0)); rich(Lr, W // 2, 120, segs, F_CAP)
            p = spring((t - a + 0.03) / 0.22, 12, 7); paste_scaled(im, Lr, W / 2, 1390, 0.88 + 0.12 * p)
            return

def hook_line(text, font):
    """Texto blanco sin fondo, con sombra suave (como los subtítulos) y emoji Apple en línea."""
    segs = emoji3d.split(text); tw = sum(font.getlength(x) if k == 't' else font.size * 1.12 for k, x in segs)
    Lh = Image.new('RGBA', (int(tw + 120), font.size * 2), (0, 0, 0, 0)); cy = Lh.height // 2
    sh = Image.new('RGBA', Lh.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); x = 60
    for k, x_ in segs:
        if k == 't': ds.text((x, cy + 5), x_, font=font, fill=(0, 0, 0, 200), anchor='lm', stroke_width=8, stroke_fill=(0, 0, 0, 200)); x += font.getlength(x_)
        else: x += font.size * 1.12
    Lh.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); d = ImageDraw.Draw(Lh); x = 60
    for k, x_ in segs:
        if k == 't': d.text((x, cy), x_, font=font, fill=WHITE + (255,), anchor='lm', stroke_width=2, stroke_fill=(0, 0, 0, 90)); x += font.getlength(x_)
        else: e = emoji3d.get(x_, int(font.size * 1.05)); Lh.alpha_composite(e, (int(x + 6), int(cy - e.height / 2))); x += font.size * 1.12
    return Lh
HOOK_L = [hook_line(l, F_HOOK) for l in HOOK.split('\n')]
def hook(im, t):
    if t > 2.7: return
    al = min(1, (2.7 - t) / 0.2)
    for k, hl in enumerate(HOOK_L):
        p = spring((t - 0.06 * k) / 0.35)
        paste_scaled(im, hl, W / 2, 1010 + k * 100, 0.8 + 0.2 * p, (1 - p) * (4 if k else -4), al * min(1, p * 1.6))

STK = []
for i, L in enumerate(LINES):
    if L.get('sticker'):
        e, w = L['sticker']; t0 = word_t(L, w); side = 1 if i % 2 == 0 else -1
        t1 = min(L['t1'] + 0.35, LINES[i + 1]['t0'] - 0.12) if i + 1 < len(LINES) else L['t1'] + 0.35
        STK.append(dict(e=emoji3d.get(e, 230), t0=t0, t1=t1, x=W / 2 + side * 300, y=1150 if L.get('caps', True) else 470, rot=side * -9))
def stickers(im, t):
    for s in STK:
        if s['t0'] <= t < s['t1']:
            p = spring((t - s['t0']) / 0.4, 11, 5); out = min(1, (s['t1'] - t) / 0.15)
            paste_scaled(im, s['e'], s['x'], s['y'] + 6 * math.sin((t - s['t0']) * 5), (0.2 + 0.8 * p) * (0.6 + 0.4 * out),
                         s['rot'] * (1 - p) * 2 + s['rot'] * 0.4 + 3 * math.sin((t - s['t0']) * 4), out)

LOC = pill('📍 Aero Burger · Santa Elena', F_LOC, padx=26, pady=14, bg=(255, 255, 255, 230))
END = pill('@aero.burger', F_LOC, padx=26, pady=14, bg=(255, 255, 255, 230))
def location(im, t):
    for L, lay in [(l, LOC) for l in LINES if l.get('loc')] + [(l, END) for l in LINES if l.get('end')]:
        a = L['t0'] - 0.1; b = L['t1'] + 0.4
        if a <= t < b:
            p = spring((t - a) / 0.4); out = min(1, (b - t) / 0.2)
            paste_scaled(im, lay, W / 2, 205 - (1 - p) * 40, 0.85 + 0.15 * p, 0, out * min(1, p * 1.5))

def frame(i):
    t = i / FPS
    im = Image.fromarray(grade(base_frame(t), i)).convert('RGBA')
    hook(im, t); location(im, t); stickers(im, t); captions(im, t)
    return im.convert('RGB')

# ---------------- audio: voz + efectos + ambiente ----------------
def mix_audio(path):
    ev = []
    for k, s in enumerate(SHOTS):
        if k and s['trans'] == 'whip': ev.append(('whoosh.mp3', s['a'] - 0.18, -9))
        if k and s['trans'] == 'flash': ev.append(('flash.mp3', s['a'] - 0.08, -12))
    for s in STK: ev.append(('pop.mp3', s['t0'] - 0.02, -10))
    for L in LINES:
        for txt, w in (L['shots'][0][3] if L['shots'][0][0] == 'card' else []): ev.append(('pop.mp3', word_t(L, w) - 0.05, -13))
    ins = ['-i', VOZ_MP3, '-stream_loop', '-1', '-i', f'{SFX}/ambiente_noche.mp3']; fl = []
    fl.append(f'[0:a]adelay={int(LEAD*1000)}|{int(LEAD*1000)},highpass=f=80[v]')
    fl.append(f'[1:a]atrim=0:{DUR:.2f},afade=t=in:d=0.4,afade=t=out:st={DUR-0.6:.2f}:d=0.6,volume=-32dB[amb]')
    labs = ['[v]', '[amb]']
    for j, (f, t0, db) in enumerate(ev):
        ins += ['-i', f'{SFX}/{f}']; n = j + 2
        fl.append(f'[{n}:a]adelay={max(0,int(t0*1000))}|{max(0,int(t0*1000))},volume={db}dB[e{j}]'); labs.append(f'[e{j}]')
    fl.append(f'{"".join(labs)}amix=inputs={len(labs)}:normalize=0:duration=first,apad,atrim=0:{DUR:.2f}[out]')
    pre = path[:-4] + '_pre.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '48000', pre], check=True)
    # loudnorm en dos pasadas y modo lineal: sube todo parejo, sin levantar las colas (el modo dinámico las hace sonar a eco)
    err = subprocess.run(['ffmpeg', '-hide_banner', '-i', pre, '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    m = json.loads(err[err.rindex('{'):err.rindex('}') + 1])
    ln = (f"loudnorm=I=-14:TP=-1.2:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', ln, '-ar', '48000', path], check=True); os.remove(pre)

if __name__ == '__main__':
    print('duración', round(DUR, 2), 's · tomas', len(SHOTS), '· voz ElevenLabs', VOZ)
    if sys.argv[1] == 'stills':
        for x in map(float, sys.argv[2:]): frame(int(x * FPS)).save(f'{SCR}/r_{x}.jpg', quality=88)
        raise SystemExit
    out = os.path.abspath(sys.argv[1]); wav = out[:-4] + '_mix.wav'; mix_audio(wav)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                          '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(NF):
        p.stdin.write(frame(i).tobytes())
        if i % 90 == 0: print(f'{i}/{NF}', flush=True)
    p.stdin.close(); p.wait(); os.remove(wav)
    json.dump(dict(dur=DUR, lineas=[dict(t0=round(L['t0'], 2), t1=round(L['t1'], 2), say=L['say']) for L in LINES]),
              open(out[:-4] + '_guion.json', 'w'), ensure_ascii=False, indent=1)
    print('ok', out)
