# Recorta la parte bonita del camino (bambú, árboles, cabaña) y borra el cono naranja cuadro a cuadro. Uso: camino.py <path.mp4> <salida.mp4> <u0> <u1> x0,y0,ancho,alto
import sys, subprocess as sp, numpy as np, cv2
e, o, a, b, r = sys.argv[1:6]; x, y, w, h = map(int, r.split(','))
p = sp.Popen(['ffmpeg', '-v', 'error', '-ss', a, '-t', str(float(b) - float(a)), '-i', e, '-vf', f'fps=30,crop={w}:{h}:{x}:{y}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE)
q = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', o], stdin=sp.PIPE)
while len(B := p.stdout.read(w * h * 3)) == w * h * 3:
    im = np.frombuffer(B, np.uint8).reshape(h, w, 3).copy(); s = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    m = ((s[..., 0] < 17) & (s[..., 1] > 140) & (s[..., 2] > 120)).astype(np.uint8); n, L, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        k = 1 + st[1:, 4].argmax()
        if st[k, 4] > 40:
            X, Y, WW, HH = st[k, :4]; g = 34; y0, y1, x0, x1 = max(0, Y - g), min(h, Y + HH + g), max(0, X - g), min(w, X + WW + g); M = np.zeros((h, w), np.uint8); M[y0:y1, x0:x1] = 255
            d = int(min(150, x0)); im = cv2.seamlessClone(im[y0:y1, x0 - d:x1 - d].copy(), im, np.full((y1 - y0, x1 - x0), 255, np.uint8), ((x0 + x1) // 2, (y0 + y1) // 2), cv2.NORMAL_CLONE)   # lo tapa con la mata de al lado
    q.stdin.write(im.tobytes())
q.stdin.close(); q.wait()
