"""Emojis 3D (Microsoft Fluent Emoji, licencia MIT) como imágenes, para dibujarlos dentro del texto.
Se descargan una vez de github.com/microsoft/fluentui-emoji y quedan en assets/emoji/<codepoints>.png."""
import os, unicodedata, urllib.request, urllib.parse
from PIL import Image
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'emoji')
BASE = 'https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/'

# nombres CLDR que no coinciden con el nombre Unicode
ALIAS = {'👇': 'backhand index pointing down', '👆': 'backhand index pointing up', '👉': 'backhand index pointing right',
         '🏔': 'snow-capped mountain', '🙌': 'raising hands', '💨': 'dashing away', '👏': 'clapping hands',
         '🤩': 'star-struck', '😍': 'smiling face with heart-eyes', '❤': 'red heart', '✨': 'sparkles', '🛬': 'airplane arrival',
         '🛫': 'airplane departure', '🥵': 'hot face', '🥶': 'cold face', '🤫': 'shushing face', '🫶': 'heart hands'}

def is_emoji(ch):
    o = ord(ch)
    return o >= 0x1F000 or 0x2600 <= o <= 0x27BF or o in (0x2B50, 0x2B55, 0x203C, 0x2049)

def _get(url):
    with urllib.request.urlopen(url, timeout=30) as r: return r.read()

def emoji(glyph, size):
    base = glyph.replace('️', '')
    key = '-'.join(f'{ord(c):x}' for c in base); p = f'{D}/{key}.png'
    if not os.path.exists(p):
        os.makedirs(D, exist_ok=True)
        name = ALIAS.get(base[0]) or unicodedata.name(base[0]).lower(); folder = name[0].upper() + name[1:]; f = name.replace(' ', '_').replace('-', '_')
        f2 = name.replace(' ', '_')
        tries = [f'{folder}/3D/{f}_3d.png', f'{folder}/Default/3D/{f}_3d_default.png', f'{folder}/3D/{f2}_3d.png', f'{folder}/Default/3D/{f2}_3d_default.png']
        for t in tries:
            try: b = _get(BASE + urllib.parse.quote(t))
            except Exception: continue
            open(p, 'wb').write(b); break
        else: raise FileNotFoundError(f'emoji no encontrado: {glyph} ({name})')
    im = Image.open(p).convert('RGBA'); im.thumbnail((size, size), Image.LANCZOS); return im

def split(s):
    """Parte un texto en tramos [('t', texto) | ('e', emoji)]."""
    out, buf, i = [], '', 0
    while i < len(s):
        ch = s[i]
        if is_emoji(ch):
            if buf: out.append(('t', buf)); buf = ''
            g = ch; i += 1
            while i < len(s) and s[i] in '️‍': g += s[i]; i += 1
            out.append(('e', g))
        else: buf += ch; i += 1
    if buf: out.append(('t', buf))
    return out

# ---- Emojis de Apple (paquete npm emoji-datasource-apple, 64 px) ampliados x4 con IA → 256 px ----
APPLE_NPM = '/tmp/claude-0/-home-user-Sangrado-ruidso/0b5a8461-eb45-580e-9088-2514990f7124/scratchpad/apple_emoji/package/img/apple/64'
APPLE_D = os.path.join(os.path.dirname(D), 'emoji_apple')
SR_MODEL = '/tmp/claude-0/-home-user-Sangrado-ruidso/0b5a8461-eb45-580e-9088-2514990f7124/scratchpad/sr/srvgg_mix06.onnx'
_sr = None

def _upscale_rgba(im):
    import numpy as np, openvino as ov
    from PIL import ImageFilter
    global _sr
    if _sr is None:
        n = ov.Core().read_model(SR_MODEL); n.reshape([1, 3, 64, 64]); _sr = ov.Core().compile_model(n, 'CPU')
    a = im.getchannel('A')
    # rellena los píxeles transparentes con el color vecino para que no salgan halos al ampliar
    rgb = Image.new('RGB', im.size, (0, 0, 0)); rgb.paste(im.convert('RGB'), mask=a)
    for r in (2, 4, 8):
        bl = rgb.filter(ImageFilter.GaussianBlur(r)); m = a.filter(ImageFilter.GaussianBlur(r)).point(lambda v: 255 if v > 8 else 0)
        filled = Image.composite(rgb, bl, a.point(lambda v: 255 if v > 0 else 0)); rgb = Image.composite(filled, rgb, m)
    x = np.asarray(rgb, np.float32).transpose(2, 0, 1)[None] / 255
    out = _sr(x)[0][0].transpose(1, 2, 0)
    big = Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA')
    big.putalpha(a.resize(big.size, Image.LANCZOS)); return big

def apple(glyph, size):
    cps = [f'{ord(c):04x}' for c in glyph]
    cands = ['-'.join(cps), '-'.join(c for c in cps if c != 'fe0f'), '-'.join(cps + ['fe0f'])]
    os.makedirs(APPLE_D, exist_ok=True)
    for k in cands:
        p = f'{APPLE_D}/{k}.png'
        if not os.path.exists(p) and os.path.exists(f'{APPLE_NPM}/{k}.png'):
            _upscale_rgba(Image.open(f'{APPLE_NPM}/{k}.png').convert('RGBA')).save(p)
        if os.path.exists(p):
            im = Image.open(p).convert('RGBA'); im.thumbnail((size, size), Image.LANCZOS); return im
    # SIEMPRE emojis de Apple: si falta el paquete, se falla en vez de usar otro estilo
    raise FileNotFoundError(f'emoji de Apple no disponible: {glyph} — instala el paquete: cd {os.path.dirname(os.path.dirname(os.path.dirname(APPLE_NPM)))}/.. && npm pack emoji-datasource-apple && tar xzf emoji-datasource-apple-*.tgz')

ESTILO = 'apple'   # regla del cliente: SIEMPRE emojis de Apple
def get(glyph, size): return apple(glyph, size) if ESTILO == 'apple' else emoji(glyph, size)
