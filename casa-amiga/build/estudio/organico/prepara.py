# Saca el video corto que viene escondido dentro de una «foto en movimiento» y lo deja grande y nítido (Real-ESRGAN x4v3 en OpenVINO).
# Uso: python3 prepara.py <foto.jpg> <modelo.onnx> <salida sin extensión>   → deja <salida>.mp4 (1584x2112, un cuadro por cuadro original) y <salida>.json (segundo de cada cuadro)
import sys, json, subprocess as sp, numpy as np, cv2, openvino as ov
foto, modelo, sal = sys.argv[1:4]; b = open(foto, 'rb').read(); i = b.find(b'ftyp'); assert i > 0, 'esta foto no trae video'
open(sal + '-crudo.mp4', 'wb').write(b[i - 4:]); src = sal + '-crudo.mp4'
pts = [float(x.strip(',')) for x in sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'frame=pts_time', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.split() if x.strip(',')]
raw = sp.run(['ffmpeg', '-v', 'error', '-i', src, '-fps_mode', 'passthrough', '-vf', 'hqdn3d=1.5:1.5:4:4', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE).stdout
w, h = (720, 960); F = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3); n = min(len(F), len(pts)); W, H = 1584, 2112
c = ov.Core(); m = c.read_model(modelo); m.reshape([1, 3, h, w]); net = c.compile_model(m, 'CPU', {'PERFORMANCE_HINT': 'LATENCY', 'INFERENCE_NUM_THREADS': 2})
o = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '8', '-preset', 'veryfast', '-threads', '2', '-pix_fmt', 'yuv420p', sal + '.mp4'], stdin=sp.PIPE)
for f in F[:n]:
    y = net((f[..., ::-1].astype(np.float32) / 255).transpose(2, 0, 1)[None].copy())[0][0].transpose(1, 2, 0)[..., ::-1]
    a = cv2.resize(np.clip(y, 0, 1).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA); q = cv2.resize(f.astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_CUBIC)
    o.stdin.write(np.clip((a * .75 + q * .25) * 255, 0, 255).astype(np.uint8).tobytes())     # 75 % red + 25 % original: nítido sin verse plástico
o.stdin.close(); o.wait(); json.dump(pts[:n], open(sal + '.json', 'w')); print(sal, n, 'cuadros', round(pts[n - 1], 2), 's')
