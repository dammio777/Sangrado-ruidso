"""comprueba que la voz se entienda: diferencia voz/efectos (dB) en cada frase.  python nivel.py r01 16 r02 16 …"""
import sys; a=sys.argv[1:]; sys.argv=['x']; exec(open('sonido.py').read().split("if __name__=='__main__'")[0])
for k,d in zip(a[::2],a[1::2]):
    m=Mezcla(float(d)); L=[]; _p=m.pon
    def pon(cap,x,t,db=0,pan=0.,vuelta=False,_p=_p,L=L):
        if cap=='voz': L.append((t,len(x)/SR))
        _p(cap,x,t,db,pan,vuelta)
    m.pon=pon; globals()[k](m); r=[]
    for t,n in L: i,j=int(t*SR),int((t+n)*SR); v=np.sqrt((m.voz[i:j]**2).mean()); o=np.sqrt(((m.amb[i:j]*.22+np.tanh(m.ef[i:j]/.7)*.7*.45)**2).mean()); r.append(f'{t:.1f}s:{20*np.log10(v/(o+1e-9)):.0f}')
    print(k,' '.join(r),'| pico ef',round(float(np.abs(m.ef).max()),2),'voz',round(float(np.abs(m.voz).max()),2),flush=True)
