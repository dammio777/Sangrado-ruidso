# Prepara fotos para que se sientan como tomas de cámara: sube calidad, corrige el blanco, desenfoca el fondo (modo retrato),
# completa la foto a 9:16 por arriba (para dejarle aire al texto) y calcula la profundidad para mover la cámara con paralaje.
# Uso: python3 fotos_vivas.py <carpeta_modelos> <carpeta_salida> [nombre ...]      (la lista está en FOTOS, abajo)
import sys, os, subprocess as sp, numpy as np, cv2, openvino as ov
MOD, SAL = sys.argv[1:3]; SOLO = sys.argv[3:]
B = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(B, '../../../material/'); A = os.path.join(B, '../../assets/')
F8, F9, F1, ZM = M + 'fotos-8-duena-navidad/', M + 'fotos-9-materas-azul/', M + 'fotos-1/', M + 'zip-montaje/'
W, H = 1600, 2844
# rec = recorte (x0,y0,x1,y1) en fracción · pie = dónde termina la foto en el lienzo (1 = abajo) · wb = punto que debe quedar blanco (x,y,radio)
# bok = desenfoque de fondo (px) · umbral = profundidad (0 lejos, 1 cerca) desde la que queda nítido · tapar = rectángulos que se rellenan antes de desenfocar
FOTOS = {
  'buda':      dict(f=F8 + 'maceta-buda.jpg', bok=16, g=dict(e=1.04)),
  'cafe':      dict(f=F8 + 'montana-cafe.jpg', bok=10, g=dict(e=1.03)),
  'puerta':    dict(f=F8 + 'gordo-puerta-sonrie.jpg', bok=20, umbral=.36, g=dict(e=1.05)),
  'jefe':      dict(f=F8 + 'gordo-puerta-1.jpg', rec=(.12, .10, .92, 1), bok=20, umbral=.36, g=dict(e=1.05)),
  'bulldog':   dict(f=F8 + 'gordo-bulldog-negro.jpg', rec=(.25, 0, 1, 1), bok=8, g=dict(e=1.03)),
  'gato':      dict(f=F9 + 'gato.jpg', wb=(.36, .60, .03), bok=10, g=dict(e=1.03, s=.96)),
  'hocico':    dict(f=F9 + 'hocico.jpg', wb=(.5, .72, .03), bok=10, g=dict(e=1.03, s=.96)),
  'dragon':    dict(f=F9 + 'dragon.jpg', wb=(.5, .62, .03), bok=10, g=dict(e=1.03, s=.96)),
  'arboles':   dict(f=ZM + 'montaje-03.jpg', rec=(.0, .0, .94, .70), liso=True, g=dict(e=.98, s=1.05, w=.55)),
  'ventana':   dict(f=F1 + '08-ventana-lampara-hongo-impresiones3d.webp', rec=(.06, .13, .56, .797), g=dict(e=1.05, s=1.08)),
  'lado':      dict(f=A + 'fotos-org/ventana-lado.jpg', g=dict(e=1.2, gam=.86, w=.15, s=1.05)),
  'mano':      dict(f=M + 'fotos-4/05-retrato-dibujando-ojos.jpg', g=dict(e=1.04, w=.12)),
  'pastor':    dict(f=F8 + 'retrato-pastor-aleman.jpg', liso=True, g=dict(e=1.06, w=.2)),
  'pug':       dict(f=A + 'retratos/pug.jpg', liso=True, g=dict(e=1.06, w=.2)),
  'siesta':    dict(f=A + 'fotos-org/gordo-siesta.jpg', rec=(.262, 0, .578, 1), sr=False, g=dict(e=1.08, w=.2)),
  'bambu':     dict(f=A + 'fotos-org/bambu-cielo.jpg', liso=True, g=dict(e=1.42, gam=.84, s=1.42, w=.25)),
  'noche':     dict(f=A + 'fotos-org/ventana-noche.jpg', sr=False, g=dict(e=1.24, gam=.86, w=.45, s=1.06)),
  'cabana':    dict(f=A + 'fotos-org/cabana-limpia.jpg', rec=(.428, .0, .81, 1), g=dict(e=1.16, gam=.88)),   # sale de cabana_limpia.py
}
core = ov.Core(); MI = core.compile_model(os.path.join(MOD, 'midas.onnx'), 'CPU'); IS = core.compile_model(os.path.join(MOD, 'isnet.onnx'), 'CPU')
SRm = core.read_model(os.path.join(MOD, 'x4v3.onnx')); SRm.reshape([1, 3, 544, 544]); SR = core.compile_model(SRm, 'CPU')
def x4(im):
    h, w = im.shape[:2]; T, P = 512, 16; out = np.zeros((h * 4, w * 4, 3), np.uint8); ex = cv2.copyMakeBorder(im, P, P + T, P, P + T, cv2.BORDER_REFLECT)
    for y in range(0, h, T):
        for x in range(0, w, T):
            q = ex[y:y + 544, x:x + 544]; r = SR((q[..., ::-1].astype(np.float32) / 255).transpose(2, 0, 1)[None].copy())[0][0].transpose(1, 2, 0)[..., ::-1]
            hh, ww = min(T, h - y) * 4, min(T, w - x) * 4; out[y * 4:y * 4 + hh, x * 4:x * 4 + ww] = np.clip(r[64:64 + hh, 64:64 + ww] * 255, 0, 255)
    return out
def profundidad(im):
    x = cv2.resize(im[..., ::-1].astype(np.float32) / 255, (384, 384), interpolation=cv2.INTER_AREA)
    d = MI(((x - [.485, .456, .406]) / [.229, .224, .225]).astype(np.float32).transpose(2, 0, 1)[None].copy())[0].squeeze()
    d = (d - np.percentile(d, 1)) / (np.percentile(d, 99) - np.percentile(d, 1)); d = np.clip(cv2.resize(d, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC), 0, 1).astype(np.float32)
    s = 8; g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; gs = cv2.resize(g, None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_AREA); ds = cv2.resize(d, (gs.shape[1], gs.shape[0]), interpolation=cv2.INTER_AREA)
    bl = lambda z: cv2.blur(z, (17, 17)); mg, md = bl(gs), bl(ds); a = (bl(gs * ds) - mg * md) / (bl(gs * gs) - mg * mg + 1e-3); b = md - a * mg   # filtro guiado: la profundidad sigue los bordes
    up = lambda z: cv2.resize(bl(z), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR); return np.clip(up(a) * g + up(b), 0, 1)
def sujeto(im):
    x = cv2.resize(im[..., ::-1].astype(np.float32) / 255, (1024, 1024), interpolation=cv2.INTER_AREA) - .5
    m = IS(x.transpose(2, 0, 1)[None].copy())[0].squeeze(); m = (m - m.min()) / (m.max() - m.min() + 1e-6); return cv2.resize(m, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR).astype(np.float32)
sys.argv = sys.argv[:1]
def graduar(f, g):
    f = f * g.get('e', 1.0); f = 255 * np.power(np.clip(f, 0, 255) / 255, g.get('gam', 1.0)); w = g.get('w', 0); f = f * np.float32([1 - .10 * w, 1 + .015 * w, 1 + .11 * w])
    s = g.get('s', 1.0); gr = f.mean(2, keepdims=True); return gr + (f - gr) * s
def lente(im, m, r):                                    # desenfoque tipo lente: el sujeto no mancha el fondo
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)).astype(np.float32); k /= k.sum()
    lin = (im.astype(np.float32) / 255) ** 2.2; w = (1 - m)[..., None] + 1e-3; q = cv2.filter2D(lin * w, -1, k); n = cv2.filter2D(np.repeat(w, 3, 2).astype(np.float32), -1, k)
    return np.clip(q / n, 0, 1) ** (1 / 2.2) * 255
os.makedirs(SAL, exist_ok=True)
for n, c in FOTOS.items():
    if SOLO and n not in SOLO: continue
    im = cv2.imread(c['f']); h, w = im.shape[:2]
    if w > 2000 and c.get('sr', True): im = cv2.resize(im, (1500, round(1500 * h / w)), interpolation=cv2.INTER_AREA); h, w = im.shape[:2]
    x0, y0, x1, y1 = c.get('rec', (0, 0, 1, 1)); im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]; h, w = im.shape[:2]
    esc = max(W / w, 0) if h / w < H / W else H / h     # llena el ancho; si es más alta que 9:16 llena el alto
    if c.get('modo') == 'alto': esc = H / h
    tw, th = round(w * esc), round(h * esc)
    if c.get('sr', True):
        a = cv2.resize(x4(im), (tw, th), interpolation=cv2.INTER_AREA).astype(np.float32); b = cv2.resize(im, (tw, th), interpolation=cv2.INTER_CUBIC).astype(np.float32); im = a * .7 + b * .3
    else: im = cv2.resize(im, (tw, th), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    if 'wb' in c:
        x, y, r = c['wb']; p = im[int((y - r) * th):int((y + r) * th), int((x - r) * tw):int((x + r) * tw)].reshape(-1, 3).mean(0); k = (p.mean() / p * np.float32([.985, 1.0, 1.01])) ** c.get('wbk', .82); im = im * k
    im = np.clip(graduar(im, c.get('g', {})), 0, 255).astype(np.uint8)
    d = profundidad(im)
    if c.get('bok'):
        m = np.clip((sujeto(im) - .3) / .4, 0, 1)
        if 'umbral' in c: m = np.maximum(m, np.clip((d - c['umbral']) / .12, 0, 1))
        m = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5))), (0, 0), 3)
        bl = lente(im, m, c['bok']); far = np.clip((.95 - d) / .35, 0, 1) if 'umbral' not in c else 1.0; mm = (m + (1 - m) * (1 - far))[..., None] if 'umbral' not in c else m[..., None]
        im = np.clip(im * mm + bl * (1 - mm), 0, 255).astype(np.uint8); d = np.maximum(d * .8, m * d.max() * .9 if 'umbral' not in c else d)
    falta = H - th
    if falta > 2:                                        # completa por arriba con el reflejo de la foto, cada vez más desenfocado
        ba = max(40, int(c.get('banda', .16) * th)); tira = np.vstack([im[:ba], im[:ba][::-1]]); r = np.vstack([np.tile(tira, (falta // (2 * ba) + 2, 1, 1))[-falta:], im]); s8 = cv2.resize(r, (W // 8, H // 8), interpolation=cv2.INTER_AREA).astype(np.float32)
        b1 = cv2.resize(cv2.GaussianBlur(s8, (0, 0), 3.5), (W, H), interpolation=cv2.INTER_CUBIC); b2 = cv2.resize(cv2.GaussianBlur(s8, (0, 0), 11), (W, H), interpolation=cv2.INTER_CUBIC)
        if c.get('liso'):                                # fondo parejo: un solo tono tomado del borde de arriba
            fila = cv2.GaussianBlur(im[:max(20, int(.05 * th))].astype(np.float32).mean(0, keepdims=True), (0, 0), W * .25, borderType=cv2.BORDER_REPLICATE); b1 = b2 = np.repeat(fila, H, 0)
        yy = np.arange(H, dtype=np.float32)[:, None, None]; k1 = np.clip((falta + 150 - yy) / 240, 0, 1); k2 = np.clip((falta - 60 - yy) / 380, 0, 1); k1, k2 = [q * q * (3 - 2 * q) for q in (k1, k2)]
        f = r * (1 - k1) + b1 * k1; f = f * (1 - k2) + b2 * k2; im = np.clip(f, 0, 255).astype(np.uint8)
        d = cv2.copyMakeBorder(d, falta, 0, 0, 0, cv2.BORDER_REPLICATE); d = cv2.GaussianBlur(d, (0, 0), 9)
    elif tw > W: x = int((tw - W) * c.get('cx', .5)); im, d = im[:, x:x + W], d[:, x:x + W]
    im, d = im[-H:], d[-H:]
    cv2.imwrite(f'{SAL}/{n}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 95]); cv2.imwrite(f'{SAL}/{n}-prof.png', (cv2.GaussianBlur(cv2.resize(d, (400, 711), interpolation=cv2.INTER_AREA), (0, 0), 2) * 255).astype(np.uint8))
    print(n, im.shape, 'falta', falta, flush=True)
