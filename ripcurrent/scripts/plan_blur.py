"""Blur steps per frame from the preview frames' optical flow (p95 motion, scaled to 1080 wide). Writes render_full/blur_plan.json"""
import cv2,json,numpy as np,os,sys
src=r"D:\3d shorts\_temp\rip_prev1";out=r"D:\3d shorts\ripcurrent\render_full";os.makedirs(out,exist_ok=True);N=1117
def g(f):return cv2.cvtColor(cv2.resize(cv2.imread(f"{src}/f{f:04d}.jpg"),(216,384)),cv2.COLOR_BGR2GRAY)
m={};prev=g(1)
for f in range(2,N+1):
    cur=g(f);fl=cv2.calcOpticalFlowFarneback(prev,cur,None,.5,3,15,3,5,1.2,0);mag=np.linalg.norm(fl,axis=2)*(1080/216);m[f]=float(np.percentile(mag,95));prev=cur
m[1]=m[2]
def steps(v):return 1 if v<24 else 3 if v<60 else 6 if v<120 else 10
P={f:steps(max(m[f],m.get(f+1,m[f]))) for f in range(1,N+1)}
json.dump({"motion":m,"steps":P},open(f"{out}/blur_plan.json","w"))
from collections import Counter;print(Counter(P.values()));print([f for f in P if P[f]>=6][:80])
