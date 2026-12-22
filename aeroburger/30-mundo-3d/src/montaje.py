"""«Santa Elena cabe en una mesa»: toma 3D + plano real con el avioncito encima + cierre. python montaje.py [hoja salida.jpg t...]
   TOMA = cuadros 4K de la toma · AVI = cuadros del avioncito · ESC=2 rinde en 4K"""
import os,sys; _A=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,_A+'/../../29-santa-elena/src'); sys.path.insert(0,_A)
import base; from base import *
TOMA,AVI,OUT=os.environ['TOMA'],os.environ['AVI'],os.environ['OUT']; base._voces=json.load(open(_A+'/../datos/voces.json')); SEG=json.load(open(_A+'/../datos/seguimiento_mesa.json')); TA=7.2; DUR=13.8; N=int(DUR*FPS); C0=.42; BAJA=88  # al cierre el avioncito vuela más bajo, para no cruzar el texto
plato=Clip(AB+'/25-biblioteca-hd/clips/mesa_airbus.mp4',0)
def resplandor(im,um=.70,am=.55):
    """halo cálido alrededor de los bombillos"""
    h,w=im.shape[:2]; p=cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA).astype(np.float32)/255; l=p*np.clip((p.max(2)-um)/(1-um),0,1)[...,None]**1.5; g=sum(k*cv2.GaussianBlur(l,(0,0),s*S) for s,k in ((2.5,.45),(9,.40),(28,.35)))*np.array([1.,.80,.55],np.float32); g=cv2.resize(g,(w,h)); f=im.astype(np.float32)/255; return ((1-(1-f)*(1-np.clip(g*am,0,1)))*255+.5).clip(0,255).astype(np.uint8)
def mundo(i):
    a=cv2.imread(f'{TOMA}/{i:04d}.jpg')[...,::-1]; w,h=int(W*S),int(H*S); a=a if a.shape[1]==w else cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA); n=ss(2.6,5.6,i/FPS); return color(resplandor(a,.80-.14*n,.34+.36*n),1.03+.09*n,1.10,1.13,.02)
def mesa(t):
    u=C0+t-TA; im=color(plato(min(u,5.60)),1.03,1.12,1.06,.02); i=int(round((t-8.5)*FPS)); f=f'{AVI}/{i:04d}.png'
    if i>=0 and os.path.exists(f):
        a=cv2.imread(f,-1).astype(np.float32); a[...,:3]*=a[...,3:]/255; k=min(max(int(round(min(u,5.60)*30))-SEG['desde'],0),len(SEG['dx'])-1); e=im.shape[0]/a.shape[0]; a=cv2.warpAffine(a,np.float32([[e,0,SEG['dx'][k]*S+(im.shape[1]-a.shape[1]*e)/2],[0,e,(SEG['dy'][k]+BAJA*ss(10.9,11.8,t))*S]]),(im.shape[1],im.shape[0]),flags=cv2.INTER_CUBIC); al=np.clip(a[...,3:]/255,0,1); im=(im*(1-al)+np.clip(a[...,2::-1],0,255)).clip(0,255).astype(np.uint8)
    return im
def emoji(c,t,t0,fin,cod,x,y,w):
    k=spring(t0,t,1.9,7.5)*(1-ss(fin,fin+.22,t))
    if k>.01: pon(c,imagen(EMO+cod+'.png'),x,y+4*math.sin((t-t0)*2.4),w,min(1,k*1.4),rot=(1-min(k,1))*-14,esc=k)
def cuadro(i):
    t=i/FPS; im=mundo(i) if t<TA-1e-6 else mesa(t); q,s,c=lienzo(im)
    if t<TA: degradado(c,1180,1920,0,.62)
    else: degradado(c,1300,1920,0,.70); degradado(c,0,760,.62*(.55+.45*ss(11.1,11.6,t)),0)
    for t0,cod,x in ((1.42,'1f490',400),(2.18,'1f332',540),(3.32,'2708-fe0f',680)): emoji(c,t,t0,4.18,cod,x,1330,104)
    if t>=11.35:
        palabras(c,'Comenta',540,266,11.40,t,'Medium',58,.05,sombra=.55); palabras(c,'«mesa»',540,408,11.62,t,'SemiBold',156,.05,sombra=.45,tr=-.035); palabras(c,'y te mandamos la ubicación',540,488,12.00,t,'Medium',46,.08,sombra=.55)
    dialogo(c,t,'m',1500); return grano(q[...,:3],i,3.0)
if __name__=='__main__':
    if sys.argv[1:2]==['hoja']: hoja('montaje','cuadro',[float(x) for x in sys.argv[3:]],sys.argv[2],6)
    else: rinde('montaje','cuadro',N,OUT+'/m_mudo.mp4')
