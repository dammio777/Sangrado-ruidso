# Efecto «modo retrato» para las tomas de Gordo en la puerta: Gordo, la puerta y el tapete quedan nítidos y el interior de la galería sale desenfocado.
# Uso: python3 fondo.py <toma> <carpeta de clips> <carpeta de modelos> [cuadro de prueba]
import sys, os, subprocess as sp, numpy as np, cv2, openvino as ov
toma, N, MOD = sys.argv[1:4]; UNO = int(sys.argv[4]) if len(sys.argv) > 4 else None; cv2.setNumThreads(2)
# contorno del hueco de la puerta en el primer cuadro (fracción del ancho y del alto), alturas entre las que el piso pasa de borroso a nítido y recuadro donde está Gordo
PUERTA = {'gordo-puerta-sonrie': ([(.157, -.05), (.862, -.05), (.768, .665), (.05, .665), (.138, .56)], .47, .63, (.25, .80, .33, .80)),
          'gordo-puerta-2':      ([(.205, -.05), (.838, -.05), (.815, .715), (.09, .715), (.195, .56)], .52, .68, (.30, .90, .36, .80)),
          'gordo-puerta-1':      ([(.208, -.05), (.830, -.05), (.822, .75), (.14, .75), (.21, .62)], .55, .71, (.15, .70, .40, .82))}[toma]
W, H = 1584, 2112; w, h = 792, 1056
raw = sp.Popen(['ffmpeg', '-v', 'error', '-i', f'{N}/{toma}.mp4', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE, bufsize=W * H * 3); F = []
while True:
    b = raw.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    F.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
c = ov.Core(); IS = c.compile_model(os.path.join(MOD, 'isnet.onnx'), 'CPU', {'INFERENCE_NUM_THREADS': 2})
def sujeto(im):                                         # se busca a Gordo solo dentro de su recuadro: así salen completas las orejas y no se cuelan las materas de atrás
    x0, x1, y0, y1 = [int(v * d) for v, d in zip(PUERTA[3], (W, W, H, H))]; q = im[y0:y1, x0:x1]; x = cv2.resize(q[..., ::-1].astype(np.float32) / 255, (1024, 1024), interpolation=cv2.INTER_AREA) - .5
    m = IS(x.transpose(2, 0, 1)[None].copy())[0].squeeze(); r = np.zeros((H, W), np.float32); r[y0:y1, x0:x1] = cv2.resize(np.clip(m, 0, 1), (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR); return cv2.resize(r, (w, h), interpolation=cv2.INTER_AREA)
def lente(im, m, r):                                    # desenfoque tipo lente: ni Gordo ni la madera manchan el fondo
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)).astype(np.float32); k /= k.sum()
    lin = (im.astype(np.float32) / 255) ** 2.2; p = (1 - m)[..., None] + 1e-3; q = cv2.filter2D(lin * p, -1, k); n = cv2.filter2D(np.repeat(p, 3, 2).astype(np.float32), -1, k)
    return np.clip(q / n, 0, 1) ** (1 / 2.2) * 255
g0 = cv2.cvtColor(cv2.resize(F[0], (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); hueco = np.zeros((h, w), np.uint8); P0 = np.float32([(x * w, y * h) for x, y in PUERTA[0]])
cv2.fillPoly(hueco, [P0.astype(np.int32)], 255); quieto = cv2.erode(255 - hueco, np.ones((9, 9))); pts = cv2.goodFeaturesToTrack(g0, 500, .01, 8, mask=quieto)    # puntos de la madera y el tapete: siguen el pulso de la mano
yy = np.mgrid[0:h, 0:w][0].astype(np.float32) / h; sal = f'{N}/{toma}-fondo'
o = None if UNO is not None else sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '8', '-preset', 'veryfast', '-threads', '2', '-pix_fmt', 'yuv420p', sal + '.mp4'], stdin=sp.PIPE)
ant = None
for i, f in enumerate(F):
    if UNO is not None and i != UNO: continue
    q = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA); g = cv2.cvtColor(q, cv2.COLOR_BGR2GRAY); p, st, _ = cv2.calcOpticalFlowPyrLK(g0, g, pts, None, winSize=(31, 31), maxLevel=4); ok = st[:, 0] == 1
    A, _ = cv2.estimateAffinePartial2D(pts[ok], p[ok], ransacReprojThreshold=2); A = A if A is not None else np.float32([[1, 0, 0], [0, 1, 0]]); m = np.zeros((h, w), np.float32)
    cv2.fillPoly(m, [cv2.transform(P0[None], A)[0].astype(np.int32)], 1.0); dy = A[1, 2] / h; m = cv2.GaussianBlur(m, (0, 0), 1.6)
    x = np.clip((PUERTA[2] + dy - yy) / (PUERTA[2] - PUERTA[1]), 0, 1); m = m * x * x * (3 - 2 * x)
    s = np.clip((sujeto(f) - .12) / .6, 0, 1); n, L, E, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx((s > .5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9)))); s = s * cv2.GaussianBlur(cv2.dilate((L == 1 + np.argmax(E[1:, 4])).astype(np.float32), np.ones((9, 9))), (0, 0), 2) if n > 1 else s
    s = s if ant is None else np.maximum(s * .7 + ant * .3, s * .9); ant = s                                                      # sin parpadeo en el borde del pelo
    m = m * (1 - s); bl = cv2.resize(lente(lente(q, np.maximum(1 - (m > .02), s), 10).astype(np.uint8), np.maximum(1 - (m > .02), s), 6).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    bl = bl + 20 * (1 - bl / 255) ** 2 * np.float32([.8, .95, 1.1])                                                              # el interior, un poco más claro y cálido
    k = cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]; r = np.clip(f * (1 - k) + bl * k, 0, 255).astype(np.uint8)
    if o: o.stdin.write(r.tobytes())
    else: cv2.imwrite(sal + '-prueba.jpg', r)
if o: o.stdin.close(); o.wait(); print(sal, len(F))
