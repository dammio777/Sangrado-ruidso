# Cortes al ritmo: rejilla(pista, t0, fase) devuelve la entrada exacta de la canción y una función pulso(n) = segundo del video del pulso n.
import json, os, numpy as np
S = os.environ.get('TOMAS', '/tmp/claude-0/s/793906176791/scratchpad') ; V = S + '/vivas'
B = os.path.dirname(os.path.abspath(__file__)); VC = os.path.join(B, '../../../assets/voz-ca/'); CAN = os.environ.get('CANCIONES', S + '/mus/')
def rejilla(pista, t0, fase=0):
    b = np.array(json.load(open(f'{S}/mus/{pista}.json'))); i = np.arange(len(b)); ok = (b >= t0 - .5) & (b < t0 + 16); m, c = np.polyfit(i[ok], b[ok], 1)   # tempo parejo por regresión
    k = next(j for j in i[ok] if j % 4 == fase and b[j] >= t0 - .25); e = m * k + c
    return e - .02, lambda n: round(n * m * 30) / 30
