"""python grid.py DIR OUT.jpg COLS f1,f2,... [cellwidth]  contact sheet"""
import sys,cv2,numpy as np,glob,os
d,out,n=sys.argv[1],sys.argv[2],int(sys.argv[3]);F=[int(x) for x in sys.argv[4].split(",")];w=int(sys.argv[5]) if len(sys.argv)>5 else 250;I=[]
for f in F:
    i=cv2.imread(f"{d}/f{f:04d}.png");i=np.zeros((480,270,3),np.uint8) if i is None else i;i=cv2.resize(i,(w,w*16//9),interpolation=cv2.INTER_AREA);cv2.putText(i,str(f),(6,24),0,.75,(0,0,0),4);cv2.putText(i,str(f),(6,24),0,.75,(255,255,255),2);I.append(i)
while len(I)%n: I.append(np.zeros_like(I[0]))
cv2.imwrite(out,np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]),[1,90])
