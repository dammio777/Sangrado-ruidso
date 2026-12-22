import math,io,urllib.request,numpy as np,concurrent.futures as cf
from PIL import Image
W,S,E,N=-75.64,6.15,-75.42,6.33; z=14
def t(lon,lat): n=2**z; return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
x0,y0=t(W,N); x1,y1=t(E,S); X=range(int(x0),int(x1)+1); Y=range(int(y0),int(y1)+1)
def g(a):
    b=urllib.request.urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{a[0]}/{a[1]}.png",timeout=30).read()
    i=np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(np.float32); return a,i[...,0]*256+i[...,1]+i[...,2]/256-32768
H=np.zeros((len(Y)*256,len(X)*256),np.float32)
with cf.ThreadPoolExecutor(16) as ex:
    for (x,y),h in ex.map(g,[(x,y) for x in X for y in Y]): H[(y-Y[0])*256:(y-Y[0]+1)*256,(x-X[0])*256:(x-X[0]+1)*256]=h
c=lambda v,o:int(round((v-o)*256)); H=H[c(y0,Y[0]):c(y1,Y[0]),c(x0,X[0]):c(x1,X[0])]
np.save('dem.npy',H); print(H.shape,H.min(),H.max())
for n,lo,la in [('Placita de Flórez aprox',-75.5583,6.2465),('Plaza Botero',-75.5685,6.2523),('El Silletero cruce',-75.512+447/44000,6.24-878/44000),('Aero Burger',-75.4923,6.2299),('Estación Arví',-75.50254,6.28125),('Herencia Silletera',-75.512+781/44000,6.24-808/44000)]:
    X_,Y_=t(lo,la); print(n,round(float(H[int((Y_-y0)*256),int((X_-x0)*256)])))
