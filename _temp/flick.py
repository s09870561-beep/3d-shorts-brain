import sys,cv2,numpy as np,glob,re
src,w,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
P=[]
for f in range(a,b+1):
    V=[]
    for p in sorted(glob.glob(f'{src}/{w}_{f:04d}_*.png')):
        i=cv2.imread(p,cv2.IMREAD_REDUCED_COLOR_8);h=i.shape[0];V.append((i[int(h*.7):].mean(),i[:int(h*.25)].mean()))
    P.append((f,V))
m=np.array([np.mean(v,0) for _,v in P])
for k,(f,v) in enumerate(P):
    n=np.median(m[max(0,k-3):k+4],0);s=np.array(v)
    if abs(m[k]-n).max()>2.5 or np.ptp(s[:,0])>3: print(f,'bottom %.1f top %.1f | local %.1f %.1f | samples'%(*m[k],*n),s[:,0].round(0).astype(int))
