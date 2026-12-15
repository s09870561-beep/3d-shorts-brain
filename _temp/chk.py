import numpy as np
from PIL import Image
L=lambda f:np.asarray(Image.open(f'pv1/f{f:04d}.jpg').convert('L').resize((135,240)),float)
import os
if not os.path.exists('pv1/f0001.jpg'): print(os.listdir('pv1')[:3])
a=[L(f) for f in range(1,1098)]
d=np.array([np.abs(a[i+1]-a[i]).mean() for i in range(1096)])
print('loop diff f1097-f1',np.abs(a[-1]-a[0]).mean().round(2))
# spikes vs neighbours
for i in range(2,1094):
    nb=np.median(np.r_[d[max(0,i-4):i],d[i+1:i+5]])
    if d[i]>6 and d[i]>2.5*nb: print('jump',i+1,'->',i+2,d[i].round(1),'nb',nb.round(1))
m=np.array([x.mean() for x in a])
for i in range(1,1096):
    if abs(m[i]-(m[i-1]+m[i+1])/2)>5: print('flash',i+1,m[i-1:i+2].round())
dup=[i+1 for i in range(1096) if d[i]<.05]; print('frozen',dup[:20],len(dup))
