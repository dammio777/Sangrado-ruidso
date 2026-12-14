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
