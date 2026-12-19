# Upscale con IA (FSRCNN x2, OpenCV dnn_superres) de clips y fotos a 1440x2560 (2K vertical).
# Uso: python3 tools/upscale_ia.py  (RES=4k para 2160x3840)   (desde casa-amiga/build). Modelo en /tmp/sr/FSRCNN_x2.pb
import cv2, os, glob, sys
from multiprocessing import Pool
W, H = (2160, 3840) if os.environ.get('RES') == '4k' else (1440, 2560)
TAG = '4k' if os.environ.get('RES') == '4k' else '2k'
M = '../material/'
CLIPS = ['ruta-1', 'ruta-2', 'ruta-3', 'ruta-4', 'gordo-perro', 'llegada-dia']
FOTOS = {  # nombre: (original, centro x, centro y)
 'interior-1': ('fotos-1/07-galeria-techo-chandelier-perro.jpg', .5, .5), 'interior-2': ('fotos-7-drive-dic/IMG-20261121-WA0002.jpg', .5, .5),
 'interior-3': ('fotos-5-drive/interior-estantes-tapete.jpg', .5, .5), 'ceramica': ('fotos-6-fin-de-ano/09.jpg', .5, .5),
 'maceta-buda': ('fotos-8-duena-navidad/maceta-buda.jpg', .5, .5), 'ilustracion': ('fotos-4/05-retrato-dibujando-ojos.jpg', .5, .5),
 'alima': ('fotos-7-drive-dic/IMG-20261119-WA0068(1).jpg', .5, .5), 'macetas-trio': ('fotos-3/01-macetas-3d-trio.jpg', .5, .5),
 'gordo-puerta': ('fotos-8-duena-navidad/gordo-puerta-2.jpg', .5, .5), 'gordo-sonrie': ('fotos-8-duena-navidad/gordo-puerta-sonrie.jpg', .5, .5),
 'gordo-puerta-serio': ('fotos-8-duena-navidad/gordo-puerta-1.jpg', .5, .5), 'gordo-udu': ('fotos-6-fin-de-ano/04.jpg', .5, .5),
 'gordo-noche': ('fotos-6-fin-de-ano/06.jpg', .5, .5), 'interior-gordo': ('fotos-5-drive/interior-techo-perro.jpg', .5, .5),
}
_sr = None
def sr():
    global _sr
    if _sr is None:
        cv2.setNumThreads(1); _sr = cv2.dnn_superres.DnnSuperResImpl_create(); _sr.readModel('/tmp/sr/FSRCNN_x2.pb'); _sr.setModel('fsrcnn', 2)
    return _sr
def cover(img, cx=.5, cy=.5):
    h, w = img.shape[:2]; s = max(W / w, H / h); nw, nh = round(w * s), round(h * s)
    img = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4)
    x = int((nw - W) * cx); y = int((nh - H) * cy); return img[y:y + H, x:x + W]
def sharpen(img, amt=.35):
    b = cv2.GaussianBlur(img, (0, 0), 1.2); return cv2.addWeighted(img, 1 + amt, b, -amt, 0)
def job(a):
    kind, src, dst, cx, cy = a
    if os.path.exists(dst): return
    img = cv2.imread(src)
    if img.shape[1] < W * 1.15: img = sr().upsample(img)   # solo si hace falta resolución
    out = img if kind == 'raw' else cover(img, cx, cy)
    cv2.imwrite(dst, sharpen(out), [cv2.IMWRITE_JPEG_QUALITY, 93])
if __name__ == '__main__':
    jobs = []
    for n in CLIPS:
        os.makedirs(f'assets/clips-{TAG}/{n}', exist_ok=True)
        for f in sorted(glob.glob(f'assets/clips/{n}/*.jpg')): jobs.append(('cover', f, f'assets/clips-{TAG}/{n}/' + os.path.basename(f), .5, .5))
    os.makedirs(f'assets/fotos-{TAG}', exist_ok=True)
    for k, (f, cx, cy) in FOTOS.items(): jobs.append(('cover', M + f, f'assets/fotos-{TAG}/{k}.jpg', cx, cy))
    jobs.append(('raw', M + 'fotos-3/04-cabana-atardecer-perro.jpg', f'assets/fotos-{TAG}/cabana-atardecer.jpg', .5, .5))
    with Pool(4) as p:
        for i, _ in enumerate(p.imap_unordered(job, jobs)):
            if i % 50 == 0: print(i, '/', len(jobs), flush=True)
    print('listo', len(jobs))
