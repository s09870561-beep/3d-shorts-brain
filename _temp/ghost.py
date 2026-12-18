"""spacing in px between neighbouring blur samples (99.5 percentile) : python ghost.py dir set a b thr"""
import cv2,numpy as np,sys,os
from concurrent.futures import ThreadPoolExecutor
R,w,a,b,t=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5])
L=lambda p:cv2.resize(cv2.imread(p,cv2.IMREAD_REDUCED_GRAYSCALE_2),(540,960))
def go(f):
    o=f'{R}/{w}_{f:04d}.ok'
    if not os.path.exists(o): return None
    k=int(open(o).read())
    if k<2: 
        g=f'{R}/{w}_{f+1:04d}.ok'
        if not os.path.exists(g): return None
        A,B,s=L(f'{R}/{w}_{f:04d}_0.png'),L(f'{R}/{w}_{f+1:04d}_0.png'),.5
    else: A,B,s=L(f'{R}/{w}_{f:04d}_{k//2-1}.png'),L(f'{R}/{w}_{f:04d}_{k//2}.png'),1
    fl=cv2.calcOpticalFlowFarneback(A,B,None,.5,5,21,3,7,1.5,0);return f,k,np.percentile(np.hypot(fl[...,0],fl[...,1])*2,99.5)*s
with ThreadPoolExecutor(3) as e:
    for r in e.map(go,range(a,b+1)):
        if r and r[2]>t: print('f%d n%d %.1f'%r,end=' | ')
print()
