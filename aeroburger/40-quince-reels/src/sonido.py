"""Sonido de cada reel: voz (vidIQ, Andrea y Francisco) + efectos de la biblioteca + efectos sintetizados aquí. Sin música.
FX=carpeta de efectos VOZ=../voz python sonido.py r07 mudo.mp4 salida.mp4"""
import sys,os; _A=os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('VOZ',_A+'/../voz')
exec(compile(open(_A+'/../../29-santa-elena/src/sonido.py').read().split('\ndef radio')[0],'mezcla','exec'))
RG=np.random.default_rng(4); tt=lambda d:np.arange(int(d*SR))/SR; st=lambda a:np.repeat(np.asarray(a)[:,None],2,1); pi=np.pi
def env(d,at=.005,k=5.): t=tt(d); return np.minimum(1,t/at)*np.exp(-k*t)*np.minimum(1,(d-t)/.02)
def ruido(d,lo,hi,k=5.,at=.004): return st(filtro(RG.normal(0,1,int(d*SR)),lo,hi)*env(d,at,k)*.5)
def tono(fs,d=1.,k=4.,at=.004,ar=(1,)): t=tt(d); return st(sum(a*np.sin(2*pi*f*t) for f in np.atleast_1d(fs) for a in ar)*env(d,at,k)/max(1,len(np.atleast_1d(fs)))*.5)
def barre(f0,f1,d,k=3.,at=.01,q=1.): t=tt(d); f=f0*(f1/f0)**((t/d)**q); return st(np.sin(2*pi*np.cumsum(f)/SR)*env(d,at,k)*.5)
click=lambda v=1.: np.concatenate([ruido(.03,1800,9000,90)*v,np.zeros((400,2))])+np.pad(tono(210,.03,70)*v,((0,400),(0,0)))
golpe=lambda f=70,d=.5: barre(f*2.1,f,d,9)*1.5+np.pad(ruido(.05,300,2600,60),((0,int(d*SR)-int(.05*SR)),(0,0)))
error=lambda: np.concatenate([tono([196,233],.14,3),tono([165,196],.26,5)])*.8
def exito():
    o=np.zeros((int(1.5*SR),2))
    for i,f in enumerate((659,831,988,1319)): q=tono([f,2*f],1.1,4.5); k=int(i*.075*SR); o[k:k+len(q)]+=q
    return o*.7
ding=lambda f=988: tono([f,f*2.01],1.3,3.4)+np.pad(tono([f*.794,f*1.59],1.3,3.2),((0,0),(0,0)))*0
def campanada(f=196,d=2.6): t=tt(d); return st(sum(a*np.sin(2*pi*f*r*t+p)*np.exp(-k*t) for r,a,k,p in ((.5,.5,1.1,0),(1,.8,1.5,1),(1.19,.55,1.9,2),(1.5,.4,2.4,0),(2,.6,2.7,1),(2.52,.28,4,0),(3.0,.22,5,2),(4.1,.16,7,1),(5.4,.1,10,0)))*np.minimum(1,t/.002)*.28)
def motor(d,f=48,s=.6): t=tt(d); f_=f*(1+.05*np.sin(2*pi*.7*t)); p=np.cumsum(f_)/SR*2*pi; return st((np.sin(p)+.5*np.sin(2*p)+.25*np.sin(3*p+1))*.22+filtro(RG.normal(0,1,len(t)),60,420)*.18)*s
def servo(d,f0=240,f1=330): t=tt(d); f=f0+(f1-f0)*np.sin(pi*t/d); p=np.cumsum(f)/SR*2*pi; return st((np.sign(np.sin(p))*.10+np.sin(2*p)*.10)*np.minimum(1,np.minimum(t/.04,(d-t)/.05)))
def escan(d): t=tt(d); return st((np.sin(2*pi*(880+240*np.sin(2*pi*9*t))*t)*.06+filtro(RG.normal(0,1,len(t)),2500,7000)*.05)*np.minimum(1,np.minimum(t/.08,(d-t)/.08)))
def vidrio(d=2.4,n=70):
    o=np.zeros((int(d*SR),2)); o[:int(.35*SR)]+=ruido(.35,1500,14000,13)*2.4; g=golpe(95,.4); o[:len(g)]+=g
    for i in range(n): q=tono([RG.uniform(2400,7800),RG.uniform(4000,9800)],.30,RG.uniform(14,30),.001)*RG.uniform(.15,.6); i0=int(min(d-.32,RG.exponential(.38))*SR); o[i0:i0+len(q)]+=q*np.array([RG.uniform(.4,1),RG.uniform(.4,1)])
    return o
def ovni(d): t=tt(d); f=330+70*np.sin(2*pi*5.6*t)+40*np.sin(2*pi*.6*t); p=np.cumsum(f)/SR*2*pi; return st((np.sin(p)*.12+np.sin(1.5*p)*.07+np.sin(p/4)*.12)*np.minimum(1,np.minimum(t/.4,(d-t)/.3)))
def redoble(d): 
    o=np.zeros((int(d*SR)+4000,2)); t=0
    while t<d: q=ruido(.06,180,3600,55)*(.25+.75*(t/d)); i=int(t*SR); o[i:i+len(q)]+=q; t+=.046
    return o
aleteo=lambda: click(.55)
def chispa(d=.3):
    o=np.zeros((int(d*SR),2))
    for i in range(7): q=ruido(.02,2500,12000,120); k=int(RG.uniform(0,d-.03)*SR); o[k:k+len(q)]+=q*1.2
    return o+st(np.sign(np.sin(2*pi*120*tt(d)))*.05*np.exp(-6*tt(d)))
def V(m,n,t,db=0): m.pon('voz',lee(f'{VOZ}/{n}.flac'),t,db)
def E(m,a,t,db=0,pan=0.): m.pon('ef',fx(a) if isinstance(a,str) else a,t,db,pan)
# ---------------------------------------------------------------- reels
def r07(m):
    m.cama(fx('diner'),0,m.d,-27,.1,.5); m.cama(motor(4,38,.5),0,m.d,-24,.1,.4)
    V(m,'07a',.05); V(m,'07b',5.45); V(m,'07c',8.85); V(m,'07d',12.45,1)
    for t in (.4,.9,1.4,1.9,2.3,2.6,2.85,3.05): E(m,click(.5),t,-14)
    for t in (3.32,6.78,10.58): E(m,'pluma',t,-9); E(m,motor(.7,70),t,-10)
    for t,d in ((4.05,1.3),(7.35,1.4),(11.15,1.2)): E(m,escan(d),t,-4)
    for t in (5.3,8.7): E(m,error(),t,-10)
    E(m,exito(),12.4,-6); E(m,'brillo',12.4,-14); E(m,'burbuja',13.8,-12); E(m,'burbuja',14.1,-12)
def r09(m):
    V(m,'09a',.12); V(m,'09b',3.55); V(m,'09c',6.85); V(m,'09d',13.0,1); ST=[(3.05,5.15),(6.35,8.35),(9.5,11.35),(12.55,99)]; ini=1.0; E(m,click(1.),.78,-6)
    for a,b in ST:
        d=a-ini-.05; e=motor(d,52,1.); n=int(.25*SR); e[:n]*=np.linspace(0,1,n)[:,None]; e[-n:]*=np.linspace(1,0,n)[:,None]; E(m,e,ini,-9); E(m,golpe(60,.35),a-.12,-14); E(m,ding(880 if a<12 else 1175),a-.06,-10); E(m,filtro(ruido(.8,120,1500,2.4,.12),None,1800),a,-9); E(m,golpe(75,.3),a+.62,-17)
        if b<90: E(m,filtro(ruido(.7,120,1500,2.4,.12),None,1800),b,-9); E(m,golpe(75,.35),b+.60,-11)
        ini=b+.65
    m.cama(fx('pajaros2'),3.1,5.6,-14,.3,.3); m.cama(fx('diner'),6.4,8.8,-14,.3,.3); m.cama(fx('grillos'),9.55,11.8,-15,.3,.3); m.cama(fx('diner'),12.6,m.d,-15,.3,.5); E(m,'brillo',12.7,-13); E(m,'burbuja',14.05,-13); E(m,'plato',13.3,-10)
def r11(m):
    M=[(.10,0),(1.75,1),(2.65,0),(4.35,1),(5.75,0),(7.35,1),(8.85,0),(10.45,1),(11.35,1),(13.0,0)]
    m.cama(fx('pajaros2'),0,4.3,-20,.1,.6); m.cama(fx('grillos'),3.8,m.d,-21,.6,.5); m.cama(fx('diner'),10.2,m.d,-21,.6,.5)
    for t,y in M: E(m,barre(520,1040,.10,18) if y else np.concatenate([tono(1046,.07,22),tono(784,.16,16)]),t,-9 if y else -8,.15 if y else -.15)
    for b in (1.7,4.3,7.3,10.4):
        for k in range(6): E(m,click(.6),b-.55+.09*k,-13)
    for t in [x-.7+.13*k for x,y in M if not y and x>1 for k in range(4)]: E(m,'lapiz',t,-26)
    E(m,'obturador',11.3,-9); E(m,golpe(60,.6),13.0,-9); E(m,'pluma',14.0,-9); E(m,'burbuja',14.95,-12)
def r12(m):
    V(m,'12a',.05); V(m,'12b',2.75,-1); m.cama(fx('grillos'),0,m.d,-26,.1,.5); m.cama(fx('diner'),0,m.d,-24,.1,.5)
    for k in range(12): t=2.45+.94*k; E(m,'burbuja',.12+.045*k,-17); E(m,campanada(),t,-7 if k<11 else -4); E(m,'pluma',t,-18); E(m,golpe(110,.18),t+.56,-14); E(m,'plato',t+.57,-19)
    for k in range(12): E(m,'burbuja',13.75+.035*k,-19)
    E(m,'brillo',13.7,-9); E(m,exito(),13.75,-12)
def r13(m):
    V(m,'13a',.08); V(m,'13b',1.85); m.cama(fx('pajaros2'),0,3.5,-15,.05,.15); m.cama(fx('diner'),3.4,m.d,-20,.15,.5); m.cama(fx('grillos'),3.4,12.4,-24,.2,.3)
    for t in (3.45,5.95,8.6,12.35): E(m,'pluma',t-.08,-11)
    for t in (2.75,5.0,7.35,14.0): E(m,'lapiz',t,-9); E(m,ding(1047),t+.05,-13)
    for t in (8.6,9.2,9.7,10.2,10.6,10.9): E(m,click(.8),t,-8)
    E(m,'riser',9.35,-15); E(m,exito(),11.25,-7); E(m,'brillo',11.25,-11)
    for k in range(5): E(m,'burbuja',12.85+.14*k,-12)
    E(m,'burbuja',14.4,-13)
def r14(m):
    V(m,'14a',.05); V(m,'14b',1.36); TI=[2.35,4.45,6.55,8.65]; m.cama(fx('bosque_noche'),0,2.4,-18,.05,.1); m.cama(fx('grillos'),2.35,6.6,-17,.05,.2); m.cama(fx('diner'),6.55,8.7,-15,.05,.15); m.cama(fx('grillos'),8.65,12.2,-19,.05,.1); m.cama(fx('diner'),12.15,m.d,-15,.05,.6)
    for t in TI: E(m,'interruptor',t-.02,-1); E(m,golpe(130,.12),t,-8); E(m,chispa(.26),t,-11); E(m,st(np.sin(2*pi*120*tt(1.6))*.10+np.sin(2*pi*240*tt(1.6))*.05)*env(1.6,.05,1.5)[:,None],t+.2,-16)
    E(m,click(1.4),11.0,-3); E(m,golpe(160,.2),11.26,-9); E(m,'riser',10.3,-13); E(m,'interruptor',12.13,1); E(m,golpe(62,.7),12.15,-3); E(m,chispa(.26),12.15,-10); E(m,exito(),12.35,-10); E(m,'brillo',12.3,-13); E(m,'pluma',13.0,-11); E(m,'burbuja',13.95,-13)
def r15(m):
    V(m,'15a',.05); V(m,'15b',.95); m.cama(motor(4,44,.3),0,m.d,-26,.1,.5); m.cama(fx('diner'),0,m.d,-28,.1,.5)
    for t in (0,.35,.70): E(m,click(1),t,-8)
    k=0
    while 1.05+k/15<12.6: E(m,tono(620+90*((k*5)%7),.03,70)+ruido(.03,2500,9000,90)*.6,1.05+k/15,-13); k+=1
    for t in (3.4,6.2,9.1,11.6): E(m,'obturador',t,-6)
    for t in (12.6,12.82,13.12,13.6): E(m,click(1.2),t,-6)
    E(m,exito(),13.62,-8); E(m,'obturador',14.2,-7)
if __name__=='__main__':
    k,mudo,o=sys.argv[1:4]; dur=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',mudo],capture_output=True,text=True).stdout); m=Mezcla(dur); globals()[k](m); m.saca(mudo,o)
