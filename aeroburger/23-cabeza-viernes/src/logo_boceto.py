"""Logo Aero Burger como boceto vectorial: trazo negro, fondo transparente (para mezclar con el crema).
Súper-resolución x4 del logo original (512 px) → umbral → potrace → assets/logo_boceto.svg"""
import sys, numpy as np, onnxruntime as ort, potrace
from PIL import Image, ImageDraw
SR, TH = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 130
s = ort.InferenceSession(SR, providers=['CPUExecutionProvider'])
x = np.asarray(Image.open('../06-nuevo/assets/logo_crop.png').convert('RGB'), np.float32) / 255
r = s.run(None, {'input': x.transpose(2, 0, 1)[None]})[0][0].transpose(1, 2, 0)
hi = Image.fromarray((np.clip(r, 0, 1) * 255 + .5).astype(np.uint8)).convert('L')
N = hi.size[0]; m = Image.new('L', hi.size, 0); ImageDraw.Draw(m).ellipse((N * .06, N * .06, N * .94, N * .94), fill=255)
bm = (np.asarray(hi, np.float32) * (np.asarray(m) / 255)) > TH          # líneas blancas del logo
ys, xs = np.nonzero(bm); x0, y0, x1, y1 = xs.min() - 10, ys.min() - 10, xs.max() + 10, ys.max() + 10
path = potrace.Bitmap(~bm[y0:y1, x0:x1]).trace(turdsize=4, alphamax=1.0, opticurve=True, opttolerance=0.2)
d = []
for c in path:
    p = c.start_point; d.append(f'M{p.x:.1f} {p.y:.1f}')
    for g in c.segments:
        if g.is_corner: d.append(f'L{g.c.x:.1f} {g.c.y:.1f}L{g.end_point.x:.1f} {g.end_point.y:.1f}')
        else: d.append(f'C{g.c1.x:.1f} {g.c1.y:.1f} {g.c2.x:.1f} {g.c2.y:.1f} {g.end_point.x:.1f} {g.end_point.y:.1f}')
    d.append('Z')
open('assets/logo_boceto.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x1-x0} {y1-y0}">'
                                           f'<path fill="#1E1813" fill-rule="evenodd" d="{"".join(d)}"/></svg>')
print('ok', x1 - x0, y1 - y0)
