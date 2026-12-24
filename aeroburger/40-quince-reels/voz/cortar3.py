"""Corta el tercer diálogo (frases de los reels comerciales).   python cortar3.py d3.mp3"""
import sys,subprocess,json,numpy as np
D={'pista':(0,3.24),'vuelos':(3.62,5.97),'capas':(6.23,8.43),'treinta':(8.68,10.45),'hambre':(10.80,13.08),'razones':(13.30,15.25),'antojo':(15.51,18.61),'hambur':(18.74,20.35),'aterrizo':(20.60,21.37),'espera':(21.56,23.85)}
SR=48000; T=json.load(open('duraciones.json')); a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
for n,(x,y) in D.items():
    s=a[max(0,int((x-.05)*SR)):int((y+.08)*SR)].copy(); k=int(.02*SR); s[:k]*=np.linspace(0,1,k); s[-k:]*=np.linspace(1,0,k); m=np.abs(s)>.02; s*=.12/np.sqrt(np.mean(s[m]**2)); p=np.abs(s).max(); s=np.tanh(s/.9)*.9 if p>.9 else s
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','flac',n+'.flac'],input=s.astype(np.float32).tobytes()); T[n]=round(len(s)/SR,2)
json.dump(T,open('duraciones.json','w')); print({k:T[k] for k in D})
