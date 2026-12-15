import numpy as np,os
from PIL import Image
A=lambda p:np.asarray(Image.open(p).convert('RGB'),float)
for f in(1019,1041,1097):
    p=f'D:/3d shorts/_temp/rt_check/f{f:04d}.png'
    if os.path.exists(p):
        a=A(p);b=A(f'D:/3d shorts/freefall/render_full/f{f:04d}.png'); d=np.abs(a-b); print(f,'mean',d.mean().round(3),'p99.9',np.percentile(d,99.9),'max',d.max(),'mean rgb',a.mean((0,1)).round(1),b.mean((0,1)).round(1))
