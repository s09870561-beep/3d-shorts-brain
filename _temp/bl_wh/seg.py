import json,numpy as np,re
from scipy.ndimage import uniform_filter1d
r=np.array(json.load(open('_temp/bl_wh/cam.json')));sp=uniform_filter1d(r[:,5],3);F=np.arange(1,len(sp)+1)
on=sp>.55;segs=[];i=0
while i<len(sp):
    if on[i]:
        j=i
        while j+1<len(sp) and (on[j+1] or (j+3<len(sp) and on[j+2:j+4].any())): j+=1
        if j-i>=3: segs.append((i+1,j+1))
        i=j+1
    else: i+=1
src=open('blister/audio/mix_blister.py').read()
wh=sorted(int(m) for m in re.findall(r"whoosh\('\w+',(\d+)",src))
for a,b in segs:
    s=sp[a-1:b];p=a+int(s.argmax());tx,ty,sc,ro=r[a-1:b,0].sum(),r[a-1:b,1].sum(),np.prod(r[a-1:b,2]),r[a-1:b,3].sum()
    near=[w for w in wh if a-8<=w<=b+4]
    print(f"{a:4d}-{b:4d} pk {p:4d} {s.max():5.1f}%/f dur {(b-a+1)/30:.2f}s pan {tx:6.0f} tilt {ty:6.0f} zoom {sc:5.2f} roll {ro:5.1f} | wh {near}")
print(len(segs),'moves; whoosh calls',wh)
