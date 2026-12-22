"""«Una vuelta» con sonido ambiente (sin canción), para poder programarlo. python sonido_vuelta.py video_mudo salida   (FX, VOZ)"""
import sys; from sonido import *
def mezcla(mudo,o,D=12.93):
    m=Mezcla(D); m.cama(fx('pajaros1'),0,7.2,-13,.15,.9); m.cama(fx('carretera'),0,2.4,-19,.1,.6); m.cama(fx('viento'),1.8,7.2,-20,.6,.8); m.cama(fx('diner'),5.3,D,-14,.7,.9)
    m.pon('ef',fx('plato'),7.35,-7); m.pon('ef',fx('burbuja'),10.55,-15); m.saca(mudo,o,lufs=-19.)
if __name__=='__main__': mezcla(*sys.argv[1:3])
