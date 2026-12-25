# Cámara lenta suave con flujo óptico (DIS). Uso: lenta.py <entrada> <salida.mp4> <u0> <u1> <factor> [x,y,ancho,alto] [fps de entrada]   (factor 3 = tres veces más lento, sale a 30 fps)
import sys, subprocess as sp, numpy as np, cv2
e, o, a, b, k = sys.argv[1:6]; a, b, k = float(a), float(b), float(k); rec = sys.argv[6] if len(sys.argv) > 6 and sys.argv[6] else None; FE = sys.argv[7] if len(sys.argv) > 7 else '60'
vf = ['fps=' + FE] + ([f'crop={rec.split(",")[2]}:{rec.split(",")[3]}:{rec.split(",")[0]}:{rec.split(",")[1]}'] if rec else []) + ['scale=1080:1920:flags=lanczos', 'hqdn3d=2:2:4:4']
B = sp.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', e, '-vf', ','.join(vf), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE).stdout
FE = float(FE); F = np.frombuffer(B, np.uint8).reshape(-1, 1920, 1080, 3); N = len(F); q = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', o], stdin=sp.PIPE)
D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g = lambda f: cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (540, 960), interpolation=cv2.INTER_AREA)
yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32); last = None; M = int((N - 1) / FE * k * 30)
for n in range(M):
    p = n / 30 / k * FE; i = min(int(p), N - 2); r = p - i
    if i != last: A, C = g(F[i]), g(F[i + 1]); up = lambda f: cv2.resize(cv2.GaussianBlur(f, (0, 0), 2), (1080, 1920)) * 2; f1, f0 = up(D.calc(A, C, None)), up(D.calc(C, A, None)); last = i
    x = cv2.remap(F[i], xx - f1[..., 0] * r, yy - f1[..., 1] * r, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); y = cv2.remap(F[i + 1], xx - f0[..., 0] * (1 - r), yy - f0[..., 1] * (1 - r), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    q.stdin.write(cv2.addWeighted(x, 1 - r, y, r, 0).tobytes())
q.stdin.close(); q.wait(); print(o, N, '->', M)
