"""Caminata de entrada a la terraza (clip de WhatsApp 478x850 a 60 cps): limpieza, Real-ESRGAN x4, estabilizado y mitad de velocidad.
Uso: OUT=carpeta python adentro.py modelo.onnx clip.mp4 inicio duración número suavizado"""
import sys,os,subprocess as sp,numpy as np,cv2,openvino as ov
m,src,t0,d,n,sm=sys.argv[1:7]; O=os.environ['OUT']; w,h=478,850; W,H=1350,2400
net=ov.Core().read_model(m); net.reshape([1,3,h,w]); s=ov.Core().compile_model(net,'CPU',{'INFERENCE_PRECISION_HINT':'bf16','INFERENCE_NUM_THREADS':2})
dec=sp.Popen(['ffmpeg','-v','error','-ss',t0,'-t',d,'-i',src,'-vf',f'fps=60,scale={w}:{h},deblock=filter=strong:block=8,hqdn3d=1.4:1.1:4:4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','8','-preset','ultrafast','-pix_fmt','yuv420p',f'{O}/s_{n}.mp4'],stdin=sp.PIPE); k=0
while len(b:=dec.stdout.read(w*h*3))==w*h*3:
    x=np.frombuffer(b,np.uint8).reshape(h,w,3).astype('f4')/255; r=s(x.transpose(2,0,1)[None])[0][0].transpose(1,2,0).clip(0,1); enc.stdin.write((cv2.resize(r,(W,H),interpolation=cv2.INTER_AREA)*255+.5).astype('u1').tobytes()); k+=1
enc.stdin.close(); enc.wait(); print(n,k,'cuadros')
sp.run(['ffmpeg','-v','error','-y','-i',f'{O}/s_{n}.mp4','-vf',f'vidstabdetect=shakiness=6:accuracy=9:stepsize=8:result={O}/s_{n}.trf','-f','null','-'],check=True)
sp.run(['ffmpeg','-v','error','-y','-i',f'{O}/s_{n}.mp4','-vf',f'vidstabtransform=input={O}/s_{n}.trf:smoothing={sm}:optzoom=1:zoomspeed=0:interpol=bicubic,scale=1080:1920:flags=lanczos,hqdn3d=0:0:3:3,unsharp=5:5:.45,setpts=2*PTS,fps=30','-c:v','libx264','-crf','10','-preset','veryfast','-pix_fmt','yuv420p','-an',f'{O}/v_{n}.mp4'],check=True)
