import sys,os,re
from PIL import Image
import numpy as np
d=sys.argv[1]
fs=sorted(f for f in os.listdir(d) if f.endswith('.png'))
nums=[int(re.findall(r'\d+',f)[-1]) for f in fs]
print('count',len(fs),'missing',sorted(set(range(1,1186))-set(nums)),'extra',sorted(set(nums)-set(range(1,1186))))
prev=None;L=[];D=[]
for n,f in zip(nums,fs):
    p=os.path.join(d,f)
    try:
        im=Image.open(p);im.load()
    except Exception as e:
        print('BAD',f,e);prev=None;continue
    if im.size!=(1080,1920):print('SIZE',f,im.size)
    a=np.asarray(im.convert('L').resize((135,240),Image.BOX)).astype(float)
    L.append((n,a.mean()))
    if a.mean()<8 or a.mean()>240 or a.std()<3:print('SUSPECT',n,round(a.mean(),1),round(a.std(),1))
    if prev is not None:D.append((n,abs(a-prev).mean()))
    prev=a
print('luma mean',np.mean([x for _,x in L]),'min',min(L,key=lambda t:t[1]),'max',max(L,key=lambda t:t[1]))
print('identical to previous',[n for n,x in D if x==0])
dd=dict(D)
# single-frame glitches: both neighbours' diffs high vs surroundings
print('jumps',[(n,round(x,1)) for n,x in D if x>18])
