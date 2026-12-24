"""Sonido de cada reel: voz (vidIQ, Andrea y Francisco) + efectos de la biblioteca + efectos sintetizados aquí. La canción es aparte: MUSICA=carpeta con los mp3 (no van al repositorio); sin esa variable sale la versión sin canción.
FX=carpeta de efectos VOZ=../voz python sonido.py r07 mudo.mp4 salida.mp4"""
import sys,os; _A=os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('VOZ',_A+'/../voz')
exec(compile(open(_A+'/../../29-santa-elena/src/sonido.py').read().split('\ndef radio')[0].replace('s.amb*(1-.62*g)[:,None]+s.ef*(1-.30*g)[:,None]','s.amb*(1-.78*g)[:,None]+np.tanh(s.ef/.7)*.7*(1-.55*g)[:,None]+s.mus*(1-DUC*sosten(g))[:,None]'),'mezcla','exec'))
MUS=os.environ.get('MUSICA'); DUC=.82; Mezcla.mus=np.zeros((1,2)); from scipy.ndimage import maximum_filter1d,uniform_filter1d
sosten=lambda g:uniform_filter1d(maximum_filter1d(g,int(.40*SR)),int(.22*SR))      # la canción no sube entre palabra y palabra
RG=np.random.default_rng(4); tt=lambda d:np.arange(int(d*SR))/SR; st=lambda a:np.repeat(np.asarray(a)[:,None],2,1); pi=np.pi
def env(d,at=.005,k=5.): t=tt(d); return np.minimum(1,t/at)*np.exp(-k*t)*np.minimum(1,(d-t)/.02)
def ruido(d,lo,hi,k=5.,at=.004): return st(filtro(RG.normal(0,1,int(d*SR)),lo,hi)*env(d,at,k)*.5)
def tono(fs,d=1.,k=4.,at=.004,ar=(1,)): t=tt(d); return st(sum(a*np.sin(2*pi*f*t) for f in np.atleast_1d(fs) for a in ar)*env(d,at,k)/max(1,len(np.atleast_1d(fs)))*(.17 if MUS else .5))      # con canción, los efectos con nota quedan atrás
def barre(f0,f1,d,k=3.,at=.01,q=1.): t=tt(d); f=f0*(f1/f0)**((t/d)**q); return st(np.sin(2*pi*np.cumsum(f)/SR)*env(d,at,k)*.5)
click=lambda v=1.: np.concatenate([ruido(.03,1800,9000,90)*v,np.zeros((400,2))])+np.pad(tono(210,.03,70)*v,((0,400),(0,0)))
golpe=lambda f=70,d=.5: barre(f*2.1,f,d,9)*1.5+np.pad(ruido(.05,300,2600,60),((0,int(d*SR)-int(.05*SR)),(0,0)))
error=lambda: np.concatenate([tono([196,233],.14,3),tono([165,196],.26,5)])*.8
def exito():
    o=np.zeros((int(1.5*SR),2))
    for i,f in enumerate((659,831,988,1319)): q=tono([f,2*f],1.1,4.5); k=int(i*.075*SR); o[k:k+len(q)]+=q
    return o*.7
ding=lambda f=988: tono([f,f*2.01],1.3,3.4)+np.pad(tono([f*.794,f*1.59],1.3,3.2),((0,0),(0,0)))*0
def campanada(f=220 if MUS else 196,d=2.6): t=tt(d); return st(sum(a*np.sin(2*pi*f*r*t+p)*np.exp(-k*t) for r,a,k,p in ((.5,.5,1.1,0),(1,.8,1.5,1),(1.19,.55,1.9,2),(1.5,.4,2.4,0),(2,.6,2.7,1),(2.52,.28,4,0),(3.0,.22,5,2),(4.1,.16,7,1),(5.4,.1,10,0)))*np.minimum(1,t/.002)*.28)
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
    V(m,'02a_airbus',.1); V(m,'02b',2.55); V(m,'02c',6.35,1); V(m,'02d',7.75); V(m,'02e_airbus',13.2,2)
    for a,b in ((.35,1.05),(1.25,2.05),(2.45,3.25),(3.25,3.6),(3.85,4.65),(5.1,6.15),(6.3,6.75),(7.6,8.05),(8.1,9.35),(9.95,11.6)): E(m,servo(b-a,220+60*(a%1),300),a,-17)
    for t in (2.05,4.7,9.5): E(m,click(1.2),t,-6); E(m,tono([420,630],.14,18),t+.05,-14)
    E(m,error(),2.5,-13); E(m,barre(700,190,.4,3),6.22,-13); E(m,golpe(80,.4),6.62,-5); E(m,error(),6.75,-14); E(m,redoble(2.6),10.4,-16); E(m,'riser',11.2,-13); E(m,'pluma',13.0,-8); E(m,exito(),13.1,-5); E(m,'brillo',13.2,-10)
    for k in range(10): E(m,tono([1046*2**(((k*5)%12)/12)],.12,20),13.3+.07*k,-20)
    for t in (2.62,4.7,8.3,10.6,14.35): E(m,'burbuja',t,-14)
def r06(m):
    m.cama(fx('diner'),0,m.d,-26,.1,.6); V(m,'06a',.05); V(m,'06b',2.45,3 if MUS else 0); V(m,'06c',5.3,1)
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
avion=lambda d: motor(d,74,.8)+st(filtro(RG.normal(0,1,int(d*SR)),700,3600)*.10)
def rampa(a,ini=0.,fin=1.,p=2.): return a*np.linspace(ini**(1/p),fin**(1/p),len(a))[:,None]**p
def radio(n): return st(filtro(lee(f'{VOZ}/{n}.flac').mean(1),420,3300)*1.5)
def r03(m):
    m.cama(fx('cabina'),0,m.d,-22,.1,.6); E(m,tono([659],.5,5),.0,-14); E(m,tono([523],.7,5),.22,-14); V(m,'vuelos',.12,1); E(m,aletas(1.2,34),.0,-11)
    for k in range(4): E(m,aletas(.55,34),4.9+.42*k,-7); E(m,tono([784+60*k],.12,18),5.5+.42*k,-19)
    E(m,aletas(1.1,34),8.55,-6); E(m,exito(),9.6,-13); E(m,'riser',11.0,-13); E(m,aletas(1.3,60),12.1,-5); E(m,'brillo',13.0,-10); E(m,'sobrevuelo',13.0,-13); E(m,'burbuja',13.95,-13)
def r04(m):
    T0,PA=2.55,1.32; JU=T0+5*PA+.12; m.cama(fx('diner'),0,m.d,-25,.1,.6); V(m,'capas',.08,1); E(m,'pluma',.40,-8); E(m,barre(180,520,.5,3,.05),.42,-15)
    for k in range(5): E(m,'pluma',T0+k*PA-.05,-15); E(m,tono([392*2**(q/12) for q in ((0,4,7),(2,6,9),(4,7,11),(5,9,12),(7,11,14))[k]],.6,5),T0+k*PA,-11); E(m,'burbuja',T0+k*PA+.12,-18)
    E(m,'riser',JU-1.2,-11)
    for k in range(1,5): t=JU+.10*k+.17; E(m,golpe(130-14*k,.35),t,-5+k); E(m,ruido(.09,300,3200,40),t,-9)
    f=JU+.57; E(m,golpe(52,.9),f,0); E(m,'plato',f+.05,-8); E(m,'brillo',f+.3,-11); E(m,exito(),f+.35,-10); E(m,ding(1175),f+.8,-13); E(m,'burbuja',f+2.0,-12)
def r05(m):
    C=4.75; m.cama(fx('diner'),0,2.1,-21,.05,.3); m.cama(fx('diner'),C+1.0,m.d,-22,.6,.6); V(m,'hambur',.12,1)
    for t,g in ((2.15,-7),(3.05,-3),(3.85,0)): E(m,golpe(46,.8),t,g); E(m,tono([1870,2810],.25,16),t+.02,g-13); E(m,tono([640,1130],.22,18),t+.10,g-12)
    E(m,rampa(ruido(1.0,60,700,.1,.2),.02,1),3.75,-10); E(m,barre(1500,160,.55,1.2,.05),C-.55,-10); E(m,golpe(38,1.4),C,3); E(m,ruido(.5,80,3000,9),C,-3); E(m,balde(),C+.42,-6); E(m,'plato',C+.12,-5); E(m,tono([1870,2810],.5,8),C+.6,-13)
    E(m,exito(),C+.8,-9); E(m,'brillo',C+.75,-11); E(m,ding(1175),C+2.15,-13); E(m,'burbuja',7.85,-13); E(m,'burbuja',11.45,-12)
def r07(m):
    T=[2.4,5.58,8.61,11.05]; m.cama(fx('diner'),0,m.d,-24,.1,.6); V(m,'treinta5',.05,1)
    for k in range(9): E(m,'tick',.03+.065*k,-12)
    E(m,ding(988),.66,-12)
    for t in (.75,T[1],T[2]):
        for k in range(6): E(m,'tick',t+.04+.075*k,-14)
        E(m,exito() if t==T[2] else ding(1175),t+.52,-12)
    for t in (T[1],T[2]): E(m,click(1.4),t-.68,-5); E(m,golpe(150,.2),t-.68,-9); E(m,'pluma',t-.36,-7)
    E(m,'pluma',T[3]-.35,-9)
    for k in range(3): E(m,'pluma',T[3]-.05+.16*k,-14); E(m,golpe(170,.18),T[3]+.12+.16*k,-9)
    E(m,'brillo',T[3]+.5,-13); E(m,'burbuja',T[3]+1.75,-12)
def r09(m):
    m.cama(fx('pajaros2'),0,2.5,-15,.05,.2); m.cama(fx('diner'),2.4,6.6,-18,.2,.3); m.cama(fx('grillos'),6.5,9.35,-15,.2,.3); m.cama(fx('diner'),9.25,13.45,-20,.2,.3); m.cama(fx('grillos'),13.35,m.d,-16,.2,.6); V(m,'razones',.10,1); V(m,'espera',13.8,1)
    for k,a in enumerate((2.45,6.55,9.28)): E(m,'pluma',a-.30,-8); E(m,golpe(82-8*k,.5),a,-2); E(m,tono([523*2**(k/6),659*2**(k/6)],.5,6),a,-12); E(m,'riser',a-.35,-15); E(m,barre(140,900,.55,1.5,.05),a+.45,-13); E(m,'burbuja',a+.80,-13)
    E(m,'sobrevuelo',10.0,-13); E(m,'pluma',13.23,-10); E(m,'brillo',13.48,-14); E(m,'burbuja',14.93,-12)
def r10(m):
    G,C,SA,BA=3.45,4.15,10.0,10.75; m.cama(fx('diner'),0,m.d,-23,.1,.6)
    for k in range(5): E(m,tono([660],.22,9),.68*k,-6); E(m,golpe(95,.3),.68*k,-6)
    E(m,rampa(redoble(3.3),.1,1),.1,-17); E(m,barre(300,1300,.32,2,.02),G,-9); E(m,tono([1320],.8,4),G+.05,-7); E(m,barre(1600,200,.5,1.2,.05),C-.5,-11); E(m,golpe(48,1.0),C,2); E(m,ruido(.6,1200,11000,7),C,-6); E(m,exito(),C+.12,-5); E(m,'brillo',C+.1,-7); V(m,'antojo',C+.55,1)
    for k in range(7): E(m,ruido(.35,300+90*k,7000,11),C+.5+.47*k+.1*(k%2),-17,.6*(-1)**k)
    E(m,'pluma',SA,-8); E(m,barre(220,700,.5,2,.05),SA+.1,-14); E(m,golpe(60,.7),BA,0); E(m,'plato',BA+.05,-7); E(m,'burbuja',BA+.4,-12); E(m,'burbuja',BA+1.75,-12)
def r11(m):
    TO,PA,C=3.35,5.7,6.95; m.cama(fx('cabina'),0,3.3,-20,.05,.3); a=radio('pista'); m.pon('voz',a,.05,3); E(m,ruido(.08,900,5000,30),.0,-12); E(m,ruido(.10,900,5000,26),3.32,-12); E(m,rampa(avion(TO),.10,1,1.4),0,-9); E(m,rampa(avion(PA-TO+.5),1,.05,1.4),TO,-9)
    E(m,ruido(.5,900,5200,6),TO,-1); E(m,barre(1500,900,.35,5),TO,-11); E(m,golpe(70,.5),TO,-2); E(m,ruido(.35,900,5000,8),TO+.42,-8); E(m,ruido(1.6,500,2600,1.6,.2),TO+.6,-15)
    E(m,servo(.62,200,320),6.12,-9); E(m,click(1.4),6.7,-5); E(m,golpe(55,.8),C,1); E(m,'plato',C+.05,-6); E(m,exito(),C+.35,-8); E(m,'brillo',C+.3,-10); V(m,'aterrizo',C+.15,1); m.cama(fx('diner'),C,m.d,-21,.5,.6); m.cama(fx('grillos'),0,m.d,-26,.2,.5); E(m,'pluma',9.2,-14); E(m,ding(1175),10.05,-13); V(m,'espera',12.35,0); E(m,'burbuja',12.35,-13)
def r13(m):
    m.cama(fx('diner'),0,m.d,-24,.1,.6); V(m,'hambre',.06,1); E(m,servo(.7,160,420),.04,-15); E(m,servo(1.0,160,300),.98,-17); E(m,click(1.2),2.0,-10); E(m,'pluma',2.2,-11)
    for k,(a,n) in enumerate(((2.65,3),(4.87,5),(7.07,8),(10.38,10))):
        E(m,barre(1200,240,.34,1.5,.04),a-.36,-15); E(m,golpe(98-15*k,.55),a,-4+1.4*k); E(m,'plato' if k else balde(),a+.02,-7); E(m,tono([392*2**(q/12) for q in ((0,4,7),(3,7,10),(5,9,12),(7,11,14,19))[k]],.9,3.6),a+.05,-9)
        for q in range(n): E(m,'tick',a-.1+.035*q,-17)
        if k<3: E(m,'pluma',[4.87,7.07,10.38][k]-.42,-12)
    for k in range(3): E(m,tono([740],.30,3,.02),10.58+.84*k,-15); E(m,tono([587],.30,3,.02),11.0+.84*k,-15)
    E(m,exito(),10.53,-9); E(m,'brillo',10.48,-11); E(m,'burbuja',12.75,-12); E(m,'burbuja',13.35,-12)
def r12(m):
    V(m,'12a',.05); V(m,'12b',2.75,-1); m.cama(fx('grillos'),0,m.d,-26,.1,.5); m.cama(fx('diner'),0,m.d,-24,.1,.5)
    for k in range(12): t=2.45+.94*k; E(m,'burbuja',.12+.045*k,-17); E(m,campanada(),t,-7 if k<11 else -4); E(m,'pluma',t,-18); E(m,golpe(110,.18),t+.56,-14); E(m,'plato',t+.57,-19)
    for k in range(12): E(m,'burbuja',13.75+.035*k,-19)
    E(m,'brillo',13.7,-9); E(m,exito(),13.75,-12)
def r14(m):
    V(m,'14a',.05); V(m,'14b',1.36); TI=[2.35,4.45,6.55,8.65]; m.cama(fx('bosque_noche'),0,2.4,-18,.05,.1); m.cama(fx('grillos'),2.35,6.6,-17,.05,.2); m.cama(fx('diner'),6.55,8.7,-15,.05,.15); m.cama(fx('grillos'),8.65,12.2,-19,.05,.1); m.cama(fx('diner'),12.15,m.d,-15,.05,.6)
    for t in TI: E(m,'interruptor',t-.02,-1); E(m,golpe(130,.12),t,-8); E(m,chispa(.26),t,-11); E(m,st(np.sin(2*pi*120*tt(1.6))*.10+np.sin(2*pi*240*tt(1.6))*.05)*env(1.6,.05,1.5)[:,None],t+.2,-16)
    E(m,click(1.4),11.0,-3); E(m,golpe(160,.2),11.26,-9); E(m,'riser',10.3,-13); E(m,'interruptor',12.13,1); E(m,golpe(62,.7),12.15,-3); E(m,chispa(.26),12.15,-10); E(m,exito(),12.35,-10); E(m,'brillo',12.3,-13); E(m,'pluma',13.0,-11); E(m,'burbuja',13.95,-13)
def r15(m):
    V(m,'15a',.05); V(m,'15b',.95); m.cama(motor(4,44,.3),0,m.d,-26,.1,.5); m.cama(fx('diner'),0,m.d,-28,.1,.5)
    TS=12.42
    for t in (0,.28,.67): E(m,click(1),t,-8)
    k=0
    while 1.05+k/15<TS: E(m,tono(620+90*((k*5)%7),.03,70)+ruido(.03,2500,9000,90)*.6,1.05+k/15,-13); k+=1
    for t in (3.4,6.2,9.1,11.6): E(m,'obturador',t,-6)
    for t in (0,.194,.418,.698,1.117): E(m,click(1.2),TS+t,-6)
    E(m,exito(),13.54,-8); E(m,'obturador',14.2,-7)
# canción de cada reel: archivo, velocidad y tramos (del video: desde, hasta; de la canción: desde). Cada arranque está medido para que los golpes caigan juntos
CAN={'r09':('elo',1.,[(0,99,46.28)]),                      # el coro entra con la razón 1; la 2, la 3 y el cierre caen en su compás
'r12':('doce',1.018,[(0,99,8.20)]),                        # «las campanas de la iglesia están sonando» sobre las campanadas (cada una, compás y medio)
'r10':('mosca',1.,[(0,99,97.83)]),                         # «…para no verte más» en la cuenta y la banda entra cuando explota
'r05':('elefante',1.,[(0,6.70,2.32),(6.70,99,16.82)]),     # la escala que baja termina en el golpe; a los 8,6 s entra la melodía
'r13':('tigre',1.,[(0,99,16.83)]),                         # un golpe de guitarra por nivel; la batería entra con el 10
'r01':('yakety',1.,[(0,11.03,5.92),(12.52,99,24.09)]),     # la persecución con las maletas; silencio en el redoble; vuelve al levantar
'r02':('pantera',1.,[(0,99,26.10)]),                       # el tema entra en el segundo agarre, la bajada en el tercero y los metales al ganar
'r06':('queen',1.,[(0,99,54.73)]),                         # «another one bites the dust» termina cuando revienta el vidrio
'r07':('milhoras',1.,[(0,99,29.86)]),                      # el coro entra al terminar la pregunta; tarjetas sobre la caja
'r15':('sindoc',1.,[(0,6.04,11.61),(6.04,99,27.645)])}     # la guitarra con los primeros cambios, la banda cuando se acelera; canta «sin documentos» al frenar
def musica(m,k):
    f,v,tr=CAN[k]; x=lee(f'{MUS}/{f}.mp3')
    if v!=1: x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{MUS}/{f}.mp3','-af',f'aresample={SR},atempo={v}','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
    o=np.zeros((m.n,2)); c=int(.012*SR)
    for j,(a,b,s0) in enumerate(tr):
        i=int(a*SR); n=min(m.n-i,int((b-a)*SR)+c); p=int(s0/v*SR); y=x[p:p+n].astype(float); e=np.ones(len(y)); w=c if j or a else int(.05*SR); e[:w]*=np.sin(np.linspace(0,np.pi/2,w)); w=c if i+n<m.n else int(1.1*SR)
        if i+n<m.n and (j+1==len(tr) or tr[j+1][0]>b+.1): w=int(.14*SR)
        e[-w:]*=np.cos(np.linspace(0,np.pi/2,w)); o[i:i+len(y)]+=y*e[:,None]
    r=np.sqrt((o[np.abs(o).max(1)>.004]**2).mean()); m.mus=o*(.135/r); m.amb*=.4
if __name__=='__main__':
    k,mudo,o=sys.argv[1:4]; dur=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',mudo],capture_output=True,text=True).stdout); m=Mezcla(dur); globals()[k](m); MUS and musica(m,k); m.saca(mudo,o,pico={'r06':-4.}.get(k,-1.2))   # el vidrio, muy agudo, sobresale al comprimir
