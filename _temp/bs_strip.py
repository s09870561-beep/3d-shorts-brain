import cv2,numpy as np,sys
o=sys.argv[1];n=int(sys.argv[2]);T=[]
for r in sys.argv[3].split(","):
    a,b=map(int,r.split("-"))
    for f in range(a,b+1):
        i=cv2.resize(cv2.imread(f"beesting/final_frames/f{f:04d}.png"),(216,384),interpolation=cv2.INTER_AREA);cv2.putText(i,str(f),(5,25),0,.7,(0,0,0),4);cv2.putText(i,str(f),(5,25),0,.7,(255,255,255),2);T.append(i)
while len(T)%n:T.append(np.zeros_like(T[0]))
cv2.imwrite(o,np.vstack([np.hstack(T[k:k+n]) for k in range(0,len(T),n)]),[1,90])
