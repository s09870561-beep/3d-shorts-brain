"""Global camera motion per frame (ORB/LK + similarity fit) + larger contact sheets. usage: ref_motion.py <root>"""
import sys,os,glob,csv,cv2,numpy as np
root=sys.argv[1]; fs=sorted(glob.glob(os.path.join(root,"frames30","f_*.jpg")))
prev=None; rows=[]
for i,f in enumerate(fs):
    g=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2GRAY)
    dx=dy=rot=0.;zoom=1.;inl=0.
    if prev is not None:
        p=cv2.goodFeaturesToTrack(prev,500,0.01,9)
        if p is not None and len(p)>12:
            q,st,_=cv2.calcOpticalFlowPyrLK(prev,g,p,None,winSize=(31,31),maxLevel=4)
            a=p[st==1];b=q[st==1]
            if len(a)>12:
                c=np.array([g.shape[1]/2,g.shape[0]/2])
                M,m=cv2.estimateAffinePartial2D(a-c,b-c,ransacReprojThreshold=2)
                if M is not None:
                    zoom=float(np.hypot(M[0,0],M[1,0]));rot=float(np.degrees(np.arctan2(M[1,0],M[0,0])));dx,dy=M[0,2]/g.shape[1]*100,M[1,2]/g.shape[0]*100;inl=float(m.mean())
    rows.append([i,round(i/30,3),round(dx,3),round(dy,3),round((zoom-1)*100,3),round(rot,3),round(inl,2)]);prev=g
with open(os.path.join(root,"motion.csv"),"w",newline="") as h:
    w=csv.writer(h);w.writerow("frame t dx_pct dy_pct zoom_pct rot_deg inlier".split());w.writerows(rows)
os.makedirs(os.path.join(root,"big"),exist_ok=True)
W,H=216,384; step=6; sel=list(range(0,len(fs),step))
for s in range(0,len(sel),20):
    S=np.zeros((H*2,W*10,3),np.uint8)
    for j,k in enumerate(sel[s:s+20]):
        im=cv2.resize(cv2.imread(fs[k]),(W,H),interpolation=cv2.INTER_AREA)
        cv2.putText(im,f"{k/30:.1f}s f{k}",(4,14),0,.45,(0,0,0),3);cv2.putText(im,f"{k/30:.1f}s f{k}",(4,14),0,.45,(0,255,255),1)
        S[(j//10)*H:(j//10+1)*H,(j%10)*W:(j%10+1)*W]=im
    cv2.imwrite(os.path.join(root,"big",f"b_{s//20:02d}.jpg"),S,[1,88])
A=np.array(rows);ok=A[1:]
sp=np.hypot(ok[:,2]*.5625,ok[:,3])+abs(ok[:,4])*.3
print("moving frames >0.05%:",(sp>.05).mean(),"median",np.median(sp),"p95",np.percentile(sp,95))
for s in range(0,len(A),15):
    b=A[s:s+15];print(f"{s/30:5.1f}s dx{b[:,2].sum():+7.1f} dy{b[:,3].sum():+7.1f} zoom{b[:,4].sum():+7.1f} rot{b[:,5].sum():+6.1f} inl{b[:,6].mean():.2f}")
