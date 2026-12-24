"""video mudo completo: python rinde.py r14 salida.mp4 [procesos]"""
import sys,time,comun; from base import rinde
if __name__=='__main__':
    m=__import__(sys.argv[1]); import base; t=time.time(); n=int(sys.argv[3]) if len(sys.argv)>3 else 4; rinde(sys.argv[1],'cuadro',int(round(m.DUR*base.FPS)),sys.argv[2],n,n*2); print(sys.argv[1],'listo',round(time.time()-t),'s')
