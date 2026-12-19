import cv2, numpy as np, glob, os, hashlib
R='D:/3d shorts/snowsniper/_prev/raw/'
def L(f): return cv2.imread(R+'f%04d.png'%f, cv2.IMREAD_UNCHANGED).astype(np.float32)
for f in (85,745,751):
    a=L(f)
    print(f, 'vs-2 %.2f vs+2 %.2f'%(np.abs(a-L(f-2)).mean(), np.abs(a-L(f+2)).mean()),
          'vs avg(neigh) %.2f'%np.abs(a-(L(f-2)+L(f+2))/2).mean(), 'mean', a[:,:,:3].mean().round(1), 'alpha', a[:,:,3].min() if a.shape[2]==4 else None)
# hash duplicates among odd raw
h={}
for p in sorted(glob.glob(R+'f*.png')):
    f=int(os.path.basename(p)[1:5])
    if f%2==0: continue
    k=hashlib.md5(open(p,'rb').read()).hexdigest()
    h.setdefault(k,[]).append(f)
print('byte-identical odd groups', [v for v in h.values() if len(v)>1])
# mtime clusters
import collections, time
c=collections.Counter(time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(R+'f%04d.png'%f))) for f in range(1,1054,2))
print([kv for kv in c.items() if kv[1]>1])
