import cv2, numpy as np
R='D:/3d shorts/snowsniper/_prev/raw/'
F=list(range(1,1054,2))
I={f:cv2.imread(R+'f%04d.png'%f, cv2.IMREAD_REDUCED_COLOR_2).astype(np.float32) for f in F}
hits=[]
for i,f in enumerate(F):
    for j in range(2,12):
        if i-j<0: break
        g=F[i-j]
        md=np.abs(I[f]-I[g]).mean()
        if md<0.05:
            # is the in-between frame different?
            mid=np.abs(I[f]-I[F[i-1]]).mean()
            if mid>0.3: hits.append((f,g,round(float(md),3),round(float(mid),2)))
print('odd frame equals an EARLIER (non-adjacent) odd frame while the frame between differs:',hits)
