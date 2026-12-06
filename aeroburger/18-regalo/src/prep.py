"""Hace súper-resolución x4 por mosaicos."""
import sys, numpy as np, onnxruntime as ort
from PIL import Image
model=sys.argv[1]
b=np.asarray(Image.open('assets/clean.png').convert('RGB'),np.float32); H,W,_=b.shape   # clean.png: icono rellenado copiando textura vecina
so=ort.SessionOptions(); so.intra_op_num_threads=4; s=ort.InferenceSession(model,so,providers=['CPUExecutionProvider'])
x=b/255; T=256; P=16; out=np.zeros((H*4,W*4,3),np.float32)
for y0 in range(0,H,T):
    for x0 in range(0,W,T):
        ya,xa=max(0,y0-P),max(0,x0-P); yb,xb=min(H,y0+T+P),min(W,x0+T+P)
        t=x[ya:yb,xa:xb].transpose(2,0,1)[None].astype(np.float32)
        r=s.run(None,{'input':t})[0][0].transpose(1,2,0)
        oy,ox=(y0-ya)*4,(x0-xa)*4; h,w=min(T,H-y0)*4,min(T,W-x0)*4
        out[y0*4:y0*4+h,x0*4:x0*4+w]=r[oy:oy+h,ox:ox+w]
im=Image.fromarray((np.clip(out,0,1)*255+.5).astype(np.uint8))
im.resize((W*2,H*2),Image.LANCZOS).save('assets/airbus_sr.png'); print('ok',im.size)
