"""Mezcla de la maqueta. python sonido3d.py video_mudo salida   (FX, VOZ)"""
import os,sys; _A=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,_A+'/../../29-santa-elena/src'); from sonido import *
def paneo(a,p0,p1): k=np.linspace(p0,p1,len(a)); return a*np.stack([np.minimum(1,1-k),np.minimum(1,1+k)],1)
def sobre(a,ent,sal): n=len(a); e=np.ones(n); k=int(ent*SR); e[:k]=np.sin(np.linspace(0,np.pi/2,k))**2; k=int(sal*SR); e[-k:]*=np.cos(np.linspace(0,np.pi/2,k))**2; return a*e[:,None]
def mezcla(mudo,o,D=13.8):
    m=Mezcla(D); v=lee(VOZ+'/mesa.mp3'); c=lambda x,y:v[int(x*SR):int(y*SR)]
    for x,y,t in ((0,4.40,.15),(4.40,6.86,4.40),(6.86,8.98,7.20),(8.98,10.68,9.53)): m.pon('voz',c(x,y),t)
    m.cama(fx('pajaros2'),0,4.6,-17,.02,1.8); m.cama(fx('grillos'),.9,7.2,-19,1.2,.5); m.cama(fx('viento'),2.2,6.4,-21,1.,1.2); m.cama(fx('diner'),4.6,D,-20,1.6,.6)
    a=lee(FX+'/cabina.wav',1,3.2); m.pon('ef',paneo(sobre(filtro(a,60,900),.05,1.9),-.7,.8),0,-7); a=lee(FX+'/carretera.wav',2.0,2.8); m.pon('ef',paneo(sobre(filtro(a,None,2600),.05,1.6),-.5,.9),0,-15)
    for t in (.75,1.0): m.pon('ef',fx('interruptor'),t,-9)
    m.pon('ef',fx('brillo'),.80,-22); m.pon('ef',filtro(fx('barrido'),None,2400),3.55,-15); m.pon('ef',fx('campana'),5.55,-20)
    m.pon('ef',lee(AB_+'/25-biblioteca-hd/clips/mesa_airbus.mp4',.42,2.6),7.2,-4); m.pon('ef',fx('plato'),8.22,-5); a=lee(FX+'/cabina.wav',2,3.4); m.pon('ef',paneo(sobre(filtro(a,90,1400),.9,1.5),.8,-.7),9.2,-15)
    for t in (1.42,2.18,3.32): m.pon('ef',fx('burbuja'),t,-15)
    m.pon('ef',fx('burbuja'),11.62,-13); m.saca(mudo,o)
AB_=_A+'/../..'
if __name__=='__main__': mezcla(*sys.argv[1:3])
