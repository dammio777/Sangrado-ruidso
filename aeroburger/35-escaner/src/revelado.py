"""Limpia el grano del escáner y marca los bordes, como la pantalla real. Uso: python revelado.py entrada.png"""
import sys,os,cv2,numpy as np
x=cv2.imread(sys.argv[1]).astype('f4')/255; d=cv2.bilateralFilter(cv2.medianBlur(x,3),7,.10,2.2); L=np.clip(d+.55*(d-cv2.GaussianBlur(d,(0,0),2.2))+.18*(d-cv2.GaussianBlur(d,(0,0),14)),0,1)
cv2.imwrite(os.path.dirname(os.path.abspath(__file__))+'/../assets/escaner.png',(np.clip(L**1.12,0,1)*255+.5).astype('u1'))
