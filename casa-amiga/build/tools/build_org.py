# Genera ca-org-<nombre>.html desde ca-org.tpl.html (estilo orgánico: frase grande Bebas Neue + paréntesis, sin voz)
# Las frases son propuestas: confirmar con la dueña antes de publicar.
# Uso: python3 tools/build_org.py            (ONLY=domingo para uno solo)
import json, os
B = os.path.join(os.path.dirname(__file__), '..')
CLARO = 'brightness(1.2) contrast(1.04)'
V = {
 'domingo': {
  'lines': [['Mi plan favorito', 0], ['del domingo es', .55], ['perderme en', 1.1], ['Santa Elena', 1.6]],
  'out': 5.0,
  'paren': ['(y terminar siempre en Casa Amiga)', 5.05],
  'fin': 11.6,
  'shots': [
    ['clip', 'c-ruta-1', 0, 1.7],
    ['clip', 'c-ruta-2', 1.7, 3.3, {'off': 1.0}],
    ['clip', 'c-camino', 3.3, 5.0, {'off': 1.0}],
    ['clip', 'c-letrero', 5.0, 6.6, {'off': 1.3, 'fx': CLARO, 'z0': 1.42, 'z1': 1.34, 'orig': '58% 42%'}],
    ['clip', 'c-llegada', 6.6, 8.4, {'off': 3.6}],
    ['clip', 'c-cafe', 8.4, 9.6],
    ['clip', 'c-buda', 9.6, 10.6],
    ['clip', 'c-yoda', 10.6, 11.6],
    ['foto', 'cafe-matera', 11.6, 99],
  ]},
}
tpl = open(f'{B}/ca-org.tpl.html', encoding='utf-8').read()
only = os.environ.get('ONLY')
for name, v in V.items():
    if only and name not in only.split(','): continue
    clips = sorted({s[1] for s in v['shots'] if s[0] == 'clip'})
    N = {c: len(os.listdir(f'{B}/assets/s5/clips/{c}')) for c in clips}
    data = {'FIN': v['fin'], 'LINES': v['lines'], 'OUT': v['out'], 'PAREN': v['paren'], 'SH': v['shots'], 'N': N, 'SIZE': v.get('size')}
    html = tpl.replace('/*DATA*/', 'const DATA = ' + json.dumps(data, ensure_ascii=False) + ';')
    open(f'{B}/ca-org-{name}.html', 'w', encoding='utf-8').write(html)
    print(name, 'FIN', v['fin'], 'DUR', round(v['fin'] + 3.4, 2), N)
