"""Quita las tomas de patacones y chuzos de dos reels ya terminados (28 y 29 dic) sin volver a renderizar todo.
    python sin_patacones.py noche entrada.mp4 salida.mp4   |   python sin_patacones.py ultimo entrada.mp4 salida.mp4"""
import sys,cv2,numpy as np,subprocess
modo,ent,sal=sys.argv[1:4]; v=cv2.VideoCapture(ent); F=[]; N=int(v.get(7)); SR=48000
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',ent,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
A0,D=(15.10,2.8) if modo=='noche' else (10.65,2.0)
i,j,x=int(A0*SR),int((A0+D)*SR),int(.03*SR); u=np.linspace(0,1,x)[:,None]; b=np.vstack([a[:i],a[i:i+x]*np.cos(u*np.pi/2)+a[j:j+x]*np.sin(u*np.pi/2),a[j+x:]]).astype(np.float32); b.tofile(sal+'.f32')
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-f','f32le','-ar',str(SR),'-ac','2','-i',sal+'.f32','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-profile:v','high','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',sal],stdin=subprocess.PIPE)
w=lambda f:p.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes()); K=[]
for k in range(N):
    ok,f=v.read()
    if not ok: break
    if modo=='noche':
        if k<454 or k>=538: w(f)
    else:
        if k<312: w(f)
        elif k<=322: K.append(f.astype(np.float32))
        if k==322:                                          # la tarjeta de la CTA dura 12 cuadros más y cierra con destello
            for q in range(23):
                z=q*10/22; n=int(z); r=z-n; g=K[n]*(1-r)+K[min(10,n+1)]*r; w(g if q<21 else g*(1.25 if q==21 else 1.7)+(12 if q==21 else 95))
        if k>=395: h=f.astype(np.float32); w(h*4.2+40 if k==395 else h*1.7+12 if k==396 else h)
p.stdin.close(); p.wait(); import os; os.remove(sal+'.f32')
