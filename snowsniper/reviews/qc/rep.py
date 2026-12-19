import json, cv2, numpy as np, math, os
R='D:/3d shorts/snowsniper/'
d=json.load(open(R+'overlay_state.json'))
def cam(f):
    s=d[str(f)]; m=np.array(s['cam_m']); return m, s['lens'], np.array(s['pts'])
def dcam(a,b):
    ma,la,pa=cam(a); mb,lb,pb=cam(b)
    dl=np.linalg.norm(ma[:3,3]-mb[:3,3])*1000
    Rr=ma[:3,:3].T@mb[:3,:3]; ang=math.degrees(math.acos(max(-1,min(1,(np.trace(Rr)-1)/2))))
    return dl, ang, lb-la, np.abs(pa-pb).max()*1000
raw={}
def im(f, D='raw'):
    p=R+'_prev/%s/f%04d.png'%(D,f)
    return cv2.imread(p, cv2.IMREAD_UNCHANGED)
rows=[]
prev=None
shape=set(); depth=set()
for f in range(1,1054,2):
    a=im(f)
    shape.add(a.shape); depth.add(a.dtype)
    if prev is not None:
        diff=np.abs(a[:,:,:3].astype(np.int16)-prev[:,:,:3].astype(np.int16))
        md=diff.mean(); mx=diff.max()
        dl,ang,dlens,dpts=dcam(f-2,f)
        rows.append((f,md,mx,dl,ang,dlens,dpts,d[str(f)]['shot']))
    prev=a
print('shapes',shape,'dtypes',depth)
print('raw odd frame vs previous odd raw: identical or near (mean<0.05)')
for r in rows:
    if r[1]<0.05:
        print('f%4d %s mean %.3f max %3d | cam move %.1f mm %.3f deg lens %+.2f | pts %.1f mm'%(r[0],r[7],r[1],r[2],r[3],r[4],r[5],r[6]))
json.dump(rows, open(R+'reviews/qc/raw_odd_diffs.json','w'))
