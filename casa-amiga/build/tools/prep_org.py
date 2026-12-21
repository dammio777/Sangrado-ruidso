# Fotos y clips para los videos de estilo orgánico (café, cosmética, retratos), desde el Drive de la dueña.
# Recortes 9:16 a 1080x1920, cálidos y nítidos. Uso: python3 tools/prep_org.py <carpeta_drive> <carpeta_motion_mp4>
import sys, os, subprocess
from PIL import Image, ImageOps, ImageFilter, ImageEnhance
D, M = sys.argv[1], sys.argv[2]
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 's5')
W, H = 1080, 1920

def load(f): return ImageOps.exif_transpose(Image.open(os.path.join(D, f))).convert('RGB')
def warm(im):
    im = ImageEnhance.Color(im).enhance(1.06)
    r, g, b = im.split(); r = r.point(lambda v: min(255, v * 1.025)); b = b.point(lambda v: v * .975)
    return Image.merge('RGB', (r, g, b))
def crop916(im, cx, cy, hf):
    h = im.height * hf; w = h * 9 / 16
    if w > im.width: w = im.width; h = w * 16 / 9
    x0 = min(max(0, cx * im.width - w / 2), im.width - w); y0 = min(max(0, cy * im.height - h / 2), im.height - h)
    return im.crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize((W, H), Image.LANCZOS)
def save(im, name, bright=1.0):
    if bright != 1.0: im = ImageEnhance.Brightness(im).enhance(bright)
    im = im.filter(ImageFilter.UnsharpMask(2, 60, 2)); im.save(f'{OUT}/fotos/{name}.jpg', quality=92); print('foto', name)

FOTOS = {  # nombre: (archivo, cx, cy, alto relativo del recorte, brillo)
  # café
  'cafe-cabana':        ('20261206_174947.jpg', .56, .5, 1.0, 1.05),
  'cafe-moka':          ('20261206_174903.jpg', .42, .55, .82, 1.05),
  'cafe-montana-moka':  ('20261206_174945.jpg', .45, .5, 1.0, 1.05),
  'cafe-montana-1':     ('IMG-20261119-WA0058.jpg', .5, .5, 1.0, 1.06),
  'cafe-montana-2':     ('IMG-20261119-WA0064.jpg', .56, .55, .9, 1.06),
  # cosmética natural
  'alima-set':          ('20261206_180248.jpg', .3, .5, 1.0, 1.04),
  'alima-frascos':      ('20261206_180248.jpg', .6, .55, .72, 1.04),
  'alima-11':           ('motion_photo_4152771902441832120.jpg', .5, .5, 1.0, 1.0),
  'hizca':              ('motion_photo_699698010286195029.jpg', .5, .5, 1.0, 1.0),
  'hizca-frascos':      ('motion_photo_699698010286195029.jpg', .42, .66, .62, 1.0),
  # retratos a lápiz
  'retratos-pared':     ('20261206_184220.jpg', .5, .5, 1.0, 1.25),
  'retrato-bulldog':    ('20261206_184220.jpg', .45, .64, .36, 1.25),
  'retrato-husky':      ('20261206_184149.jpg', .29, .26, .3, 1.25),
  'retrato-pastor':     ('IMG-20261206-WA0028.jpg', .625, .5, 1.0, 1.0),   # recorte sin la mano de la izquierda
}
for name, (f, cx, cy, hf, br) in FOTOS.items():
    save(crop916(warm(load(f)), cx, cy, hf), name, br)

if os.environ.get('ONLY') == 'fotos': sys.exit()
G = "eq=saturation=1.08:contrast=1.03:brightness=0.015,colorbalance=rs=.03:bs=-.03:rm=.03:bm=-.04"
PORT = "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920"
for name, f in {'c-hizca': '699698010286195029'}.items():
    o = f'{OUT}/clips/{name}'; os.makedirs(o, exist_ok=True)
    for x in os.listdir(o): os.remove(os.path.join(o, x))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{M}/motion_photo_{f}.mp4', '-t', '2.8', '-vf', f'{PORT},fps=30,{G},unsharp=5:5:0.5:3:3:0', '-q:v', '3', f'{o}/%04d.jpg'], check=True)
    print('clip', name, len(os.listdir(o)))
