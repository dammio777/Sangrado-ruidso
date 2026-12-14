"""Quita eco de una voz: WPE (dereverberación lineal, pip install nara_wpe) + expansor de colas. Uso: dereverb.py entrada salida.wav [taps] [delay]"""
import sys, subprocess, numpy as np
from nara_wpe.wpe import wpe
from nara_wpe.utils import stft, istft
src, dst = sys.argv[1], sys.argv[2]; taps = int(sys.argv[3]) if len(sys.argv) > 3 else 10; delay = int(sys.argv[4]) if len(sys.argv) > 4 else 3
SR = 44100
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(np.float64)
Y = stft(x[None], size=1024, shift=256).transpose(2, 0, 1)            # (F, D, T)
Z = wpe(Y, taps=taps, delay=delay, iterations=5, statistics_mode='full').transpose(1, 2, 0)
y = istft(Z, size=1024, shift=256)[0][:len(x)]
y = y / (np.abs(y).max() + 1e-9) * 0.89
# expansor: atenúa lo que cae >18 dB por debajo de la envolvente reciente (colas de eco), ataque rápido
fr = 220; n = len(y) // fr; e = 10 * np.log10((y[:n * fr].reshape(n, fr) ** 2).mean(1) + 1e-12)
peak = np.copy(e)
for i in range(1, n): peak[i] = max(e[i], peak[i - 1] - 0.6)               # envolvente de picos con caída lenta (~120 dB/s)
over = np.clip((peak - e) - 14, 0, None); g_db = -np.clip(over * 1.2, 0, 24)
g = 10 ** (np.repeat(g_db, fr) / 20); g = np.convolve(np.pad(g, (0, len(y) - len(g)), mode='edge'), np.ones(132) / 132, 'same')
y = (y * g).astype(np.float32)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', dst], input=y.tobytes(), check=True)
print('ok', dst)
