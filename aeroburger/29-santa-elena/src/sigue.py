"""Seguimiento: matrices que llevan el primer cuadro del plano a cada cuadro (coordenadas 1080x1920)."""
from base import *
def sigue(p,t0,dur,modo='sim',zona=None,dx=.5):
    cl=Clip(p,t0,dx); n=int(round(dur*FPS))+1; M=np.eye(3); o=[M.tolist()]; a=None; e=.5
    for i in range(n):
        g=cv2.cvtColor(cl(i/FPS,540,960).copy(),cv2.COLOR_RGB2GRAY); g=cv2.createCLAHE(3,(8,8)).apply(g)
        if a is not None:
            m=np.zeros_like(g); z=zona or (0,0,1,1); m[int(z[1]*960):int(z[3]*960),int(z[0]*540):int(z[2]*540)]=255; q=cv2.goodFeaturesToTrack(a,500,.008,7,mask=m); r,s1,_=cv2.calcOpticalFlowPyrLK(a,g,q,None,winSize=(27,27),maxLevel=4); b,s2,_=cv2.calcOpticalFlowPyrLK(g,a,r,None,winSize=(27,27),maxLevel=4); ok=(s1.ravel()==1)&(np.abs(b-q).max((1,2))<.7); A=q[ok].reshape(-1,2)/e; B=r[ok].reshape(-1,2)/e
            T,_=(cv2.estimateAffinePartial2D if modo!='hom' else cv2.findHomography)(A,B,ransacReprojThreshold=3) if modo!='hom' else cv2.findHomography(A,B,cv2.RANSAC,3)
            if modo!='hom': T=np.vstack([T,[0,0,1]])
            M=T@M; o.append((M/M[2,2]).tolist())
        a=g
    return o
C=AB+'/25-biblioteca-hd/clips/'; O=os.environ.get('OUT',AQUI+'/../salida')
PL={ # nombre: clip, inicio, duración, modo, zona
 'b1':(O+'/164121.mp4',3.0,2.9,'sim',(0,0,1,.45)),'b2':(C+'llegada_letrero.mp4',5.75,1.95,'sim',(0,0,1,1)),'b3':(C+'llegada_letrero.mp4',3.95,1.9,'sim',(0,0,1,1)),'b4':(C+'noche_letrero_recorrido.mp4',9.0,4.6,'sim',None),'b5':(C+'noche_terraza.mp4',.7,2.6,'sim',(0,.2,1,1)),'b6':(C+'mesa_airbus.mp4',.8,3.0,'sim',(0,0,1,.45)),
 'c3':(C+'mesa_airbus.mp4',3.9,1.75,'sim',(.1,.3,.95,.85)),'c1':(C+'noche_lampara_luna.mp4',0.,4.8,'hom',(.35,.1,1,.85)),'c5':(C+'noche_letrero_recorrido.mp4',6.95,1.35,'hom',(.1,.1,.95,.8))}
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    ks=sys.argv[1:] or list(PL)
    with ThreadPoolExecutor(3) as ex: r=dict(zip(ks,ex.map(lambda k:sigue(*PL[k][:5]),ks)))
    f=AQUI+'/../datos/seguimiento.json'; o=json.load(open(f)) if os.path.exists(f) else {}; o.update(r); json.dump(o,open(f,'w')); I=[]
    for k in ks:
        cl=Clip(PL[k][0],PL[k][1]); n=len(r[k])
        for i in (0,n//2,n-1):
            q=cl(i/FPS).copy(); M=np.array(r[k][i]); 
            for x,y in ((300,500),(780,500),(540,900),(300,1200),(780,1200)): v=M@[x,y,1]; v=v/v[2]; abs(v[0])<3000 and abs(v[1])<3000 and cv2.circle(q,(int(v[0]),int(v[1])),16,(255,0,0),-1)
            I.append(cv2.resize(q,(270,480),interpolation=cv2.INTER_AREA))
    while len(I)%9: I.append(I[0]*0)
    cv2.imwrite('/tmp/sg.jpg',np.vstack([np.hstack(I[j:j+9]) for j in range(0,len(I),9)])[...,::-1])
