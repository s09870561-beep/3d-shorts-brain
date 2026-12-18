import sys,cv2,numpy as np
pre,out,n=sys.argv[1],sys.argv[2],int(sys.argv[3]);F=[int(x) for x in sys.argv[4].split(',')]
I=[]
for f in F:
    i=cv2.imread('_temp/t/%s%04d.png'%(pre,f))
    if i is None: i=np.zeros((480,270,3),np.uint8)
    i=cv2.resize(i,(360,640));cv2.putText(i,str(f),(6,28),0,.9,(0,0,255),2);I.append(i)
while len(I)%n: I.append(np.zeros_like(I[0]))
cv2.imwrite(out,np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]),[1,90])
