"""Súper-resolución x4 (Real-ESRGAN compacto) cuadro por cuadro → 1080x1920. Uso: python sr_frames.py modelo.onnx dir_lo dir_hi"""
import sys, os, numpy as np, onnxruntime as ort
from PIL import Image
m, lo, hi = sys.argv[1:4]
so=ort.SessionOptions(); so.intra_op_num_threads=4; s=ort.InferenceSession(m,so,providers=['CPUExecutionProvider'])
for f in sorted(os.listdir(lo)):
    if os.path.exists(os.path.join(hi,f)): continue
    x=np.asarray(Image.open(os.path.join(lo,f)).convert('RGB'),np.float32)/255
    r=s.run(None,{'input':x.transpose(2,0,1)[None]})[0][0].transpose(1,2,0)
    Image.fromarray((np.clip(r,0,1)*255+.5).astype(np.uint8)).resize((1080,1920),Image.LANCZOS).save(os.path.join(hi,f),compress_level=1)
print('ok')
