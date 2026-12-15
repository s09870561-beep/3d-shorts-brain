import cv2,numpy as np,sys
v,o,w,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); F=[int(x) for x in sys.argv[5:]]; c=cv2.VideoCapture(v); T={}; i=0
while i<max(F):
    k,f=c.read(); i+=1
    if i in F: T[i]=cv2.resize(f,(w,w*16//9),interpolation=cv2.INTER_AREA)
h=w*16//9; W=np.zeros((h*((len(F)+cols-1)//cols),w*cols,3),np.uint8)
for q,j in enumerate(F):
    t=T[j]; cv2.putText(t,str(j),(4,20),0,.6,(255,255,255),2); W[q//cols*h:q//cols*h+h,q%cols*w:q%cols*w+w]=t
cv2.imwrite(o,W)
