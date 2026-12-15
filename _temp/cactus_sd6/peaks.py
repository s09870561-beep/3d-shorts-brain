import numpy as np, subprocess, sys
from scipy.ndimage import uniform_filter1d, maximum_filter1d
SR=48000
for i in sys.argv[1:]:
    p=f"D:/3d shorts/assets/cactus/sfx/fs_{i}.mp3"
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    m=np.frombuffer(raw,np.float32).astype(float)
    e=np.sqrt(np.maximum(uniform_filter1d(m**2,int(.05*SR)),0)); db=20*np.log10(e+1e-9); hop=int(.02*SR); s=db[::hop]
    mx=maximum_filter1d(s,25); pk=[(round(k*.02,2),round(s[k]-s.max(),1)) for k in range(len(s)) if s[k]==mx[k] and s[k]>s.max()-15]
    act=(s>s.max()-25); segs=[];st=None
    for k,a in enumerate(act):
        if a and st is None: st=k
        if not a and st is not None: segs.append((round(st*.02,2),round(k*.02,2))); st=None
    if st is not None: segs.append((round(st*.02,2),round(len(s)*.02,2)))
    print(i, f"{len(m)/SR:.1f}s", "peaks", pk[:12]); print("    active", [x for x in segs if x[1]-x[0]>.05][:14])
