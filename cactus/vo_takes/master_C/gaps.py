import json,re,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
x,SR=sf.read("raw.wav");e=10*np.log10(np.maximum(uniform_filter1d(x*x,480),1e-14))[::240]  # 5 ms hop
print("peak dB",round(e.max(),1),"len",round(len(x)/SR,3))
q=e<e.max()-48
al=json.load(open("../natural/cactus_s37.json"))["alignment"];t="".join(al["characters"]);st=al["character_start_times_seconds"]
i0=t.index("]")+2;W=[(m.group(),st[i0+m.start()]) for m in re.finditer(r"\S+",t[i0:])]
i=0
while i<len(q):
    j=i
    while j<len(q) and q[j]==q[i]:j+=1
    if q[i] and j-i>=10:
        a,b=i/200,j/200;m=(a+b)/2
        pr=[w for w,s in W if s<m][-1:];nx=[w for w,s in W if s>=m][:1]
        print(f"{a:.3f}-{b:.3f} {b-a:.3f}  {pr}|{nx}  floor {np.median(e[i:j]):.0f}")
    i=j
