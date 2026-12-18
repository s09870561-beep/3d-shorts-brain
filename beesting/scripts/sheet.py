import cv2,numpy as np,sys
d=sys.argv[1];F=sys.argv[2].split(",");I=[]
for f in F:
    i=cv2.imread(f"{d}/f{int(f):04d}.png");cv2.putText(i,f,(8,30),0,.9,(0,0,0),4);cv2.putText(i,f,(8,30),0,.9,(255,255,255),2);I.append(i)
n=int(sys.argv[3]) if len(sys.argv)>3 else len(I)
while len(I)%n: I.append(np.zeros_like(I[0]))
cv2.imwrite(f"{d}/sheet.jpg",np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]),[1,90])
