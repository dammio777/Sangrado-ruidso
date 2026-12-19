"""Reel producido «Plan para esta noche cerca de Medellín» — Aero Burger.

Edición de creador: tomas nativas HD de noche, movimiento de cámara (push-in + punch-in), transiciones whip con
desenfoque de movimiento y destellos, gradación de color única + viñeta + grano, comida en tarjetas animadas (fotos
enteras), stickers de emojis Apple con rebote, subtítulos palabra por palabra estilo iPhone (Inter Display),
voz ElevenLabs con tiempos por palabra, efectos y ambiente generados en ElevenLabs. Final que empalma con el inicio.

    cd aeroburger/26-reel-producido && python3 src/reel.py out/PlanDeNoche.mp4
    GUION=dia python3 src/reel.py out/PlanDeDia.mp4      # segundo reel: plan de domingo (de día)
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
F = lambda n: os.path.join(ROOT, 'fotos', n)   # fotos de Aero Burger (6-dic, Drive), versionadas con el proyecto
FOTOS = {'patacones': F('patacones.jpg'), 'chuzo': F('chuzo.jpg'), 'torre': F('torre_1.jpg'), 'airbus': R('18-regalo/assets/airbus_sr.png'),
         'torre_1': F('torre_1.jpg'), 'torre_2': F('torre_2.jpg'), 'torre_3': F('torre_3.jpg'),
         'torre_hd': R('06-nuevo/assets/n_torre_sr.png'),
         'cta': R('06-nuevo/assets/n_cta.jpg')}
ORIGINAL = {'cta'}   # fotos que van tal cual, sin realce (pedido del dueño)
CALIDO = {'torre_hd': 1.5}   # calidez extra por foto (misma luminancia: no se quema)
VOZ = os.environ.get('VOZ', 'yfUfwZTRubVrsUZWqzwp')   # Lina (paisa); se cambia con la variable VOZ. Los reels van con multilingual v2; el anuncio, con Eleven v4 (ver VOZ.md)

# ---------------- guion ----------------
# shots: ('clip', nombre, inicio_s) | ('card', foto, etiqueta, [chips]) ; trans = transición AL ENTRAR a esa toma
# sticker: emoji grande que salta en la palabra indicada; caps=False oculta subtítulos (la tarjeta lleva el texto)
# opciones de toma (5.º elemento de un clip): dur=segundos fijos, quieto=sin zoom, claro=comida aclarada sin la gradación oscura
GUIONES = {}
GUIONES['noche'] = dict(amb='ambiente_noche.mp3', hook='Plan para esta noche\ncerca de Medellín 👀', lines=[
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
])
GUIONES['dia'] = dict(amb='ambiente_dia.mp3', hook='Plan de domingo\ncerca de Medellín 👀', lines=[
 dict(say="¿No sabes qué hacer este domingo? Mira esto.", sticker=('👀', 'Mira'),
      shots=[('clip', 'llegada_letrero', 4.2, 'cut', dict(dur=1.5)), ('clip', 'ruta_dia', 0.4, 'flash')], punch='Mira'),
 dict(say="Sube a Santa Elena, entre montañas y aire puro…", sticker=('🌲', 'montañas'),
      shots=[('clip', 'ruta_dia', 6.0, 'whip')], loc=True),
 dict(say="y aterriza en Aero Burger.", sticker=('✈️', 'aterriza'),
      shots=[('clip', 'llegada_letrero', 3.3, 'whip')], punch='Burger'),
 dict(say="Terraza al aire libre y petfriendly: trae a tu perro.", sticker=('🐶', 'perro'),
      shots=[('clip', 'llegada_letrero', 6.0, 'whip')]),
 dict(say="Todo está ambientado en la aviación…", sticker=('🛫', 'aviación'),
      shots=[('clip', 'llegada_letrero', 2.1, 'whip', dict(dur=1.2)), ('clip', 'dia_ventana_salon', 0.6, 'cut')]),
 dict(say="pide unos patacones para compartir…", shots=[('clip', 'patacones_4k', 0.0, 'whip', dict(claro=True))]),
 dict(say="un chuzo con papitas…", shots=[('clip', 'mesa_chuzos', 0.3, 'whip', dict(claro=True))]),
 dict(say="o la Airbus: doble carne, doble cheddar y tocineta.", sticker=('🔥', 'tocineta'),
      shots=[('clip', 'mesa_airbus', 2.0, 'whip', dict(claro=True))]),
 dict(say="Mándaselo a tu parche y cuadren el domingo.", sticker=('📌', 'Mándaselo'),
      shots=[('clip', 'llegada_letrero', 3.7, 'flash')], end=True),
])
GUIONES['torre'] = dict(amb='ambiente_noche.mp3', hook='¿Adivinas qué trae\nla Torre de Control? 🤔', hook_y=150, hook_t=6.0, lines=[
 dict(say="Este plato se llama Torre de Control… y te tenemos un reto.", caps=False, sticker=('🤔', 'reto'),
      shots=[('card', 'torre_1', 'Torre de Control', [], 'cut')]),
 dict(say="¿Qué crees que lleva? Escríbelo en los comentarios.", caps=False, sticker=('💬', 'comentarios'),
      shots=[('card', 'torre_3', '¿Qué crees que lleva?', [('Escríbelo en los comentarios', 'Escríbelo')], 'whip')]),
 dict(say="Te contamos si acertaste.", sticker=('👀', 'acertaste'), shots=[('clip', 'noche_terraza', 1.6, 'whip')], punch='acertaste'),
 dict(say="Y si no aguantas la curiosidad, ven a probarla a Santa Elena.", sticker=('🤤', 'probarla'),
      shots=[('clip', 'noche_letrero_recorrido', 9.6, 'whip')], loc=True),
 dict(say="Guárdalo para tu próximo plan.", sticker=('📌', 'Guárdalo'), shots=[('clip', 'noche_letrero_recorrido', 17.2, 'flash')], end=True),
])
# anuncio pagado (pauta): comercial, invita a subir a Santa Elena el fin de semana y muestra los platos estrella
# Voz: Eleven v4 (el modelo nuevo). say = lo que se ve en subtítulos; tts = lo mismo con la dirección de actuación entre corchetes.
# Las frases de las tarjetas van dichas como se habla («está…, con…», «que trae…») para que no suene a lista leída.
GUIONES['anuncio'] = dict(amb='ambiente_noche.mp3', hook='¿Este finde a Santa Elena?\nVamos a Aero Burger ✈️', hook_t=3.0,
                          v4=dict(stab=0.4, sim=0.75, seed=11, maxp=0.55,
                                  ctx="Nota de voz entre amigas, con confianza, sonriendo y antojada: —¡Parce, ya tengo el plan perfecto para este fin de semana!"), lines=[
 dict(say="Oye… ¿este finde subimos a Santa Elena?", tts="[mischievously] Oye… ¿este finde subimos a Santa Elena?", stickers=[('👀', 'Oye', W / 2 + 290, 640)],
      shots=[('clip', 'noche_letrero_recorrido', 0.0, 'cut', dict(dur=1.6)), ('clip', 'noche_letrero_recorrido', 10.0, 'flash')], punch=('Oye', 'Elena')),
 dict(say="Caigamos con el parche a Aero Burger: hamburguesas, lucecitas y aire de montaña…",
      tts="[warm, friendly tone] Caigamos con el parche a Aero Burger: hamburguesas, lucecitas y aire de montaña…", sticker=('🍔', 'hamburguesas'), stickers=[('✨', 'lucecitas'), ('🌲', 'montaña')],
      shots=[('clip', 'noche_terraza', 0.0, 'whip'), ('clip', 'noche_lampara_luna', 0.5, 'whip')], loc=True, punch='Burger'),
 dict(say="Está la Clásica CTA, con carne de res y cheddar.", caps=False, shots=[('card', 'cta', 'Clásica CTA', [('Carne de res 🥩', 'res'), ('Cheddar 🧀', 'cheddar')], 'whip')]),
 dict(say="La Torre de Control personal, que trae papas, salchicha, carne de res, tocineta, guacamole, pico de gallo y queso…", caps=False,
      shots=[('card', 'torre_hd', 'Torre de Control personal', [('Papas 🍟', 'papas'), ('Salchicha 🌭', 'salchicha'), ('Carne de res 🥩', 'carne'), ('Tocineta 🥓', 'tocineta'),
                                                               ('Guacamole 🥑', 'guacamole'), ('Pico de gallo 🍅', 'pico'), ('Queso 🧀', 'queso')], 'whip')]),
 dict(say="¡Y la Airbus! Doble carne, doble cheddar y tocineta.", caps=False, sticker=('🔥', 'tocineta'),
      shots=[('card', 'airbus', 'Airbus', [('Doble carne 🥩', 'carne'), ('Doble cheddar 🧀', 'cheddar'), ('Tocineta 🥓', 'tocineta')], 'whip')]),
 dict(say="Pidan unos patacones para compartir…", tts="Pidan unos patacones para compartir,", shots=[('clip', 'patacones_4k', 0.0, 'whip', dict(claro=True))]),
 dict(say="armen el parche y traigan al perro: este fin de semana los esperamos en Santa Elena.",
      tts="armen el parche y traigan al perro. [warm, inviting tone] Este fin de semana los esperamos en Santa Elena.", sticker=('🐶', 'perro'),
      shots=[('clip', 'noche_letrero_recorrido', 11.2, 'flash', dict(dur=1.5)), ('clip', 'noche_terraza', 2.2, 'whip', dict(dur=1.9)),
             ('clip', 'noche_letrero_recorrido', 0.0, 'flash')], end=True),   # cierra en el letrero: empalma con el inicio
])
# diciembre 2026: abre todos los días menos 24, 25, 31 dic y 1 ene (confirmado). Misma voz y config que el anuncio.
V4DIC = dict(stab=0.4, sim=0.75, seed=11, maxp=0.55, ctx="Nota de voz entre amigas, con confianza y sonriendo: —¡Parce, te tengo el plan para diciembre!")
AIRBUS_CHIPS = [('Doble carne 🥩', 'carne'), ('Doble cheddar 🧀', 'cheddar'), ('Tocineta 🥓', 'tocineta')]
# Retención (referencia del usuario, 19-dic): gancho en el 1.er segundo, cero relleno (~15 s), cierre con «comenta X» que trae DMs.
GUIONES['diciembre'] = dict(amb='ambiente_noche.mp3', hook='Abierto TODO diciembre\nen Santa Elena 🎄', hook_t=2.0, v4=V4DIC, lines=[
 dict(say="En diciembre abrimos todos los días.", tts="[excited] ¡En diciembre abrimos todos los días!", sticker=('✈️','días'),
      shots=[('clip','noche_letrero_recorrido',4.2,'cut')], punch='todos'),
 dict(say="Terraza, lucecitas y aire de montaña…", stickers=[('✨','lucecitas'),('🌲','montaña')], shots=[('clip','noche_terraza',0.4,'whip')], loc=True),
 dict(say="y la Airbus: doble carne, doble cheddar y tocineta.", caps=False, sticker=('🔥','tocineta'), shots=[('card','airbus','Airbus',AIRBUS_CHIPS,'whip')]),
 dict(say="Solo cerramos el 24, el 25, el 31 y el 1.", shots=[('clip','noche_letrero_recorrido',9.6,'whip')], punch='cerramos'),
 dict(say="Comenta «diciembre» y te mandamos la ubicación.", tts="[warm, inviting tone] Comenta «diciembre» y te mandamos la ubicación.", sticker=('💬','Comenta'),
      shots=[('clip','noche_letrero_recorrido',17.2,'flash')], punch='diciembre', end=True),
])
GUIONES['navidad'] = dict(amb='ambiente_noche.mp3', hook='El 24 y 25 cerramos\nVen antes 👀', hook_t=2.0, v4=V4DIC, lines=[
 dict(say="Ojo: el 24 y el 25 la pista está cerrada.", tts="[mischievously] Ojo: el 24 y el 25 la pista está cerrada.", sticker=('👀','24'),
      shots=[('clip','noche_letrero_recorrido',10.0,'cut')], punch='cerrada'),
 dict(say="Si quieres tu Airbus, doble carne, doble cheddar y tocineta…", caps=False, sticker=('🍔','Airbus'), shots=[('card','airbus','Airbus',AIRBUS_CHIPS,'whip')]),
 dict(say="sube antes de Navidad, hasta el 23.", tts="sube antes de Navidad, hasta el 23.", sticker=('🎄','Navidad'), shots=[('clip','noche_terraza',2.2,'whip')], loc=True, punch='23'),
 dict(say="Y desde el 26 volvemos a volar.", sticker=('✈️','volar'), shots=[('clip','noche_lampara_luna',0.3,'whip')]),
 dict(say="Comenta «pista» y te mandamos la ubicación.", tts="[warm, inviting tone] Comenta «pista» y te mandamos la ubicación.", sticker=('💬','Comenta'),
      shots=[('clip','noche_letrero_recorrido',17.2,'flash')], punch='pista', end=True),
])
GUIONES['ultimo'] = dict(amb='ambiente_noche.mp3', hook='Último vuelo del año ✈️', hook_t=2.0, v4=V4DIC, lines=[
 dict(say="Atención, pasajeros: último vuelo del año.", tts="[playfully, like an airport announcement] Atención, pasajeros: último vuelo del año.",
      sticker=('🛫','vuelo'), shots=[('clip','noche_letrero_recorrido',4.2,'cut')], punch='último'),
 dict(say="El 31 y el 1 de enero estamos cerrados.", shots=[('clip','noche_letrero_recorrido',10.0,'whip')], punch='cerrados'),
 dict(say="Despidan el año con una Clásica CTA, de res y cheddar…", caps=False,
      shots=[('card','cta','Clásica CTA',[('Carne de res 🥩','res'),('Cheddar 🧀','cheddar')],'whip')]),
 dict(say="y patacones para compartir.", shots=[('clip','patacones_4k',0.0,'whip',dict(claro=True))]),
 dict(say="Comenta «vuelo» y te mandamos la ubicación.", tts="[warm, inviting tone] Comenta «vuelo» y te mandamos la ubicación.", sticker=('💬','Comenta'),
      shots=[('clip','noche_letrero_recorrido',17.2,'flash')], punch='vuelo', end=True),
])
GUION = os.environ.get('GUION', 'noche'); G = GUIONES[GUION]
HOOK, LINES = G['hook'], G['lines']

# ---------------- voz (ElevenLabs con tiempos por carácter) ----------------
def eleven(text):
    key = hashlib.md5(f'{VOZ}|v3|{text}'.encode()).hexdigest(); p = f'{CACHE}/{key}.json'
    if not os.path.exists(p):
        body = dict(text=text, model_id='eleven_multilingual_v2', language_code='es',
                    voice_settings=dict(stability=0.35, similarity_boost=0.8, style=0.45, use_speaker_boost=True, speed=1.1))
        req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOZ}/with-timestamps?output_format=mp3_44100_128',
                                     data=json.dumps(body).encode(), headers={'xi-api-key': 'proxy', 'Content-Type': 'application/json'})
        json.dump(json.loads(urllib.request.urlopen(req, timeout=180).read()), open(p, 'w'))
    r = json.load(open(p)); mp3 = p[:-5] + '.mp3'
    if not os.path.exists(mp3): open(mp3, 'wb').write(base64.b64decode(r['audio_base64']))
    return mp3, r['alignment']

def eleven4(text, cfg):
    """Eleven v4, el modelo más nuevo y expresivo. Solo lleva estabilidad y similitud (no hay velocidad ni estilo): el ritmo
    y la actuación se dirigen con la puntuación y con etiquetas entre corchetes dentro del texto. ctx no se dice: es el
    contexto de la escena (previous_text) para que el modelo entienda el tono. La toma se guarda: no se vuelve a generar."""
    body = dict(text=text, model_id='eleven_v4', language_code='es', voice_settings=dict(stability=cfg['stab'], similarity_boost=cfg['sim']), seed=cfg['seed'])
    if cfg.get('ctx'): body['previous_text'] = cfg['ctx']
    key = hashlib.md5(json.dumps([VOZ, body], sort_keys=True, ensure_ascii=False).encode()).hexdigest(); p = f'{CACHE}/v4_{key}.json'
    if not os.path.exists(p):
        req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOZ}/with-timestamps?output_format=mp3_44100_128',
                                     data=json.dumps(body).encode(), headers={'xi-api-key': 'proxy', 'Content-Type': 'application/json'})
        json.dump(json.loads(urllib.request.urlopen(req, timeout=300).read()), open(p, 'w'))
    r = json.load(open(p)); mp3 = p[:-5] + '.mp3'
    if not os.path.exists(mp3): open(mp3, 'wb').write(base64.b64decode(r['audio_base64']))
    return mp3, r['alignment']

SRA = 44100
def pcm(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SRA), '-'],
                                                capture_output=True, check=True).stdout, np.float32)
def apretar(mp3, maxp, ini=0.06):
    """Montaje de la voz como lo haría un editor: a las pausas más largas que maxp se les quita el silencio que sobra
    (solo silencio puro; lo hablado y las respiraciones no se tocan). Devuelve el wav y la función que corrige los tiempos."""
    x = pcm(mp3); h = SRA // 100; n = len(x) // h
    rms = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1) + 1e-12); sil = rms < np.percentile(rms, 95) * 10 ** (-42 / 20)
    cortes = []; i = 0
    while i < n:
        if not sil[i]: i += 1; continue
        k = i
        while k < n and sil[k]: k += 1
        d = (k - i) / 100; lim = ini if i == 0 else maxp
        if d > lim + 0.03 and k < n:                           # la cola final se deja como está
            c0 = i / 100 + (0 if i == 0 else lim / 2); cortes.append((c0, c0 + d - lim))
        i = k
    partes = []; q = 0
    for a, b in cortes: partes.append(x[q:int(a * SRA)]); q = int(b * SRA)
    partes.append(x[q:]); wav = mp3[:-4] + f'_m{int(maxp * 100)}.wav'
    if not os.path.exists(wav):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SRA), '-ac', '1', '-i', '-', wav + '.tmp.wav'], input=np.concatenate(partes).tobytes(), check=True)
        os.replace(wav + '.tmp.wav', wav)
    tm = lambda t: t - sum(min(max(t - a, 0.0), b - a) for a, b in cortes)
    return wav, tm, tm(int(np.argmax(~sil)) / 100)             # wav montado, corrección de tiempos e instante en que arranca la voz

LEAD = 0.12
FULL = ' '.join(L['say'] for L in LINES)
REGRAB = None
V4 = G.get('v4')   # guion con el motor nuevo (Eleven v4): dict(stab, sim, seed, ctx, voz, maxp)
if V4:
    if 'VOZ' not in os.environ and V4.get('voz'): VOZ = V4['voz']
    TTS = ' '.join(L.get('tts', L['say']) for L in LINES)   # tts: lo que se le manda a la voz (con etiquetas de actuación); say: lo que se ve
    VOZ_MP3, AL = eleven4(TTS, V4); assert ''.join(AL['characters']) == TTS, 'la voz devolvió otro texto'
    VOZ_MP3, tm, ARRANQUE = apretar(VOZ_MP3, V4.get('maxp', 0.55))
    cs = [tm(t) for t in AL['character_start_times_seconds']]; ce = [tm(t) for t in AL['character_end_times_seconds']]
    pos = 0
    for L in LINES:
        txt = L.get('tts', L['say']); fich = []; i = 0
        while i < len(txt):                                    # palabras habladas: se saltan las etiquetas [..] y los espacios
            if txt[i] == '[': i = txt.index(']', i) + 1; continue
            if txt[i].isspace(): i += 1; continue
            k = i
            while k < len(txt) and not txt[k].isspace() and txt[k] != '[': k += 1
            fich.append((pos + i, pos + k)); i = k
        vis = L['say'].split(); assert len(vis) == len(fich), f"«{L['say']}»: tts y say deben tener las mismas palabras"
        L['words'] = [(w, cs[a] + LEAD, ce[b - 1] + LEAD) for w, (a, b) in zip(vis, fich)]
        if L is LINES[0]: w0 = L['words'][0]; L['words'][0] = (w0[0], min(w0[1], ARRANQUE + LEAD + 0.02), w0[2])   # el primer tiempo viene grueso: manda el audio
        L['t0'], L['t1'] = L['words'][0][1], L['words'][-1][2]; pos += len(txt) + 1
else:
    FULL_BASE = ' '.join(L.get('say_base', L['say']) for L in LINES)   # say_base: lo que dice la toma de voz ya aprobada
    VOZ_MP3, AL = eleven(FULL_BASE)
    cs, ce = list(AL['character_start_times_seconds']), list(AL['character_end_times_seconds'])
    REGRAB = None
    if FULL_BASE != FULL:
        # «Regrabar» UNA frase: se genera sola (misma voz y ajustes) y se empalma en la toma aprobada, respetando las pausas.
        # Todo lo que viene después se corre un número ENTERO de cuadros (D), así el video viejo se reutiliza tal cual.
        SRA = 44100
        def pcm(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SRA), '-'],
                                                        capture_output=True, check=True).stdout, np.float32)
        ks = [k for k, L in enumerate(LINES) if 'say_base' in L]; assert len(ks) == 1 and 0 < ks[0] < len(LINES) - 1; k = ks[0]
        pos = 0; bnd = []
        for L in LINES:
            t = L.get('say_base', L['say']); i0 = FULL_BASE.index(t, pos); bnd.append((i0, i0 + len(t))); pos = i0 + len(t)
        i0, i1 = bnd[k]
        cutA = (ce[bnd[k - 1][1] - 1] + cs[i0]) / 2; cutB = (ce[i1 - 1] + cs[bnd[k + 1][0]]) / 2
        pre, post = cs[i0] - cutA, cutB - ce[i1 - 1]
        seg_mp3, al = eleven(LINES[k]['say']); seg = pcm(seg_mp3); ss, se = al['character_start_times_seconds'], al['character_end_times_seconds']
        s0, s1 = int(round((ss[0] - pre) * SRA)), int(round((se[-1] + post) * SRA))
        part = np.concatenate([np.zeros(max(0, -s0), np.float32), seg[max(0, s0):s1], np.zeros(max(0, s1 - len(seg)), np.float32)])
        base = pcm(VOZ_MP3); a_s, b_s = int(round(cutA * SRA)), int(round(cutB * SRA))
        D = math.ceil((len(part) - (b_s - a_s)) / (SRA / FPS))
        extra = D * (SRA // FPS) - (len(part) - (b_s - a_s))
        voz = np.concatenate([base[:a_s], part, np.zeros(extra, np.float32), base[b_s:]])
        sh = D / FPS; off = a_s / SRA - s0 / SRA
        cs = cs[:i0] + [t + off for t in ss] + [t + sh for t in cs[i1:]]
        ce = ce[:i0] + [t + off for t in se] + [t + sh for t in ce[i1:]]
        VOZ_MP3 = f"{CACHE}/empalme_{hashlib.md5((FULL + VOZ).encode()).hexdigest()}.wav"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SRA), '-ac', '1', '-i', '-', VOZ_MP3], input=voz.tobytes(), check=True)
        REGRAB = dict(linea=k, D=D, cutA=cutA + LEAD, cutB=cutB + LEAD)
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
        SHOTS.append(dict(a=x, b=x + d, sh=sh[:4] if sh[0] == 'clip' else sh, line=L, trans=sh[3] if sh[0] == 'clip' else sh[-1], quieto=o.get('quieto', False), claro=o.get('claro', False)))
        x += d
PUNCH = [word_t(L, w) for L in LINES if L.get('punch') for w in ([L['punch']] if isinstance(L['punch'], str) else L['punch'])]   # una o varias palabras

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
def realce(im):
    """Platos más luminosos y nítidos: quita algo de dominante naranja, sube sombras, contraste local y color."""
    a = np.asarray(im, np.float32) / 255
    m = a.reshape(-1, 3).mean(0); a = a * (1 + 0.3 * (m.mean() / m - 1))           # balance de blancos suave (menos naranja = menos "quemado")
    L = a @ np.array([0.299, 0.587, 0.114], np.float32)
    gam = min(1, max(0.55, np.log(0.5) / np.log(max(np.percentile(L, 50), 1e-3))))
    a = a * ((np.clip(L, 1e-4, 1) ** gam) / np.clip(L, 1e-4, None))[..., None]   # exposición (gamma sobre luminancia)
    a = a / max(np.percentile(a, 99.7), 0.92)
    g = a.mean(2, keepdims=True); a = g + (a - g) * 1.02
    o = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    b = np.asarray(Image.fromarray(o).filter(ImageFilter.GaussianBlur(30)), np.float32)
    o = np.clip(o + 0.12 * (o.astype(np.float32) - b), 0, 255) / 255
    Y = np.array([0.299, 0.587, 0.114], np.float32); L0 = (o @ Y)[..., None]          # toque cálido (pedido del dueño) con la MISMA
    w = o * np.array([1.08, 1.017, 0.89], np.float32); w = w * L0 / np.maximum((w @ Y)[..., None], 1e-4)   # luminancia: no oscurece ni quema
    return Image.fromarray((np.clip(w, 0, 1) * 255 + 0.5).astype(np.uint8))

_lc = {}
def lut_claro(idx):
    """LUT por toma (desde cuadros de muestra): balance de blancos suave + gamma que lleva la mediana a ~0,5."""
    if idx not in _lc:
        fr = clip_frames(idx); a = fr[::max(1, len(fr) // 4), ::6, ::6].astype(np.float32) / 255
        m = a.reshape(-1, 3).mean(0); gn = (1 + 0.15 * (m.mean() / m - 1)) * np.array([1.05, 1.01, 0.92], np.float32)   # + toque cálido
        L = (a * gn) @ np.array([0.299, 0.587, 0.114], np.float32)
        gam = min(1, max(0.8, np.log(0.48) / np.log(max(np.median(L), 1e-3))))
        x = np.arange(256, dtype=np.float32) / 255
        _lc[idx] = (np.stack([np.clip(x * g, 0, 1) ** gam for g in gn], 1) * 255 + 0.5).astype(np.uint8)
    return _lc[idx]

def calido(im, k):
    a = np.asarray(im, np.float32) / 255; Y = np.array([0.299, 0.587, 0.114], np.float32); L0 = (a @ Y)[..., None]
    w = a * np.array([1 + 0.07 * k, 1 + 0.015 * k, 1 - 0.1 * k], np.float32); w = w * L0 / np.maximum((w @ Y)[..., None], 1e-4)
    return Image.fromarray((np.clip(w, 0, 1) * 255 + 0.5).astype(np.uint8))

_card = {}
def pendiente(key):   # foto que el dueño aún no envía: tarjeta provisional (se reemplaza sola al poner la foto en fotos/)
    im = Image.new('RGB', (900, 1120), (40, 32, 28)); d = ImageDraw.Draw(im)
    d.text((450, 520), 'FOTO PENDIENTE', font=F_PILL, fill=(255, 196, 64), anchor='mm')
    d.text((450, 610), os.path.basename(FOTOS[key]), font=F_CHIP, fill=(220, 220, 220), anchor='mm'); return im
def card_assets(key):
    if key not in _card:
        im = pendiente(key) if not os.path.exists(FOTOS[key]) else ImageOps.exif_transpose(Image.open(FOTOS[key])).convert('RGB')
        if key not in ORIGINAL and os.path.exists(FOTOS[key]): im = realce(im)
        if key in CALIDO: im = calido(im, CALIDO[key])
        s = max(W / im.width, H / im.height); bg = im.resize((int(im.width * s) + 2, int(im.height * s) + 2), Image.LANCZOS)
        bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
        bg = Image.blend(bg.filter(ImageFilter.GaussianBlur(45)), Image.new('RGB', (W, H), (12, 8, 6)), 0.40)
        cw, ch = 900, 1120; s = min(cw / im.width, ch / im.height)
        fg = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.1, 85, 2)).convert('RGBA')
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
    L = s['line']
    cps = [pill(txt, F_CHIP, fg=INK, bg=AMB + (250,), padx=26, pady=14) for txt, w in chips]; gap = 18
    filas = [[]]                                               # etiquetas en filas que quepan en pantalla
    for j, c in enumerate(cps):
        if filas[-1] and sum(cps[k].width + gap for k in filas[-1]) + c.width > W - 100: filas.append([])
        filas[-1].append(j)
    off = 96 * (len(filas) - 1); ks = 1 - 0.07 * (len(filas) - 1)   # varias filas: todo sube (la última queda donde siempre) y la foto se achica un poco
    p = spring(u / 0.55) if u < 0.75 else 1.0; sc = (0.82 + 0.18 * p) * ks; rot = (1 - p) * -5   # al asentarse queda a escala 1:1 → nítida
    paste_scaled(base, cd, W / 2, 860 - 0.8 * off - (1 - p) * 140, sc, rot)
    lp = spring((u - 0.12) / 0.5); paste_scaled(base, pill(label, F_PILL), W / 2, 1530 - off, 0.7 + 0.3 * lp, (1 - lp) * 6, min(1, lp * 1.4))
    for r, fila in enumerate(filas):
        x = W / 2 - (sum(cps[j].width for j in fila) + gap * (len(fila) - 1)) / 2
        for j in fila:
            (txt, w), c = chips[j], cps[j]
            tj = word_t(L, w) - 0.05; cp = spring((t - tj) / 0.45)
            if t >= tj: paste_scaled(base, c, x + c.width / 2, 1660 - off + r * 96, 0.6 + 0.4 * cp, (1 - cp) * 8, min(1, cp * 1.5))
            x += c.width + gap
    return base

# ---------------- gradación, viñeta, grano ----------------
x = np.linspace(0, 1, 256)
curve = np.clip(x + 0.08 * np.sin(2 * np.pi * (x - 0.5)) * (x * (1 - x)) * 4, 0, 1)        # contraste suave en S
if GUION == 'dia': curve = np.clip(curve, 0, 1) ** 0.9                                      # de día: más luz (cielo nublado)
LUT = np.stack([np.clip(curve * 1.035 + 0.006, 0, 1), curve, np.clip(curve * 0.955 + 0.012, 0, 1)], 1) * 255
LUT = LUT.astype(np.uint8)
yy, xx = np.mgrid[0:H, 0:W]; vg = ((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2
VIG = (1 - (0.22 if GUION == 'dia' else 0.38) * np.clip(vg - 0.25, 0, 1) ** 1.3)[..., None].astype(np.float32)
rng = np.random.default_rng(7); GRAIN = [rng.normal(0, 5.0, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]
def grade(arr, i, card=False):
    if card:                                                  # tarjetas de comida: sin curva oscura, sin viñeta ni grano
        return arr
    a = LUT[arr, [0, 1, 2]].astype(np.float32)
    g = a.mean(2, keepdims=True); a = g + (a - g) * (1.15 if GUION == 'dia' else 1.08)      # saturación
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
    if s['claro']: im = Image.fromarray(lut_claro(idx)[np.asarray(im), [0, 1, 2]])          # comida: más luz, menos naranja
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
HOOK_Y, HOOK_T = G.get('hook_y', 1010), G.get('hook_t', 2.7)
def hook(im, t):
    if t > HOOK_T: return
    al = min(1, (HOOK_T - t) / 0.2)
    for k, hl in enumerate(HOOK_L):
        p = spring((t - 0.06 * k) / 0.35)
        paste_scaled(im, hl, W / 2, HOOK_Y + k * 100, 0.8 + 0.2 * p, (1 - p) * (4 if k else -4), al * min(1, p * 1.6))

STK = []
for i, L in enumerate(LINES):
    lst = ([L['sticker']] if L.get('sticker') else []) + L.get('stickers', [])   # stickers=[(emoji, palabra[, x, y])]: varios por línea
    lst = sorted(lst, key=lambda st: word_t(L, st[1]))
    for j, st in enumerate(lst):
        e, w = st[:2]; t0 = word_t(L, w); side = (1 if i % 2 == 0 else -1) * (1 if j % 2 == 0 else -1)
        t1 = min(L['t1'] + 0.35, LINES[i + 1]['t0'] - 0.12) if i + 1 < len(LINES) else L['t1'] + 0.35
        if j + 1 < len(lst): t1 = max(t0 + 0.5, word_t(L, lst[j + 1][1]) - 0.02) if len(lst[j + 1]) < 4 and len(st) < 4 else t1
        x, y = (st[2], st[3]) if len(st) > 3 else (W / 2 + side * 300, 1150 if L.get('caps', True) else 470)
        STK.append(dict(e=emoji3d.get(e, 230), t0=t0, t1=t1, x=x, y=y, rot=side * -9))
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
    k = next(k for k, s in enumerate(SHOTS) if s['a'] <= t < s['b'] or k == len(SHOTS) - 1)
    im = Image.fromarray(grade(base_frame(t), i, SHOTS[k]['sh'][0] == 'card' or SHOTS[k]['claro'])).convert('RGBA')
    hook(im, t); location(im, t); stickers(im, t)
    if SHOTS[k]['sh'][0] != 'card': captions(im, t)   # sobre la tarjeta del plato manda la etiqueta, no el subtítulo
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
    ins = ['-i', VOZ_MP3, '-stream_loop', '-1', '-i', f'{SFX}/' + G['amb']]; fl = []
    fl.append(f'[0:a]adelay={int(LEAD*1000)}|{int(LEAD*1000)},highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=90,volume=1.0[v]')
    fl.append(f'[1:a]atrim=0:{DUR:.2f},afade=t=in:d=0.4,afade=t=out:st={DUR-0.6:.2f}:d=0.6,volume=-24dB[amb]')
    labs = ['[v]', '[amb]']
    for j, (f, t0, db) in enumerate(ev):
        ins += ['-i', f'{SFX}/{f}']; n = j + 2
        fl.append(f'[{n}:a]adelay={max(0,int(t0*1000))}|{max(0,int(t0*1000))},volume={db}dB[e{j}]'); labs.append(f'[e{j}]')
    fl.append(f'{"".join(labs)}amix=inputs={len(labs)}:normalize=0:duration=first,apad,atrim=0:{DUR:.2f},loudnorm=I=-14:TP=-1.2:LRA=9[out]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '48000', path], check=True)

if __name__ == '__main__':
    print('guion', GUION, '· duración', round(DUR, 2), 's · tomas', len(SHOTS), '· voz ElevenLabs', VOZ)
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
