# Pasa las fuentes woff2 del proyecto a ttf para poder usarlas en Blender
import sys, os; from fontTools.ttLib import TTFont
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts'); O = sys.argv[1]; os.makedirs(O, exist_ok=True)
for n, f in dict(shrik='shrikhand-latin-400-normal', chango='chango-latin-400-normal', yeseva='yeseva-one-latin-400-normal', gloock='gloock-latin-400-normal', brush='caveat-brush-latin-400-normal').items(): t = TTFont(f'{A}/{f}.woff2'); t.flavor = None; t.save(f'{O}/{n}.ttf'); print(n)
