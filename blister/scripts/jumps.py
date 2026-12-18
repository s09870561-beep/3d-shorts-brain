"""frame-to-frame difference check for a preview folder: prints one-frame jumps, loop match, still stretches"""
import cv2,numpy as np,glob,sys
F=sorted(glob.glob(sys.argv[1]+"/f*.png"));g=[cv2.cvtColor(cv2.resize(cv2.imread(f),(180,320)),cv2.COLOR_BGR2GRAY).astype(float) for f in F];d=np.array([np.abs(a-b).mean() for a,b in zip(g,g[1:])])
r=[(d[i]/max(2,np.median(np.r_[d[max(0,i-4):i],d[i+1:i+5]])),i+2,d[i]) for i in range(len(d))];print(len(F),"frames, median",round(np.median(d),2),"loop",round(np.abs(g[0]-g[-1]).mean(),2))
for q in sorted(r)[::-1][:8]: print("f",q[1],"ratio",round(q[0],2),"diff",round(q[2],1))
