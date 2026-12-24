"""pega las zonas nuevas sobre los cuadros viejos.  junta.py e02_garra carpeta ini fin salida.mp4 | junta.py ver escena carpeta"""
import json,sys,subprocess,glob,re,os,numpy as np,cv2
S=os.environ.get('RENDERS','r')+'/'; W,H=1080,1920
def viejo(e,a,b):
    """cuadros a..b del render viejo, rgb"""
    for x,y,p in sorted((int(m[0]),int(m[1]),p) for p in glob.glob(S+f'{e}_v1_*.mp4') for m in re.findall(r'_(\d{4})_(\d{4})\.mp4$',p)):
        if y<=a or x>=b: continue
        d=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'select=between(n\\,{max(a,x)-x}\\,{min(b,y)-x-1}),scale=in_color_matrix=bt709:in_range=tv:out_range=pc','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True,check=True).stdout
        for k in range(len(d)//(W*H*3)): yield max(a,x)+k,np.frombuffer(d,np.uint8,W*H*3,k*W*H*3).reshape(H,W,3).copy()
def conserva(e,k):
    """zonas del render viejo que no se tocan (palanca y botón mientras se mueven)"""
    if e!='e02_garra' or k>=312: return None
    m=np.zeros((H,W),'f4'); m[1370:,:440]=1; m[1512:,640:960]=1; return cv2.GaussianBlur(m,(0,0),7)
def pega(f,p,e='',k=0,F=16):
    x0,y0,x1,y1=map(int,open(p[:-4]+'.txt').read().split()); n=cv2.imread(p)
    if e=='e06_vidrio': n=cv2.bilateralFilter(n,5,14,2)      # quita el grano fino del papel
    n=n[...,::-1].astype('f4'); h,w=n.shape[:2]; X=np.minimum(np.arange(w)+1 if x0>0 else 99,np.arange(w)[::-1]+1 if x1<W else 99); Y=np.minimum(np.arange(h)+1 if y0>0 else 99,np.arange(h)[::-1]+1 if y1<H else 99); m=np.clip(np.minimum(X[None],Y[:,None])/F,0,1)[...,None]; m=m*m*(3-2*m); z=conserva(e,k); m=m if z is None else m*(1-z[y0:y1,x0:x1,None]); q=f[y0:y1,x0:x1]; d=np.abs(q-n).mean(2); bo=np.concatenate([d[:F].ravel(),d[-F:].ravel(),d[:,:F].ravel(),d[:,-F:].ravel()]).mean(); f[y0:y1,x0:x1]=np.round(q*(1-m)+n*m).clip(0,255).astype('u1'); return f,bo
if __name__=='__main__':
    if sys.argv[1]=='ver':
        e,c=sys.argv[2:4]; r=[]
        for p in sorted(glob.glob(c+'/????.png')):
            k=int(os.path.basename(p)[:4]); f=next(viejo(e,k,k+1))[1]; g,bo=pega(f.copy(),p,e,k); print(k,'diferencia en el borde',round(float(bo),2)); r.append(np.vstack([cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA),cv2.resize(g,(540,960),interpolation=cv2.INTER_AREA)]) if len(sys.argv)>4 else cv2.resize(g,(720,1280),interpolation=cv2.INTER_AREA))
        cv2.imwrite(c+'.jpg',np.hstack(r)[...,::-1],[1,90])
    else:
        e,c,a,b,o=sys.argv[1:6]; a,b=int(a),int(b); M=json.load(open(c+'/mapa.json')); q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','7','-pix_fmt','yuv444p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',o],stdin=subprocess.PIPE); B=[]
        for k,f in viejo(e,a,b): g,bo=pega(f,f'{c}/{M[str(k)]:04d}.png',e,k); B.append(bo); q.stdin.write(g.tobytes())
        q.stdin.close(); q.wait(); print(o,len(B),'cuadros · borde medio',round(float(np.mean(B)),2),'peor',round(float(np.max(B)),2))
