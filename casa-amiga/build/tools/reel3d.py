# Montaje de un reel 3D: sube los cuadros a 1080x1920 (Real-ESRGAN), pone la capa de letras, grano suave y la canción a -14 LUFS.
# Uso: python3 reel3d.py <cuadros c_NNNN.png> <letras NNNN.png> <canción> <segundo de entrada> <cuántos cuadros> <salida.mp4> [salida suave en s=.5] [atenúa «a:b:dB»]
import cv2, numpy as np, os, sys, subprocess, re
from multiprocessing import Pool
D, LE, CAN, INI, N, SAL = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; FO = float(sys.argv[7]) if len(sys.argv) > 7 else .5
W, H, FPS = 1080, 1920, 24; UP, OUT = D + '_up', D + '_out'; S = os.environ.get('TOMAS', '/tmp/claude-0/s/793906176791/scratchpad'); PROC = 4
def borde(im):  # las nubes cortadas por el borde salen con ruido del render y al ampliarlas se ven "agrietadas": se alisan por dentro, sin tocar su contorno
    h, w = im.shape[:2]; f = im.astype(np.float32); s = cv2.GaussianBlur(f, (0, 0), 1); m = np.clip((s.min(2) - 135) / 25, 0, 1) * np.clip((50 - s.max(2) + s.min(2)) / 14, 0, 1)
    q = cv2.GaussianBlur(f * m[..., None], (0, 0), 2.6) / np.maximum(cv2.GaussianBlur(m, (0, 0), 2.6), 1e-3)[..., None]; y, x = np.mgrid[:h, :w]; a = m * np.clip((34 - np.minimum(np.minimum(x, w - 1 - x), y)) / 14, 0, 1) * np.clip((h * .42 - y) / 20, 0, 1)
    return (f + (q - f) * a[..., None] + .5).clip(0, 255).astype(np.uint8)
def sube(k):
    import openvino as ov
    c = ov.Core(); m = c.read_model(S + '/mod/x4v3.onnx'); B, net = 16, None
    for n in range(k, N, PROC):
        o, f = f'{UP}/{n:04d}.png', f'{D}/c_{n:04d}.png'
        if os.path.exists(o) or not os.path.exists(f): continue
        im = borde(cv2.imread(f)); h, w = im.shape[:2]
        if net is None: bw, bh = w // 2, h // 4; m.reshape([1, 3, bh + 2 * B, bw + 2 * B]); net = c.compile_model(m, 'CPU', {'INFERENCE_NUM_THREADS': 1, 'INFERENCE_PRECISION_HINT': 'bf16', 'ENABLE_CPU_PINNING': False})
        p = cv2.copyMakeBorder(im, B, B, B, B, cv2.BORDER_REFLECT).astype(np.float32) / 255; q = np.zeros((h * 4, w * 4, 3), np.float32)
        for y in range(0, h, bh):
            for x in range(0, w, bw): r = net(p[y:y + bh + 2 * B, x:x + bw + 2 * B].transpose(2, 0, 1)[::-1][None].copy())[0][0][::-1].transpose(1, 2, 0); q[y * 4:(y + bh) * 4, x * 4:(x + bw) * 4] = r[B * 4:-B * 4, B * 4:-B * 4]
        q = cv2.resize(q, (W, H), interpolation=cv2.INTER_AREA) * .6 + cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255 * .4; cv2.imwrite(o + '.t.png', (q.clip(0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(o + '.t.png', o)
def luz(im):                                                                                 # LUZ=1: resplandor suave en lo más claro, un toque de contraste y color, y orillas apenas más oscuras
    x = np.clip(im / 255, 0, 1); p = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA); b = p * np.clip((p.max(2, keepdims=True) - .80) / .20, 0, 1) ** 1.5; b = cv2.GaussianBlur(b, (0, 0), 7) * .6 + cv2.GaussianBlur(b, (0, 0), 26) * .4; b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR) * np.array((.80, .94, 1.0), np.float32)
    x = 1 - (1 - x) * (1 - .16 * b); x = x + .10 * (x - .5) * (1 - np.abs(2 * x - 1)); g = x.mean(2, keepdims=True); s = x.max(2, keepdims=True) - x.min(2, keepdims=True); x = g + (x - g) * (1 + .10 * (1 - s)); yy, xx = np.mgrid[:H, :W].astype(np.float32); d = ((xx / W - .5) ** 2 + ((yy / H - .5) * .9) ** 2)[..., None]; return np.clip(x * (1 - .16 * np.clip(d - .12, 0, 1)), 0, 1) * 255
def arma(n):
    im = cv2.imread(f'{UP}/{n:04d}.png').astype(np.float32); im = luz(im) if os.environ.get('LUZ') else im; f = f'{LE}/{n:04d}.png'
    if os.path.exists(f): l = cv2.imread(f, -1).astype(np.float32); a = l[..., 3:] / 255; im = im * (1 - a) + l[..., :3] * a
    g = cv2.GaussianBlur(np.random.default_rng(n).normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8) * 2.0; im = np.clip(im / 255, 0, 1); im = im + .04 * (im - .5) * (1 - np.abs(2 * im - 1)); cv2.imwrite(f'{OUT}/{n:04d}.png', np.clip(im * 255 + g[..., None], 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
if __name__ == '__main__':
    [os.makedirs(x, exist_ok=True) for x in (UP, OUT)]; cv2.setNumThreads(1)
    with Pool(PROC) as p: p.map(sube, range(PROC), 1); p.map(arma, range(N), 8)
    d = N / FPS; af = f'atrim={INI}:{INI + d},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={d - FO}:d={FO}'
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', CAN, '-vn', '-af', af + ',loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; v = {k: re.search(f'"{k}" : "([^"]+)"', r).group(1) for k in ('input_i', 'input_tp', 'input_lra', 'input_thresh', 'target_offset')}
    af += f",loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={v['input_i']}:measured_TP={v['input_tp']}:measured_LRA={v['input_lra']}:measured_thresh={v['input_thresh']}:offset={v['target_offset']}:linear=true"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{OUT}/%04d.png', '-i', CAN, '-filter_complex', f'[1:a]{af}[a]', '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-ar', '48000', '-b:a', '256k', '-t', f'{d:.3f}', '-movflags', '+faststart', SAL], check=True); print('listo', SAL)
