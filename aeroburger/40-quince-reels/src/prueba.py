"""hoja de contacto: python prueba.py r13 salida.jpg t1 t2 … [cols=6]"""
import sys,comun; from base import hoja; m=__import__(sys.argv[1]); c=[a for a in sys.argv[3:] if '=' in a]; ts=[float(a) for a in sys.argv[3:] if '=' not in a]; import cv2; cv2.setNumThreads(2); hoja(sys.argv[1],'cuadro',ts,sys.argv[2],int(c[0][5:]) if c else min(6,len(ts)),330)
