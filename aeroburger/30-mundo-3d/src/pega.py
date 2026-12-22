"""Pega los parches 4K de arregla.py sobre los cuadros 4K, con borde difuminado. python pega.py carpeta_parches toma4k [respaldo]"""
import sys,os,glob,json,shutil,numpy as np,cv2
p,t,r=sys.argv[1:4]; os.makedirs(r,exist_ok=True); g=np.random.default_rng(2)
for j in sorted(glob.glob(p+'/*.json')):
    n=os.path.basename(j)[:-5]; f=f'{t}/{n}.jpg'; b=f'{r}/{n}.jpg'
    if not os.path.exists(b): shutil.copy(f,b)
    a=cv2.imread(b).astype(np.float32); q=cv2.imread(f'{p}/{n}.png',cv2.IMREAD_UNCHANGED)[...,:3].astype(np.float32)/257; h,w=a.shape[:2]; x0,y0,x1,y1=[int(round(v)) for v in np.array(json.load(open(j)))*(w,h,w,h)]
    m=np.zeros((h,w),np.float32); e=22; m[(y0+e if y0>0 else 0):(y1-e if y1<h else h),(x0+e if x0>0 else 0):(x1-e if x1<w else w)]=1; m=cv2.GaussianBlur(m,(0,0),7)[...,None]; q+=g.triangular(-1,0,1,(h,w))[...,None]
    cv2.imwrite(f,(a*(1-m)+q*m).round().clip(0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,96])
print('pegados',len(glob.glob(p+'/*.json')))
