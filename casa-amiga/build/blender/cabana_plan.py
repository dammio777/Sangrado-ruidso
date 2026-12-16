# Plan de la escena 3D «cabana» (Gordo narra «La cabaña escondida», ca-escondida.html): tramos de animación y boca.
# Voz: assets/voz-ca/gordo-escondida-voz.wav (Leo, con 0.35 s de silencio al inicio) · palabras: gordo-escondida-leo-palabras.json
# Uso: python3 cabana_plan.py  ->  blender/cabana_plan.json
import os, json, subprocess
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); VC = os.path.join(AQUI, '..', 'assets', 'voz-ca')
SR, FPS, V0, DUR = 44100, 60, 0.35, 17.2
y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(VC, 'gordo-escondida-voz.wav'), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                                 capture_output=True, check=True).stdout, dtype='<i2').astype(np.float32) / 32768
y = np.concatenate([y, np.zeros(max(0, int(DUR * SR) - len(y)))])   # la voz termina antes que el video
W = [[w, a + V0, b + V0] for w, a, b in json.load(open(os.path.join(VC, 'gordo-escondida-leo-palabras.json')))]
W[32][2] = 11.86 + V0                                     # «diseño.» (igual que en la página)
tw = lambda i: W[i][1]
# cortes de la página
T_RUTA, T_LETRERO, T_CAMINO, T_CABANA = tw(9) - .12, tw(13) - .1, tw(16) - .12, tw(24) - .05
T_ARTE, T_GORDO, T_FIN = tw(27) - .1, tw(33) - .1, tw(38) - .14
TR = [[0.0, 'saluda'], [T_RUTA, 'parado'], [T_LETRERO + .15, 'sorpresa'], [T_CAMINO + .1, 'parado'], [T_CABANA + .1, 'feliz'],
      [T_ARTE, 'piensa'], [T_ARTE + (T_GORDO - T_ARTE) * 2 / 3, 'guino'], [T_GORDO, 'saluda'], [T_FIN + .15, 'saluda']]
# frases (para saber cuándo habla)
fr = []; cur = None
for w in W:
    if cur is None: cur = [w[1], w[2]]
    cur[1] = w[2]
    if w[0][-1] in '.,:!': fr.append(cur); cur = None
if cur: fr.append(cur)
n = int(round(DUR * FPS)); win = int(SR / FPS)
rms = np.array([np.sqrt(np.mean(y[max(0, int((f + .5) / FPS * SR) - win // 2):int((f + .5) / FPS * SR) + win // 2] ** 2) + 1e-12) for f in range(n)])
ref = np.percentile(rms[rms > 0.01], 96)
raw = np.clip((np.clip(rms / ref, 0, 1) ** 0.8 - 0.10) / 0.90, 0, 1)
boca = np.zeros(n)
for f in range(1, n):
    k = 0.70 if raw[f] > boca[f - 1] else 0.50
    boca[f] = boca[f - 1] + (raw[f] - boca[f - 1]) * k
habla = np.zeros(n, dtype=int)
for a, b in fr: habla[int((a - 0.03) * FPS):int((b + 0.06) * FPS) + 1] = 1
boca *= habla
json.dump(dict(dur=DUR, fps=FPS, tramos=[[round(a, 3), s] for a, s in TR], boca=[round(float(v), 3) for v in boca], habla=[int(v) for v in habla]),
          open(os.path.join(AQUI, 'cabana_plan.json'), 'w'))
print('tramos', [[round(a, 2), s] for a, s in TR]); print('frases', len(fr), 'cuadros hablando', int(habla.sum()))
