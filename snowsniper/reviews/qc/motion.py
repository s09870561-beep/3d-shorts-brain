import json, cv2, numpy as np, math
R='D:/3d shorts/snowsniper/'
d=json.load(open(R+'overlay_state.json'))
W,H=1080,1920
def proj(s, P):
    m=np.array(s['cam_m']); Rm=m[:3,:3]; t=m[:3,3]
    pc=(P-t)@Rm   # camera coords (x right,y up,z back)
    k=s['lens']/s['sensor'][0]*H
    z=-pc[:,2]; z=np.where(z<1e-4,1e-4,z)
    return np.stack([pc[:,0]/z*k+W/2, -pc[:,1]/z*k+H/2],1)
def L(f): return cv2.imread(R+'_prev/raw/f%04d.png'%f, cv2.IMREAD_UNCHANGED)[:,:,:3].astype(np.float32)
out=[]
prev=L(1)
for f in range(3,1054,2):
    a,b=d[str(f-2)],d[str(f)]
    P=np.array(a['pts'])
    px=np.abs(proj(b,P)-proj(a,P)).max(1).max()   # max screen motion of the grid points (1080x1920 px) from camera move only
    fw=math.degrees(math.acos(max(-1,min(1,np.dot(a['cam_fwd'],b['cam_fwd'])))))
    cur=L(f); md=np.abs(cur-prev).mean(); prev=cur
    out.append((f,b['shot'],a['shot']==b['shot'],px,md))
# suspicious: camera-predicted motion > 8 px (full-res; = 2 px preview) but image barely changed
print('SUSPECT (cam moves, image static):')
for f,sh,same,px,md in out:
    if same and px>8 and md<0.5: print(f,sh,'pred %.1f px  imgdiff %.3f'%(px,md))
print('static camera, list of zero-motion odd frames:')
z=[(f,sh,round(md,3)) for f,sh,same,px,md in out if px<0.5]
print(z)
json.dump([list(map(lambda x: x if not isinstance(x,(np.floating,)) else float(x), o)) for o in out], open(R+'reviews/qc/motion.json','w'))
