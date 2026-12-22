# Revelado natural de las fotos de comida: escala con IA solo lo que hace falta, abre sombras, sin contraste duro ni halos.
# uso: python revelar.py <carpeta de trabajo> <foto…>
import sys,os,glob,cv2,numpy as np,openvino as ov
S=sys.argv[1]; R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../'); A=R+'33-dinamicas/assets/'; TMP=S+'/out/rev/'; os.makedirs(TMP,exist_ok=True)
U=glob.glob('/root/.claude/uploads/*/0467ec2f-image.jpg')[0]; G=os.path.dirname(glob.glob('/root/.claude/projects/*/*/tool-results/mcp-Google_Drive-blob-1797968187306-jyax8e.jpg')[0])+'/mcp-Google_Drive-blob-'
C=R+'06-nuevo/src_media/IMG_collage.jpg'
# nombre: (archivo, x,y,w,h, ancho final, escala IA, sombras, saturación, recorte de fondo)
F={'mano':(U,0,860,1080,868,2000,1,.10,1.04,1),'torre':(C,0,230,540,672,1500,1,.12,1.05,1),'avion':(C,542,222,538,672,1500,1,.22,1.06,0),
'patacones':(G+'1797968187306-jyax8e.jpg',230,480,2540,3175,1600,0,.68,.95,0),'chuzo':(G+'1797966904842-0tvp3e.jpg',120,60,2140,2675,1600,0,.30,1.0,0),'airbus':(R+'18-regalo/assets/clean.png',0,380,1080,1043,2160,1,.62,1.02,1),
'bebidas':(R+'06-nuevo/src_media/IMG_bebidas.jpg',480,760,1750,2190,1600,0,.40,1.04,0),'mesa':(R+'19-nuevos/raw/dic06/194936.jpg',0,120,3000,3750,2160,0,.10,.86,0),
'sanduche':(R+'06-nuevo/src_media/IMG_sanduche.jpg',0,400,1080,1350,1600,1,.25,1.0,0)}
core=ov.Core()
def ia(im):
    a=im[...,::-1].astype(np.float32)/255; h,w=a.shape[:2]; T,P=256,16; n=core.read_model(S+'/sr/srvgg_mix06.onnx'); n.reshape([1,3,T+2*P,T+2*P]); s=core.compile_model(n,'CPU',{'INFERENCE_NUM_THREADS':2})
    H,W=(h+T-1)//T*T,(w+T-1)//T*T; p=np.pad(a,((P,H-h+P),(P,W-w+P),(0,0)),mode='reflect'); o=np.empty((H*4,W*4,3),np.float32)
    for y in range(0,H,T):
        for x in range(0,W,T): o[y*4:(y+T)*4,x*4:(x+T)*4]=s(p[y:y+T+2*P,x:x+T+2*P].transpose(2,0,1)[None])[0][0].transpose(1,2,0)[P*4:-P*4,P*4:-P*4]
    return (np.clip(o[:h*4,:w*4],0,1)*255+.5).astype(np.uint8)[...,::-1].copy()
def tono(im,so,sat):
    l=cv2.cvtColor(im.astype(np.float32)/255,cv2.COLOR_BGR2LAB); L=l[...,0]/100; r=max(8,im.shape[1]//40); m=cv2.blur(L,(r,r)); v=cv2.blur(L*L,(r,r))-m*m; a=v/(v+.006); b=m*(1-a); B=cv2.blur(a,(r,r))*L+cv2.blur(b,(r,r)); d=L-B
    N=B+so*(1-B)**2.2*np.sqrt(np.clip(B,0,1))*1.05; N=np.where(N>.86,.86+(N-.86)*.7,N); l[...,0]=np.clip(N+d*1.04,0,1)*100; l[...,1:]*=sat
    return (np.clip(cv2.cvtColor(l,cv2.COLOR_LAB2BGR),0,1)*255+.5).astype(np.uint8)
def masc(im):
    n=core.compile_model(core.read_model(S+'/seg/isnet-general-use.onnx'),'CPU',{'INFERENCE_NUM_THREADS':2}); x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255-.5
    m=list(n(x.transpose(2,0,1)[None]).values())[0][0,0]; m=(m-m.min())/(m.max()-m.min()); return cv2.resize(m,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC)
for k in sys.argv[2:]:
    f,x,y,w,h,out,sr,so,sat,mk=F[k]; im=cv2.imread(f)[y:y+h,x:x+w]; print(k,im.shape,end=' ')
    if sr: g=ia(im); q=cv2.resize(im,(g.shape[1],g.shape[0]),interpolation=cv2.INTER_CUBIC); im=cv2.addWeighted(g,.82,q,.18,0)  # algo de la textura original para que no quede plástico
    im=cv2.resize(im,(out,round(out*h/w)),interpolation=cv2.INTER_AREA); im=tono(im,so,sat); cv2.imwrite(TMP+k+'.png',im)
    if mk: cv2.imwrite(TMP+k+'_m.png',(np.clip(masc(im),0,1)*255).astype(np.uint8))
    print(im.shape)
# recortes finales → assets
def lee(k): return cv2.imread(TMP+k+'.png')
def png(k,im,a): cv2.imwrite(A+k+'.png',np.dstack([im,np.clip(a,0,255).astype(np.uint8)]),[9 and cv2.IMWRITE_PNG_COMPRESSION,9])
if 'final' in os.environ.get('PASO',''):
    # mano: papel, mano y palillo se separan por color (el fondo es naranja plano o casi negro)
    im=lee('mano'); m=cv2.imread(TMP+'mano_m.png',0); h=cv2.cvtColor(cv2.GaussianBlur(im,(0,0),2),cv2.COLOR_BGR2HSV); H,Sa,V=cv2.split(h)
    fondo=((Sa>165)&(H>=8)&(H<=24))|(V<78); f=((~fondo)|(m>170)).astype(np.uint8); f[:, :250]=0; f[:,1760:]=0
    f=cv2.morphologyEx(f,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(f); g=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
    for i in range(1,n):
        if st[i,4]>9000 and st[i,1]<420: g|=(l==i).astype(np.uint8)
    g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))); inv=1-g; n,l,st,_=cv2.connectedComponentsWithStats(inv)
    for i in range(1,n):
        if st[i,4]<20000: g[l==i]=1
    a=cv2.GaussianBlur(cv2.erode(g,np.ones((5,5),np.uint8)).astype(np.float32)*255,(0,0),1.8); png('mano',im,a)
    # torre: mismo plato, fondo de la foto cambiado por una luz cálida lisa
    im=lee('torre').astype(np.float32); m=cv2.imread(TMP+'torre_m.png',0).astype(np.float32)/255; m=cv2.GaussianBlur(np.clip((m-.35)/.4,0,1),(0,0),1.5)[...,None]
    h,w=m.shape[:2]; yy,xx=np.mgrid[0:h,0:w]; r=np.hypot((xx-w*.5)/w,(yy-h*.30)/h)[...,None]; bg=np.array([96,150,196],np.float32)*(1.12-r*.95); bg+=np.random.default_rng(2).normal(0,1.6,(h,w,1))
    so=cv2.GaussianBlur(np.roll(m[...,0],30,0),(0,0),38)[...,None]*np.clip((yy-h*.55)/(h*.3),0,1)[...,None]; bg*=1-.55*so; cv2.imwrite(A+'torre.jpg',np.clip(im*m+bg*(1-m),0,255).astype(np.uint8),[1,93])
    # airbus: el recorte de siempre con el revelado nuevo
    c=cv2.imread(R+'23-cabeza-viernes/assets/airbus_regalo.png',-1); g=cv2.cvtColor(cv2.imread(R+'18-regalo/assets/airbus_sr.png'),6); k=.25; t=cv2.resize(cv2.cvtColor(c[...,:3],6),None,fx=k,fy=k,interpolation=3); mm=cv2.resize(c[...,3],None,fx=k,fy=k,interpolation=3)
    r=cv2.matchTemplate(cv2.resize(g,None,fx=k,fy=k,interpolation=3),t,cv2.TM_CCORR_NORMED,mask=(mm>200).astype(np.uint8)); _,v,_,q=cv2.minMaxLoc(np.nan_to_num(r)); print('airbus',v,q)
    x,y=int(q[0]/k),int(q[1]/k)-760; n=lee('airbus'); H,W=n.shape[:2]; al=np.zeros((H,W),np.float32); yy0=max(y,0); hh=min(c.shape[0]-(yy0-y),H-yy0); al[yy0:yy0+hh,x:x+c.shape[1]]=c[yy0-y:yy0-y+hh,:,3]
    # la tira de papel completa, con su borde real (antes salía rasgada)
    im=cv2.imread(TMP+'airbus_m.png',0).astype(np.float32); yy,xx=np.mgrid[0:H,0:W]; der=(yy>880)&(yy<1800-(xx-1500)*.35)&(xx>1141+(yy-672)*.4287+40); s=np.where(der,np.clip((im-110)*4,0,255),0); s=cv2.GaussianBlur(s,(0,0),1.6); al=np.maximum(al,s)
    # carne: menos morado y un punto más de luz en lo oscuro
    l=cv2.cvtColor(n.astype(np.float32)/255,cv2.COLOR_BGR2LAB); o=np.clip((62-l[...,0])/40,0,1); l[...,0]+=o*5; l[...,1]-=o*2.5; l[...,2]+=o*4; n=(np.clip(cv2.cvtColor(l,cv2.COLOR_LAB2BGR),0,1)*255).astype(np.uint8)
    q=np.argwhere(al>20); (y0,x0),(y1,x1)=q.min(0),q.max(0); print('recorte',x0,y0,x1,y1); png('airbus_fruta',n[y0:y1,x0:x1],al[y0:y1,x0:x1])
    t=lee('bebidas'); l=cv2.cvtColor(t.astype(np.float32)/255,cv2.COLOR_BGR2LAB); m=cv2.GaussianBlur(np.clip((14-l[...,2])/16,0,1),(0,0),4); osc=np.clip((62-l[...,0])/25,0,1); l[...,2]=l[...,2]*(1-m)+m*(12+16*osc); l[...,1]=l[...,1]*(1-m)+m*(3+7*osc); L=l[...,0]/100; l[...,0]=100*np.clip(L+.62*L*L*(1-L)+.10*L*(1-L),0,1); l[...,0]+=m*(1-osc)*5; cv2.imwrite(TMP+'bebidas.png',(np.clip(cv2.cvtColor(l,cv2.COLOR_LAB2BGR),0,1)*255).astype(np.uint8))  # sin el morado de la luz de neón
    for k in ('avion','patacones','chuzo','sanduche','bebidas'): cv2.imwrite(A+k+'.jpg',lee(k),[1,93])
    cv2.imwrite(A+'mesa.jpg',lee('mesa'),[1,86])
