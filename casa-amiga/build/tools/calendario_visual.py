# hoja con los 18 videos en orden de publicación: miniatura, número, día, hora y título. Uso: python3 tools/calendario_visual.py <carpeta con programacion.json y videos> <salida.jpg>
import json, sys, subprocess as sp, io, datetime as dt
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, O = sys.argv[1:3]; P = json.load(open(D + '/programacion.json')); F = lambda n, t: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf', t)
T = {'01': 5.0, '02': 1.6, '03': 3.0, '04': 2.2, '05': 1.4, '06': 3.2, '07': 1.6, '08': 1.2, '09': 2.9, '10': 1.9, '11': 3.0, '12': 6.6, '13': 9.0, '14': .4, '15': 1.7, '16': 2.6, '17': 3.6, '18': 2.0}
S = ['LUN', 'MAR', 'MIÉ', 'JUE', 'VIE', 'SÁB', 'DOM']; M = {12: 'DIC', 1: 'ENE'}; w, h, g, mx, top = 300, 533, 26, 60, 190; ch = h + 128; C = 6
W, H = mx * 2 + C * w + (C - 1) * g, top + 3 * ch + 2 * g + 50; im = Image.new('RGB', (W, H), '#fff6e9'); d = ImageDraw.Draw(im)
d.text((mx, 52), 'Casa Amiga · plan de publicación', font=F('ExtraBold', 56), fill='#5a2a12'); d.text((mx, 124), '18 videos · 27 de diciembre a 15 de enero · hora de Colombia', font=F('Medium', 30), fill='#a0623a')
for i, p in enumerate(P):
    x, y = mx + (i % C) * (w + g), top + (i // C) * (ch + g); q = dt.datetime.fromisoformat(p['f']); a = sp.run(['ffmpeg', '-v', 'error', '-ss', str(T[p['v'][:2]]), '-i', f"{D}/{p['v']}.mp4", '-frames:v', '1', '-vf', f'scale={w}:{h}', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
    m = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 44, fill=255); im.paste(Image.open(io.BytesIO(a)).convert('RGB'), (x, y), m.resize((w, h), 1))
    d.ellipse((x + 12, y + h - 60, x + 60, y + h - 12), fill='#f29021'); d.text((x + 36, y + h - 36), str(i + 1), font=F('ExtraBold', 26), fill='white', anchor='mm')
    d.text((x, y + h + 12), f"{S[q.weekday()]} {q.day} {M[q.month]} · {q.strftime('%I:%M').lstrip('0')} {'a. m.' if q.hour < 12 else 'p. m.'}", font=F('ExtraBold', 25), fill='#d9640f')
    l = ['']; f = F('SemiBold', 23)
    for pal in p['t'].split(): l = l[:-1] + [(l[-1] + ' ' + pal).strip()] if d.textlength((l[-1] + ' ' + pal).strip(), f) <= w else l + [pal]
    for k, s in enumerate(l): d.text((x, y + h + 46 + k * 28), s, font=f, fill='#5a2a12')
im.save(O, quality=92); print(im.size)
