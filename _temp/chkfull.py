import numpy as np, os, sys
from PIL import Image
D='D:/3d shorts/freefall/render_full/'; a={}; bad=[]
for f in range(1,1098):
    p=f'{D}f{f:04d}.png'
    if not os.path.exists(p): bad.append((f,'missing')); continue
    try:
        im=Image.open(p); im.load()
        if im.size!=(1080,1920): bad.append((f,im.size))
        a[f]=np.asarray(im.convert('L').resize((135,240),Image.BOX),float)
    except Exception as e: bad.append((f,repr(e)))
print('loaded',len(a),'bad/missing',len(bad),bad[:3],'...',bad[-3:] if bad else '')
d={f:np.abs(a[f+1]-a[f]).mean() for f in a if f+1 in a}
if 1 in a and 1097 in a: print('loop 1097->1',np.abs(a[1097]-a[1]).mean().round(2),'| 1->2',d.get(1),'| 1096->1097',d.get(1096))
for f in d:
    nb=[d[g] for g in range(f-4,f+5) if g!=f and g in d]
    if nb and d[f]>6 and d[f]>2.5*np.median(nb): print('jump',f,'->',f+1,d[f].round(1),'nb',np.median(nb).round(1))
for f in a:
    if f-1 in a and f+1 in a:
        m=[a[g].mean() for g in(f-1,f,f+1)]
        if abs(m[1]-(m[0]+m[2])/2)>5: print('flash',f,np.round(m))
        # one odd frame: neighbours closer to each other than to it
        s=np.abs(a[f+1]-a[f-1]).mean()
        if min(d[f-1],d[f])>3 and s<.6*min(d[f-1],d[f]): print('odd frame',f,round(d[f-1],1),round(d[f],1),round(s,1))
fz=[f for f in d if d[f]<.05]; print('frozen',len(fz),fz[:30])
