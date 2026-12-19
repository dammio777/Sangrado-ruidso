# Junta los meta-*.json que deja anim.py en un solo meta.js para las páginas HTML.
# Uso: python3 meta.py <carpeta de cuadros> [fps=60]
# Deja window.G3D = {fps, m:[[cabezaX, cabezaY, pisoX, pisoY, hayCuadro], ...]} (posiciones en px de 1080x1920).
import sys, os, json, glob

d = sys.argv[1]
fps = float(sys.argv[2]) if len(sys.argv) > 2 else 60
meta = {}
for f in glob.glob(os.path.join(d, 'meta-*.json')):
    meta.update({int(k): v for k, v in json.load(open(f)).items()})
n = max(meta) + 1
rows = []
for i in range(n):
    m = meta.get(i)
    ok = 1 if any(os.path.exists(p) and os.path.getsize(p) > 1000 for p in (os.path.join(d, f'f{i:05d}.png'), os.path.join(d, f'f{i:05d}.webp'))) else 0
    rows.append(m['cabeza'] + m['piso'] + [ok] if m else None)
ext = 'webp' if glob.glob(os.path.join(d, 'f*.webp')) else 'png'
open(os.path.join(d, 'meta.js'), 'w').write('window.G3D=' + json.dumps(dict(fps=fps, ext=ext, m=rows), separators=(',', ':')) + ';\n')
print(n, 'cuadros,', sum(1 for r in rows if r and r[4]), 'con imagen,', sum(1 for r in rows if r is None), 'sin datos')
