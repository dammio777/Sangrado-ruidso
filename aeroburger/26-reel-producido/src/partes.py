"""Re-render POR PARTES: solo los tramos que cambiaron se renderizan (4 procesos) y se escalan a 4K;
el resto se toma del master/4K ya hechos. Mucho más rápido que rehacer todo (el escalado 4K es lo lento).

    GUION=anuncio python3 src/partes.py viejo_master.mp4 viejo_4K.mp4 nuevo_master.mp4 nuevo_4K.mp4 modelo.onnx 0-8.4 13.6-17.5

Los tramos van en segundos. La voz tiene que ser la misma; si UNA frase cambia de texto (say_base en el guion), reel.py
la regraba sola y la empalma, y aquí se rehace solo esa toma: lo de después se toma del video viejo corrido D cuadros.
"""
import os, sys, subprocess, time, numpy as np
from multiprocessing import Pool
old_hd, old_4k, new_hd, new_4k, onnx = sys.argv[1:6]; tramos = sys.argv[6:]
sys.argv = [sys.argv[0], 'x']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import reel
W, H, FPS, NF = reel.W, reel.H, reel.FPS, reel.NF
dur_old = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', old_hd]))
RG = reel.REGRAB; D = RG['D'] if RG else 0
assert abs(dur_old + D / FPS - reel.DUR) < 0.1, f'la duración cambió ({dur_old} vs {reel.DUR}): hay que renderizar completo'
if RG:   # frase regrabada: se rehace su toma (con margen para las transiciones); lo de después es el video viejo corrido D cuadros
    ks = [k for k, s in enumerate(reel.SHOTS) if s['line'] is reel.LINES[RG['linea']]]
    TA, TB = reel.SHOTS[ks[0]]['a'] - 0.35, reel.SHOTS[ks[-1]]['b'] + 0.45
    tramos = tramos + [f'{TA}-{TB}']; FA, FB = int(TA * FPS), int(TB * FPS) + 1
def fuente(i):   # cuadro del video viejo que corresponde al cuadro nuevo i
    return i if not RG or i < FA else i - D
idx = sorted({i for tr in tramos for i in range(int(float(tr.split('-')[0]) * FPS), min(NF, int(float(tr.split('-')[1]) * FPS) + 1))})
print('cuadros a rehacer', len(idx), 'de', NF, flush=True)

def hacer(i): return i, np.asarray(reel.frame(i), np.uint8)
t0 = time.time()
with Pool(4) as p: NUEVOS = dict(p.map(hacer, idx, chunksize=4))
print(f'render HD {time.time() - t0:.0f}s', flush=True)

def empalmar(src, w, h, nuevos, enc_args, dst, audio):
    """Decodifica el video viejo y reemplaza los cuadros indicados; nuevos(i) devuelve el cuadro nuevo."""
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-',
                            '-i', audio, '-map', '0:v', '-map', '1:a', *enc_args, '-shortest', '-movflags', '+faststart', dst], stdin=subprocess.PIPE)
    n = w * h * 3; cur, b = -1, None
    for i in range(NF):
        if i in NUEVOS: enc.stdin.write(nuevos(i).tobytes()); continue
        j = fuente(i)
        while cur < j:
            b = dec.stdout.read(n); cur += 1
            if len(b) < n: raise SystemExit(f'el video viejo se acabó en el cuadro {cur}')
        enc.stdin.write(b)
    dec.stdout.close()
    enc.stdin.close(); enc.wait(); dec.wait()

# audio nuevo (los stickers nuevos traen su «pop»)
wav = new_hd[:-4] + '_mix.wav'; reel.mix_audio(wav)
empalmar(old_hd, W, H, lambda i: NUEVOS[i], ['-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                                              '-c:a', 'aac', '-b:a', '256k'], new_hd, wav)
os.remove(wav); print('master HD listo', flush=True)

# escalado 4K solo de los cuadros nuevos (Real-ESRGAN x4, OpenVINO) → Lanczos a 2160x3840
import openvino as ov
from PIL import Image
core = ov.Core(); net = core.read_model(onnx); net.reshape([1, 3, H, W])
sr = core.compile_model(net, 'CPU', {'INFERENCE_PRECISION_HINT': 'bf16', 'PERFORMANCE_HINT': 'LATENCY'})
def a4k(i):
    r = sr((NUEVOS[i].astype(np.float32) / 255).transpose(2, 0, 1)[None])[0][0].transpose(1, 2, 0)
    return np.asarray(Image.fromarray((np.clip(r, 0, 1) * 255 + .5).astype(np.uint8)).resize((2160, 3840), Image.LANCZOS))
t0 = time.time(); k = [0]
def a4k_log(i):
    k[0] += 1
    if k[0] % 30 == 0: print(f'4K {k[0]}/{len(idx)} {(time.time() - t0) / k[0]:.2f}s/c', flush=True)
    return a4k(i)
empalmar(old_4k, 2160, 3840, a4k_log, ['-vf', 'hqdn3d=0:0:2:2,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
                                        '-maxrate', '28M', '-bufsize', '56M', '-profile:v', 'high', '-level', '5.1', '-c:a', 'copy'], new_4k, new_hd)
print('ok', new_4k)
