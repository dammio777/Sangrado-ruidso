"""Mezcla de voz, ambiente y efectos. Uso: python sonido.py a|b|c|d|e video_mudo salida. Sin música (la pone la marca en Instagram).
   FX = carpeta con efectos de la biblioteca de vidIQ · VOZ = carpeta con los diálogos."""
import sys,os,subprocess,numpy as np; from scipy.signal import butter,sosfilt
FX,VOZ,SR=os.environ['FX'],os.environ['VOZ'],48000
def lee(p,ini=0,dur=None):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ini),'-i',p]+(['-t',str(dur)] if dur else [])+['-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2); return a.copy()
fx=lambda n:lee(f'{FX}/{n}.wav')
def filtro(a,lo=None,hi=None,o=2):
    if lo: a=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),a,axis=0)
    if hi: a=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),a,axis=0)
    return a
def bucle(a,dur,cr=1.2):
    """alarga un ambiente con cruces suaves"""
    n=int(dur*SR); c=int(min(cr,len(a)/SR/3)*SR); o=np.zeros((n+len(a),2)); r=np.sin(np.linspace(0,np.pi/2,c))[:,None]; b=a.copy(); b[:c]*=r; b[-c:]*=r[::-1]; p=0
    while p<n: o[p:p+len(b)]+=b; p+=len(b)-c
    return o[c//2:c//2+n] if c//2+n<=len(o) else o[:n]
class Mezcla:
    def __init__(s,dur): s.n=int(round(dur*SR)); s.d=dur; s.amb=np.zeros((s.n,2)); s.ef=np.zeros((s.n,2)); s.voz=np.zeros((s.n,2))
    def pon(s,cap,a,t,db=0,pan=0.,vuelta=False):
        a=np.asarray(a)*10**(db/20)*np.array([min(1,1-pan),min(1,1+pan)]); i=int(t*SR); d=getattr(s,cap)
        if vuelta: d[(i+np.arange(len(a)))%s.n]+=a; return
        if i<0: a=a[-i:]; i=0
        a=a[:max(0,s.n-i)]; d[i:i+len(a)]+=a
    def cama(s,a,t0,t1,db,ent=.5,sal=.5):
        """ambiente entre t0 y t1 con entrada y salida suaves"""
        a=bucle(a,t1-t0); n=len(a); e=np.ones(n); k=max(1,int(ent*SR)); e[:k]*=np.sin(np.linspace(0,np.pi/2,k)); k=max(1,int(sal*SR)); e[-k:]*=np.cos(np.linspace(0,np.pi/2,k)); s.pon('amb',a*e[:,None],t0,db,vuelta=t0<0 or t1>s.d)
    def saca(s,mudo,o,lufs=-14.,pico=-1.2):
        v=np.abs(s.voz).max(1); w=int(.03*SR); env=np.sqrt(np.convolve(v**2,np.ones(w)/w,'same')); g=np.clip(env/.05,0,1); k=int(.18*SR); g=np.convolve(g,np.ones(k)/k,'same'); m=s.amb*(1-.62*g)[:,None]+s.ef*(1-.30*g)[:,None]+s.voz
        p=o+'.wav'; q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-',p],stdin=subprocess.PIPE); q.stdin.write(m.astype(np.float32).tobytes()); q.stdin.close(); q.wait()
        import json,re; t=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr; I=float(json.loads(t[t.rindex('{'):t.rindex('}')+1])['input_i']); m=m*10**((lufs-I)/20); L=10**(pico/20)
        # limitador suave (el bucle del afiche queda intacto)
        x=np.abs(m).max(1); from scipy.ndimage import maximum_filter1d,uniform_filter1d; h=np.minimum(1,L/np.maximum(maximum_filter1d(x,int(.006*SR),mode='wrap'),1e-9)); h=uniform_filter1d(h,int(.006*SR),mode='wrap'); m=np.clip(m*h[:,None],-L,L)
        q=subprocess.Popen(['ffmpeg','-v','error','-y','-i',mudo,'-f','f32le','-ar',str(SR),'-ac','2','-i','-','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',o],stdin=subprocess.PIPE); q.stdin.write(m.astype(np.float32).tobytes()); q.stdin.close(); q.wait(); os.remove(p); print(o,'entrada',round(I,1),'LUFS')
def radio(a):
    """voz por radio de torre: banda angosta, saturación leve y un hilo de estática"""
    b=filtro(a,420,3100,3); r=np.abs(b).max()+1e-9; b=np.tanh(b/r*2.6)*r*.62; g=np.random.default_rng(3).normal(0,1,(len(a),1)); return b+filtro(np.repeat(g,2,1),900,4200)*.006
def a(m):
    v=lee(VOZ+'/vuelo.mp3'); c=lambda x,y:v[int(x*SR):int(y*SR)]
    for x,y,rd in ((0,3.60,0),(3.60,7.52,1),(7.52,10.50,0),(10.50,14.62,1),(14.62,18.9,0)): m.pon('voz',radio(c(x,y)) if rd else c(x,y),x,1.5 if rd else 0)
    for t in (3.56,7.46,10.46,14.56): m.pon('ef',filtro(fx('dial'),500,5000),t,-12)
    m.cama(filtro(fx('cabina'),None,2600),0,2.7,-9,.05,.9); m.cama(fx('viento'),1.8,11.05,-13,.9,.3); m.cama(filtro(fx('cabina'),None,900),2.2,11.05,-17,.8,.3)
    m.pon('ef',fx('campana'),.02,-13); m.pon('ef',filtro(fx('riser'),None,5000),1.35,-10); m.pon('ef',fx('riser'),9.45,-9); m.pon('ef',fx('burbuja'),8.05,-20)
    m.cama(fx('pajaros2'),11.05,12.4,-14,.05,.1); m.cama(fx('grillos'),12.35,13.4,-15,.05,.1); m.cama(fx('diner'),13.35,16.8,-17,.05,.15); m.cama(fx('bosque_noche'),16.7,18.9,-14,.1,.3)
    for t in (12.27,13.27,16.67): m.pon('ef',fx('pluma'),t,-15)
def b(m):
    m.cama(fx('pajaros2'),0,6.55,-6,.05,.25); m.cama(fx('pajaros1'),2.6,6.5,-8,.3,.3); m.cama(fx('viento'),0,6.55,-13,.05,.25); m.cama(fx('diner'),6.45,9.55,-8,.08,.12); m.cama(fx('grillos'),9.45,16.55,-9,.08,.5); m.cama(fx('bosque_noche'),9.45,12.1,-10,.1,.4); m.cama(fx('diner'),11.95,16.55,-13,.2,.5)
    for t in (0.0,2.75,4.55,6.5,9.5,12.0): m.pon('ef',fx('pluma'),t-.05,-14,)
def c(m):
    m.pon('voz',lee(VOZ+'/detalles.mp3'),0); m.cama(fx('grillos'),0,6.0,-19,.05,.2); m.cama(fx('diner'),0,17.9,-20,.1,.4); m.cama(fx('bosque_noche'),14.8,17.9,-18,.2,.4)
    for t in (1.12,2.68,7.0): m.pon('ef',fx('burbuja'),t,-14)
    for t in (4.74,5.92,9.68,11.02,13.42,14.80): m.pon('ef',fx('pluma'),t,-15)
    for k,t in enumerate((7.5,7.86,8.15,8.4,8.62,8.85)): m.pon('ef',fx('lapiz'),t,-9,(-.3,.3)[k%2])
    m.pon('ef',fx('campana'),8.6,-17); [m.pon('ef',fx('tick'),10.0+k*.09,-9-k*.4) for k in range(7)]
def d(m):
    m.pon('voz',lee(VOZ+'/plan.mp3'),0); m.cama(fx('pajaros2'),0,12.4,-19,.1,.6); m.cama(fx('viento'),0,17.2,-24,.1,.5); m.cama(fx('diner'),13.9,17.3,-20,.4,.4); m.cama(fx('grillos'),15.4,19.9,-20,.4,.4)
    for t in (1.75,7.35,10.75,17.0): m.pon('ef',fx('pluma'),t,-14)
    for t in (4.05,8.8,12.4): m.pon('ef',fx('burbuja'),t,-10)
    for t in (7.55,7.95,8.35,11.0,11.4,11.8): m.pon('ef',fx('lapiz'),t,-15)
    for t in (14.05,15.6): m.pon('ef',fx('obturador'),t,-11)
def e(m): # todo da la vuelta: bucle perfecto
    m.cama(fx('pajaros2'),-1.4,5.6,-6,1.2,1.8); m.cama(fx('pajaros1'),3.0,7.8,-12,1,1.5); m.cama(fx('viento'),0,15,-15,.01,.01); m.cama(fx('grillos'),7.2,14.4,-10,1.6,1.2); m.cama(fx('bosque_noche'),8.0,14.6,-10,1.5,1.2); m.pon('ef',filtro(fx('cabina')[:int(4*SR)]*np.sin(np.linspace(0,np.pi,int(4*SR)))[:,None],None,700),0,-20)
if __name__=='__main__':
    k,mudo,o=sys.argv[1:4]; dur=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',mudo],capture_output=True,text=True).stdout); m=Mezcla(dur); globals()[k](m); m.saca(mudo,o,-14. if k in 'acd' else -19.)
