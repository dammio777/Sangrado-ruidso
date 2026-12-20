# Prepara fotos y clips de la semana 21-27 dic (Drive de la dueña) a 1080x1920, cálidos y nítidos.
# Uso: python3 tools/prep_s5.py <carpeta_drive> <carpeta_motion_mp4>
import sys, os, subprocess
from PIL import Image, ImageOps, ImageFilter, ImageDraw, ImageEnhance
D, M = sys.argv[1], sys.argv[2]
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 's5')
os.makedirs(OUT + '/fotos', exist_ok=True); os.makedirs(OUT + '/clips', exist_ok=True)
W, H = 1080, 1920

def warm(im, k=1.0):
    im = ImageEnhance.Color(im).enhance(1 + .06 * k)
    r, g, b = im.split()
    r = r.point(lambda v: min(255, int(v * (1 + .03 * k) + 2 * k))); b = b.point(lambda v: int(v * (1 - .04 * k)))
    return Image.merge('RGB', (r, g, b))

def cover(im, cx=.5, cy=.5, w=W, h=H, z=1.0):
    s = max(w / im.width, h / im.height) * z; im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = min(max(0, round(cx * im.width - w / 2)), im.width - w); y = min(max(0, round(cy * im.height - h / 2)), im.height - h)
    return im.crop((x, y, x + w, y + h))

def save(im, name, **kw):
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2)); im.save(f'{OUT}/fotos/{name}.jpg', quality=92); print('foto', name, im.size)

def load(f): return ImageOps.exif_transpose(Image.open(os.path.join(D, f))).convert('RGB')

# --- fotos de piezas ---
FOTOS = {  # nombre: (archivo, cx, cy, modo)  modo cover = pantalla completa · card = tarjeta sobre la misma foto desenfocada
  'yoda': ('IMG-20261211-WA0063.jpg', .4, .58, 'cover', 1.3),
  'bulldog-blanco': ('IMG-20261211-WA0065.jpg', .66, .6, 'cover', 1.3),
  'buda': ('motion_photo_5956401900738510929.jpg', .5, .5, 'cover'),
  'cafe': ('motion_photo_889772541272721858.jpg', .5, .5, 'cover'),
  'retratos': ('IMG-20261206-WA0029.jpg', .5, .5, 'cover'),
  'retratos-2': ('IMG-20261206-WA0027.jpg', .5, .5, 'cover'),
  'gatos': ('motion_photo_1827755569794140944.jpg', .5, .5, 'card'),
  'alima': ('motion_photo_4152771902441832120.jpg', .5, .5, 'card'),
  'libro': ('motion_photo_4660109454906132874.jpg', .5, .5, 'card'),
  'calendario': ('IMG-20261211-WA0045.jpg', .5, .5, 'card'),
}
for name, (f, cx, cy, mode, *zz) in FOTOS.items():
    im = warm(load(f))
    if mode == 'cover': save(cover(im, cx, cy, z=zz[0] if zz else 1.0), name)
    else:
        im.thumbnail((1600, 1600), Image.LANCZOS); save(im, name)
# dragones 3D con suculentas (6 dic): recorte 4:3 de la mesa de madera, un poco más luminoso
im = warm(load('20261206_180347.jpg')).crop((120, 2050, 1960, 3430))
im = ImageEnhance.Brightness(im).enhance(1.12); im.thumbnail((1600, 1600), Image.LANCZOS); save(im, 'dragones')
# Yoda y bulldog blanco con el letrero de Casa Suculenta (tarjeta 4:3, sin la ropa colgada de abajo)
for name, f in {'yoda-letrero': 'IMG-20261211-WA0063.jpg', 'bulldog-letrero': 'IMG-20261211-WA0065.jpg'}.items():
    save(warm(load(f)).crop((0, 300, 1200, 1200)), name)
# matera perrito con el café: acercamiento
save(cover(warm(load('motion_photo_889772541272721858.jpg')), .86, .72, z=1.9), 'cafe-matera')

# --- clips (cuadros a 30 fps) ---
if os.environ.get('ONLY') == 'fotos': sys.exit()
ONLY_CLIP = os.environ.get('ONLY_CLIP')
G = "eq=saturation=1.08:contrast=1.03:brightness=0.015,colorbalance=rs=.03:bs=-.03:rm=.03:bm=-.04"
def clip(name, src, ss, t, vf, rate=30):
    if ONLY_CLIP and name != ONLY_CLIP: return
    o = f'{OUT}/clips/{name}'; os.makedirs(o, exist_ok=True)
    for x in os.listdir(o): os.remove(os.path.join(o, x))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', str(t), '-i', src, '-vf', f'{vf},fps={rate},{G},unsharp=5:5:0.5:3:3:0', '-q:v', '3', f'{o}/%04d.jpg'], check=True)
    print('clip', name, len(os.listdir(o)))
PORT = "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920"
for name, f in {'c-yoda': '7911831043874333280', 'c-buda': '5956401900738510929', 'c-cafe': '889772541272721858'}.items():
    clip(name, f'{M}/motion_photo_{f}.mp4', 0, 3, PORT)
# caminata hasta Casa Amiga (4K vertical), estabilizada
clip('c-gatos', f'{M}/motion_photo_1827755569794140944.mp4', 0, 3, "scale=1280:960:flags=lanczos")   # tarjeta 4:3 (cardclip tall)
R = f'{D}/20261206_160126.mp4'; RV = "deshake=rx=48:ry=48,scale=1080:1920:flags=lanczos"
clip('c-ruta-1', R, 1.5, 4, RV); clip('c-ruta-2', R, 13.5, 4, RV); clip('c-letrero', R, 33.0, 6.5, RV)
clip('c-camino', R, 43.0, 6.5, RV); clip('c-llegada', R, 51.5, 7.4, RV)
