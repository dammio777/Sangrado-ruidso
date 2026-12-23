# Endereza las obras fotografiadas en la casa y las deja listas para la pared de «Exposiciones»
import cv2, numpy as np, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(AQUI, '..', '..', 'material') + '/'; O = os.path.join(AQUI, 'img') + '/'
def recta(f, q, w, h, borde=0):
    im = cv2.copyMakeBorder(cv2.imread(M + f), 0, 60, 0, 60, cv2.BORDER_REPLICATE); b = borde
    return cv2.warpPerspective(im, cv2.getPerspectiveTransform(np.float32(q), np.float32([[-b, -b], [w + b, -b], [w + b, h + b], [-b, h + b]])), (w, h), flags=cv2.INTER_CUBIC)
def papel(im, blanco=.93, neg=.05, calido=(.93, .975, 1.0), gam=1.0):          # iguala la luz del papel y lo deja claro
    x = im.astype(np.float32) / 255; g = x.mean(2); fon = cv2.GaussianBlur(cv2.dilate(cv2.GaussianBlur(g, (0, 0), 3), np.ones((41, 41))), (0, 0), 45); y = np.clip(g / np.maximum(fon, .05), 0, 1.03); y = np.clip((y - neg) / (blanco - neg), 0, 1) ** gam
    c = np.array([36, 40, 48], np.float32) / 255; p = np.array(calido) * .985; return ((y[..., None] * p + (1 - y[..., None]) * c).clip(0, 1) * 255).astype(np.uint8)
def guarda(n, im, q=84): cv2.imwrite(O + n + '.webp', im, [cv2.IMWRITE_WEBP_QUALITY, q]); print(n, im.shape, os.path.getsize(O + n + '.webp') // 1024, 'KB')
R = [('bulldog', 'fotos-1/04-retratos-perros-adoptame.webp', [(893, 1815), (1293, 1873), (1251, 2598), (834, 2613)]), ('lobita', 'fotos-7-drive-dic/20261206_184220.jpg', [(603, 922), (1010, 1047), (988, 1625), (577, 1562)]),
     ('pastor', 'fotos-7-drive-dic/IMG-20261206-WA0028.jpg', [(480, 270), (985, 561), (512, 1305), (75, 955)]), ('orejon', 'fotos-1/04-retratos-perros-adoptame.webp', [(1601, 2278), (1842, 2292), (1832, 2845), (1585, 2900)])]
for n, f, q in R: guarda(n, papel(recta(f, q, 640, 900, 14), .90 if n != 'pastor' else .86, .12, gam=1.15))
# tríptico blanco sobre negro: tres placas recortadas
f = 'fotos-1/06-ilustraciones-abeja-orquidea-dientedeleon.jpg'
def placa(n, pol, w, h, q=None):
    pol = np.float32(pol); q = np.float32(q if q is not None else pol); T = cv2.getPerspectiveTransform(q, np.float32([[0, 0], [w, 0], [w, h], [0, h]])); im = cv2.warpPerspective(cv2.imread(M + f), T, (w, h), flags=cv2.INTER_CUBIC).astype(np.float32) / 255; g = im.mean(2)
    neg = cv2.GaussianBlur(cv2.erode(cv2.GaussianBlur(g, (0, 0), 1.2), np.ones((75, 75))), (0, 0), 30); neg = np.maximum(neg, cv2.GaussianBlur(cv2.medianBlur((g * 255).astype(np.uint8), 5).astype(np.float32) / 255, (0, 0), 60) * .16)
    bl = cv2.GaussianBlur(cv2.dilate(g, np.ones((61, 61))), (0, 0), 50); y = np.clip((g - neg * 1.45 - .03) / np.maximum((bl - neg) * .62, .10), 0, 1) ** .9
    c = np.array([26, 22, 24], np.float32) / 255; p = np.array([.92, .97, 1.0]); o = c * (1 - y[..., None]) + p * y[..., None]; a = np.zeros((h, w), np.float32); P = cv2.perspectiveTransform(pol[None], T)[0]; cv2.fillPoly(a, [np.round(P * 16).astype(int)], 1, cv2.LINE_AA, 4); return np.dstack([o, a]) * 255
guarda('abeja', placa('abeja', [(279, 304), (661, 315), (662, 642), (280, 638)], 760, 660).clip(0, 255).astype(np.uint8))
guarda('orquidea', placa('orquidea', [(279, 673), (692, 667), (298, 1066)], 800, 780, [(279, 673), (692, 667), (697, 1066), (290, 1072)]).clip(0, 255).astype(np.uint8))
guarda('diente', placa('diente', [(630, 816), (697, 822), (694, 1414), (314, 1443), (315, 1086)], 760, 1240, [(315, 812), (698, 822), (694, 1414), (314, 1443)]).clip(0, 255).astype(np.uint8))
def foto(f, q, w, h, g=.8, s=1.12):
    x = (recta(f, q, w, h).astype(np.float32) / 255); x = x / np.percentile(x, 97, axis=(0, 1)) ; x = x.clip(0, 1) ** g; m = x.mean(2, keepdims=True); return ((m + (x - m) * s).clip(0, 1) * np.array([.96, .985, 1.0]) * 255).astype(np.uint8)
guarda('calendario', foto('fotos-8-duena-navidad/calendario-2027.jpg', [(556, 224), (1600, 132), (1600, 928), (539, 950)], 1200, 860, 1.0))
# el libro se recorta por sus propios dobleces (sin la mesa ni la maceta que lo tapa a la izquierda)
P = np.float32([(385, 198), (512, 236), (698, 181), (945, 231), (1216, 174), (1412, 229), (1599, 183), (1599, 850), (1395, 813), (1216, 840), (936, 795), (681, 815), (502, 778), (385, 795)]) - np.float32([385, 173]); k = 1.0
x = foto('fotos-8-duena-navidad/libro-ilustrado.jpg', [(385, 173), (1599, 173), (1599, 842), (385, 842)], 1214, 669, 1.0); al = np.zeros((669 * 4, 1214 * 4), np.uint8); cv2.fillPoly(al, [np.round(P * 4).astype(int)], 255); al = cv2.resize(al, (1214, 669), interpolation=cv2.INTER_AREA)
guarda('libro', np.dstack([x, al]), 84)
