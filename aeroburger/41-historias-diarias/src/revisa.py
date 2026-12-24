"""Compara cada precio de platos.js con la carta (38-carta-digital/src/datos.json) y busca palabras prohibidas."""
import json,re,os
b=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(b+'/../../38-carta-digital/src/datos.json')); C={}
def w(o):
    if isinstance(o,dict):
        if 'id' in o and 'p' in o: C[o['id']]=[x[1] for x in o['p']]
        for v in o.values(): w(v)
    elif isinstance(o,list): [w(v) for v in o]
w(J); K={'airbus':'airbus380','atr':'atr45','f16':'f16','cta':'cta','pilatus':'pilatus','boeing':'boeing737','legacy':'legacy'}
K={k:next((c for c in C if c.startswith(v[:4])),None) for k,v in K.items()}
K.update({'airbus2':K['airbus'],'airbus3':K['airbus'],**{k+'_b':K[k] for k in('airbus','f16','cta','pilatus','boeing','legacy')}})
K.update(torre=next(c for c in C if 'torre' in c),hercules=next(c for c in C if 'herc' in c),gavilan=next(c for c in C if 'gavi' in c),choripan='choripan',punta='punta',costillas='costillas',hercules_b=next(c for c in C if 'herc' in c),empanadas='empanadas',soda='soda',canelazo='canelazo')
t=open(b+'/platos.js').read(); mal=0; n=0
print({k:(v,C[v]) for k,v in K.items() if v}); print({k:v for k,v in C.items() if 'pollo' in k or 'jugo' in k or 'vino' in k})
for l in t.splitlines():
    m=re.match(r"(plano|amarillo|azul|verde|ficha)\('(\w+)'",l)
    if not m: continue
    n+=1; d=m[2]; pr=[int(x.replace('.','')) for x in re.findall(r"\$([\d.]+)",l)]+[int(x) for x in re.findall(r"(?<![\d.])(\d{4,5})(?![\d.])",l) if int(x)>=4500 and int(x)%500==0]
    ok=C.get(K.get(d),None)
    if ok is None: print('a mano:',m[1],d,pr); continue
    esp={'plano':ok,'amarillo':ok[:1],'azul':ok[1:],'verde':ok+([22000] if d=='canelazo' else []),'ficha':ok+([22000] if d=='canelazo' else [])}[m[1]]
    if sorted(pr)!=sorted(esp): mal+=1; print('MAL',m[1],d,pr,esp)
print(n,'historias ·',mal,'precios mal ·',re.findall(r'patac|chuzo|brocheta|malteada',re.sub(r'/\*.*?\*/','',t,flags=re.S),re.I))
