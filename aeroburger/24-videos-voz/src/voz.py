"""6 Reels orgánicos con voz (plan «Análisis y plan Aero Burger»), con la fórmula de viralidad de cada uno.

Voz: Kokoro TTS en español latino (es-419), generada aquí mismo, sin créditos. Subtítulos grandes por frases.
Sin música (la canción se pone en Instagram), sin cocina ni plancha, video a velocidad real, fotos enteras (sin recorte).

    cd aeroburger/24-videos-voz && python3 src/voz.py <id> out/<archivo>.mp4      # render
    python3 src/voz.py <id> stills 0.5 3 8                                        # cuadros de revisión
ids: mesa, ruta, cual, sabias, primera, niebla
"""
import os, sys, subprocess, json, hashlib
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); AB = os.path.dirname(os.path.dirname(HERE))
SCR = '/tmp/claude-0/-home-user-Sangrado-ruidso/0b5a8461-eb45-580e-9088-2514990f7124/scratchpad'
UP = '/root/.claude/uploads/0b5a8461-eb45-580e-9088-2514990f7124'
TTS = f'{SCR}/tts'; CACHE = f'{SCR}/voz_cache'; os.makedirs(CACHE, exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, 24000
FD = '/usr/share/fonts/opentype/inter/'
F_CAP = ImageFont.truetype(FD + 'InterDisplay-Black.otf' if os.path.exists(FD + 'InterDisplay-Black.otf') else FD + 'InterDisplay-Bold.otf', 78)
F_HOOK = ImageFont.truetype(FD + 'InterDisplay-ExtraBold.otf', 72)
AMB = (233, 161, 59)

R = lambda p: os.path.join(AB, p)
P = {  # fotos reales (se muestran enteras)
    'patacones_a': R('19-nuevos/raw/patacones_a.jpg'), 'patacones_b': R('19-nuevos/raw/patacones_b.jpg'), 'patacones_c': R('19-nuevos/raw/patacones_c.jpg'),
    'chuzo_a': R('19-nuevos/raw/chuzo_a.jpg'), 'chuzo_b': R('19-nuevos/raw/chuzo_b.jpg'), 'chuzo_c': R('19-nuevos/raw/chuzo_c.jpg'),
    'torre': R('19-nuevos/raw/torre_b.jpg'), 'pared': R('19-nuevos/raw/pared.jpg'), 'letrero': R('19-nuevos/raw/letrero.jpg'),
    'gavilan': R('03-gavilan/assets/photo_top.jpg'), 'airbus': R('06-nuevo/assets/n_airbus_sr.png'),
    'airbus_regalo': R('18-regalo/assets/airbus_sr.png'), 'sanduche': R('07-aerosanduche/assets/hero.jpg'),
    'combo': R('07-aerosanduche/assets/combo_top.jpg'), 'fuego': R('06-nuevo/assets/fire_sr.png'),
}
V = {  # videos (archivo, recorte) a velocidad real
    'moon': f'{UP}/e228af8a-20261115_160127.mp4', 'cert': f'{UP}/767288cf-20261115_160317.mp4',
    'entrada': f'{UP}/16b381ea-20261115_160132.mp4', 'bar': f'{UP}/19bfed6a-20261115_160117.mp4',
    'lampara': f'{UP}/0b59460a-20261114_191542.mp4', 'noche': f'{UP}/66b82bf9-20261114_191712_1.mp4',
    'jardin': f'{UP}/c23ea259-20261114_191740.mp4', 'llegadadia': f'{UP}/98f03849-VID-20261115-WA0074.mp4',
}
# frames ya ampliados x4 (súper-resolución) de los clips de WhatsApp
FR = {d: f'{SCR}/real/{d}/hi' for d in ['entrega', 'mesa', 'carretera', 'llegada', 'mural', 'terraza', 'chuzomesa', 'patamesa']}

# Cada video: voz, gancho en pantalla y tomas. Toma = ('foto', clave) | ('vid', clave, inicio_s) | ('fr', carpeta, primer_cuadro)
# Las tomas de una línea se reparten su duración.
SPEC = {
 'mesa': dict(voice='ef_dora', hook='Lo que nadie pide\n(y debería)', lines=[
    ("Todo el mundo viene a Aero Burger por las hamburguesas… y se pierde esto.", [('fr', 'patamesa', 1)]),
    ("Canastas de patacón, cargaditas.", [('foto', 'patacones_b'), ('foto', 'patacones_c')]),
    ("Y los chuzos, con sus papitas y su ensalada.", [('fr', 'chuzomesa', 1), ('foto', 'chuzo_a')]),
    ("Llegan así a la mesa, en la terraza al aire libre.", [('fr', 'chuzomesa', 96)]),
    ("Escribe PATACÓN o CHUZO, y te digo cuál pedir primero.", [('foto', 'chuzo_b'), ('foto', 'patacones_a')]),
 ]),
 'ruta': dict(voice='em_alex', hook='Plan para este finde\nen Medellín', lines=[
    ("Si vives en Medellín y no sabes qué hacer este fin de semana… guarda esto.", [('fr', 'carretera', 1)]),
    ("Subes a Santa Elena, por la vía.", [('fr', 'llegada', 1)]),
    ("Buscas el avión…", [('fr', 'mural', 1)]),
    ("Y llegas a una terraza al aire libre, con montaña y todo.", [('vid', 'llegadadia', 2.4), ('fr', 'terraza', 1)]),
    ("Puedes traer a tu perro, aquí también es bienvenido.", [('vid', 'entrada', 0.0)]),
    ("Pides algo de la carta de vuelo…", [('fr', 'entrega', 12)]),
    ("Y aterriza en tu mesa.", [('fr', 'mesa', 30)]),
    ("Mándaselo a quien te va a acompañar.", [('foto', 'airbus_regalo')]),
 ]),
 'cual': dict(voice='ef_dora', hook='Solo puedes\npedir UNO', lines=[
    ("Solo puedes pedir uno. ¿Cuál es?", [('foto', 'airbus'), ('foto', 'gavilan'), ('foto', 'torre'), ('foto', 'patacones_b')]),
    ("Uno: la Airbus. Doble carne, doble cheddar y tocineta.", [('foto', 'airbus')]),
    ("Dos: el Gavilán.", [('foto', 'gavilan')]),
    ("Tres: la Torre de Control.", [('foto', 'torre')]),
    ("Cuatro: la canasta de patacones.", [('foto', 'patacones_b')]),
    ("Cinco: el chuzo.", [('foto', 'chuzo_a')]),
    ("Comenta el número… y te digo si tienes buen gusto.", [('foto', 'airbus'), ('foto', 'gavilan'), ('foto', 'torre'), ('foto', 'patacones_b'), ('foto', 'chuzo_a')]),
 ]),
 'sabias': dict(voice='em_alex', hook='Cosas que no sabías\nde Aero Burger', lines=[
    ("Cosas que no sabías de Aero Burger. La última es mi favorita.", [('vid', 'noche', 1.0)]),
    ("Uno: adentro hay una luna gigante.", [('vid', 'moon', 0.0)]),
    ("Dos: en la pared hay un certificado real de la Aeronáutica Civil.", [('vid', 'cert', 0.0), ('foto', 'pared')]),
    ("Tres: la carta tiene nombres de aviones.", [('fr', 'entrega', 20)]),
    ("Cuatro: es petfriendly. Tu perro también sube.", [('fr', 'terraza', 1)]),
    ("Y cinco: comes en una terraza al aire libre, a dos mil quinientos metros de altura.", [('vid', 'llegadadia', 2.4), ('vid', 'jardin', 0.5)]),
    ("¿Cuál no sabías? Cuéntame en los comentarios.", [('vid', 'lampara', 0.0)]),
 ]),
 'primera': dict(voice='ef_dora', hook='Si es tu primera vez\nen Aero Burger', lines=[
    ("Si nunca has venido a Aero Burger, te digo qué pedir.", [('vid', 'entrada', 0.0)]),
    ("Si tienes mucha hambre: la Airbus. Doble carne, doble cheddar y tocineta.", [('foto', 'airbus_regalo'), ('fr', 'entrega', 30)]),
    ("Si vienes a compartir: la Torre de Control o el Gavilán, al centro de la mesa.", [('foto', 'torre'), ('foto', 'gavilan')]),
    ("Si quieres algo distinto: el Aerosánduche, con sus papitas.", [('foto', 'sanduche'), ('foto', 'combo')]),
    ("Y para picar: patacones y chuzos.", [('foto', 'patacones_c'), ('foto', 'chuzo_c')]),
    ("Guárdalo para tu primera visita, y etiqueta a quien vas a traer.", [('fr', 'mesa', 60)]),
 ]),
 'niebla': dict(voice='em_alex', hook='Las noches en\nSanta Elena', lines=[
    ("Las noches en Santa Elena son así.", [('vid', 'noche', 0.8)]),
    ("Frío de montaña… las luces prendidas…", [('vid', 'jardin', 0.3), ('vid', 'noche', 5.0)]),
    ("Un fuego calientito…", [('foto', 'fuego')]),
    ("Y una hamburguesa en la mesa.", [('fr', 'mesa', 40)]),
    ("Solo falta la persona correcta al lado.", [('vid', 'lampara', 0.0)]),
    ("Etiqueta a quien traerías esta noche.", [('vid', 'noche', 12.0)]),
 ]),
}

ID = sys.argv[1]; S = SPEC[ID]; PREVIEW = sys.argv[2] == 'stills'

# ---------- voz ----------
_k = None
def tts(txt, voice):
    global _k
    key = hashlib.md5(f'{voice}|{txt}|v2'.encode()).hexdigest(); p = f'{CACHE}/{key}.wav'
    if not os.path.exists(p):
        if _k is None:
            from kokoro_onnx import Kokoro
            _k = Kokoro(f'{TTS}/kokoro-v1.0.onnx', f'{TTS}/voices-v1.0.bin')
        say = txt.replace('PATACÓN', 'patacón').replace('CHUZO', 'chuzo').replace('UNO', 'uno')
        a, sr = _k.create(say, voice=voice, speed=1.06, lang='es-419'); sf.write(p, a, sr)
    a, _ = sf.read(p)
    nz = np.nonzero(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - 240): nz[-1] + 1200]   # recorta silencios
    return a

GAP, LEAD, TAIL = 0.18, 0.25, 0.9
audio, lines = [np.zeros(int(LEAD * SR))], []
t = LEAD
for txt, shots in S['lines']:
    a = tts(txt, S['voice']); d = len(a) / SR
    lines.append(dict(txt=txt, t0=t, t1=t + d, shots=shots)); audio += [a, np.zeros(int(GAP * SR))]; t += d + GAP
DUR = t + TAIL - GAP
voz = np.concatenate(audio + [np.zeros(int(TAIL * SR))]); voz = voz / max(1e-6, np.abs(voz).max()) * 0.89

# ---------- tomas ----------
TL = []  # (t0, t1, shot)
for i, L in enumerate(lines):
    a = 0 if i == 0 else L['t0'] - GAP / 2
    b = DUR if i == len(lines) - 1 else lines[i + 1]['t0'] - GAP / 2
    n = len(L['shots'])
    for k, sh in enumerate(L['shots']): TL.append((a + (b - a) * k / n, a + (b - a) * (k + 1) / n, sh))

_pcache = {}
def foto(key):
    if key not in _pcache:
        im = ImageOps.exif_transpose(Image.open(P[key])).convert('RGB')
        bg = im.copy(); s = max(W / bg.width, H / bg.height); bg = bg.resize((int(bg.width * s) + 1, int(bg.height * s) + 1), Image.LANCZOS)
        bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(40))
        bg = Image.blend(bg, Image.new('RGB', (W, H), (10, 8, 6)), 0.35)
        s = min(W / im.width, H / im.height); fg = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2)); _pcache[key] = bg
    return _pcache[key]

_vcache = {}
def vidframes(key, start, n):
    k = (key, start)
    if k not in _vcache:
        cmd = ['ffmpeg', '-v', 'error', '-ss', f'{start}', '-i', V[key], '-frames:v', str(n),
               '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.4',
               '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        raw = subprocess.run(cmd, capture_output=True).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); _vcache[k] = fr
    return _vcache[k]

def frdir(d, first, i):
    files = sorted(os.listdir(FR[d])); j = min(len(files) - 1, first - 1 + i)
    return Image.open(f'{FR[d]}/{files[j]}').convert('RGB').resize((W, H))

def shot_frame(sh, u, span):
    i = int(u * FPS)
    if sh[0] == 'foto': return foto(sh[1])
    if sh[0] == 'vid':
        fr = vidframes(sh[1], sh[2], int(span * FPS) + 2); return Image.fromarray(fr[min(i, len(fr) - 1)])
    return frdir(sh[1], sh[2], i)

# ---------- texto ----------
def chunks(txt, maxw=3):
    ws = txt.split(); out = []; cur = []
    for w in ws:
        cur.append(w)
        if len(cur) >= maxw or w[-1] in '.,?…:': out.append(' '.join(cur)); cur = []
    if cur: out.append(' '.join(cur))
    return out

CAPS = []
for L in lines:
    cs = chunks(L['txt']); tot = sum(len(c) for c in cs); t = L['t0']
    for c in cs:
        d = (L['t1'] - L['t0']) * len(c) / tot; CAPS.append((t, t + d, c)); t += d

def outlined(im, s, f, cx, y, fill, stroke=9):
    d = ImageDraw.Draw(im)
    d.text((cx, y), s, font=f, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=(0, 0, 0))

KEY = {'PATACÓN', 'CHUZO', 'UNO', 'Airbus.', 'Gavilán.', 'Control.', 'patacones.', 'chuzo.'}
def caption(im, t):
    for a, b, c in CAPS:
        if a <= t < b:
            col = AMB if any(k in c for k in KEY) else (255, 255, 255)
            words = c.strip('…'); outlined(im, words, F_CAP, W // 2, 1380, col)
            return

def hook(im, t):
    if t > 2.6: return
    al = min(1, (2.6 - t) / 0.3)
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    ys = [300, 390]
    for k, s in enumerate(S['hook'].split('\n')):
        bb = d.textbbox((W // 2, ys[k]), s, font=F_HOOK, anchor='mm')
        d.rounded_rectangle((bb[0] - 26, bb[1] - 14, bb[2] + 26, bb[3] + 14), 18, fill=(255, 255, 255, int(240 * al)))
        d.text((W // 2, ys[k]), s, font=F_HOOK, fill=(20, 16, 12, int(255 * al)), anchor='mm', embedded_color=True)
    im.alpha_composite(L)

logo = Image.open(R('06-nuevo/assets/logo_crop.png')).convert('RGBA'); logo.thumbnail((120, 120), Image.LANCZOS)
_m = Image.new('L', logo.size, 0); ImageDraw.Draw(_m).ellipse((2, 2, logo.width - 3, logo.height - 3), 255); logo.putalpha(_m)

gy = np.linspace(0, 1, H)[:, None]
_g = np.zeros((H, W, 4), np.uint8); _g[..., 3] = (np.clip((gy - 0.6) / 0.4, 0, 1) ** 1.5 * 150).astype(np.uint8).repeat(W, 1)
GRAD = Image.fromarray(_g)

NUMW = {'Uno:': '1', 'Dos:': '2', 'Tres:': '3', 'Cuatro:': '4', 'Cinco:': '5', 'Y cinco:': '5'}
F_NUM = ImageFont.truetype(FD + 'InterDisplay-Black.otf', 120)
def numero(im, t):
    for L in lines:
        a = L['t0'] - 0.1; b = L['t1'] + GAP
        w = next((n for k, n in NUMW.items() if L['txt'].startswith(k)), None)
        if w and a <= t < b:
            al = min(1, (t - a) / 0.15); r = int(95 * (0.85 + 0.15 * al))
            Lr = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(Lr)
            d.ellipse((W // 2 - r, 330 - r, W // 2 + r, 330 + r), fill=AMB + (int(250 * al),), outline=(255, 255, 255, int(255 * al)), width=8)
            d.text((W // 2, 334), w, font=F_NUM, fill=(255, 255, 255, int(255 * al)), anchor='mm', stroke_width=4, stroke_fill=(60, 35, 10))
            im.alpha_composite(Lr); return

def frame(t):
    for a, b, sh in TL:
        if a <= t < b or (b >= DUR - 1e-6 and t >= a): break
    im = shot_frame(sh, t - a, b - a).convert('RGBA')
    im.alpha_composite(GRAD); hook(im, t); numero(im, t); caption(im, t)
    im.alpha_composite(logo, (W - logo.width - 40, 60))
    return im.convert('RGB')

if __name__ == '__main__':
    print(ID, 'dur', round(DUR, 2), 'tomas', len(TL))
    if PREVIEW:
        for x in map(float, sys.argv[3:]): frame(x).save(f'{SCR}/v_{ID}_{x}.jpg', quality=85)
        raise SystemExit
    out = os.path.abspath(sys.argv[2]); os.makedirs(os.path.dirname(out), exist_ok=True)
    wav = out[:-4] + '_voz.wav'; sf.write(wav, voz, SR)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', wav, '-af', 'highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,loudnorm=I=-15:TP=-1.5:LRA=7',
                          '-ar', '44100', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav)
    json.dump([dict(t0=round(L['t0'], 2), t1=round(L['t1'], 2), txt=L['txt']) for L in lines], open(out[:-4] + '_guion.json', 'w'), ensure_ascii=False, indent=1)
    print('ok', out)
