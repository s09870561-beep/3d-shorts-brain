import json,numpy as np,re
from scipy.signal import find_peaks
k=np.array(json.load(open('_temp/bl_wh/keys.json')))
pk,pr=find_peaks(k,height=.75,prominence=.35,distance=8)
src=open('blister/audio/mix_blister.py').read()
wh=sorted((int(m.group(2)),m.group(1),float(m.group(3))) for m in re.finditer(r"whoosh\('(\w+)',(\d+),(-?[\d.]+)",src))
for p,h in zip(pk,pr['peak_heights']):
    f=p+1;l=pr['left_bases'][list(pk).index(p)]+1;r=pr['right_bases'][list(pk).index(p)]+1
    near=[(w,n,g) for w,n,g in wh if f-14<=w<=f+6]
    print(f"move pk f{f:4d} speed {h:5.2f}  base {l}-{r}  existing {near}")
print(len(pk))
