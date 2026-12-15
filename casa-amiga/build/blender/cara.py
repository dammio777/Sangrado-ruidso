# Primeros planos de la cara:  python3 cara.py salida.jpg pose[:yaw] ...
import sys, math
sys.path.insert(0, '.')
import gordo3d as G
from PIL import Image
out = sys.argv[1]; names = sys.argv[2:]
R = G.build(); W, H = 640, 600
G.setup_render(R, W, H, 16)
G.look_at(R, (0, -4.6, 1.62), (0, 0, 1.56))
tmp = '/tmp/claude-0/-home-user-Sangrado-ruidso/c4d6db94-62aa-5d66-9d73-7b0e5bcaca98/scratchpad/g3d/_c.png'
ims = []
for n in names:
    nm, _, yaw = n.partition(':')
    p = G.pose(nm)
    if yaw: p['yaw'] = float(yaw)
    G.apply(R, p); G.render(R, tmp)
    im = Image.open(tmp).convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); ims.append(bg.convert('RGB'))
cols = min(3, len(ims)); rows = math.ceil(len(ims) / cols)
s = Image.new('RGB', (cols * W, rows * H), 'white')
for i, im in enumerate(ims): s.paste(im, ((i % cols) * W, (i // cols) * H))
s.save(out, quality=90)
