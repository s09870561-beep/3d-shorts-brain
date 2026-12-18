"""python psheet.py DIR OUT.jpg A B STEP [cols] [w]"""
import cv2,numpy as np,os,sys
d,o=sys.argv[1:3];a,b,s=map(int,sys.argv[3:6]);c=int(sys.argv[6]) if len(sys.argv)>6 else 12;w=int(sys.argv[7]) if len(sys.argv)>7 else 165;T=[]
for f in range(a,b+1,s):
    p=f'{d}/f{f:04d}.png'
    if os.path.exists(p): i=cv2.resize(cv2.imread(p),(w,w*16//9));cv2.putText(i,str(f),(4,16),0,.5,(255,255,255),2);T.append(i)
while len(T)%c: T.append(T[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(T[k:k+c]) for k in range(0,len(T),c)]))
