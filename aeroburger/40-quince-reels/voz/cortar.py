"""Corta los dos diálogos (Andrea y Francisco, voces de vidIQ) en frases sueltas con los tiempos medidos por silencios.   python cortar.py d1.mp3 d2.mp3"""
import sys,subprocess,json,numpy as np
D1={'01a':(.03,1.58),'01b':(1.87,4.22),'01c':(4.43,5.21),'02a':(5.56,7.64),'02b':(7.86,8.53),'02c':(8.70,9.90),'02d':(10.15,11.17),'02e':(11.56,12.28),'03a':(12.60,16.68),'03b':(17.24,18.56),'03c':(19.0,20.54),'03d':(21.01,22.63),'03e':(23.06,24.58),'03f':(25.09,26.93),'04a':(27.16,30.69),'05a':(30.97,34.39),'05a2':(34.64,36.17),'05b':(36.43,38.02),'05c':(38.48,38.95),'05d':(39.41,39.96),'05e':(40.44,40.96),'05f':(41.36,42.35),'05g':(42.73,44.14),'05h':(44.39,45.77)}
D2={'06a':(.03,2.11),'06b':(2.46,3.15),'06c':(3.41,4.25),'07a':(4.64,7.62),'07b':(8.22,8.69),'07c':(9.05,10.43),'07d':(10.77,11.36),'08a':(11.68,12.50),'08b':(12.85,15.84),'09a':(16.19,17.95),'09b':(18.25,19.06),'09c':(19.37,20.02),'09d':(20.28,20.72),'10a':(21.25,24.01),'10b':(24.38,24.83),'10c':(25.22,26.51),'10d':(27.0,28.83),'12a':(29.10,31.21),'12b':(31.55,33.01),'13a':(33.22,34.75),'13b':(35.10,36.32),'14a':(36.53,37.70),'14b':(37.96,39.35),'15a':(39.63,40.19),'15b':(40.57,42.40)}
SR=48000; T={}
for f,D in ((sys.argv[1],D1),(sys.argv[2],D2)):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    for n,(x,y) in D.items():
        s=a[max(0,int((x-.05)*SR)):int((y+.10)*SR)].copy(); k=int(.02*SR); s[:k]*=np.linspace(0,1,k); s[-k:]*=np.linspace(1,0,k); m=np.abs(s)>.02; s*=.12/np.sqrt(np.mean(s[m]**2)); p=np.abs(s).max(); s=np.tanh(s/.9)*.9 if p>.9 else s
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','flac',n+'.flac'],input=s.astype(np.float32).tobytes()); T[n]=round(len(s)/SR,2)
json.dump(T,open('duraciones.json','w')); print(T)
