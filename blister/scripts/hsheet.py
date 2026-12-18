import cv2,sys,numpy as np
d,a,b,s,o=sys.argv[1],*map(int,sys.argv[2:5]),sys.argv[5];c=int(sys.argv[6]) if len(sys.argv)>6 else 11;I=[]
for f in range(a,b+1,s): x=cv2.resize(cv2.imread(f"{d}/f{f:04d}.png"),(230,409));cv2.putText(x,str(f),(6,22),0,.6,(0,0,0),3);cv2.putText(x,str(f),(6,22),0,.6,(255,255,255),1);I.append(x)
I+=[I[0]*0]*(-len(I)%c);cv2.imwrite(o,np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),[1,90])
