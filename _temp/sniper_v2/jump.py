import numpy as np
from PIL import Image
a=[];p=None
L=lambda i:np.asarray(Image.open(f'full/f_{i:04d}.png').convert('RGB').resize((108,192),Image.BOX)).astype(float)
F=[L(i) for i in range(1,1186)]
d=np.array([np.abs(F[i+1]-F[i]).mean() for i in range(1184)]); m=np.array([f.mean() for f in F])
print('loop 1185->1',np.abs(F[0]-F[-1]).mean(),'1->2',d[0],'1184->1185',d[-1])
# spikes against local neighbourhood
for i in range(1184):
    w=np.r_[d[max(0,i-4):i],d[i+1:i+5]]
    if d[i]>2.2*np.median(w)+1.5: print('spike %d->%d %.1f (med %.1f)'%(i+1,i+2,d[i],np.median(w)))
# single frame outliers: differs from both neighbours but neighbours agree
for i in range(1,1184):
    s=np.abs(F[i+1]-F[i-1]).mean()
    if min(d[i-1],d[i])>1.4*s+.8: print('outlier frame',i+1,d[i-1],d[i],s)
print('still pairs',[i+1 for i in range(1184) if d[i]<.08])
print('luma min/max',m.min(),m.argmin()+1,m.max(),m.argmax()+1)
