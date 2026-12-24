"""Corta el quinto diálogo (los 40.000), dos tomas.   python cortar5.py d5.mp3"""
import sys,subprocess,json,numpy as np
D={'cuarenta':(.02,1.97),'cuarenta_b':(3.45,5.26)}
SR=48000; T=json.load(open('duraciones.json')); a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
for n,(x,y) in D.items():
    s=a[max(0,int((x-.05)*SR)):int((y+.08)*SR)].copy(); k=int(.02*SR); s[:k]*=np.linspace(0,1,k); s[-k:]*=np.linspace(1,0,k); m=np.abs(s)>.02; s*=.12/np.sqrt(np.mean(s[m]**2)); p=np.abs(s).max(); s=np.tanh(s/.9)*.9 if p>.9 else s
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','flac',n+'.flac'],input=s.astype(np.float32).tobytes()); T[n]=round(len(s)/SR,2)
json.dump(T,open('duraciones.json','w')); print({k:T[k] for k in D})
