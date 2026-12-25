# Montaje de «Santa Elena en miniatura»: sube los cuadros 3D a 1080x1920, pone el texto palabra por palabra y la canción.
# Uso: python3 maqueta_montaje.py <carpeta de cuadros> <canción> <segundo de entrada> <salida.mp4> [cuadros de prueba]
import cv2, numpy as np, os, sys, math, subprocess, re
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
D, CAN, INI, SAL = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]; PRU = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else None
W, H, FPS, N, PULSO, REP = 1080, 1920, 24, 392, .37121, 1;                                      # REP = cuántos cuadros de video dura cada cuadro 3D
UP = D + '_up'; OUT = D + '_out'; S = os.environ.get('TOMAS', '/tmp/claude-0/s/793906176791/scratchpad')
# texto: entra, sale (en pulsos), tamaño, altura del primer renglón, renglones
TEX = [(.8, 7.5, 60, 772, ['amanece entre nubes']), (8.3, 15.7, 92, 318, ['de día es pura flor']), (16.3, 21.7, 92, 322, ['en Casa Amiga', 'hay arte']), (22.4, 27.7, 84, 240, ['Gordo cuida la puerta']), (28.5, 33.4, 82, 312, ['y de noche se enciende']), (37.6, 42.0, 56, 758, ['Guárdalo para', 'tu próxima subida'])]
FR, CA, SO = (255, 244, 196), (176, 70, 38), (40, 18, 10)                                    # frente crema, canto terracota, sombra
FUE = S + '/maq/Inter-800t.ttf'
sale = lambda x: 1 + 2.2 * (min(1, max(0, x)) - 1) ** 3 + 1.2 * (min(1, max(0, x)) - 1) ** 2
def palabra(p, px):                                                                          # palabra con canto en relieve como las letras 3D
    f = ImageFont.truetype(FUE, px * 2); w = int(f.getlength(p)) + 60; h = int(px * 3.2); m = Image.new('L', (w, h)); ImageDraw.Draw(m).text((30, 30), p, font=f, fill=255); m = np.asarray(m, np.float32) / 255; g = np.zeros_like(m); n = max(4, int(px * .13)); k = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    for i in range(n + 1): g = np.maximum(g, np.roll(k, (i, 0), (0, 1)))
    so = cv2.GaussianBlur(np.roll(g, int(px * .12), 0), (0, 0), px * .16) * .42; a = so; c = np.ones((h, w, 3), np.float32) * SO * a[..., None]
    for q, col in ((g, CA), (m, FR)): c = c * (1 - q[..., None]) + np.float32(col) * q[..., None]; a = a * (1 - q) + q
    return np.dstack([c[..., ::-1], a]), f.getlength(p) / 2
CAP = []
def prepara():
    for (a, b, px, y, ren) in TEX:
        f = ImageFont.truetype(FUE, px * 2); es = f.getlength(' ') / 2 * .92; k = 0; o = []
        for j, l in enumerate(ren):
            ps = [palabra(p, px) for p in l.split()]; tot = sum(w for _, w in ps) + es * (len(ps) - 1); x = (W - tot) / 2
            for im, w in ps: o.append((im, x + w / 2, y + j * px * 1.12, k, w)); x += w + es; k += 1
        CAP.append((a, b, px, o))
def cuadro(n):
    im = cv2.imread(f'{UP}/{n // REP:04d}.png').astype(np.float32); b = n / FPS / PULSO
    for a, z, px, o in CAP:
        if not a - .1 <= b <= z + .1: continue
        for t, cx, y, k, w in o:
            u = (b - a - k * .5) / .95; s = sale(u); q = min(1, max(0, (z - b) / .55)); al = min(1, max(0, u * 3)) * q
            if al <= 0: continue
            e = .5 * (.55 + .45 * s); M = np.float32([[e, 0, cx - t.shape[1] * e / 2], [0, e, y - (30 + px * 1.2) * e + 26 * (1 - s) - 14 * (1 - q)]]); r = cv2.warpAffine(t, M, (W, H), flags=cv2.INTER_AREA)
            if q < 1: r = cv2.GaussianBlur(r, (0, 0), .1 + 5 * (1 - q))
            im = im * (1 - r[..., 3:] * al) + r[..., :3] * al
    g = cv2.GaussianBlur(np.random.default_rng(n).normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8) * 2.6; im = np.clip(im / 255, 0, 1); im = im + .05 * (im - .5) * (1 - np.abs(2 * im - 1)); return np.clip(im * 255 + g[..., None], 0, 255).astype(np.uint8)
def corre(n): cv2.imwrite(f'{OUT}/{n:04d}.png', cuadro(n), [cv2.IMWRITE_PNG_COMPRESSION, 1])
TAM = (540, 960)                                                                             # tamaño de los cuadros 3D
def sube(lista):
    import openvino as ov
    c = ov.Core(); m = c.read_model(S + '/mod/x4v3.onnx'); B, bw, bh = 16, TAM[0] // 2, TAM[1] // 4; m.reshape([1, 3, bh + 2 * B, bw + 2 * B]); net = c.compile_model(m, 'CPU')
    for n in lista:
        o = f'{UP}/{n:04d}.png'; f = f'{D}/c_{n:04d}.png'
        if os.path.exists(o) or not os.path.exists(f): continue
        im = cv2.imread(f); im = cv2.resize(im, TAM, interpolation=cv2.INTER_CUBIC) if im.shape[1] != TAM[0] else im; p = cv2.copyMakeBorder(im, B, B, B, B, cv2.BORDER_REFLECT).astype(np.float32) / 255; q = np.zeros((TAM[1] * 4, TAM[0] * 4, 3), np.float32)
        for y in range(0, TAM[1], bh):
            for x in range(0, TAM[0], bw): r = net(p[y:y + bh + 2 * B, x:x + bw + 2 * B].transpose(2, 0, 1)[::-1][None].copy())[0][0][::-1].transpose(1, 2, 0); q[y * 4:(y + bh) * 4, x * 4:(x + bw) * 4] = r[B * 4:-B * 4, B * 4:-B * 4]
        q = cv2.resize(q, (W, H), interpolation=cv2.INTER_AREA) * .6 + cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255 * .4; cv2.imwrite(o + '.t.png', (q.clip(0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(o + '.t.png', o)
def principal():
    [os.makedirs(x, exist_ok=True) for x in (UP, OUT)]; prepara()
    if PRU: sube([n // REP for n in PRU]); cv2.imwrite(SAL, np.hstack([cuadro(n) for n in PRU])); return
    sube(range(N // REP)); cv2.setNumThreads(1)
    with Pool(4) as p: p.map(corre, range(N), 8)
    dur = N / FPS; af = f'atrim={INI}:{INI + dur},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={dur - .25}:d=0.25'
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', CAN, '-vn', '-af', af + ',loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; v = {k: re.search(f'"{k}" : "([^"]+)"', r).group(1) for k in ('input_i', 'input_tp', 'input_lra', 'input_thresh', 'target_offset')}
    af += f",loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={v['input_i']}:measured_TP={v['input_tp']}:measured_LRA={v['input_lra']}:measured_thresh={v['input_thresh']}:offset={v['target_offset']}:linear=true"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{OUT}/%04d.png', '-i', CAN, '-filter_complex', f'[1:a]{af}[a]', '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-ar', '48000', '-b:a', '256k', '-t', f'{dur:.3f}', '-movflags', '+faststart', SAL], check=True)
if __name__ == '__main__': principal()
