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
 'cafe': {   # música: musica-eleven-regalo-calma.mp3 desde 9,24 s (acorde final en 19,12 s)
  'lines': [['Cuando Santa Elena', 0], ['amanece con', .5], ['frío y neblina', 1.0]],
  'out': 4.5,
  'paren': ['(nada como un café de montaña)', 4.55],
  'fin': 9.88, 'tail': 3.2, 'size': 124, 'dim': .6,
  'music': ['voz-ca/musica-eleven-regalo-calma.mp3', 9.24],
  'shots': [
    ['foto', 'cafe-cabana', 0, 1.6],
    ['clip', 'c-cafe', 1.6, 3.1],
    ['foto', 'cafe-montana-1', 3.1, 4.5],
    ['foto', 'cafe-moka', 4.5, 5.9],
    ['foto', 'cafe-montana-moka', 5.9, 7.3],
    ['foto', 'cafe-montana-2', 7.3, 8.6],
    ['clip', 'c-llegada', 8.6, 9.88, {'off': 3.6}],
    ['foto', 'cafe', 9.88, 99],
  ]},
 'cosmetica': {   # música: musica-eleven-historia.mp3 desde 17,82 s (acorde final en 28,13 s)
  'lines': [['Mi rutina de', 0], ['autocuidado', .5], ['ahora es local', 1.0]],
  'out': 4.6,
  'paren': ['(cosmética natural en Casa Amiga)', 4.65],
  'fin': 10.31, 'tail': 3.2, 'dim': 1,
  'music': ['voz-ca/musica-eleven-historia.mp3', 17.82],
  'shots': [
    ['foto', 'alima-set', 0, 1.7],
    ['clip', 'c-hizca', 1.7, 3.2],
    ['foto', 'alima-frascos', 3.2, 4.6],
    ['foto', 'hizca-frascos', 4.6, 6.0],
    ['foto', 'alima-11', 6.0, 7.4],
    ['foto', 'hizca', 7.4, 8.8],
    ['clip', 'c-llegada', 8.8, 10.31, {'off': 3.6}],
    ['foto', 'alima-set', 10.31, 99],
  ]},
 'retratos': {   # música: musica-eleven-regalo-calma-voz.mp3 desde 16,84 s (acorde final en 26,41 s)
  'lines': [['Tu mascota', 0], ['convertida en', .5], ['obra de arte', 1.0]],
  'out': 4.4,
  'paren': ['(comenta RETRATO y te contamos cómo)', 4.45],
  'fin': 9.57, 'tail': 3.2, 'dim': 1,
  'music': ['voz-ca/musica-eleven-regalo-calma-voz.mp3', 16.84],
  'shots': [
    ['foto', 'retrato-pastor', 0, 1.6],
    ['foto', 'retratos-pared', 1.6, 3.0],
    ['foto', 'retrato-bulldog', 3.0, 4.4],
    ['foto', 'retrato-husky', 4.4, 5.8],
    ['foto', 'retratos', 5.8, 7.2, {'fx': 'brightness(1.18)'}],
    ['foto', 'retratos-2', 7.2, 8.4, {'fx': 'brightness(1.18)'}],
    ['clip', 'c-letrero', 8.4, 9.57, {'off': 1.3, 'fx': CLARO, 'z0': 1.42, 'z1': 1.34, 'orig': '58% 42%'}],
    ['foto', 'retratos-pared', 9.57, 99],
  ]},
}
tpl = open(f'{B}/ca-org.tpl.html', encoding='utf-8').read()
only = os.environ.get('ONLY')
for name, v in V.items():
    if only and name not in only.split(','): continue
    clips = sorted({s[1] for s in v['shots'] if s[0] == 'clip'})
    N = {c: len(os.listdir(f'{B}/assets/s5/clips/{c}')) for c in clips}
    data = {'FIN': v['fin'], 'LINES': v['lines'], 'OUT': v['out'], 'PAREN': v['paren'], 'SH': v['shots'], 'N': N, 'SIZE': v.get('size'), 'TAIL': v.get('tail'), 'DIM': v.get('dim')}
    html = tpl.replace('/*DATA*/', 'const DATA = ' + json.dumps(data, ensure_ascii=False) + ';')
    open(f'{B}/ca-org-{name}.html', 'w', encoding='utf-8').write(html)
    print(name, 'FIN', v['fin'], 'DUR', round(v['fin'] + (v.get('tail') or 3.4), 2), N)
