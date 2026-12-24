import cv2,sys,glob,numpy as np
d,o,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); w=int(sys.argv[4]) if len(sys.argv)>4 else 360; f=sorted(glob.glob(d+'/*.jpg')); f=[x for x in f if len(sys.argv)<6 or any(k in x for k in sys.argv[5].split(','))]
T=[cv2.resize(cv2.imread(x),(w,w*16//9),interpolation=cv2.INTER_AREA) for x in f]
while len(T)%n: T.append(np.zeros_like(T[0]))
cv2.imwrite(o,np.vstack([np.hstack(T[i:i+n]) for i in range(0,len(T),n)]),[1,88])
