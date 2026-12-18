"""python _temp/bs_qc.py FRAMES OUT  -> small copies, per-frame outlier test, contact sheets (every 6th frame)"""
import cv2,numpy as np,sys,os
d,o=sys.argv[1:3];os.makedirs(o,exist_ok=True);S=[];bad=[]
for f in range(1,1101):
    i=cv2.imread(f"{d}/f{f:04d}.png")
    if i is None or i.shape!=(1920,1080,3): bad.append(f);S.append(np.zeros((480,270,3),np.uint8));continue
    S.append(cv2.resize(i,(270,480),interpolation=cv2.INTER_AREA))
print("unreadable/wrong size",bad)
F=[cv2.GaussianBlur(s,(0,0),2).astype(np.float32) for s in S]
D=[np.abs(F[k]-F[k-1]).mean() for k in range(1,1100)]
# a one-frame glitch differs from both neighbours while the neighbours agree
R=[]
for k in range(1,1099):
    nb=np.abs(F[k-1]-F[k+1]).mean();e=min(D[k-1],D[k]);R.append((e/(nb+.6),e,nb,k+1))
print("one-frame outliers (ratio,own diff,neighbour diff,frame)");[print("  %.2f %.2f %.2f f%d"%r) for r in sorted(R,reverse=True)[:15]]
L=[f.mean() for f in F];J=sorted(((abs(L[k]-L[k-1]),k+1) for k in range(1,1100)),reverse=True)[:12];print("luma jumps",[(round(a,1),f) for a,f in J])
print("biggest changes",[(round(a,1),f) for a,f in sorted(((D[k-1],k+1) for k in range(1,1100)),reverse=True)[:20]])
z=[k+1 for k in range(1,1100) if D[k-1]<.03];print("identical neighbours",z)
print("mean luma %.1f, crushed %.2f%%"%(np.mean(L),100*np.mean([(s.max(2)<6).mean() for s in S])))
n=0
for a in range(0,1100,192):
    T=[]
    for k in range(a,min(a+192,1100),6):
        t=S[k].copy();cv2.putText(t,str(k+1),(6,28),0,.8,(0,0,0),4);cv2.putText(t,str(k+1),(6,28),0,.8,(255,255,255),2);T.append(t)
    while len(T)%8:T.append(np.zeros_like(T[0]))
    cv2.imwrite(f"{o}/sheet{n}.jpg",np.vstack([np.hstack(T[q:q+8]) for q in range(0,len(T),8)]),[1,88]);n+=1
