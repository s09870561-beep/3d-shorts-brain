import sys,os
from PIL import Image
import numpy as np
a,b=sys.argv[1:3]
R=[]
def g(d,n):
    return np.asarray(Image.open(os.path.join(d,'f_%04d.png'%n)).convert('RGB').resize((108,192),Image.BOX)).astype(float)
for n in range(1,1186):
    try:x=g(a,n);y=g(b,n)
    except Exception as e:print('ERR',n,e);continue
    d=abs(x-y).mean(2)
    R.append((d.mean(),d.reshape(24,8,12,9).mean((1,3)).max(),n))
m=np.array([r[0] for r in R]);print('mean diff',m.mean(),'p99',np.percentile(m,99))
print('worst whole',[(n,round(w,1)) for w,_,n in sorted(R,reverse=True)[:25]])
print('worst local',[(n,round(l,1)) for _,l,n in sorted(R,key=lambda r:-r[1])[:40]])
