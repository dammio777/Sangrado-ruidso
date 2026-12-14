"""Biblioteca HD: upscale de clips a 1080 de ancho (vertical 1080x1920) con Real-ESRGAN compacto x4 (OpenVINO en bf16: usa AMX del CPU, ~0,8 s por cuadro a 478x850).
Cadena: ffmpeg (autorotación, limpieza suave de bloques de WhatsApp) → SR x4 por cuadro → Lanczos a 1080
→ ffmpeg (denoise temporal leve contra el parpadeo, nitidez suave, H.264 CRF 17 (cada archivo < 100 MB para GitHub), audio original).
Uso: python3 upscale.py modelo.onnx entrada.mp4 salida.mp4 [--sr|--copy] [--max-seg N]"""
import sys, subprocess, json, time, numpy as np, openvino as ov
from PIL import Image
m, src, dst = sys.argv[1:4]; mode = '--copy' if '--copy' in sys.argv else '--sr'
maxs = float(sys.argv[sys.argv.index('--max-seg')+1]) if '--max-seg' in sys.argv else None
pr = json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate:stream_side_data=rotation','-of','json',src]))['streams'][0]
w, h = pr['width'], pr['height']
rot = abs(int(next((d.get('rotation',0) for d in pr.get('side_data_list',[])), 0)))
if rot in (90, 270): w, h = h, w
fps = '30'
# tamaño final: lado corto 1080 (vertical 1080x1920 aprox., horizontal 1920x1080), alto par
if w <= h: W, H = 1080, int(round(h*1080/w/2))*2
else: H, W = 1080, int(round(w*1080/h/2))*2
lim = ['-t', str(maxs)] if maxs else []
has_audio = bool(subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip())
enc_in = ['-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',fps,'-i','-']
aud = ([*lim, '-i', src, '-map','0:v','-map','1:a','-c:a','aac','-b:a','192k','-shortest'] if has_audio else [])
post = 'hqdn3d=0:0:2.5:2.5,unsharp=5:5:0.45:5:5:0,format=yuv420p' if mode=='--sr' else 'format=yuv420p'
enc = subprocess.Popen(['ffmpeg','-v','error','-y',*enc_in,*aud,'-vf',post,'-c:v','libx264','-preset','slow','-crf','17','-movflags','+faststart',dst],stdin=subprocess.PIPE)
if mode == '--copy':
    dec = subprocess.Popen(['ffmpeg','-v','error',*lim,'-i',src,'-vf',f'fps={fps},scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    while (b := dec.stdout.read(W*H*3)) and len(b) == W*H*3: enc.stdin.write(b)
else:
    core = ov.Core(); net = core.read_model(m); net.reshape([1, 3, h, w])
    s = core.compile_model(net, 'CPU', {'INFERENCE_PRECISION_HINT': 'bf16', 'PERFORMANCE_HINT': 'LATENCY'})
    # limpieza previa: deblock + denoise espacial leve (los bloques de WhatsApp se amplifican si no)
    pre = f'fps={fps},deblock=filter=strong:block=8,hqdn3d=1.2:1.0:2:2'
    dec = subprocess.Popen(['ffmpeg','-v','error',*lim,'-i',src,'-vf',pre,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    n, t0 = 0, time.time()
    while (b := dec.stdout.read(w*h*3)) and len(b) == w*h*3:
        x = np.frombuffer(b, np.uint8).reshape(h, w, 3).astype(np.float32)/255
        r = s(x.transpose(2,0,1)[None])[0][0].transpose(1,2,0)
        im = Image.fromarray((np.clip(r,0,1)*255+.5).astype(np.uint8)).resize((W,H), Image.LANCZOS)
        enc.stdin.write(im.tobytes()); n += 1
        if n % 60 == 0: print(f'{src.split("/")[-1]} {n} cuadros {(time.time()-t0)/n:.2f}s/c', flush=True)
enc.stdin.close(); enc.wait(); print('ok', dst, W, H)
