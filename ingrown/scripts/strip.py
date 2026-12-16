"""python strip.py DIR OUT.jpg COLS A B STEP [cellwidth]  contact sheet of preview frames"""
import sys,os,cv2,numpy as np
d,out,n,a,b,st=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]);w=int(sys.argv[7]) if len(sys.argv)>7 else 190;I=[]
for f in range(a,b+1,st):
    p=f"{d}/p{f:04d}.png"
    if not os.path.exists(p): continue
    i=cv2.resize(cv2.imread(p),(w,w*16//9),interpolation=cv2.INTER_AREA);cv2.putText(i,str(f),(5,20),0,.6,(0,0,0),4);cv2.putText(i,str(f),(5,20),0,.6,(255,255,255),2);I.append(i)
while len(I)%n: I.append(I[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]),[1,90])
