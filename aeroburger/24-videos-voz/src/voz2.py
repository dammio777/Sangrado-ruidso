"""Reels con voz v2: guiones con más enganche, voz ElevenLabs (o Kokoro si no hay clave), subtítulos palabra por palabra
estilo iPhone (Inter Display, el clon libre de San Francisco) con emojis 3D (Fluent, MIT) y SOLO material de la biblioteca HD.

    cd aeroburger/24-videos-voz && python3 src/voz2.py <id> out2/<id>.mp4      # render
    python3 src/voz2.py <id> stills 0.5 3 8                                     # cuadros de revisión
    python3 src/voz2.py voces                                                    # lista voces de ElevenLabs en español
ids: mesa, ruta, cual, sabias, primera, niebla
Voz: ElevenLabs (api.elevenlabs.io; la clave la pone el proxy del entorno) con tiempos por palabra; si falla, Kokoro local.
"""
import os, sys, subprocess, json, hashlib, base64, re, urllib.request, urllib.parse
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emoji3d

HERE = os.path.dirname(os.path.abspath(__file__)); AB = os.path.dirname(os.path.dirname(HERE))
SCR = '/tmp/claude-0/-home-user-Sangrado-ruidso/0b5a8461-eb45-580e-9088-2514990f7124/scratchpad'
CACHE = os.path.join(os.path.dirname(HERE), 'voz_cache'); os.makedirs(CACHE, exist_ok=True)
W, H, FPS = 1080, 1920, 30
FD = '/usr/share/fonts/opentype/inter/'
F_CAP = ImageFont.truetype(FD + 'InterDisplay-Bold.otf', 84)
F_HOOK = ImageFont.truetype(FD + 'InterDisplay-Bold.otf', 66)
F_NUM = ImageFont.truetype(FD + 'InterDisplay-Bold.otf', 112)
AMB = (255, 196, 64); WHITE = (255, 255, 255)
R = lambda p: os.path.join(AB, p)
CL = R('25-biblioteca-hd/clips')

P = {  # fotos (se muestran enteras, sin recorte)
    'patacones_a': R('19-nuevos/raw/patacones_a.jpg'), 'patacones_b': R('19-nuevos/raw/patacones_b.jpg'), 'patacones_c': R('19-nuevos/raw/patacones_c.jpg'),
    'chuzo_a': R('19-nuevos/raw/chuzo_a.jpg'), 'chuzo_b': R('19-nuevos/raw/chuzo_b.jpg'), 'chuzo_c': R('19-nuevos/raw/chuzo_c.jpg'),
    'torre': R('19-nuevos/raw/torre_b.jpg'), 'gavilan': R('03-gavilan/assets/photo_top.jpg'), 'airbus': R('06-nuevo/assets/n_airbus_sr.png'),
    'airbus_regalo': R('18-regalo/assets/airbus_sr.png'), 'sanduche': R('07-aerosanduche/assets/hero.jpg'), 'combo': R('07-aerosanduche/assets/combo_top.jpg'),
}

# Voces: ElevenLabs (ids se fijan con `voz2.py voces`); Kokoro de respaldo
# f = Lina (colombiana, acento paisa, redes); m = Juan Pablo (colombiano, conversacional)
VOICES = {'f': dict(el=os.environ.get('EL_VOZ_F', 'yfUfwZTRubVrsUZWqzwp'), kokoro='ef_dora'), 'm': dict(el=os.environ.get('EL_VOZ_M', 'JmwppWx5vSX4FtbIik4Z'), kokoro='em_alex')}
EL_MODEL = 'eleven_multilingual_v2'

# Toma: ('clip', nombre_en_biblioteca, inicio_s) | ('foto', clave). Las tomas de una línea se reparten su duración.
# En el texto: los emojis se dibujan pero no se leen; *palabra* = palabra clave en ámbar fijo.
SPEC = {
 'mesa': dict(voice='f', hook='Todos piden hamburguesa…\ny se pierden esto 👀', lines=[
    ("Todo el mundo viene a Aero Burger por la hamburguesa… y se pierde esto.", [('clip', 'mesa_patacones', 0.0), ('clip', 'mesa_chuzos', 0.2)]),
    ("Mira esta canasta de *patacón*, bien cargadita. 🤤", [('foto', 'patacones_b'), ('foto', 'patacones_c')]),
    ("Y el *chuzo*, con papitas y ensaladita.", [('clip', 'mesa_chuzos', 2.0), ('foto', 'chuzo_a')]),
    ("Así llega a la mesa, en plena terraza.", [('clip', 'mesa_chuzos', 4.2)]),
    ("¿*Patacón* o *chuzo*? Escríbelo, y te digo cuál pedir primero. 👇", [('foto', 'chuzo_b'), ('foto', 'patacones_a')]),
 ]),
 'cual': dict(voice='f', hook='Solo puedes\npedir UNO 😳', lines=[
    ("Solo puedes pedir uno. Piénsalo bien, que no hay segunda ronda.", [('foto', 'airbus'), ('foto', 'gavilan'), ('foto', 'torre'), ('foto', 'patacones_b'), ('foto', 'chuzo_a')]),
    ("Uno: la *Airbus*. Doble carne, doble cheddar y tocineta. 🔥", [('foto', 'airbus'), ('clip', 'mesa_airbus', 3.0)]),
    ("Dos: el *Gavilán*.", [('foto', 'gavilan')]),
    ("Tres: la *Torre de Control*.", [('foto', 'torre')]),
    ("Cuatro: la canasta de *patacones*.", [('foto', 'patacones_b')]),
    ("Cinco: el *chuzo*.", [('foto', 'chuzo_a')]),
    ("Comenta tu número.", [('foto', 'airbus'), ('foto', 'gavilan'), ('foto', 'torre')]),
    ("Yo voy con el cuatro… y sé que me van a odiar. 👇", [('foto', 'patacones_c'), ('foto', 'patacones_b')]),
 ]),
 'ruta': dict(voice='m', hook='El plan de domingo\nque tu parche necesita 📍', lines=[
    ("Si vives en Medellín y no sabes qué hacer este fin de semana… guarda esto.", [('clip', 'ruta_carretera', 9.0)]),
    ("Suben a Santa Elena…", [('clip', 'ruta_carretera', 37.0)]),
    ("Buscan el avión. ✈️", [('clip', 'letrero_mural_terraza', 4.0)]),
    ("Y llegan a una terraza al aire libre, con montaña y todo.", [('clip', 'dia_llegada', 2.4), ('clip', 'letrero_mural_terraza', 9.5)]),
    ("Y sí: el perro también va. 🐶", [('clip', 'dia_ventana_salon', 0.0)]),
    ("Piden de la carta de vuelo…", [('clip', 'ventanilla_entrega', 10.2)]),
    ("Y aterriza en la mesa.", [('clip', 'mesa_airbus', 0.9)]),
    ("Mándaselo a tu parche, y cuadren. 📌", [('clip', 'noche_terraza', 0.5)]),
 ]),
 'niebla': dict(voice='m', hook='Así se siente cenar\nen Santa Elena de noche 🌫️', lines=[
    ("Así se siente cenar en Santa Elena de noche.", [('clip', 'noche_letrero_recorrido', 0.3)]),
    ("Frío de montaña… las luces prendidas…", [('clip', 'noche_terraza', 0.5), ('clip', 'noche_letrero_recorrido', 5.0)]),
    ("Un fuego calientito… 🔥", [('clip', 'noche_fuego', 1.0)]),
    ("Y una hamburguesa que aterriza en la mesa.", [('clip', 'mesa_airbus', 0.9)]),
    ("Solo falta quién te acompañe.", [('clip', 'noche_lampara_luna', 0.0)]),
    ("Etiquétalo. 👇", [('clip', 'noche_letrero_recorrido', 12.0)]),
 ]),
 'primera': dict(voice='f', hook='¿Primera vez en Aero Burger?\nNo pidas sin ver esto 👇', lines=[
    ("Si vas a ir por primera vez a Aero Burger, no pidas sin ver esto.", [('clip', 'noche_letrero_recorrido', 0.3)]),
    ("Si llegas con mucha hambre: la *Airbus*. Doble carne, doble cheddar y tocineta.", [('foto', 'airbus_regalo'), ('clip', 'ventanilla_entrega', 10.2)]),
    ("Si vas a compartir: la *Torre de Control*, o el *Gavilán*, al centro de la mesa.", [('foto', 'torre'), ('foto', 'gavilan')]),
    ("Si quieres algo distinto: el *Aerosánduche*, con sus papitas.", [('foto', 'sanduche'), ('foto', 'combo')]),
    ("Y para picar: *patacones* y *chuzos*.", [('clip', 'mesa_patacones', 0.0), ('clip', 'mesa_chuzos', 2.0)]),
    ("Guárdalo, que se te va a olvidar. Y etiqueta a quien vas a llevar. 📌", [('clip', 'mesa_airbus', 2.5)]),
 ]),
 'sabias': dict(voice='m', hook='5 cosas de Aero Burger\nque nadie te cuenta 🤫', lines=[
    ("Cinco cosas de Aero Burger que nadie te cuenta. La última es la mejor.", [('clip', 'noche_letrero_recorrido', 0.3)]),
    ("Uno: adentro hay una luna gigante. 🌕", [('clip', 'luna', 0.0), ('clip', 'noche_lampara_luna', 2.6)]),
    ("Dos: en la pared hay un certificado real de la Aeronáutica Civil.", [('clip', 'dia_certificado', 0.0)]),
    ("Tres: todo en la carta tiene nombre de avión. ✈️", [('clip', 'ventanilla_entrega', 10.2)]),
    ("Cuatro: es petfriendly. Tu perro también vuela. 🐶", [('clip', 'letrero_mural_terraza', 9.5)]),
    ("Y cinco: comes al aire libre, a dos mil quinientos metros de altura. 🏔️", [('clip', 'dia_llegada', 2.4), ('clip', 'noche_terraza', 2.0)]),
    ("¿Cuál no sabías? Te leo en los comentarios. 👇", [('clip', 'noche_lampara_luna', 0.0)]),
 ]),
}

# ---------- utilidades de texto ----------
def clean_say(t):   # lo que se lee en voz alta
    t = ''.join(ch for ch in t if not emoji3d.is_emoji(ch) and ch not in '️‍').replace('*', '')
    return re.sub(r'\s+', ' ', t).strip()

def words_of(t):    # palabras visibles: [(texto, es_clave)] — los emojis se pegan a la palabra anterior
    out = []
    for tok in t.split():
        if all(emoji3d.is_emoji(c) or c in '️‍' for c in tok) and out:
            out[-1] = (out[-1][0] + ' ' + tok, out[-1][1]); continue
        out.append((tok.replace('*', ''), '*' in tok))
    # una clave de varias palabras (*Torre de Control*) marca todas las del tramo
    toks = [w for w in t.split() if not all(emoji3d.is_emoji(c) or c in '️‍' for c in w)]
    inside = False; keys = []
    for w in toks:
        st = w.startswith('*') or w.startswith('¿*'); en = w.rstrip('.,?!…:').endswith('*')
        keys.append(inside or st); inside = (inside or st) and not en
    return [(txt, kk) for (txt, _), kk in zip(out, keys)]

# ---------- voz ----------
def el_request(path, body=None):
    req = urllib.request.Request('https://api.elevenlabs.io' + path, data=json.dumps(body).encode() if body else None,
                                 headers={'xi-api-key': 'proxy', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=120) as r: return json.loads(r.read())

def tts_eleven(text, voice_id):
    key = hashlib.md5(f'el|{voice_id}|{EL_MODEL}|{text}'.encode()).hexdigest(); p = f'{CACHE}/{key}.json'
    if not os.path.exists(p):
        r = el_request(f'/v1/text-to-speech/{voice_id}/with-timestamps?output_format=mp3_44100_128',
                       dict(text=text, model_id=EL_MODEL, language_code='es',
                            voice_settings=dict(stability=0.4, similarity_boost=0.8, style=0.35, use_speaker_boost=True)))
        json.dump(r, open(p, 'w'))
    r = json.load(open(p)); mp3 = f'{CACHE}/{key}.mp3'
    if not os.path.exists(mp3): open(mp3, 'wb').write(base64.b64decode(r['audio_base64']))
    a = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-f', 'f32le', '-ac', '1', '-ar', '44100', '-'], capture_output=True).stdout
    al = r['alignment']; return np.frombuffer(a, np.float32), 44100, al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']

_k = None
def tts_kokoro(text, voice):
    global _k
    key = hashlib.md5(f'{voice}|{text}|v2'.encode()).hexdigest(); p = f'{SCR}/voz_cache/{key}.wav'
    if not os.path.exists(p):
        if _k is None:
            from kokoro_onnx import Kokoro
            _k = Kokoro(f'{SCR}/tts/kokoro-v1.0.onnx', f'{SCR}/tts/voices-v1.0.bin')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        a, sr = _k.create(text, voice=voice, speed=1.06, lang='es-419'); sf.write(p, a, sr)
    a, sr = sf.read(p); nz = np.nonzero(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - 240): nz[-1] + 1200]
    return a.astype(np.float32), sr

def build_voice(S):
    """Devuelve (audio, sr, lines) con t0/t1 por línea y tiempos por palabra."""
    v = VOICES[S['voice']]; says = [clean_say(t) for t, _ in S['lines']]; LEAD = 0.15
    if v['el']:
        try:
            full = ' '.join(says); a, sr, ch, cs, ce = tts_eleven(full, v['el'])
            lines, pos = [], 0
            for (txt, shots), say in zip(S['lines'], says):
                i0 = full.index(say, pos); i1 = i0 + len(say); pos = i1
                wl, j = [], i0
                for m in re.finditer(r'\S+', say):
                    a0 = i0 + m.start(); a1 = i0 + m.end() - 1
                    wl.append((cs[a0] + LEAD, ce[a1] + LEAD))
                lines.append(dict(txt=txt, t0=cs[i0] + LEAD, t1=ce[i1 - 1] + LEAD, wt=wl, shots=shots))
            a = np.concatenate([np.zeros(int(LEAD * sr), np.float32), a]); return a, sr, lines, 'ElevenLabs'
        except Exception as e:
            print('ElevenLabs falló, uso Kokoro:', e)
    GAP = 0.16; parts, lines, t, sr = [np.zeros(int(LEAD * 24000), np.float32)], [], LEAD, 24000
    for (txt, shots), say in zip(S['lines'], says):
        a, sr = tts_kokoro(say, v['kokoro']); d = len(a) / sr; ws = say.split(); tot = sum(len(w) + 1 for w in ws); wl, u = [], t
        for w in ws: dw = d * (len(w) + 1) / tot; wl.append((u, u + dw)); u += dw
        lines.append(dict(txt=txt, t0=t, t1=t + d, wt=wl, shots=shots)); parts += [a, np.zeros(int(GAP * sr), np.float32)]; t += d + GAP
    return np.concatenate(parts), sr, lines, 'Kokoro'

# ---------- imagen ----------
_pc = {}
def foto(key):
    if key not in _pc:
        im = ImageOps.exif_transpose(Image.open(P[key])).convert('RGB')
        bg = im.copy(); s = max(W / bg.width, H / bg.height); bg = bg.resize((int(bg.width * s) + 1, int(bg.height * s) + 1), Image.LANCZOS)
        bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(40))
        bg = Image.blend(bg, Image.new('RGB', (W, H), (10, 8, 6)), 0.35)
        s = min(W / im.width, H / im.height); fg = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2)); _pc[key] = bg
    return _pc[key]

_vc = {}
def clipframes(name, start, n):
    k = (name, start, n)
    if k not in _vc:
        src = f'{CL}/{name}.mp4'
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{start}', '-i', src, '-frames:v', str(n),
                              '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        _vc[k] = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
        if len(_vc[k]) == 0: raise RuntimeError(f'sin cuadros: {name} @ {start}')
    return _vc[k]

def shot_frame(sh, u, span):
    if sh[0] == 'foto': return foto(sh[1])
    fr = clipframes(sh[1], sh[2], int(span * FPS) + 2); return Image.fromarray(fr[min(int(u * FPS), len(fr) - 1)])

# ---------- texto enriquecido (texto + emojis 3D) ----------
def rich_width(segs, font):
    w = 0
    for kind, s, *_ in segs: w += font.getlength(s) if kind == 't' else font.size * 1.08
    return w

def draw_rich(layer, cx, cy, segs, font, shadow=True, alpha=255):
    """segs: [('t', texto, color) | ('e', emoji)] centrado en (cx, cy)."""
    tw = rich_width(segs, font); x = cx - tw / 2; d = ImageDraw.Draw(layer)
    if shadow:
        sh = Image.new('RGBA', layer.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); xx = x
        for kind, s, *c in segs:
            if kind == 't': ds.text((xx, cy + 4), s, font=font, fill=(0, 0, 0, int(alpha * .75)), anchor='lm', stroke_width=6, stroke_fill=(0, 0, 0, int(alpha * .75))); xx += font.getlength(s)
            else: xx += font.size * 1.08
        layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    for kind, s, *c in segs:
        if kind == 't':
            d.text((x, cy), s, font=font, fill=c[0] + (alpha,), anchor='lm', stroke_width=2, stroke_fill=(0, 0, 0, int(alpha * .35))); x += font.getlength(s)
        else:
            e = emoji3d.emoji(s, int(font.size * 1.0))
            if alpha < 255: e = e.copy(); e.putalpha(e.getchannel('A').point(lambda v: v * alpha // 255))
            layer.alpha_composite(e, (int(x + font.size * .04), int(cy - e.height / 2))); x += font.size * 1.08

def to_segs(text, color):
    return [('t', s, color) if k == 't' else ('e', s) for k, s in emoji3d.split(text)]

# ---------- armado ----------
def prepare(ID):
    S = SPEC[ID]; voz, sr, lines, motor = build_voice(S)
    DUR = lines[-1]['t1'] + 1.0
    TL = []
    for i, L in enumerate(lines):
        a = 0 if i == 0 else (lines[i - 1]['t1'] + L['t0']) / 2
        b = DUR if i == len(lines) - 1 else (L['t1'] + lines[i + 1]['t0']) / 2
        n = len(L['shots'])
        for k, sh in enumerate(L['shots']): TL.append((a + (b - a) * k / n, a + (b - a) * (k + 1) / n, sh))
    # subtítulos: grupos de hasta 3 palabras, cortando en puntuación
    CAPS = []
    for L in lines:
        ws = words_of(L['txt']); wt = L['wt']; grp = []
        for i, ((w, key), tt) in enumerate(zip(ws, wt)):
            grp.append((w, key, tt))
            if len(grp) == 3 or re.search(r'[.,?!…:]$', w.split(' ')[0]) or i == len(ws) - 1:
                CAPS.append(grp); grp = []
    return S, voz, sr, lines, DUR, TL, CAPS, motor

def caption_layer(CAPS, t):
    for gi, g in enumerate(CAPS):
        a = g[0][2][0]; b = CAPS[gi + 1][0][2][0] if gi + 1 < len(CAPS) else g[-1][2][1] + 0.6
        b = min(b, g[-1][2][1] + 0.6)
        if a - 0.04 <= t < b:
            segs = []
            for j, (w, key, (w0, w1)) in enumerate(g):
                nxt = g[j + 1][2][0] if j + 1 < len(g) else b
                col = AMB if (key or (w0 - 0.02 <= t < nxt - 0.02)) else WHITE
                segs += to_segs(('' if j == 0 else ' ') + w.strip('…'), col)
            L = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); draw_rich(L, W // 2, 130, segs, F_CAP)
            pop = min(1, (t - a + 0.04) / 0.1); s = 0.9 + 0.1 * pop
            if s < 1: L = L.resize((int(W * s), int(260 * s)), Image.LANCZOS)
            return L
    return None

def hook_layer(S, t):
    if t > 2.8: return None
    al = min(1, (2.8 - t) / 0.25); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    pop = min(1, (t + 0.05) / 0.15)
    for k, s in enumerate(S['hook'].split('\n')):
        segs = to_segs(s, (17, 17, 17)); tw = rich_width(segs, F_HOOK); cy = 300 + k * 96
        d.rounded_rectangle((W / 2 - tw / 2 - 28, cy - 44, W / 2 + tw / 2 + 28, cy + 44), 22, fill=(255, 255, 255, int(245 * al)))
        draw_rich(L, W // 2, cy, segs, F_HOOK, shadow=False, alpha=int(255 * al))
    if pop < 1:
        s = 0.92 + 0.08 * pop; Ls = L.resize((int(W * s), int(H * s)), Image.LANCZOS)
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); L.alpha_composite(Ls, ((W - Ls.width) // 2, int(300 * (1 - s))))
    return L

NUMW = {'Uno:': '1', 'Dos:': '2', 'Tres:': '3', 'Cuatro:': '4', 'Cinco:': '5', 'Y cinco:': '5'}
def numero(im, lines, t):
    for i, L in enumerate(lines):
        a = L['t0'] - 0.1; b = lines[i + 1]['t0'] - 0.05 if i + 1 < len(lines) else L['t1'] + 0.3
        w = next((n for k, n in NUMW.items() if L['txt'].startswith(k)), None)
        if w and a <= t < b:
            al = min(1, (t - a) / 0.15); r = int(92 * (0.8 + 0.2 * al))
            Lr = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(Lr)
            d.ellipse((W // 2 - r, 330 - r, W // 2 + r, 330 + r), fill=AMB + (int(250 * al),), outline=(255, 255, 255, int(255 * al)), width=7)
            d.text((W // 2, 334), w, font=F_NUM, fill=(17, 17, 17, int(255 * al)), anchor='mm')
            im.alpha_composite(Lr); return

logo = Image.open(R('06-nuevo/assets/logo_crop.png')).convert('RGBA'); logo.thumbnail((120, 120), Image.LANCZOS)
_m = Image.new('L', logo.size, 0); ImageDraw.Draw(_m).ellipse((2, 2, logo.width - 3, logo.height - 3), 255); logo.putalpha(_m)
gy = np.linspace(0, 1, H)[:, None]
_g = np.zeros((H, W, 4), np.uint8); _g[..., 3] = (np.clip((gy - 0.55) / 0.45, 0, 1) ** 1.6 * 140).astype(np.uint8).repeat(W, 1)
GRAD = Image.fromarray(_g)

def frame(ctx, t):
    S, voz, sr, lines, DUR, TL, CAPS, motor = ctx
    for a, b, sh in TL:
        if a <= t < b or (b >= DUR - 1e-6 and t >= a): break
    im = shot_frame(sh, t - a, b - a).convert('RGBA'); im.alpha_composite(GRAD)
    hl = hook_layer(S, t)
    if hl: im.alpha_composite(hl)
    numero(im, lines, t)
    cl = caption_layer(CAPS, t)
    if cl: im.alpha_composite(cl, ((W - cl.width) // 2, 1380 - cl.height // 2))
    im.alpha_composite(logo, (W - logo.width - 40, 60))
    return im.convert('RGB')

if __name__ == '__main__':
    ID = sys.argv[1]
    if ID == 'voces':   # voces de la biblioteca de ElevenLabs con acento colombiano / latino
        for acc in ['colombian', 'latin american', 'mexican']:
            r = el_request(f'/v1/shared-voices?page_size=20&language=es&accent={urllib.parse.quote(acc)}&sort=trending')
            for v in r.get('voices', []): print(acc, '|', v['voice_id'], '|', v['name'], '|', v.get('gender'), '|', v.get('age'), '|', v.get('use_case'), '|', v.get('preview_url', '')[:90])
        raise SystemExit
    ctx = prepare(ID); S, voz, sr, lines, DUR, TL, CAPS, motor = ctx
    print(ID, 'voz', motor, 'dur', round(DUR, 2), 'tomas', len(TL))
    if sys.argv[2] == 'stills':
        for x in map(float, sys.argv[3:]): frame(ctx, x).save(f'{SCR}/v2_{ID}_{x}.jpg', quality=85)
        raise SystemExit
    out = os.path.abspath(sys.argv[2]); os.makedirs(os.path.dirname(out), exist_ok=True)
    wav = out[:-4] + '_voz.wav'; sf.write(wav, np.concatenate([voz, np.zeros(int(sr * 1.2), np.float32)]), sr)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', wav, '-af', 'highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=80,loudnorm=I=-14:TP=-1.5:LRA=7',
                          '-ar', '44100', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p.stdin.write(frame(ctx, i / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav)
    json.dump(dict(voz=motor, lineas=[dict(t0=round(L['t0'], 2), t1=round(L['t1'], 2), txt=L['txt']) for L in lines]),
              open(out[:-4] + '_guion.json', 'w'), ensure_ascii=False, indent=1)
    print('ok', out)
