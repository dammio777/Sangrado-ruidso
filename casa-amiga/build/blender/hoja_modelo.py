# Hoja de modelo de Gordo 3D (vistas, poses y expresiones).  python3 hoja_modelo.py salida.png
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gordo3d as G
from PIL import Image, ImageDraw, ImageFont
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
out = sys.argv[1]
tmp = out + '.tmp.png'
R = G.build()


def shot(p, w, h, cam, tgt):
    G.setup_render(R, w, h, 32)
    G.look_at(R, cam, tgt)
    G.apply(R, p); G.render(R, tmp)
    return Image.open(tmp).convert('RGBA')


W = 2400
vistas = [('De frente', dict(yaw=0)), ('Tres cuartos', dict(yaw=-38)), ('De perfil', dict(yaw=-90)), ('De espalda', dict(yaw=180))]
poses = [('Saluda', G.pose('saluda')), ('Feliz', G.pose('feliz')), ('Sentado', G.pose('sentado', yaw=-22)), ('Camina', dict(G.walk(0.18), yaw=52)),
         ('Aúlla', G.pose('aullido', yaw=34)), ('Piensa', G.pose('piensa')), ('Brinca', G.pose('brinca', z=0.42)), ('Dormido', G.pose('dormido', yaw=18))]
caras = [('Contento', G.pose('feliz')), ('Sorpresa', G.pose('sorpresa')), ('Guiño', G.pose('guino')), ('Lengua afuera', G.pose('lengua')),
         ('Tímido', G.pose('timido')), ('Triste', G.pose('triste'))]
CW, CH = 600, 720
FW, FH = 400, 400
HD = 250; LB = 64; GAP = 26
H = HD + (CH + LB) * 3 + (FH + LB) + GAP * 5 + 150
S = Image.new('RGBA', (W, H), (255, 255, 255, 255))
d = ImageDraw.Draw(S)
f_t = ImageFont.truetype(os.path.join(A, 'Anton-400.woff2'), 118)
f_s = ImageFont.truetype(os.path.join(A, 'Caveat-700.woff2'), 58)
f_l = ImageFont.truetype(os.path.join(A, 'Caveat-700.woff2'), 50)
f_h = ImageFont.truetype(os.path.join(A, 'Anton-400.woff2'), 44)
INK = (22, 22, 22, 255)
d.text((70, 44), 'GORDO 3D', font=f_t, fill=INK)
d.text((560, 100), 'hoja de modelo  ·  el anfitrión de Casa Amiga', font=f_s, fill=(90, 90, 90, 255))
d.line((70, 205, W - 70, 205), fill=INK, width=5)


def fila(y, titulo, items, w, h, cam, tgt):
    d.text((70, y), titulo, font=f_h, fill=INK)
    y += 58
    n = len(items)
    for i, (lab, p) in enumerate(items):
        im = shot(p, w, h, cam, tgt)
        x = int((W - n * w) / 2 + i * w)
        S.alpha_composite(im, (x, y))
        tw = d.textlength(lab, font=f_l)
        d.text((x + w / 2 - tw / 2, y + h - 8), lab, font=f_l, fill=(70, 70, 70, 255))
    return y + h + LB


y = 222
y = fila(y, 'VISTAS', vistas, CW, CH, (0, -7.4, 1.45), (0, 0, 1.22))
y = fila(y, 'POSES', poses[:4], CW, CH, (0, -7.4, 1.45), (0, 0, 1.22))
y = fila(y - 58, '', poses[4:], CW, CH, (0, -7.4, 1.45), (0, 0, 1.30))
y = fila(y, 'EXPRESIONES', caras, FW, FH, (0, -5.2, 1.60), (0, 0, 1.55))
S = S.crop((0, 0, W, y + 30))
S.convert('RGB').save(out)
os.remove(tmp)
print(S.size)
