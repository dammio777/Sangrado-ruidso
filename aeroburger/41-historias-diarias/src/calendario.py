"""Reparte las historias: 2 al día en días abiertos, sin repetir plato en 3 días ni diseño seguido. Copia las imágenes numeradas a salida/ y escribe CALENDARIO.md.
Uso: python calendario.py carpeta_render_2x"""
import sys,os,glob,datetime as dt,cv2
A=sys.argv[1]; b=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ids=sorted(os.path.basename(p)[:-4] for p in glob.glob(A+'/*.jpg'))
N=dict(airbus='Airbus 380',atr='ATR 45',f16='F 16',cta='CTA',pilatus='Pilatus',boeing='Boeing 737',legacy='Legacy',torre='Torre de Control',hercules='Hércules',gavilan='Gavilán',choripan='Choripán',punta='Punta de anca',costillas='Costillas BBQ',empanadas='Empanadas',soda='Soda saborizada',canelazo='Canelazo',jugos='Jugos',sanduche_pollo='Sánduche de pollo',aerosanduche='Aerosánduche',general='Pídela en combo',todas='Todas salen en combo')
T=dict(plano='Plano',amarillo='Amarilla',combo='Combo',verde='Verde',ficha='Ficha'); HB={'airbus','atr','f16','cta','pilatus','boeing','legacy'}
f=[]; d=dt.date(2026,12,26)
while len(f)<25:
    if (d.year==2026 and d.day<31) or (d.year==2027 and d!=dt.date(2027,1,1) and d.weekday()>1): f.append(d)
    d+=dt.timedelta(1)
par=lambda i:i.split('_',1); D3={k:0 for k in N}
def fam(p): return 'sanduche' if 'sanduche' in p else 'gen' if p in('general','todas') else p
# mediodía: hamburguesa o combo; tarde: plato. Cuando se acaban los platos, combos en la tarde.
B=[i for i in ids if par(i)[0] in('plano','amarillo','ficha') and par(i)[1] in HB]; C=[i for i in ids if par(i)[0]=='combo']; P=[i for i in ids if i not in B and i not in C]
S=[]; peso=['plano','amarillo','ficha','combo','verde']
def saca(L,noche):
    q=[fam(par(x)[1]) for x in S[-7:]]; u=[par(x)[0] for x in S[-2:]]; r=lambda i:(fam(par(i)[1]) in q, par(i)[0] in u, sum(par(x)[0]==par(i)[0] for x in S), sum(fam(par(x)[1])==fam(par(i)[1]) for x in S), 0 if (par(i)[1] in('canelazo','jugos','soda'))==False else 1, peso.index(par(i)[0]), i)
    i=min(L,key=r); L.remove(i); S.append(i)
for k in range(25):
    hay=B+C; X=C if (k%4==1 and C) or not B else B; saca(X,0); Y=P if P and (k%5!=4 or len(P)>=25-k) else (C or B or P); saca(Y,1)
assert sorted(S)==ids
M='lunes martes miércoles jueves viernes sábado domingo'.split(); ME={12:'dic',1:'ene'}
o=b+'/salida'; os.makedirs(o,exist_ok=True); [os.remove(p) for p in glob.glob(o+'/*.jpg')]
md=['# Calendario de historias\n','Dos por día, solo en días abiertos (en enero, de miércoles a domingo). El número del archivo es el orden.\n','| Día | 11:30 a. m. | 5:30 p. m. |','|---|---|---|']
for k,x in enumerate(f):
    c=[]
    for j in(0,1):
        i=S[2*k+j]; n=f"{2*k+j+1:02d}_{x.day:02d}{ME[x.month]}_{i}.jpg"; cv2.imwrite(o+'/'+n,cv2.resize(cv2.imread(f'{A}/{i}.jpg'),(1080,1920),interpolation=cv2.INTER_AREA),[1,94]); c.append(f"{2*k+j+1:02d} · {T[par(i)[0]]}: {N[par(i)[1]]}")
    md.append(f"| {M[x.weekday()]} {x.day} {ME[x.month]} | {c[0]} | {c[1]} |")
open(b+'/CALENDARIO.md','w').write('\n'.join(md)+'\n'); print('\n'.join(md[2:]))
