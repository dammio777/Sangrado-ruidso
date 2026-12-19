# Utilidades comunes para la voz de Gordo «al natural»: la toma de ElevenLabs se usa ENTERA y seguida,
# tal como salió (una sola pasada). No se parte en frases ni se le meten silencios: es el video el que
# sigue a la voz. Lo único que se permite es (1) quitar el silencio de sobra al principio y al final y
# (2) si alguna pausa quedó más larga que `max_pausa`, acortarla por el centro del silencio (nunca se toca voz).
#
#   from voz_natural import cargar, buscar, boca_habla, guardar_wav
#   v = cargar('toma.mp3', 'toma.json', entrada=0.3, cola=1.2, max_pausa=0.6)
#   v['y']         muestras (float64, 44100 Hz, mono) ya con `entrada` s de silencio al inicio y `cola` al final
#   v['dur']       duración total en segundos
#   v['palabras']  [[texto, t0, t1], ...] en tiempos de la pista final
#   v['pausas']    [(t0, t1), ...] silencios entre palabras que quedaron (>= 0.12 s), en la pista final
#   cargar(..., ajustes={'también bailo': 0.8})  deja exactamente 0.8 s de silencio antes de esa frase
#   i = buscar(v['palabras'], 'me pongo feliz')   -> índice de la primera palabra de esa frase (sin importar signos)
import re, json, subprocess, unicodedata
import numpy as np

SR, FPS = 44100, 60
HOP, WIN = int(0.005 * SR), int(0.02 * SR)


def _env(x):
    return np.array([np.sqrt(np.mean(x[i:i + WIN] ** 2)) for i in range(0, max(1, len(x) - WIN), HOP)])


def norm(s):
    """minúsculas, sin tildes ni signos: para comparar palabras."""
    s = unicodedata.normalize('NFD', s.lower())
    return re.sub(r'[^a-z0-9ñ]', '', ''.join(c for c in s if unicodedata.category(c) != 'Mn' or c == '\u0303'))


def palabras_de(al):
    """Palabras [texto, t0, t1] a partir de la alineación por caracteres de ElevenLabs. Ignora etiquetas [así]."""
    ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    out, cur, t0, t1, dentro = [], '', None, None, False
    for c, a, b in zip(ch, st, en):
        if c == '[':
            dentro = True
        if dentro:
            if c == ']':
                dentro = False
            continue
        if c.isspace():
            if cur:
                out.append([cur, a if t0 is None else t0, t1]); cur = ''; t0 = None
        else:
            if not cur:
                t0 = a
            cur += c; t1 = b
    if cur:
        out.append([cur, t0, t1])
    return [w for w in out if norm(w[0])]


def cargar(mp3, jal, entrada=0.3, cola=1.2, max_pausa=None, ajustes=None):
    """ajustes: {'frase': segundos} -> deja EXACTAMENTE ese silencio antes de esa frase (acorta o alarga el silencio
    natural por su centro; sirve para darle a Gordo un momentico para actuar). Úsese con moderación."""
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True, check=True).stdout, dtype=np.float32).astype(np.float64)
    d = json.load(open(jal))
    al = d.get('alignment', d)
    W = palabras_de(al)
    env = _env(x)
    umbral = max(0.006, 0.04 * np.percentile(env, 95))
    callado = env < umbral
    # tramos callados (en segundos) de al menos 0.12 s
    sil, i = [], 0
    while i < len(callado):
        if callado[i]:
            j = i
            while j < len(callado) and callado[j]:
                j += 1
            a, b = i * HOP / SR + WIN / SR / 2, (j - 1) * HOP / SR + WIN / SR / 2
            if b - a >= 0.12:
                sil.append((a, b))
            i = j
        else:
            i += 1
    fin = len(x) / SR
    ini_voz = sil[0][1] if sil and sil[0][0] < 0.03 else 0.0
    fin_voz = sil[-1][0] if sil and sil[-1][1] > fin - 0.05 else fin
    a0 = max(0.0, ini_voz - 0.03)
    b0 = min(fin, fin_voz + 0.15)
    sil = [(a, b) for a, b in sil if a > a0 and b < b0]
    # cuánto debe durar cada silencio
    meta = [min(b - a, max_pausa) if max_pausa else b - a for a, b in sil]
    for frase, seg in (ajustes or {}).items():
        t = W[buscar(W, frase)][1]                               # inicio de la frase en la toma original
        k = min(range(len(sil)), key=lambda k: abs(sil[k][1] - t))
        assert abs(sil[k][1] - t) < 0.35, 'no hay silencio antes de: ' + frase
        meta[k] = seg
    # se arma la pista por trozos: (inicio en la toma, fin en la toma, inicio en la pista final)
    f = int(0.004 * SR)
    partes, trozos, pos, dst = [], [], a0, entrada
    for (a, b), m in list(zip(sil, meta)) + [((b0, b0), 0.0)]:
        c = (a + b) / 2
        corte0, corte1 = (c - (b - a - m) / 2, c + (b - a - m) / 2) if m < b - a else (c, c)
        if (a, b) == (b0, b0):
            corte0 = corte1 = b0
        t = x[int(pos * SR):int(corte0 * SR)].copy()
        if len(t) > 2 * f:
            t[:f] *= np.linspace(0, 1, f); t[-f:] *= np.linspace(1, 0, f)
        partes.append((pos, corte0, dst)); trozos.append(t)
        dst += len(t) / SR
        if m > b - a:                                            # silencio añadido en el centro del silencio natural
            z = np.zeros(int((m - (b - a)) * SR)); trozos.append(z); dst += len(z) / SR
        pos = corte1
    y = np.concatenate([np.zeros(int(entrada * SR))] + trozos + [np.zeros(int(cola * SR))])
    dur = len(y) / SR

    def mapa(t):
        """tiempo de la toma original -> tiempo en la pista final."""
        for p0, p1, d0 in reversed(partes):
            if t >= p0:
                return d0 + min(t, p1) - p0
        return entrada

    pal = [[w, round(mapa(t0), 3), round(mapa(t1), 3)] for w, t0, t1 in W]
    pausas = [(round(mapa(a), 3), round(mapa(a) + m, 3)) for (a, b), m in zip(sil, meta)]
    return dict(y=y, dur=dur, palabras=pal, pausas=pausas, texto=d.get('text', ''.join(al['characters'])), umbral=umbral)


def buscar(palabras, frase, desde=0):
    """Índice de la primera palabra de `frase` dentro de `palabras` (ignora mayúsculas, tildes y signos)."""
    obj = [norm(p) for p in frase.split() if norm(p)]
    pn = [norm(p[0]) for p in palabras]
    for i in range(desde, len(pn) - len(obj) + 1):
        if pn[i:i + len(obj)] == obj:
            return i
    raise KeyError('no encuentro en la voz: ' + frase)


def tiempo(palabras, frase, desde=0, fin=False):
    """Segundo en que empieza `frase` (o en que termina su última palabra si fin=True)."""
    i = buscar(palabras, frase, desde)
    n = len([p for p in frase.split() if norm(p)])
    return palabras[i + n - 1][2] if fin else palabras[i][1]


def boca_habla(y, dur, palabras, fps=FPS):
    """Boca (0..1 por cuadro, según el volumen de la voz) y habla (0/1 por cuadro). Igual que los planes anteriores."""
    n = int(round(dur * fps)); w = int(SR / fps)
    rms = np.array([np.sqrt(np.mean(y[max(0, int((f + .5) / fps * SR) - w // 2):int((f + .5) / fps * SR) + w // 2] ** 2) + 1e-12)
                    if int((f + .5) / fps * SR) + w // 2 <= len(y) + w else 0.0 for f in range(n)])
    rms = np.nan_to_num(rms)
    ref = np.percentile(rms[rms > 0.008], 96)
    raw = np.clip((np.clip(rms / ref, 0, 1) ** 0.8 - 0.10) / 0.90, 0, 1)
    boca = np.zeros(n)
    for f in range(1, n):
        k = 0.70 if raw[f] > boca[f - 1] else 0.50
        boca[f] = boca[f - 1] + (raw[f] - boca[f - 1]) * k
    habla = np.zeros(n, dtype=int)
    for _, t0, t1 in palabras:
        habla[max(0, int((t0 - 0.03) * fps)):int((t1 + 0.06) * fps) + 1] = 1
    boca *= habla
    return [round(float(v), 3) for v in boca], [int(v) for v in habla]


def guardar_wav(y, ruta):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', ruta],
                   input=(np.clip(y, -1, 1) * 32767).astype('<i2').tobytes(), check=True)


if __name__ == '__main__':
    import sys
    v = cargar(sys.argv[1], sys.argv[2], max_pausa=float(sys.argv[3]) if len(sys.argv) > 3 else None)
    print('dur %.2f · %d palabras' % (v['dur'], len(v['palabras'])))
    print('pausas:', ' '.join('%.2f' % (b - a) for a, b in v['pausas']))
    print(' '.join('%s@%.2f' % (w, t) for w, t, _ in v['palabras']))
