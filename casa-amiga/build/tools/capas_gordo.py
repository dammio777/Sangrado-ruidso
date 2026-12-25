# Gordo recortado en capas de papel a partir de su foto real: contornos por tono
import cv2, numpy as np, json, sys
B='/home/user/Sangrado-ruidso/casa-amiga/build/assets/album/gordo-sticker.webp'
im=cv2.imread(B,cv2.IMREAD_UNCHANGED); h,w=im.shape[:2]; a=im[...,3]; bgr=im[...,:3].astype(np.float32)
al=(a>127).astype(np.uint8); print(im.shape)
# el borde blanco del sticker se quita: silueta interior
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*15+1,)*2); inn=cv2.erode(al,k)
g=cv2.bilateralFilter(cv2.cvtColor(im[...,:3],cv2.COLOR_BGR2GRAY),11,38,11).astype(np.float32); vals=np.sort(g[inn>0]); print([float(vals[int(len(vals)*q)]) for q in (.02,.1,.25,.5,.75,.9,.98)])
0 and cv2.imwrite('rev/gp0.png',np.hstack([cv2.resize(im[...,:3],None,fx=.6,fy=.6),cv2.cvtColor(cv2.resize((inn*255),None,fx=.6,fy=.6),cv2.COLOR_GRAY2BGR)]))
cl=cv2.createCLAHE(2.2,(6,6)).apply(g.astype(np.uint8)); cl=cv2.bilateralFilter(cl,15,45,15); cl=cv2.GaussianBlur(cl,(0,0),3.2).astype(np.float32)
lum=.62*g+.38*cl; fino=cv2.GaussianBlur(lum,(0,0),2.0); suave=cv2.GaussianBlur(lum,(0,0),7.0)
yy,xx=np.mgrid[:h,:w]; cab=cv2.GaussianBlur((((xx-950)/175)**2+((yy-285)/185)**2<1).astype(np.float32),(0,0),22); lum=fino*cab+suave*(1-cab)      # cara con detalle, cuerpo de formas grandes
TH=[92,135,172,196,213]; niv=np.zeros((h,w),int)
for t in TH: niv+=lum>t
COL=['#1f2028','#4d5262','#8a91a2','#c0c5d0','#e6e5e5','#fffaf0']
esc=2.0/w; out=[]
def cont(m,area,eps=1.0):
    m=(cv2.GaussianBlur(m.astype(np.float32),(0,0),2.4)>.5).astype(np.uint8); cs,hi=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); L=[]
    for i,c in enumerate(cs):
        if hi[0][i][3]>=0 or cv2.contourArea(c)<area: continue
        P=[cv2.approxPolyDP(c,eps,True)[:,0]]; j=hi[0][i][2]
        while j>=0:
            if cv2.contourArea(cs[j])>=area*.45: P.append(cv2.approxPolyDP(cs[j],eps,True)[:,0])
            j=hi[0][j][0]
        L.append([[[float((x-w/2)*esc),float((h-y)*esc)] for x,y in p] for p in P])
    return L
out.append(dict(color='#fffdf7',polis=cont(cv2.dilate(inn,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(39,39))),400,1.4)))
vis=np.full((h,w,3),(170,200,120),np.uint8)
def pinta(L,c):
    b=tuple(int(c[i:i+2],16) for i in (5,3,1))
    for g_ in L: cv2.fillPoly(vis,[np.array([(x/esc+w/2,h-y/esc) for x,y in p],np.int32) for p in g_],b)
pinta(out[0]['polis'],'#fffdf7')
for k,c in enumerate(COL): m=(inn>0)&(niv>=k); L=cont(m,150 if k<3 else 420); out.append(dict(color=c,polis=L)); pinta(L,c); print(k,c,len(L),sum(len(p) for g_ in L for p in g_))
json.dump(out,open(sys.argv[1],'w')) if len(sys.argv)>1 else 0; len(sys.argv)>2 and cv2.imwrite(sys.argv[2],cv2.resize(vis,None,fx=.9,fy=.9,interpolation=cv2.INTER_AREA))
