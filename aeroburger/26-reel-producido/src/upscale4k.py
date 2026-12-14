"""Upscale del reel terminado a 4K vertical (2160x3840): Real-ESRGAN compacto x4 sobre el master 1080 (OpenVINO bf16) → Lanczos a 2160.
Uso: python3 upscale4k.py modelo.onnx master.mp4 salida.mp4"""
import sys, subprocess, time, numpy as np, openvino as ov
from PIL import Image
m, src, dst = sys.argv[1:4]; w, h, W, H = 1080, 1920, 2160, 3840
core = ov.Core(); net = core.read_model(m); net.reshape([1, 3, h, w])
s = core.compile_model(net, 'CPU', {'INFERENCE_PRECISION_HINT': 'bf16', 'PERFORMANCE_HINT': 'LATENCY'})
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-i', src, '-map', '0:v', '-map', '1:a', '-c:a', 'copy', '-vf', 'hqdn3d=0:0:2:2,format=yuv420p',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-maxrate', '28M', '-bufsize', '56M', '-profile:v', 'high',
                        '-level', '5.1', '-movflags', '+faststart', dst], stdin=subprocess.PIPE)
n, t0 = 0, time.time()
while (b := dec.stdout.read(w * h * 3)) and len(b) == w * h * 3:
    x = np.frombuffer(b, np.uint8).reshape(h, w, 3).astype(np.float32) / 255
    r = s(x.transpose(2, 0, 1)[None])[0][0].transpose(1, 2, 0)
    enc.stdin.write(Image.fromarray((np.clip(r, 0, 1) * 255 + .5).astype(np.uint8)).resize((W, H), Image.LANCZOS).tobytes()); n += 1
    if n % 30 == 0: print(f'{n} cuadros {(time.time() - t0) / n:.2f}s/c', flush=True)
enc.stdin.close(); enc.wait(); print('ok', dst)
