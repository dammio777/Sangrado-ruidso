"""Casting de voces ElevenLabs para Aero Burger: fondo negro, cada voz dice el mismo texto."""
import json, os, subprocess, urllib.request
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(ROOT, 'tmp'); os.makedirs(TMP, exist_ok=True)
OUT = os.path.join(ROOT, 'out'); os.makedirs(OUT, exist_ok=True)
FD = '/usr/share/fonts/opentype/inter/'
TEXTO = ('Qué más pues. Si estás en Medellín y no sabes qué hacer esta noche, subí a Santa Elena: '
         'terraza al aire libre, lucecitas, y la Airbus: doble carne, doble cheddar y tocineta. '
         'Te esperamos en Aero Burger.')
VOCES = [('3Fx71T889APcHRu4VtQf', 'Medellín', 'mujer'),
         ('o2vbTbO3g4GrKUg7rehy', 'Cristian Sánchez', 'hombre'),
         ('aLA88pewYI8sJzecjzX0', 'Andrés Jaramillo', 'hombre'),
         ('CUpuXTxjB4hhpAJNei6V', 'Valentina', 'mujer'),
         ('SmgKjOvC1aIujLWcMzqq', 'Alisson', 'mujer')]

def tts(vid, path):
    if os.path.exists(path) and os.path.getsize(path) > 1000: return
    body = dict(text=TEXTO, model_id='eleven_multilingual_v2', language_code='es',
                voice_settings=dict(stability=0.4, similarity_boost=0.8, style=0.35, use_speaker_boost=True))
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128',
                                 data=json.dumps(body).encode(), headers={'xi-api-key': 'proxy', 'Content-Type': 'application/json'})
    open(path, 'wb').write(urllib.request.urlopen(req, timeout=120).read())

def card(n, nombre, genero, path):
    im = Image.new('RGB', (1080, 1920), 'black'); d = ImageDraw.Draw(im)
    for txt, f, y, c in [(f'VOZ {n}', ImageFont.truetype(FD + 'InterDisplay-Black.otf', 200), 760, (255, 196, 60)),
                         (nombre, ImageFont.truetype(FD + 'InterDisplay-Bold.otf', 84), 1010, 'white'),
                         (genero, ImageFont.truetype(FD + 'InterDisplay-Medium.otf', 54), 1120, (170, 170, 170))]:
        w = d.textlength(txt, font=f); d.text(((1080 - w) / 2, y), txt, font=f, fill=c)
    im.save(path)

parts = []
for i, (vid, nombre, genero) in enumerate(VOCES, 1):
    mp3, png, mp4 = f'{TMP}/voz{i}.mp3', f'{TMP}/voz{i}.png', f'{TMP}/voz{i}.mp4'
    tts(vid, mp3); card(i, nombre, genero, png)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-framerate', '30', '-i', png, '-i', mp3,
                    '-af', 'adelay=500|500,apad=pad_dur=0.8,loudnorm=I=-14:TP=-1.5', '-shortest',
                    '-c:v', 'libx264', '-tune', 'stillimage', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', mp4], check=True)
    parts.append(mp4); print('ok', i, nombre)
lst = f'{TMP}/lista.txt'; open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart',
                f'{OUT}/CastingVoces.mp4'], check=True)
print('listo', f'{OUT}/CastingVoces.mp4')
