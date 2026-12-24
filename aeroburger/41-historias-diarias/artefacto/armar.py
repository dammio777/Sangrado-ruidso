"""Prepara las imágenes y los datos del calendario visual.   python armar.py <carpeta con los reels terminados>
Los afiches salen de ../salida y ../programacion.json; las descripciones, de ../../40-quince-reels/DESCRIPCIONES.md."""
import json,re,sys,cv2
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
A=Path(__file__).parent; H=A.parent; M=Path(sys.argv[1])
REELS=[('2026-12-25T19:00',9,'3 razones para subir','09-3-razones-para-subir',1.2,'vidIQ'),('2026-12-30T19:00',12,'Las 12 papas','12-las-12-papas',1.,'vidIQ'),
('2027-01-02T12:00',10,'Primer antojo del 2027','10-primer-antojo-2027',7.5,'vidIQ'),('2027-01-07T19:00',7,'¿Qué comes con $40.000?','07-que-comes-con-40000',1.5,'Buffer'),
('2027-01-09T12:00',13,'Nivel de hambre','13-nivel-de-hambre',1.5,'vidIQ'),('2027-01-14T19:00',15,'Haz captura','15-haz-captura',1.,'vidIQ'),
('2027-01-16T12:00',5,'Yo solo pedí una hamburguesita','05-yo-solo-pedi-una-hamburguesita-sin-precio',1.,'Buffer'),('2027-01-21T19:00',2,'La garra','02-la-garra',1.5,'vidIQ'),
('2027-01-23T12:00',1,'La bolita','01-la-bolita',1.2,'vidIQ'),('2027-01-28T19:00',6,'Rompa el vidrio','06-rompa-el-vidrio',1.2,'vidIQ')]
PLATO=dict(airbus='Airbus 380',boeing='Boeing 737',cta='CTA',f16='F 16',legacy='Legacy',pilatus='Pilatus',todas='Todas las hamburguesas',aerosanduche='Aerosánduche',sanduche_pollo='Sánduche de pollo',
general='Pídela en combo',canelazo='Canelazo',choripan='Choripán',combo='Hazla combo',costillas='Costillas BBQ',empanadas='Empanadas x 4',hercules='Hércules',punta='Punta de anca',soda='Soda saborizada',torre='Torre de Control')
def nombre(f):
    d,p=f.split('_',1); p=re.sub(r'(_b|\d(?<=airbus\d))$','',p); n=PLATO[p]
    return n if d!='combo' or p=='general' else ('Todas en combo' if p=='todas' else n+' en combo')
def guarda(im,n):
    im=im.convert('RGB'); im.resize((360,640),Image.LANCZOS).save(A/f't/{n}.webp',quality=80,method=5); im.resize((900,1600),Image.LANCZOS).save(A/f'g/{n}.webp',quality=82,method=4)
def reel(r):
    v=cv2.VideoCapture(str(M/(r[3]+'.mp4'))); v.set(1,int(r[4]*v.get(5))); ok,f=v.read(); assert ok,r; guarda(Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)),f'reel{r[1]}')
P=json.load(open(H/'programacion.json')); nn=sorted({Path(x['imagen']).stem for x in P})
with ThreadPoolExecutor(4) as e: list(e.map(lambda n:guarda(Image.open(H/f'salida/{n}.jpg'),n),nn)); list(e.map(reel,REELS))
D=(H/'../40-quince-reels/DESCRIPCIONES.md').read_text(); T={int(a):b.strip() for a,b in re.findall(r'^## (\d+) ·[^\n]*\n(?:(?!^## ).*\n)*?```\n(.*?)\n```',D,re.S|re.M)}
S=[[x['fecha'][:16],Path(x['imagen']).stem,nombre(Path(x['imagen']).stem)] for x in P]
R=[[f,f'reel{n}',t,q,T[n]] for f,n,t,_,_,q in REELS]
assert len(S)==144 and len(nn)==72 and all(len(re.findall(r'#\w+',r[4]))==5 for r in R)
j=lambda L:'[\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in L)+'\n]'
(A/'datos.js').write_text('// [fecha y hora de Bogotá, imagen, nombre] y, en los reels, dónde está programado y su descripción\nconst HISTORIAS='+j(S)+';\nconst REELS='+j(R)+';\n')
print(sorted({x[2] for x in S})); [print(r[0],r[2],'|',r[4][:70].replace('\n',' ')) for r in R]
