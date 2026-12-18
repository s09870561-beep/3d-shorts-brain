# Camera motion per frame from the final picture: dense flow -> robust global similarity fit (pan, tilt, zoom, roll).
# Object motion (germs, shoe) is rejected by fitting the background/skin majority with RANSAC.
import cv2, numpy as np, subprocess, json, sys
V=sys.argv[1]; OUT=sys.argv[2]; W,H=270,480
raw=subprocess.run(["ffmpeg","-v","error","-i",V,"-vf",f"scale={W}:{H}","-pix_fmt","gray","-f","rawvideo","-"],capture_output=True).stdout
v=np.frombuffer(raw,np.uint8).reshape(-1,H,W); n=len(v)
ys,xs=np.mgrid[8:H-8:6,8:W-8:6]; P=np.c_[xs.ravel(),ys.ravel()].astype(np.float32)
res=[]
for i in range(n):
    a=v[i-1] if i else v[0]; b=v[i]
    fl=cv2.calcOpticalFlowFarneback(a,b,None,.5,4,21,3,5,1.1,0)
    gx=cv2.Sobel(b,cv2.CV_32F,1,0,ksize=3);gy=cv2.Sobel(b,cv2.CV_32F,0,1,ksize=3);g=cv2.GaussianBlur(np.hypot(gx,gy),(0,0),3)
    k=g[P[:,1].astype(int),P[:,0].astype(int)]>6.          # skip flat sky: it has no texture to track
    if k.sum()<60: k=np.argsort(-g[P[:,1].astype(int),P[:,0].astype(int)])[:200]
    Pk=P[k]; d=fl[Pk[:,1].astype(int),Pk[:,0].astype(int)]; Q=Pk+d
    M,inl=cv2.estimateAffinePartial2D(Pk,Q,method=cv2.RANSAC,ransacReprojThreshold=1.0)
    if M is None: res.append((0,0,0,0,0,0.)); continue
    s=float(np.hypot(M[0,0],M[1,0])); r=float(np.degrees(np.arctan2(M[1,0],M[0,0])))
    c=np.array([W/2,H/2]); t=M[:,:2]@c+M[:,2]-c
    # speed in % of frame height per frame: translation + zoom (edge travel) + roll (edge travel)
    sp=100*(np.hypot(*t)+abs(s-1)*H/2+abs(np.radians(r))*H/2)/H
    res.append((float(t[0]),float(t[1]),s,r,float(inl.mean()),float(sp)))
json.dump(res,open(OUT,"w"))
sp=np.array([r[5] for r in res]); print("frames",n,"median speed",np.median(sp),"p90",np.percentile(sp,90))
