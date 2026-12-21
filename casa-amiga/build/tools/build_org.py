# Genera ca-org-<nombre>.html desde ca-org.tpl.html (estilo orgánico: frase grande Bebas Neue + paréntesis, sin voz)
# Las frases son propuestas: confirmar con la dueña antes de publicar.
# Uso: python3 tools/build_org.py            (ONLY=domingo para uno solo)
import json, os
B = os.path.join(os.path.dirname(__file__), '..')
CLARO = 'brightness(1.2) contrast(1.04)'
V = {
 'domingo': {
  'lines': [['Mi plan favorito', 0], ['del domingo es', .5], ['perderme en', 1.0], ['Santa Elena', 1.45]],
  'out': 4.5,
  'paren': ['(y terminar siempre en Casa Amiga)', 4.55],
  'fin': 10.4,     # acorde final de la música de Eleven (musica-eleven-org-domingo.mp3, recortada desde 1,40 s)
  'tail': 2.9,
  'shots': [
    ['clip', 'c-ruta-1', 0, 1.5],
    ['clip', 'c-ruta-2', 1.5, 3.0, {'off': 1.0}],
    ['clip', 'c-camino', 3.0, 4.5, {'off': 1.0}],
    ['clip', 'c-letrero', 4.5, 6.0, {'off': 1.3, 'fx': CLARO, 'z0': 1.42, 'z1': 1.34, 'orig': '58% 42%'}],
    ['clip', 'c-llegada', 6.0, 7.6, {'off': 3.6}],
    ['clip', 'c-cafe', 7.6, 8.6],
    ['clip', 'c-buda', 8.6, 9.5],
    ['clip', 'c-yoda', 9.5, 10.4],
    ['foto', 'cafe-matera', 10.4, 99],
  ]},
}
tpl = open(f'{B}/ca-org.tpl.html', encoding='utf-8').read()
only = os.environ.get('ONLY')
for name, v in V.items():
    if only and name not in only.split(','): continue
    clips = sorted({s[1] for s in v['shots'] if s[0] == 'clip'})
    N = {c: len(os.listdir(f'{B}/assets/s5/clips/{c}')) for c in clips}
    data = {'FIN': v['fin'], 'LINES': v['lines'], 'OUT': v['out'], 'PAREN': v['paren'], 'SH': v['shots'], 'N': N, 'SIZE': v.get('size'), 'TAIL': v.get('tail')}
    html = tpl.replace('/*DATA*/', 'const DATA = ' + json.dumps(data, ensure_ascii=False) + ';')
    open(f'{B}/ca-org-{name}.html', 'w', encoding='utf-8').write(html)
    print(name, 'FIN', v['fin'], 'DUR', round(v['fin'] + (v.get('tail') or 3.4), 2), N)
