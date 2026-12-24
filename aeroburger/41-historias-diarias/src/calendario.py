"""Calendario de historias: 3 al día, 25 dic 2026 a 28 feb 2027. Sin lunes ni martes, salvo el 28 y 29 de diciembre; si el lunes es festivo se publica y ese miércoles no.
Ningún afiche sale más de 2 veces, y entre una y otra pasan semanas, en otra hora y otro día. Uso: python calendario.py [segundos] [semilla]
Escribe CALENDARIO.md y programacion.json (fecha, hora de Bogotá e imagen)."""
import sys,os,re,json,math,random,time,datetime as dt
D=dt.date; b=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); seg=float(sys.argv[1]) if len(sys.argv)>1 else 40; random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 1)
FEST={D(2027,1,11)}; CERR={D(2026,12,31),D(2027,1,1)}|{f+dt.timedelta(2) for f in FEST}; HORAS=['11:30','15:30','18:30']; ABRE={D(2026,12,28),D(2026,12,29)}
dias=[]; d=D(2026,12,25)
while d<=D(2027,2,28):
    if d not in CERR and (d.weekday()>1 or d in FEST|ABRE): dias.append(d)
    d+=dt.timedelta(1)
ids=[('combo' if a=='azul' else a)+'_'+k for a,k in re.findall(r"^(plano|amarillo|azul|verde|ficha)\('(\w+)'",open(b+'/src/platos.js').read(),re.M)]; assert len(ids)==len(set(ids))==72
dis=lambda i:i.split('_',1)[0]
def fam(i):
    k=re.sub(r'(_b|2|3)$','',i.split('_',1)[1]); return 'sanduche' if 'sanduche' in k else 'gen' if k in('general','todas','combo') else k
HB={'airbus','f16','cta','pilatus','boeing','legacy'}; N=len(dias)*3; DI={i:dis(i) for i in ids}; FA={i:fam(i) for i in ids}; sem=[x.isocalendar()[:2] for x in dias]
S=(ids+ids)[:N]; random.shuffle(S)
def coste(S):
    c=0; pos={}; uf={}
    for k,i in enumerate(S):
        q,h=divmod(k,3); f=FA[i]
        if i in pos:
            p=pos[i]; g=(dias[q]-dias[p//3]).days; c+=max(0,28-g)*4+(4 if p%3==h else 0)+(4 if dias[q].weekday()==dias[p//3].weekday() else 0)
        pos[i]=k
        if f in uf: g=q-uf[f]; c+=60 if g==0 else 25 if g==1 else 2 if g==2 and f not in HB else 0
        uf[f]=q
        if f=='canelazo' and h!=2: c+=20
        if f=='soda' and h==2: c+=8
        if k and DI[S[k-1]]==DI[i]: c+=12
    for q in range(len(dias)):
        t=S[3*q:3*q+3]; c+=15*(3-len({DI[x] for x in t})); n=sum(FA[x] in HB for x in t); c+=0 if n in(1,2) else 12
    return c
c=coste(S); m,mS=c,S[:]; t0=time.time()
while (r:=(time.time()-t0)/seg)<1 and m>0:
    T=9*(1-r)**2+.15
    for _ in range(50):
        a,e=random.randrange(N),random.randrange(N); S[a],S[e]=S[e],S[a]; n=coste(S)
        if n<=c or random.random()<math.exp((c-n)/T): c=n; m,mS=(c,S[:]) if c<m else (m,mS)
        else: S[a],S[e]=S[e],S[a]
S=mS
# comprobaciones duras
u={}; [u.setdefault(i,[]).append(k) for k,i in enumerate(S)]; gap=[(dias[v[1]//3]-dias[v[0]//3]).days for v in u.values() if len(v)>1]
assert set(u)==set(ids) and max(map(len,u.values()))==2; assert all(len({S[k] for k in range(N) if sem[k//3]==w})==sum(3 for x in sem if x==w) for w in set(sem)); assert not any(x.weekday()<2 and x not in FEST|ABRE for x in dias)
print('coste',m,'· días',len(dias),'· historias',N,'· mínimo entre repeticiones',min(gap),'días · mismo plato el mismo día',sum(len({FA[x] for x in S[3*q:3*q+3]})<3 for q in range(len(dias))),'· al día siguiente',sum(bool({FA[x] for x in S[3*q:3*q+3]}&{FA[x] for x in S[3*q+3:3*q+6]}) for q in range(len(dias)-1)),'· misma hora',sum(v[0]%3==v[1]%3 for v in u.values() if len(v)>1),'· mismo día de semana',sum(dias[v[0]//3].weekday()==dias[v[1]//3].weekday() for v in u.values() if len(v)>1))
P=dict(airbus='Airbus',f16='F 16',cta='CTA',pilatus='Pilatus',boeing='Boeing',legacy='Legacy',torre='Torre',hercules='Hércules',choripan='Choripán',punta='Punta de anca',costillas='Costillas',empanadas='Empanadas',soda='Soda',canelazo='Canelazo',sanduche_pollo='Sánduche de pollo',aerosanduche='Aerosánduche',general='Pídela',todas='Todas',combo='Hazla combo'); T=dict(plano='plano',amarillo='amarilla',combo='combo',verde='verde',ficha='ficha')
def nom(i): a,k=i.split('_',1); z=re.sub(r'(_b|2|3)$','',k); return f"{P[z]} · {T[a]}{' 3' if k[-1]=='3' else ' 2' if z!=k else ''}"
W='lun mar mié jue vie sáb dom'.split(); ME={12:'dic',1:'ene',2:'feb'}
md=['# Calendario de historias\n','Tres por día. Sin lunes ni martes, salvo el 28 y 29 de diciembre y el lunes festivo 11 de enero; esa semana no se publica el miércoles 13. Hora de Bogotá.\n','| Día | 11:30 a. m. | 3:30 p. m. | 6:30 p. m. |','|---|---|---|---|']+[f"| {W[x.weekday()]} {x.day} {ME[x.month]}{' (festivo)' if x in FEST else ''} | "+' | '.join(nom(i) for i in S[3*q:3*q+3])+' |' for q,x in enumerate(dias)]
if '--no' not in sys.argv: open(b+'/CALENDARIO.md','w').write('\n'.join(md)+'\n'); json.dump([dict(fecha=f"{dias[k//3]}T{HORAS[k%3]}:00-05:00",imagen=f"salida/{i}.jpg") for k,i in enumerate(S)],open(b+'/programacion.json','w'),indent=0)
