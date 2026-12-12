"""Reel de Navidad de Aero Burger (1080x1920, 17,5 s).

Cada toma es una foto real completa (sin recortes ni zoom). Las fotos que no son 9:16
van centradas sobre una versión desenfocada de sí mismas. El texto entra a los 0,3 s
de cada toma con un fundido; los cortes caen en el compás de la música (3 s a 80 BPM).

    cd aeroburger && python3 20-navidad/src/navidad.py
"""
import os, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, '20-navidad', 'out')
TMP = os.path.join(OUT, 'tmp'); os.makedirs(TMP, exist_ok=True)
W, H = 1080, 1920
BOLD = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
MED = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'

# (foto, título, línea pequeña, dónde va el texto, duración en s)
SHOTS = [
    ('18-regalo/assets/airbus_sr.png', 'El regalo que sí quieres\nesta Navidad', 'Una Airbus', 'top', 3.0),
    ('06-nuevo/assets/fire_sr.png', 'Noches frías,\nchimenea encendida', '', 'top', 3.0),
    ('06-nuevo/assets/n_intro_terraza.jpg', 'Terraza al aire libre\nen Santa Elena', '', 'top', 3.0),
    ('20-navidad/assets/dibujo_perro.jpg', 'Tu perro también\nestá invitado', 'Somos petfriendly', 'split', 3.0),
    ('19-nuevos/assets/letrero.jpg', 'Feliz Navidad', 'Aero Burger · Santa Elena\nDomicilios en Santa Elena', 'mid', 5.5),
]
XF = 0.4  # fundido entre tomas


def fit(path):
    im = Image.open(os.path.join(ROOT, path)).convert('RGB')
    if abs(im.width / im.height - W / H) < 0.01:
        return im.resize((W, H), Image.LANCZOS)
    # fondo: la misma foto cubriendo el cuadro, muy desenfocada y oscurecida
    s = max(W / im.width, H / im.height)
    bg = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg = bg.filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new('RGB', (W, H), (0, 0, 0)), 0.35)
    # foto completa, ajustada al ancho
    s = min(W / im.width, H / im.height)
    fg = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    return bg


def text_layer(title, sub, where):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    big = ImageFont.truetype(BOLD, 96 if where == 'mid' and '\n' not in title else (58 if where == 'split' else 76))
    small = ImageFont.truetype(MED, 44)
    d = ImageDraw.Draw(lay)
    tb = d.multiline_textbbox((0, 0), title, font=big, spacing=14, align='center')
    sb = d.multiline_textbbox((0, 0), sub, font=small, spacing=12, align='center') if sub else (0, 0, 0, 0)
    th, sh = tb[3] - tb[1], (sb[3] - sb[1]) if sub else 0
    block = th + (36 + sh if sub else 0)
    y0 = {'top': 150, 'split': 62}.get(where, (H - block) // 2)
    # split: título en la franja de arriba y la línea pequeña en la de abajo, sin tapar la foto
    ys = H - 190 if where == 'split' else y0 + th + 36
    # sombra suave para que se lea sobre cualquier foto
    sh_l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh_l)
    for dr, txt, f, y, sp in [(sd, title, big, y0, 14)] + ([(sd, sub, small, ys, 12)] if sub else []):
        dr.multiline_text((W // 2, y), txt, font=f, fill=(0, 0, 0, 200), anchor='ma', align='center', spacing=sp)
    sh_l = sh_l.filter(ImageFilter.GaussianBlur(10))
    lay = Image.alpha_composite(lay, sh_l); d = ImageDraw.Draw(lay)
    d.multiline_text((W // 2, y0), title, font=big, fill=(255, 255, 255, 255), anchor='ma', align='center', spacing=14)
    if sub:
        d.multiline_text((W // 2, ys), sub, font=small, fill=(244, 236, 220, 255), anchor='ma', align='center', spacing=12)
    return lay


def main():
    inputs, filt = [], []
    for i, (photo, title, sub, where, dur) in enumerate(SHOTS):
        bgp, txp = f'{TMP}/bg{i}.png', f'{TMP}/tx{i}.png'
        fit(photo).save(bgp); text_layer(title, sub, where).save(txp)
        inputs += ['-loop', '1', '-t', f'{dur + XF:.2f}', '-i', bgp, '-loop', '1', '-t', f'{dur + XF:.2f}', '-i', txp]
        filt.append(f'[{2*i+1}:v]format=rgba,fade=in:st=0.3:d=0.5:alpha=1[t{i}];'
                    f'[{2*i}:v][t{i}]overlay=0:0,format=yuv420p,setsar=1,fps=30[s{i}]')
    # cadena de fundidos: cada corte cae al final de su compás
    prev, t = 's0', 0.0
    for i in range(1, len(SHOTS)):
        t += SHOTS[i - 1][4]
        filt.append(f'[{prev}][s{i}]xfade=transition=fade:duration={XF}:offset={t - XF / 2:.2f}[x{i}]')
        prev = f'x{i}'
    total = sum(s[4] for s in SHOTS)
    music = os.path.join(OUT, 'navidad.wav')
    filt.append(f'[{len(SHOTS)*2}:a]atrim=0:{total},afade=t=out:st={total-1.4}:d=1.4[a]')
    out = os.path.join(OUT, 'Navidad_AeroBurger.mp4')
    cmd = ['ffmpeg', '-y', *inputs, '-i', music, '-filter_complex', ';'.join(filt),
           '-map', f'[{prev}]', '-map', '[a]', '-t', f'{total}', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(out)


if __name__ == '__main__':
    main()
