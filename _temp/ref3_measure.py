import json,cv2,numpy as np,glob,subprocess
d=json.load(open("audio16.json",encoding="utf-8"))
W=[w for s in d["segments"] for w in s["words"]]
print("words",len(W)," ".join(f"{w['word'].strip()}@{w['start']:.2f}" for w in W))
# camera motion: global affine per frame pair + median flow
fs=sorted(glob.glob("frames30/*.jpg")); prev=None; out=[]
for f in fs:
    g=cv2.resize(cv2.imread(f,0),(270,480))
    if prev is not None:
        fl=cv2.calcOpticalFlowFarneback(prev,g,None,.5,4,21,3,5,1.1,0)
        out.append(np.percentile(np.hypot(fl[...,0],fl[...,1]),75)*4)
    prev=g
m=np.array(out); np.savetxt("motion_px.csv",m,fmt="%.2f")
print("moving(>1px@1080) %.0f%%  median %.1f px/f"%((m>1).mean()*100,np.median(m)))
for t in np.arange(0,38.5,.5):
    a=m[int(t*30):int(t*30)+15]; print(f"{t:4.1f}s {a.mean():6.1f} "+"#"*int(min(a.mean(),80)/2))
