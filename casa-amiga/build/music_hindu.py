#!/usr/bin/env python3
"""Música de inspiración hindú (original, sintetizada): tanpura, bansuri, sitar y tabla suave.
Uso: DUR=33 python3 music_hindu.py salida.wav [variante]
Variantes: yaman (luminosa, por defecto) · bhairav (más mística)."""
import os, sys, numpy as np, wave

SR = 44100
DUR = float(os.environ.get('DUR', 33))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'hindu.wav'
VAR = sys.argv[2] if len(sys.argv) > 2 else 'yaman'
N = int(SR * DUR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

SA = 146.83  # Re (D3) como tónica
# intervalos (semitonos) desde Sa
RAGA = {'yaman': [0, 2, 4, 6, 7, 9, 11], 'bhairav': [0, 1, 4, 5, 7, 8, 11]}[VAR]
def hz(deg, octv=0):
    o, d = divmod(deg, 7)
    return SA * 2 ** ((RAGA[d] + 12 * (o + octv)) / 12)

def env(n, a, r):
    e = np.ones(n); a = max(1, int(a * SR)); r = max(1, int(r * SR))
    e[:a] = np.linspace(0, 1, a) ** 1.5
    e[-r:] *= np.linspace(1, 0, r) ** 2
    return e

L = np.zeros(N); R = np.zeros(N)
def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR)
    if i >= N: return
    sig = sig[:N - i]
    L[i:i + len(sig)] += sig * gain * (1 - pan) * 0.5 * 2 ** .5
    R[i:i + len(sig)] += sig * gain * (1 + pan) * 0.5 * 2 ** .5

# ---- Tanpura: Pa - Sa' - Sa' - Sa, cuerdas largas con armónicos brillantes (jawari)
def tanpura_string(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for k in range(1, 14):
        amp = (1 / k ** 0.9) * (1 + 0.6 * np.sin(2 * np.pi * (0.25 + 0.07 * k) * t + k))  # armónicos que "respiran"
        s += amp * np.sin(2 * np.pi * f * k * t * (1 + 0.0004 * k) + rng.uniform(0, 6))
    return s * np.exp(-t / 3.2) * env(n, 0.02, 0.6)
cycle = [hz(4, -1), hz(0), hz(0), hz(0, -1)]   # Pa bajo, Sa, Sa, Sa grave
step = 1.15; t = 0.0; k = 0
while t < DUR:
    add(tanpura_string(cycle[k % 4], 4.0), t, 0.055, pan=[-.3, .2, .3, -.1][k % 4]); t += step; k += 1

# ---- Bansuri (flauta de bambú): seno + soplo, vibrato lento, deslizamientos (meend)
def bansuri(notes, start):
    for (deg, octv, d, slide) in notes:
        n = int(d * SR); tt = np.arange(n) / SR
        f1 = hz(deg, octv); f0 = hz(slide, octv) if slide is not None else f1
        glide = np.clip(tt / 0.18, 0, 1); f = f0 + (f1 - f0) * (glide * glide * (3 - 2 * glide))
        vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * tt) * np.clip((tt - .35) / .4, 0, 1)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        tone = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
        breath = rng.normal(0, 1, n)
        for _ in range(3): breath = np.convolve(breath, np.ones(60) / 60, 'same')  # soplo suave, sin siseo
        breath = breath * 0.08 * np.sin(ph)
        add((tone + breath) * env(n, 0.12, min(0.5, d * 0.45)), start, 0.16, pan=0.12)
        start += d
    return start

# Frase (alap) — grados de la escala: 0=Sa 1=Re 2=Ga 3=Ma 4=Pa 5=Dha 6=Ni
PH1 = [(4, 0, 1.6, 3), (2, 0, 1.0, None), (3, 0, .7, None), (4, 0, 2.2, 5), (5, 0, .9, None), (4, 0, 1.0, None), (2, 0, 2.4, 1)]
PH2 = [(0, 1, 1.4, 6), (6, 0, .8, None), (5, 0, .9, None), (4, 0, 1.8, None), (3, 0, .7, None), (2, 0, 1.1, None), (1, 0, .8, None), (0, 0, 2.8, 1)]
PH3 = [(2, 0, .9, None), (4, 0, 1.2, None), (6, 0, 1.0, 5), (0, 1, 2.4, None), (6, 0, .8, None), (4, 0, 1.3, None), (2, 0, 1.0, None), (0, 0, 3.2, 1)]
t = 2.4
for ph in (PH1, PH2, PH3):
    t = bansuri(ph, t) + 0.6
    if t > DUR - 4: break

# ---- Sitar: pulsos punteados con cuerdas simpáticas (brillo metálico) — en los huecos
def sitar(f, dur=1.6):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = sum((1 / k ** 1.1) * np.sin(2 * np.pi * f * k * tt * (1 + 0.0009 * k)) * np.exp(-tt * (2.0 + 0.35 * k)) for k in range(1, 18))
    sym = sum(0.08 * np.sin(2 * np.pi * hz(d, 1) * tt) * np.exp(-tt * 0.9) for d in (0, 2, 4))
    buzz = np.tanh(3 * s) * 0.25
    return (s + buzz + sym) * env(n, 0.002, 0.4)
SIT = [(0, 0), (2, 0), (4, 0), (2, 0), (5, 0), (4, 0), (0, 1), (4, 0)]
for i, tt in enumerate(np.arange(1.0, DUR - 2, 2.3)):
    deg, o = SIT[i % len(SIT)]
    add(sitar(hz(deg, o)), tt, 0.07, pan=-0.35)
    if i % 2: add(sitar(hz(deg + 1 if deg < 6 else deg, o)), tt + 0.38, 0.045, pan=-0.35)

# ---- Tabla muy suave (keharwa 8 tiempos, ~84 BPM): dha ge na ti na ka dhi na
def tabla(kind):
    n = int(0.5 * SR); tt = np.arange(n) / SR
    if kind == 'ge':   # bayan, grave con "pitch bend"
        f = 95 * (1 + 0.5 * np.exp(-tt * 18)); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 7)
    elif kind == 'na':  # dayan resonante
        s = sum(np.sin(2 * np.pi * hz(0, 1) * m * tt) * np.exp(-tt * (9 + 4 * m)) for m in (1, 2, 3)) * 0.7
    else:               # ti/ka seco
        s = rng.normal(0, 1, n) * np.exp(-tt * 60) * 0.35 + np.sin(2 * np.pi * 620 * tt) * np.exp(-tt * 40) * 0.3
    return s
BOL = ['ge', 'ti', 'na', 'ka', 'na', 'ti', 'ge', 'na']
beat = 60 / 84; t = 6.0; i = 0
while t < DUR - 2.5:
    b = BOL[i % 8]
    add(tabla(b), t, 0.10 if b != 'ti' else 0.06, pan=0.25)
    if b == 'ge': add(tabla('na'), t, 0.05, pan=0.25)
    t += beat / 2; i += 1

# ---- Campanitas (ghungroo) en momentos clave
def bells(n=0.9):
    m = int(n * SR); tt = np.arange(m) / SR
    return sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5) for f in (3200, 4150, 5230)) * 0.2
for tb in (0.3, DUR * 0.48, DUR - 3.6):
    add(bells(), tb, 0.05, pan=0.4)

# ---- Reverb sencilla (eco + difusión) y salida suave
def reverb(x):
    y = x.copy()
    for d, g in ((0.031, .35), (0.047, .3), (0.073, .25), (0.11, .2), (0.17, .15), (0.23, .1)):
        k = int(d * SR); y[k:] += x[:-k] * g
    return y
L = reverb(L); R = reverb(R)
fade = np.ones(N); fi = int(1.2 * SR); fo = int(3.0 * SR)
fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo) ** 1.5
L *= fade; R *= fade
peak = max(np.abs(L).max(), np.abs(R).max()) or 1
st = (np.stack([L, R], 1) / peak * 0.85 * 32767).astype(np.int16)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print('ok', OUT, DUR, VAR)
