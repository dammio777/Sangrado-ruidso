# Casa Amiga · render de un afiche ilustrado en loop + sonido (música suave y ambiente sintetizado).
# Uso: python3 hacer.py pagina.html salida.mp4 [--textos textos.js] [--musica pista.mp3] [--off 0] [--dur 15] [--fps 60]
# Ambiente: pajaritos de mañana, viento suave, grillos de noche (todo sintetizado, sin derechos).
import sys, os, subprocess as sp, argparse, math
import numpy as np, soundfile as sf
ap = argparse.ArgumentParser()
ap.add_argument('pagina'); ap.add_argument('salida')
ap.add_argument('--textos'); ap.add_argument('--musica', default=os.path.join(os.path.dirname(__file__), '../../assets/voz-ca/musica-eleven-regalo-calma-voz.mp3'))
ap.add_argument('--off', type=float, default=0.0); ap.add_argument('--dur', type=float, default=15.0); ap.add_argument('--fps', type=int, default=60)
ap.add_argument('--mus', type=float, default=1.0, help='volumen relativo de la música')
ap.add_argument('--noche', default='9.0,13.6', help='inicio,fin de la noche (grillos)')
a = ap.parse_args()
B = os.path.dirname(os.path.abspath(__file__))
SR = 48000; N = int(a.dur * SR); t = np.arange(N) / SR
r = np.random.default_rng(11)

def banda(x, f0, f1):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); X[(fr < f0) | (fr > f1)] = 0
    return np.fft.irfft(X, len(x)).astype(np.float32)
def env(a0, a1, b0, b1):  # sube entre a0-a1, baja entre b0-b1
    return np.clip((t - a0) / max(1e-3, a1 - a0), 0, 1) * np.clip((b1 - t) / max(1e-3, b1 - b0), 0, 1)

n0, n1 = map(float, a.noche.split(','))
# viento: ruido grave que respira
viento = banda(r.standard_normal(N), 120, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 7.3)) * 0.05
# pajaritos de mañana (trinos con barrido de frecuencia)
pajaros = np.zeros(N, np.float32)
for c in np.concatenate([np.sort(r.uniform(0.2, 4.6, 9)), np.sort(r.uniform(13.9, a.dur - .3, 3))]):
    f0 = r.uniform(2600, 4200); n = r.integers(2, 5)
    for k in range(n):
        st = c + k * r.uniform(.09, .14); d = r.uniform(.05, .11); i0 = int(st * SR); m = int(d * SR)
        if i0 + m >= N: break
        u = np.arange(m) / SR
        f = f0 * (1 + .35 * np.sin(np.pi * u / d)) + r.uniform(-200, 200)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u / d) ** 2
        pajaros[i0:i0 + m] += x * r.uniform(.04, .08)
# grillos de noche: pulsos a ~4.6 kHz en ráfagas
gr = np.sin(2 * np.pi * 4600 * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 28 * t))) * (np.sin(2 * np.pi * 2.1 * t) > .2)
gr2 = np.sin(2 * np.pi * 4100 * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 31 * t + 1))) * (np.sin(2 * np.pi * 1.7 * t + 2) > .35)
grillos = (gr * .016 + gr2 * .012) * env(n0, n0 + 1.0, n1 - .8, n1)
amb = viento + pajaros + grillos.astype(np.float32)
# música suave, con fundidos que permiten loop
m = sp.run(['ffmpeg', '-v', 'error', '-ss', str(a.off), '-t', str(a.dur), '-i', a.musica, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], stdout=sp.PIPE).stdout
mus = np.frombuffer(m, np.float32).copy(); mus = np.pad(mus, (0, max(0, N - len(mus))))[:N]
mus *= np.clip(t / .6, 0, 1) * np.clip((a.dur - t) / 1.4, 0, 1) * a.mus
mono = mus * .9 + amb
est = np.stack([mono + .3 * pajaros * np.sin(t * 3), mono - .3 * pajaros * np.sin(t * 3)], 1)
wav = a.salida + '.wav'; sf.write(wav, est, SR, subtype='FLOAT')

cmd_node = ['node', os.path.join(B, 'render.js'), a.pagina, str(a.fps), str(a.dur)] + ([a.textos] if a.textos else [])
nodo = sp.Popen(cmd_node, stdout=sp.PIPE)
ff = sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(a.fps), '-c:v', 'png', '-i', '-', '-i', wav,
             '-vf', 'noise=c0s=7:c0f=t,format=yuv420p', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000',
             '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-profile:v', 'high', '-r', str(a.fps),
             '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', a.salida], stdin=nodo.stdout)
nodo.wait(); os.remove(wav)
print('listo', a.salida)
