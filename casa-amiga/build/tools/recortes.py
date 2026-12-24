# Recorta los dibujos reales del Calendario 2027 (para levantarlos como pop-up) y endereza las páginas del libro en acordeón. Uso: python3 tools/recortes.py
import cv2, numpy as np, os, json
B = os.path.dirname(os.path.abspath(__file__)); I = B + '/../../web/exposiciones/img/'; T = B + '/../blender/tex/'; os.makedirs(T, exist_ok=True)
a = cv2.imread(I + 'calendario.webp'); H, W = a.shape[:2]; info = {}
P = dict(porton=(18, 122, 176, 470), pino=(163, 172, 300, 462), arboles=(332, 96, 656, 292), iglesia=(692, 116, 960, 346), casa=(944, 58, 1170, 252), toldo=(482, 286, 660, 440), mata=(96, 390, 222, 608), vaca=(1066, 278, 1200, 404))
POL = dict(iglesia=[(701, 312), (745, 281), (783, 300), (783, 236), (829, 184), (828, 150), (839, 149), (839, 126), (847, 126), (848, 150), (865, 150), (869, 183), (937, 234), (940, 262), (947, 300), (951, 338), (716, 338), (716, 314)], casa=[(954, 79), (954, 69), (1112, 69), (1116, 79), (1109, 80), (1112, 121), (1130, 122), (1156, 162), (1150, 165), (1160, 242), (1006, 244), (980, 243), (976, 205), (970, 162), (964, 122), (974, 120), (970, 80)],
    mata=[(160, 400), (200, 455), (214, 500), (205, 540), (170, 568), (166, 602), (154, 602), (153, 573), (120, 550), (106, 500), (125, 450)], vaca=[(1086, 322), (1092, 310), (1112, 306), (1125, 288), (1160, 286), (1188, 312), (1194, 340), (1178, 380), (1170, 378), (1168, 396), (1115, 398), (1105, 374), (1082, 366), (1074, 354), (1100, 348), (1086, 335)])   # los de fondo blanco van marcados a mano
for n, (x0, y0, x1, y1) in P.items():
    c = a[y0:y1, x0:x1]; h = cv2.cvtColor(c, cv2.COLOR_BGR2HSV); m = ((h[..., 1] > 55) | (h[..., 2] < 165)).astype(np.uint8); c = cv2.resize(c, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC); m = cv2.resize(m, (c.shape[1], c.shape[0]), interpolation=cv2.INTER_LINEAR)
    k = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k(1)); g = cv2.copyMakeBorder(m, 60, 60, 60, 60, cv2.BORDER_CONSTANT); g = cv2.morphologyEx(g, cv2.MORPH_CLOSE, k(26))[60:-60, 60:-60]; cn, _ = cv2.findContours(g, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); q = max(cn, key=cv2.contourArea); g = np.zeros_like(g); cv2.drawContours(g, [q], -1, 255, -1) if n not in POL else cv2.fillPoly(g, [np.int32([((x - x0) * 3, (y - y0) * 3) for x, y in POL[n]])], 255); g = cv2.dilate(g, k(7)); g = cv2.GaussianBlur(g, (0, 0), 2)
    c = np.clip(c.astype(float) * 1.10, 0, 255).astype(np.uint8); cv2.imwrite(T + f'cal_{n}.png', np.dstack([c, g])); ys = np.where(g.max(1) > 128)[0]; info[n] = [x0 / W, y0 / H, x1 / W, y1 / H, (y0 + ys.max() / 3) / H]
b = cv2.imread(I + 'libro.webp', -1); X = [2, 122, 298, 560, 829, 1026, 1212]; al = b[..., 3] > 128; L = []
for x in X: y = np.where(al[:, x])[0]; L.append((x, y.min() + 5, y.max() - 5))
print(L)
for i in range(6):
    (xa, ta, ba), (xb, tb, bb) = L[i], L[i + 1]; w = int((xb - xa) * 1.7); h = 1024; M = cv2.getPerspectiveTransform(np.float32([(xa, ta), (xb, tb), (xb, bb), (xa, ba)]), np.float32([(0, 0), (w, 0), (w, h), (0, h)])); p = cv2.warpPerspective(b[..., :3], M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(float); v = np.percentile(p.max(2), 88); p = np.clip(p * min(1.25, 246 / v), 0, 255).astype(np.uint8); cv2.imwrite(T + f'libro_{i}.png', p); info[f'p{i}'] = [w / h]
json.dump(info, open(T + 'info.json', 'w'))
