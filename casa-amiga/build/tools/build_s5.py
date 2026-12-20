# Genera ca-s5-joya.html, ca-s5-regalos.html y ca-s5-materas.html desde ca-s5.tpl.html
# Subtítulos: tiempos reales de cada palabra (ElevenLabs with-timestamps, assets/s5/lina-*-words.json)
# Uso: python3 tools/build_s5.py
import json, os
B = os.path.join(os.path.dirname(__file__), '..')
VO = 0.30   # la voz entra 0,3 s después del cuadro 0 (el gancho ya se lee desde el cuadro 0)

V = {
 'joya': {
  'blocks': [(6, '🌿'), (3, ''), (3, ''), (5, ''), (4, ''), (2, '🏡'), (6, '🎨'), (5, ''), (3, ''), (3, '🔖'), (4, '✨')],
  'cta': '🔖 Guárdalo para tu próximo plan',
  'shots': [
    ['clip', 'c-llegada', 0, 2.3, {'off': 3.6}],
    ['clip', 'c-ruta-1', 2.3, 3.65],
    ['clip', 'c-letrero', 3.65, 4.9, {'off': 1.2, 'fx': 'brightness(1.2) contrast(1.04)'}],
    ['clip', 'c-camino', 4.9, 6.4, {'off': 1.0}],
    ['clip', 'c-llegada', 6.4, 8.4],
    ['cardclip', 'c-gatos', 8.4, 9.3, {'tall': 1}],
    ['card', 'libro', 9.3, 10.15],
    ['card', 'calendario', 10.15, 11.35],
    ['foto', 'retratos', 11.35, 12.8, {'fx': 'brightness(1.25) saturate(1.05)'}],
    ['clip', 'c-ruta-2', 12.8, 14.2, {'off': 1.0}],
    ['foto', 'cafe', 14.2, 99, {'z0': 1.1, 'z1': 1.0}],
  ]},
 'regalos': {
  'blocks': [(5, '🎁'), (5, ''), (2, '✨'), (4, ''), (2, '🪴'), (4, '🌿'), (5, '☕'), (5, ''), (4, ''), (3, '🏡'), (2, '🎁'), (5, '💬')],
  'cta': '🎁 Comenta REGALO',
  'shots': [
    ['clip', 'c-yoda', 0, 2.1],
    ['foto', 'bulldog-blanco', 2.1, 3.45],
    ['card', 'gatos', 3.45, 4.7],
    ['clip', 'c-buda', 4.7, 6.35],
    ['card', 'dragones', 6.35, 7.55],
    ['card', 'alima', 7.55, 9.3],
    ['clip', 'c-cafe', 9.3, 11.55],
    ['card', 'libro', 11.55, 13.35],
    ['card', 'calendario', 13.35, 15.7],
    ['clip', 'c-ruta-2', 15.7, 16.9, {'off': 1.0}],
    ['foto', 'yoda', 16.9, 99, {'z0': 1.1, 'z1': 1.0}],
  ]},
 'materas': {
  'blocks': [(4, '🪴'), (5, '🏡'), (3, ''), (2, ''), (1, ''), (4, '🐉'), (3, ''), (3, '🌿'), (4, ''), (3, '🪴'), (5, ''), (3, '📍'), (4, '💬')],
  'cta': '🪴 Comenta cuál te llevarías',
  'shots': [
    ['foto', 'cafe-matera', 0, 1.45, {'z0': 1.16, 'z1': 1.04}],
    ['cardclip', 'c-gatos', 1.45, 2.85, {'tall': 1}],
    ['clip', 'c-yoda', 2.85, 3.5],
    ['foto', 'bulldog-blanco', 3.5, 4.4],
    ['clip', 'c-buda', 4.4, 5.2],
    ['card', 'gatos', 5.2, 6.0],
    ['card', 'dragones', 6.0, 7.2],
    ['foto', 'buda', 7.2, 8.5],
    ['card', 'bulldog-letrero', 8.5, 9.7],
    ['card', 'yoda-letrero', 9.7, 11.1],
    ['foto', 'yoda', 11.1, 12.3],
    ['clip', 'c-letrero', 12.3, 13.7, {'off': 1.2, 'fx': 'brightness(1.2) contrast(1.04)'}],
    ['clip', 'c-camino', 13.7, 15.0, {'off': 4.0}],
    ['foto', 'cafe', 15.0, 99, {'z0': 1.1, 'z1': 1.0}],
  ]},
}
tpl = open(f'{B}/ca-s5.tpl.html', encoding='utf-8').read()
only = os.environ.get('ONLY')
for name, v in V.items():
    if only and name not in only.split(','): continue
    words = json.load(open(f'{B}/assets/s5/lina-{name}-words.json', encoding='utf-8'))
    assert sum(n for n, _ in v['blocks']) == len(words), (name, sum(n for n, _ in v['blocks']), len(words))
    caps, i = [], 0
    for n, e in v['blocks']:
        caps.append({'w': [[w, round(a + VO, 3), round(b + VO, 3)] for w, a, b in words[i:i + n]], 'e': e}); i += n
    fin = round(words[-1][2] + VO + .25, 2)
    clips = sorted({s[1] for s in v['shots'] if s[0] in ('clip', 'cardclip')})
    N = {c: len(os.listdir(f'{B}/assets/s5/clips/{c}')) for c in clips}
    data = {'FIN': fin, 'CAPS': caps, 'SH': v['shots'], 'N': N, 'CTA': v['cta']}
    html = tpl.replace('/*DATA*/', 'const DATA = ' + json.dumps(data, ensure_ascii=False) + ';')
    open(f'{B}/ca-s5-{name}.html', 'w', encoding='utf-8').write(html)
    print(name, 'FIN', fin, 'DUR', round(fin + 4.6, 2), N)
