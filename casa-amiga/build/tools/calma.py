# Quita el parpadeo de un render: promedia cada cuadro con el anterior y el siguiente llevados a su sitio (flujo óptico), solo donde coinciden. No cambia la cantidad de cuadros ni el movimiento.
# Uso: python3 calma.py <carpeta con c_NNNN.png> <cuántos> <carpeta de salida>
import cv2, numpy as np, os, sys
from multiprocessing import Pool
D, N, O = sys.argv[1], int(sys.argv[2]), sys.argv[3]
def uno(n):
    o = f'{O}/c_{n:04d}.png'
    if os.path.exists(o): return
    a = cv2.imread(f'{D}/c_{n:04d}.png'); ga = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY); h, w = ga.shape; yy, xx = np.mgrid[:h, :w].astype(np.float32); A = a.astype(np.float32); S = A.copy(); P = np.ones((h, w, 1), np.float32); fl = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    for m in (n - 1, n + 1):
        f = f'{D}/c_{m:04d}.png'
        if m < 0 or m >= N or not os.path.exists(f): continue
        b = cv2.imread(f); q = fl.calc(ga, cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), None); B = cv2.remap(b, xx + q[..., 0], yy + q[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        d = cv2.GaussianBlur(np.abs(cv2.GaussianBlur(B, (0, 0), 1.2) - cv2.GaussianBlur(A, (0, 0), 1.2)).max(2), (0, 0), 1.5); k = (.75 * np.exp(-(d / 11) ** 2))[..., None]; S += B * k; P += k
    r = S / P; r = r + .35 * (r - cv2.GaussianBlur(r, (0, 0), .8)); cv2.imwrite(o + '.t.png', (r + .5).clip(0, 255).astype(np.uint8)); os.replace(o + '.t.png', o)
if __name__ == '__main__':
    os.makedirs(O, exist_ok=True); cv2.setNumThreads(1)
    with Pool(4) as p: p.map(uno, range(N), 6)
    print('calma', N)
