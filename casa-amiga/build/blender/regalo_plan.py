# Arma la voz de Gordo para «El regalo para quien le habla a sus plantas» y el plan de tiempos (frases, boca)
# que usan la escena 3D «regalo» (escena_regalo.py) y la página ca-regalo-plantas.html.
# La voz (Little Dude, ElevenLabs) se generó en UNA sola pasada; aquí solo se acomodan los silencios entre frases
# para que cada matera entre en un golpe de la música (75 bpm). No se toca el sonido de la voz.
# Uso: python3 regalo_plan.py   ->  blender/regalo_plan.json  ·  assets/voz-ca/gordo-regalo-voz.wav
import os, re, json, subprocess
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__)); VC = os.path.join(AQUI, '..', 'assets', 'voz-ca')
SR, FPS = 44100, 60
B0, P = 0.8533, 0.7997                     # golpes de musica-eleven-regalo-calma-voz.mp3 (librosa)
B = lambda n: B0 + n * P
C1, STEP = 7, 4                            # la 1.ª matera entra en el golpe 7; cada matera dura 4 golpes
F = B(C1 + 5 * STEP)                       # cierre

x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(VC, 'gordo-regalo-dude.mp3'), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                                 capture_output=True, check=True).stdout, dtype='<i2').astype(np.float32) / 32768
al = json.load(open(os.path.join(VC, 'gordo-regalo-dude.json')))['alignment']
ch = ''.join(al['characters']); st = al['character_start_times_seconds']; en = al['character_end_times_seconds']
fr = [(m.group(0), m.start(), m.end() - 1) for m in re.finditer(r'[¿¡]?[A-ZÁÉÍÓÚ][^.!?]*[.!?]', ch)]

# recorte de cada frase: entre el punto medio con la frase anterior y con la siguiente, quitando el silencio de los bordes
def rms_db(a, b):
    s = x[int(a * SR):int(b * SR)]
    return 20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-9)
seg = []
for k, (txt, i0, i1) in enumerate(fr):
    lo = 0.0 if k == 0 else (en[fr[k - 1][2]] + st[i0]) / 2
    hi = len(x) / SR if k == len(fr) - 1 else (en[i1] + st[fr[k + 1][1]]) / 2
    a = lo
    while a < hi and rms_db(a, a + .01) < -45: a += .005
    b = hi
    while b > a and rms_db(b - .01, b) < -45: b -= .005
    seg.append(dict(texto=txt, a=round(max(lo, a - .03), 3), b=round(min(hi, b + .05), 3), i0=i0, i1=i1))

# dónde va cada frase en el video
p = [0.30]
p.append(p[0] + (seg[0]['b'] - seg[0]['a']) + 0.30)                       # «¡Tengo el regalo perfecto!»
for k in range(5): p.append(B(C1 + k * STEP) + 0.25)                       # una frase por matera
p.append(F + 0.35)                                                         # «¿Cuál le regalas?»
p.append(p[-1] + (seg[7]['b'] - seg[7]['a']) + 0.18)                       # «¡Envíale este video!»
p.append(p[-1] + (seg[8]['b'] - seg[8]['a']) + 0.45)                       # «Te espero en Casa Amiga.»
for s, q in zip(seg, p): s['p'] = round(q, 3)
assert seg[1]['p'] + seg[1]['b'] - seg[1]['a'] < B(C1), 'el gancho no cabe antes de la 1.ª matera'
for k in range(2, 7): assert seg[k]['p'] + seg[k]['b'] - seg[k]['a'] < B(C1 + (k - 1) * STEP) + .05, seg[k]['texto']
dur = round(seg[-1]['p'] + seg[-1]['b'] - seg[-1]['a'] + 1.3, 2)

y = np.zeros(int(dur * SR)); fade = int(0.008 * SR)
for s in seg:
    q = x[int(s['a'] * SR):int(s['b'] * SR)].copy(); q[:fade] *= np.linspace(0, 1, fade); q[-fade:] *= np.linspace(1, 0, fade)
    i = int(s['p'] * SR); y[i:i + len(q)] += q[:len(y) - i]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', os.path.join(VC, 'gordo-regalo-voz.wav')],
               input=(np.clip(y, -1, 1) * 32767).astype('<i2').tobytes(), check=True)

# palabras con su tiempo en el video (para los subtítulos)
frases = []
for s in seg:
    sh = s['p'] - s['a']; ws = []; cur = ''; w0 = None
    for i in range(s['i0'], s['i1'] + 1):
        c = ch[i]
        if c == ' ':
            if cur: ws.append([cur, round(w0 + sh, 3), round(we + sh, 3)]); cur = ''
        else:
            if not cur: w0 = st[i]
            cur += c; we = en[i]
    if cur: ws.append([cur, round(w0 + sh, 3), round(we + sh, 3)])
    frases.append(dict(texto=s['texto'], t0=ws[0][1], t1=ws[-1][2], palabras=ws))

# boca: qué tan abierta en cada cuadro (0..1), según el volumen de la voz (igual que voz_plan.py)
n = int(round(dur * FPS)); w = int(SR / FPS)
rms = np.array([np.sqrt(np.mean(y[max(0, int((f + .5) / FPS * SR) - w // 2):int((f + .5) / FPS * SR) + w // 2] ** 2) + 1e-12) for f in range(n)])
ref = np.percentile(rms[rms > 0.01], 96)
raw = np.clip((np.clip(rms / ref, 0, 1) ** 0.8 - 0.10) / 0.90, 0, 1)
boca = np.zeros(n)
for f in range(1, n):
    k = 0.70 if raw[f] > boca[f - 1] else 0.50
    boca[f] = boca[f - 1] + (raw[f] - boca[f - 1]) * k
habla = np.zeros(n, dtype=int)
for f in frases: habla[int((f['t0'] - 0.03) * FPS):int((f['t1'] + 0.06) * FPS) + 1] = 1
boca *= habla
json.dump(dict(dur=dur, fps=FPS, B0=B0, P=P, C1=C1, STEP=STEP, fin=round(F, 3), frases=frases,
               boca=[round(float(v), 3) for v in boca], habla=[int(v) for v in habla]),
          open(os.path.join(AQUI, 'regalo_plan.json'), 'w'), ensure_ascii=False)
print('duración', dur, '· cierre', round(F, 2))
for f in frases: print(f"{f['t0']:6.2f} {f['t1']:6.2f}  {f['texto']}")
