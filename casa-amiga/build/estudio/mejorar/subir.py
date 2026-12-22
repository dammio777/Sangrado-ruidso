# Sube la calidad de un clip o una foto con Real-ESRGAN (realesr-general-x4v3) en CPU con OpenVINO (~1 s por cuadro 576x1024).
# Clip:  python3 subir.py clip  <modelo.onnx> <entrada> <salida.mp4> <inicio> <fin> [paso]   (paso 2 = doble velocidad)
# Foto:  python3 subir.py foto  <modelo.onnx> <entrada> <salida.png> [ancho_salida=1800] [y0,y1,x0,x1 en fracción]
import sys, subprocess as sp, numpy as np, cv2, openvino as ov
modo, modelo, ent, sal = sys.argv[1:5]
core = ov.Core(); COMP = {}
def red(h, w):
    if (h, w) not in COMP:
        m = core.read_model(modelo); m.reshape([1, 3, h, w]); COMP[(h, w)] = core.compile_model(m, 'CPU', {'PERFORMANCE_HINT': 'LATENCY'})
    return COMP[(h, w)]
def x4(im):                                             # por mosaicos con solape, para no gastar memoria en fotos grandes
    h, w = im.shape[:2]; T, P = 512, 16
    if h * w <= 1024 * 620: 
        y = red(h, w)((im[..., ::-1].astype(np.float32) / 255).transpose(2, 0, 1)[None].copy())[0][0]
        return y.transpose(1, 2, 0)[..., ::-1]
    out = np.zeros((h * 4, w * 4, 3), np.float32); ex = cv2.copyMakeBorder(im, P, P + T, P, P + T, cv2.BORDER_REFLECT)
    for y in range(0, h, T):
        for x in range(0, w, T):
            q = ex[y:y + T + 2 * P, x:x + T + 2 * P]
            r = red(T + 2 * P, T + 2 * P)((q[..., ::-1].astype(np.float32) / 255).transpose(2, 0, 1)[None].copy())[0][0].transpose(1, 2, 0)[..., ::-1]
            r = r[P * 4:(P + T) * 4, P * 4:(P + T) * 4]; hh, ww = min(T, h - y) * 4, min(T, w - x) * 4
            out[y * 4:y * 4 + hh, x * 4:x * 4 + ww] = r[:hh, :ww]
    return out
def mezcla(im, W, H, k=.72):                            # 72 % red + 28 % original: nítido sin verse plástico
    a = cv2.resize(np.clip(x4(im), 0, 1).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
    b = cv2.resize(im.astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_CUBIC)
    return np.clip((a * k + b * (1 - k)) * 255, 0, 255).astype(np.uint8)
if modo == 'clip':
    t0, t1 = float(sys.argv[5]), float(sys.argv[6]); paso = float(sys.argv[7]) if len(sys.argv) > 7 else 1
    p = sp.Popen(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', ent, '-vf', 'fps=30,hqdn3d=1.2:1.2:3:3', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE)
    w, h = 576, 1024; o = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1440x2560', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', sal], stdin=sp.PIPE)
    i = n = 0; sig = 0.0
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        if i >= round(sig):
            o.stdin.write(mezcla(np.frombuffer(b, np.uint8).reshape(h, w, 3), 1440, 2560).tobytes()); n += 1; sig += paso
        i += 1
    o.stdin.close(); o.wait(); print(sal, n, 'cuadros')
else:
    im = cv2.imread(ent); W = int(sys.argv[5]) if len(sys.argv) > 5 else 1800
    if len(sys.argv) > 6:
        y0, y1, x0, x1 = map(float, sys.argv[6].split(',')); h, w = im.shape[:2]; im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    H = round(W * im.shape[0] / im.shape[1]); cv2.imwrite(sal, mezcla(im, W, H)); print(sal, W, H)
