"""Sonido de cada reel: voz (vidIQ, Andrea y Francisco) + efectos de la biblioteca + efectos sintetizados aquí. Sin música.
FX=carpeta de efectos VOZ=../voz python sonido.py r07 mudo.mp4 salida.mp4"""
import sys,os; _A=os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('VOZ',_A+'/../voz')
exec(compile(open(_A+'/../../29-santa-elena/src/sonido.py').read().split('\ndef radio')[0].replace('s.amb*(1-.62*g)[:,None]+s.ef*(1-.30*g)[:,None]','s.amb*(1-.78*g)[:,None]+np.tanh(s.ef/.7)*.7*(1-.55*g)[:,None]'),'mezcla','exec'))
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
def V(m,n,t,db=0,ritmo=1.):
    a=lee(f'{VOZ}/{n}.flac')
    if ritmo!=1: a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{VOZ}/{n}.flac','-af',f'atempo={ritmo}','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
    m.pon('voz',a,t,db+1)
def E(m,a,t,db=0,pan=0.): m.pon('ef',fx(a) if isinstance(a,str) else a,t,db,pan)
# ---------------------------------------------------------------- reels
def aletas(d,n=26):
    """tablero de aletas: muchos golpecitos secos"""
    o=np.zeros((int(d*SR)+3000,2))
    for t in np.arange(0,d,1/n): q=ruido(.028,1500,8000,110)*RG.uniform(.5,1); i=int((t+RG.uniform(0,.02))*SR); o[i:i+len(q)]+=q*np.array([RG.uniform(.5,1),RG.uniform(.5,1)])
    return o
balde=lambda: golpe(120,.25)+np.pad(tono([640,1130,1710],.24,16)*.5,((0,int(.25*SR)-int(.24*SR)),(0,0)))
def roce(d): t=tt(d); return st(filtro(RG.normal(0,1,len(t)),300,2600)*np.sin(pi*t/d)**2*.35)
def r01(m):
    m.cama(fx('diner'),0,m.d,-25,.1,.6); V(m,'01a',.05); V(m,'01b',9.55); V(m,'01c',13.2,1); E(m,'pluma',1.2,-10); E(m,balde(),1.92,-6)
    for t,d in ((2.55,.62),(3.30,.58),(4.0,.52),(4.62,.46),(5.16,.42),(5.66,.38),(6.12,.36),(6.56,.33),(6.97,.31),(7.36,.30),(7.74,.29),(8.11,.28),(8.47,.27),(8.82,.30)): E(m,roce(d),t,-3,.25 if int(t*10)%2 else -.25); E(m,balde(),t+d-.03,-13)
    for t in (2.55,4.62,6.56,9.6,10.42,11.15): E(m,'burbuja',t,-13)
    for k in range(6): E(m,'tick',10.7+.36*k,-12)
    E(m,redoble(2.0),10.9,-17); E(m,balde(),12.9,-6); E(m,'pluma',12.95,-9); E(m,exito(),13.3,-8); E(m,'brillo',13.3,-13); E(m,'burbuja',14.7,-13)
def r02(m):
    m.cama(filtro(fx('diner'),None,3000),0,m.d,-25,.1,.6); m.cama(motor(4,60,.4),0,m.d,-28,.1,.4)
    for k,f in enumerate((523,659,784,659,523,659,880,784)): E(m,tono([f,2*f],.16,16),.02+.09*k,-22)
    V(m,'02a',.1); V(m,'02b',2.55); V(m,'02c',6.35,1); V(m,'02d',7.75); V(m,'02e',13.2,2)
    for a,b in ((.35,1.05),(1.25,2.05),(2.45,3.25),(3.25,3.6),(3.85,4.65),(5.1,6.15),(6.3,6.75),(7.6,8.05),(8.1,9.35),(9.95,11.6)): E(m,servo(b-a,220+60*(a%1),300),a,-17)
    for t in (2.05,4.7,9.5): E(m,click(1.2),t,-6); E(m,tono([420,630],.14,18),t+.05,-14)
    E(m,error(),2.5,-13); E(m,barre(700,190,.4,3),6.22,-13); E(m,golpe(80,.4),6.62,-5); E(m,error(),6.75,-14); E(m,redoble(2.6),10.4,-16); E(m,'riser',11.2,-13); E(m,'pluma',13.0,-8); E(m,exito(),13.1,-5); E(m,'brillo',13.2,-10)
    for k in range(10): E(m,tono([1046*2**(((k*5)%12)/12)],.12,20),13.3+.07*k,-20)
    for t in (2.62,4.7,8.3,10.6,14.35): E(m,'burbuja',t,-14)
def r03(m):
    P=38/24; m.cama(fx('cabina'),0,m.d,-22,.1,.6); E(m,tono([659],.5,5),.0,-14); E(m,tono([523],.7,5),.22,-14); V(m,'03a',.25,0,1.13)
    E(m,aletas(1.9),.0,-15)
    for n,t in (('03b',1.95),('03c',3.75),('03d',5.55),('03e',7.35),('03f',9.35)): E(m,aletas(.75,34),t+P,-7); V(m,n,t+P+.32)
    for t in (1.95,7.35): E(m,error(),t+P+.95,-17)
    E(m,exito(),9.35+P+1.0,-10); E(m,aletas(.7,34),11.05+P,-8); E(m,aletas(1.1,60),12.1+P,-6); E(m,'riser',10.9+P,-14); E(m,'brillo',13.0+P,-11); E(m,'burbuja',13.5+P,-13); E(m,'sobrevuelo',13.0+P,-14)
def r04(m):
    TI=[1.55]
    for d in (.62,.55,.52,.50,.50,.52,.55,.60,.74,1.15): TI.append(TI[-1]+1.24*d)
    TB=TI[-1]+.95; m.cama(fx('grillos'),0,TB,-25,.1,.1); m.cama(fx('diner'),TB,m.d,-15,.1,.7); V(m,'04a',.05)
    for k,t in enumerate(TI): E(m,golpe(150-5*k,.22),t+.42,-5+.3*k); E(m,click(1.3),t+.42,-9); E(m,roce(.42),t,-12)
    E(m,'riser',TB-1.75,-10); E(m,'interruptor',TB,0); E(m,golpe(58,.8),TB+.03,-3); E(m,chispa(.3),TB+.06,-12); E(m,tono([1240,1870,2490],1.4,3.4),TB+.75,-13); E(m,'pluma',TB+.8,-9); E(m,'brillo',TB+1.1,-11); E(m,exito(),TB+1.15,-13); E(m,'burbuja',TB+1.9,-13)
def r05(m):
    P=1.75; m.cama(fx('cabina'),0,m.d,-24,.1,.6); V(m,'05a',.05,0,1.14)
    for t in (0,.5,1.0,1.75,2.25,2.75): E(m,tono([880,1108],.12,14),t,-16)
    S_=[1.7,3.1,4.5,5.9,7.3,8.7]
    V(m,'05b',P+1.62-.2,0,1.08); V(m,'05c',P+3.35); V(m,'05d',P+4.75); V(m,'05e',P+6.1); V(m,'05f',P+7.4); V(m,'05g',P+8.85); V(m,'05h',P+10.75,1)
    for k,t in enumerate(S_): E(m,'pluma',P+t,-14); E(m,barre(180,420,.5,2.5,.08),P+t,-20); E(m,golpe(62,.55),P+t+1.42,-2-.3*k); E(m,tono([310,470],.25,14),P+t+1.42,-14); E(m,tono([660+70*k],.10,24),P+t+.2,-15)
    E(m,exito(),P+9.0,-13); E(m,'pluma',P+10.3,-10); E(m,'brillo',P+10.6,-11); E(m,exito(),P+10.8,-12); E(m,'burbuja',P+13.05,-13)
def r06(m):
    m.cama(fx('diner'),0,m.d,-26,.1,.6); V(m,'06a',.05); V(m,'06b',2.45); V(m,'06c',5.3,1)
    for t,g in ((1.55,-6),(3.85,-4)): E(m,golpe(90,.35),t,g); E(m,ruido(.22,1800,13000,18),t,g+1); E(m,tono([3100,4700,5900],.35,14),t,g-8)
    for t in (1.75,2.1,4.1,4.4,4.8): E(m,ruido(.03,3000,12000,100),t,-10)
    E(m,'riser',5.15,-9); E(m,golpe(60,.8),7.1,1); E(m,vidrio(2.8,95),7.1,-1); E(m,barre(160,60,1.8,1.2,.05),7.25,-13); E(m,'pluma',9.0,-9); E(m,'brillo',9.6,-9); E(m,exito(),10.3,-11)
    for t in (2.35,5.15,10.7,11.3): E(m,'burbuja',t,-14)
def r08(m):
    import json; PC=json.load(open(_A+'/../assets/x/cubos.json')); m.cama(motor(4,40,.35),0,m.d,-25,.1,.6); V(m,'08a',.05); V(m,'08b',1.35)
    ant=0
    for i,p in enumerate(PC):
        n=int(round((p-ant)*100)); ant=p
        for k in range(min(n,3)): E(m,click(.9),i/24+.012*k,-13 if i<270 else -10,.4*np.sin(i*1.7)); E(m,tono([420+7*p*100],.05,50),i/24,-22)
    for k in range(10): E(m,'tick',5.8+.72*k,-20)
    E(m,redoble(1.6),9.9,-17); E(m,'riser',9.75,-12); E(m,exito(),12.95,-7); E(m,'brillo',13.0,-11); E(m,'pluma',13.75,-10); E(m,'burbuja',14.3,-13)
def r10(m):
    m.cama(fx('grillos'),0,2.3,-12,.05,.3); m.cama(fx('bosque_noche'),0,m.d,-19,.1,.6); m.cama(fx('grillos'),12.9,m.d,-14,.4,.5); V(m,'10a',.05); V(m,'10b',3.15); V(m,'10c',6.6,1); V(m,'10d',12.85)
    for t in (.95,1.2,1.5,1.75): E(m,chispa(.22),t,-12)
    E(m,'interruptor',1.9,-6); E(m,ruido(.32,1500,9000,4),2.22,-13); E(m,ruido(.3,1500,9000,4),12.2,-13); E(m,ovni(10.4),2.35,-10); E(m,barre(90,46,1.4,1.5,.1),2.35,-8); E(m,barre(300,900,.8,2,.1),4.1,-15); E(m,barre(260,620,.9,1.5,.1),4.95,-15); E(m,barre(620,200,.3,2,.02),5.85,-14); E(m,barre(240,1100,1.6,1,.1),6.45,-14)
    for k in range(9): E(m,ruido(.10,300,2400,30),8.45+.19*k,-7,.3*(-1)**k)
    E(m,tono([392,494,587],.5,5),10.0,-13); E(m,balde(),11.07,-4); E(m,'plato',11.1,-6); E(m,'lapiz',11.4,-14); E(m,barre(300,1800,.55,2,.03),12.25,-10); E(m,'pluma',12.25,-8); E(m,'interruptor',12.75,-7); E(m,'burbuja',14.0,-13)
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
