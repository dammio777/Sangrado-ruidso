"""Agranda x4 los emojis de Apple (160 px) para que se vean nítidos a 2160 de ancho. Uso: python emojis_sr.py modelo.onnx ../emojis"""
import sys,glob,cv2,numpy as np,openvino as ov
from PIL import Image
net=ov.Core().read_model(sys.argv[1]); net.reshape([1,3,176,176]); s=ov.Core().compile_model(net,'CPU')
up=lambda a:np.clip(s(np.pad(a,((8,8),(8,8),(0,0)),mode='edge').transpose(2,0,1)[None].astype('f4'))[0][0].transpose(1,2,0),0,1)[32:-32,32:-32]
for f in sorted(glob.glob(sys.argv[2]+'/*.png')):
    im=Image.open(f).convert('RGBA')
    if im.width!=160: continue
    a=np.asarray(im,'f4')/255; al=a[...,3:]; rgb=a[...,:3]*al; bl=np.zeros_like(rgb); w=np.zeros_like(al)   # color extendido fuera del borde: sin halo
    for r in (1,2,4,8,16):
        k=lambda x:cv2.GaussianBlur(x,(0,0),r).reshape(x.shape)
        kw=k(al); m=(w<.02)&(kw>.02); bl=np.where(m,k(rgb)/np.maximum(kw,1e-4),bl); w=np.where(m,kw,w)
    base=np.where(al>.98,a[...,:3],np.where(al>.05,rgb/np.maximum(al,.05),bl)).clip(0,1)
    c=up(base); m=up(np.repeat(al,3,2)).mean(2,keepdims=True); m=np.clip((m-.06)/.88,0,1)
    Image.fromarray((np.concatenate([c,m],2)*255+.5).astype('u1')).save(f,optimize=True)
