# «Santa Elena de mañana a noche» para Casa Amiga: el mismo video de referencia, cambiando la casa, el letrero, el nombre y sumando a Gordo.
# Uso: python3 afiche.py <carpeta de trabajo> <salida.mp4> [cuadros de prueba separados por coma | desde:hasta para rehacer solo un tramo]
#   carpeta: f/ (cuadros originales 720x1280) · g/ (los mismos a 1080x1920, nítidos) · d/ (PNG de dibujo.py + pinta.js) · orig.mp4 (para el sonido)
import cv2, numpy as np, sys, os, subprocess, math
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
T, SAL = sys.argv[1], sys.argv[2]; TRA = [int(x) for x in sys.argv[3].split(':')] if len(sys.argv) > 3 and ':' in sys.argv[3] else [1, 451]; PRU = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 and ':' not in sys.argv[3] else None
W, H, E, NF = 1080, 1920, 1.5, 450; B = os.path.dirname(os.path.abspath(__file__)); AS = B + '/../../assets/'
F = lambda n: cv2.imread(f'{T}/f/{n:04d}.png').astype(np.float32); G = lambda n: cv2.imread(f'{T}/g/{n:04d}.png').astype(np.float32)
def lee(n, w=W, h=H):
    a = cv2.imread(f'{T}/d/{n}.png', -1).astype(np.float32) / 255; a[..., :3] *= a[..., 3:]; return cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
def noche():                                                                                 # cuánto de noche hay en cada cuadro, leído del techo rojo del original
    k = np.array([(178.5 - F(n)[920:950, 520:600, 2].mean()) for n in range(1, NF + 1)]); return np.clip(k / np.percentile(k, 97), 0, 1)
kf = f'{T}/noche.npy'; KN = np.load(kf) if os.path.exists(kf) else noche(); np.save(kf, KN)
def frente():                                                                                # pasto del frente: tapa el borde de abajo de la tarima
    a = np.mean([F(n) for n in (28, 30, 32, 34)], 0); m = np.zeros((1280, 720), np.float32); yb = []
    for x in range(296, 632): d = np.abs(a[1050:1110, x] - (43, 62, 76)).sum(1) < 34; yb.append(1050 + (np.where(d)[0].max() if d.any() else 40))
    xs = np.arange(296, 632); p = np.polyfit(xs, yb, 3); q = np.abs(np.polyval(p, xs) - yb) < 2.5; p = np.polyfit(xs[q], np.array(yb)[q], 3); return p
PF = frente(); xx = np.arange(W) / E; curva = np.polyval(PF, np.clip(xx, 286, 642)) * E + 3.4; yy = np.arange(H)[:, None]; PASTO = np.clip(yy - curva[None] + .5, 0, 1).astype(np.float32)[..., None]
MASK = np.zeros((H, W), np.uint8); cv2.fillPoly(MASK, [(np.array([(274, 962), (298, 934), (464, 934), (482, 906), (614, 906), (640, 964), (632, 985), (628, 1036), (639, 1036), (639, 1110), (287, 1110), (287, 1036), (284, 985)]) * E).astype(np.int32)], 255)
MASK = cv2.GaussianBlur(MASK, (0, 0), 1.6).astype(np.float32)[..., None] / 255 * (1 - PASTO)
ART = {m: lee('casa-' + m) for m in ('dia', 'noche')}; LUZ = lee('luces'); GE = .47; GW, GH = 720, 540
GO = {(k, m): lee(f'gordo-{k}-{m}', GW, GH) for k in ('cola', 'cuerpo', 'cabeza', 'dormido') for m in ('dia', 'noche')}
lo = cv2.imread(AS + 'logo-circulo.png', -1).astype(np.float32) / 255; R = 54.5; lo[..., :3] *= lo[..., 3:]; lo = cv2.resize(lo, (round(2 * R * E),) * 2, interpolation=cv2.INTER_AREA)
RX0, RX1, RY0, RY1 = 260, 652, 900, 1116                                                     # zona de la loma (en 720x1280) para rellenar detrás de la casa
_y, _x = np.mgrid[RY0:RY1, RX0:RX1]; VAL = ((_y > 940 - 40 * (_x > 630)) & (_y < np.polyval(PF, np.clip(_x, 286, 642)) - 6) & (np.hypot(_x - 242.2, _y - 913) > 60) & (cv2.resize(MASK[..., 0], (720, 1280), interpolation=cv2.INTER_AREA)[RY0:RY1, RX0:RX1] < .004)).astype(np.float32)
def relleno(im):                                                                             # membrana suave (pull-push) desde los bordes de la loma, también con el resplandor de la noche
    a = cv2.resize(im, (720, 1280), interpolation=cv2.INTER_AREA)[RY0:RY1, RX0:RX1]; q = np.zeros_like(a); w = np.zeros(VAL.shape, np.float32)
    for s in (4, 9, 20, 45, 90): v = cv2.GaussianBlur(VAL, (0, 0), s); c = cv2.GaussianBlur(a * VAL[..., None], (0, 0), s); f = np.clip(v * 8, 0, 1) if s < 90 else np.ones_like(v); f = f * (1 - w); q += c / np.maximum(v, 1e-6)[..., None] * f[..., None]; w += f
    q = cv2.GaussianBlur(q, (0, 0), 5); o = im.copy(); o[int(RY0 * E):int(RY1 * E), int(RX0 * E):int(RX1 * E)] = cv2.resize(q, (int(RX1 * E) - int(RX0 * E), int(RY1 * E) - int(RY0 * E)), interpolation=cv2.INTER_LINEAR); return o
def pega(im, a, k=1.0): return im * (1 - a[..., 3:] * k) + a[..., :3] * 255 * k
def gordo(im, t, k):
    e = E * GE / 3; ox, oy = 476 * E, (1043 - (150 + 15) * GE) * E; mz = lambda n: GO[(n, 'dia')] * (1 - k) + GO[(n, 'noche')] * k; res = 1 + .010 * math.sin(2 * math.pi * 6 * t / 15)
    parp = any(abs(t - q) < .075 for q in (1.6, 4.4, 4.75, 7.3, 9.6, 12.2, 12.5)); ang = 13 * math.sin(2 * math.pi * 27 * t / 15) * (.55 + .45 * math.sin(2 * math.pi * 2 * t / 15)); cab = 3.2 * math.sin(2 * math.pi * 2 * t / 15) + 1.2 * math.sin(2 * math.pi * 5 * t / 15)
    for n, a, piv in (('cola', ang, (50, 118)), ('cuerpo', 0, (0, 0)), ('dormido' if parp else 'cabeza', cab, (164, 104))):
        px, py = (piv[0] + 5) * 3, (piv[1] + 15) * 3; M = cv2.getRotationMatrix2D((px, py), a, 1.0); sube = 0 if n == 'cola' else (1 - res) * 60; S_ = np.array([[e, 0, ox], [0, e * (res if n == 'cuerpo' else 1), oy + ((1 - res) * 495 * e if n == 'cuerpo' else sube * e)], [0, 0, 1]]); M = (S_ @ np.vstack([M, [0, 0, 1]]))[:2]
        im = pega(im, cv2.warpAffine(mz(n), M, (W, H), flags=cv2.INTER_AREA if e < .5 else cv2.INTER_LINEAR))
    return im
# ------------- texto «De noche, Casa Amiga.» con la misma entrada palabra por palabra
FU = ImageFont.truetype(f'{T}/Inter-500.ttf', 200)
PX, TR, BASE = 54.0, -7.4, 274.7 * E                                                        # tamaño, espacio entre letras y altura medidos sobre el texto del original
def palabras(txt):
    o = []; x = 0
    for p in txt.split():
        im = Image.new('L', (int(FU.getlength(p)) + 80, 320)); d = ImageDraw.Draw(im); u = 0
        for c in p: d.text((40 + u, 30), c, font=FU, fill=255); u += FU.getlength(c) + TR
        o.append((np.asarray(im, np.float32) / 255, x)); x += u + FU.getlength(' ') + TR
    return o, (x - FU.getlength(' ') - TR) * PX / 200
PAL, ANCHO = palabras('De noche, Casa Amiga.'); ESC = PX / 200; asc = 30 + FU.getmetrics()[0]
sm = lambda x: (lambda q: 1 - (1 - q) ** 3)(min(1, max(0, x)))
def texto(im, n):
    if not 253 <= n <= 331: return im
    x0, x1, y0, y1 = [int(v * E) for v in (160, 562, 233, 306 if n < 284 else 291)]; u = np.linspace(0, 1, x1 - x0)[None, :, None]; v = np.linspace(0, 1, y1 - y0)[:, None, None]; bl = cv2.GaussianBlur(im[y0 - 30:y1 + 30, x0 - 30:x1 + 30], (0, 0), 3)[24:-24, 24:-24]
    iz, de, ar, ab = bl[6:-6, :1], bl[6:-6, -1:], bl[:1, 6:-6], bl[-1:, 6:-6]; fill = iz * (1 - u) + de * u if n < 290 else (iz * (1 - u) + de * u) * .5 + (ar * (1 - v) + ab * v) * .5; m = np.zeros((y1 - y0, x1 - x0), np.float32); m[6:-6, 6:-6] = 1; m = cv2.GaussianBlur(m, (0, 0), 3)[..., None]; im = im.copy(); im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - m) + fill * m
    out = min(1, max(0, (n - 325) / 6.5)); capa = np.zeros((H, W), np.float32)
    for i, (a, x) in enumerate(PAL):
        e = sm((n - (258 + 4.2 * i)) / 10); al = e * (1 - out)
        if al < .01: continue
        M = np.float32([[ESC, 0, (W - ANCHO) / 2 + (x - 40) * ESC], [0, ESC, BASE - asc * ESC + 11 * (1 - e) - 7 * out]]); q = cv2.warpAffine(cv2.GaussianBlur(a, (0, 0), .5 / ESC), M, (W, H), flags=cv2.INTER_LINEAR); s = 9 * (1 - e) ** 1.2 + 7 * out; q = cv2.GaussianBlur(q, (0, 0), s) if s > .3 else q; capa = np.maximum(capa, q * al)
    so = cv2.GaussianBlur(capa, (0, 0), 7)[..., None] * .22; return im * (1 - so) * (1 - capa[..., None]) + capa[..., None] * 252
_hy, _hx = np.mgrid[0:H, 0:W].astype(np.float32) / E; BRUMA = (np.exp(-((_hx - 458) / 175) ** 2 - ((_hy - 985) / 80) ** 2)[..., None] * np.float32([.13, .24, .42]) * (1 - PASTO)).astype(np.float32); del _hy, _hx
def cuadro(n):
    im = G(n); k = float(KN[n - 1]); t = (n - 1) / 30
    # placa limpia: el color de la loma a los lados, interpolado
    im = im * (1 - MASK) + relleno(im) * MASK
    # letrero redondo con el logo original
    c = np.zeros((H, W, 4), np.float32); x, y = round((242.2 - R) * E), round((913.0 - R) * E); c[y:y + lo.shape[0], x:x + lo.shape[1]] = lo * [1 - .16 * k, 1 - .12 * k, 1 - .05 * k, 1]; im = pega(im, c)
    im = 255 - (255 - im) * (1 - BRUMA * k)
    a = ART['dia'] * (1 - k) + ART['noche'] * k; pasto = im.copy(); im = pega(im, a); im = im * (1 - PASTO) + pasto * PASTO
    im = gordo(im, t, k); lz = LUZ[..., :3] * 255 * k * (.80 + .03 * math.sin(2 * math.pi * 9 * t / 15)); im = 255 - (255 - np.clip(im, 0, 255)) * (1 - lz / 255)
    im = texto(im, n); r = np.random.default_rng(n); g = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .7) * 3.0; return np.clip(im + g[..., None], 0, 255).astype(np.uint8)
def corre(n): cv2.imwrite(f'{T}/o/{n:04d}.png', cuadro(n), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return n
if __name__ == '__main__':
    cv2.setNumThreads(1); os.makedirs(f'{T}/o', exist_ok=True); print('PX', PX, 'ANCHO', ANCHO / E)
    if PRU: cv2.imwrite(SAL, np.hstack([cuadro(n) for n in PRU])); sys.exit()
    with Pool(3) as p: [None for _ in p.imap_unordered(corre, range(*TRA), 4)]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', f'{T}/o/%04d.png', '-i', f'{T}/orig.mp4', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-t', '15', '-movflags', '+faststart', SAL], check=True)
