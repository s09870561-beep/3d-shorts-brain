import numpy as np, soundfile as sf, subprocess, re, sys
from scipy.signal import butter, sosfiltfilt
SR=48000; R="D:/3d shorts/"
def st(p, af=""):
    s=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af",(af+"," if af else "")+"ebur128=metadata=1,ametadata=print:key=lavfi.r128.S:file=-" ,"-f","null","-"],capture_output=True,text=True).stdout
    t=[float(x) for x in re.findall(r"pts_time:([\d.]+)",s)]; v=[float(x) for x in re.findall(r"lavfi.r128.S=(-?[\d.inf]+)",s)]
    return np.array(t),np.array(v)
for p in sys.argv[1:]:
    t,v=st(R+p); tp,vp=st(R+p,"pan=mono|c0=0.5*c0+0.5*c1,highpass=f=300,highpass=f=300,lowpass=f=7000")
    print(p)
    for s in np.arange(1,t.max(),1.0):
        i=np.argmin(abs(t-s)); j=np.argmin(abs(tp-s)); print(f"  t={s:4.0f} S {v[i]:6.1f}  phoneS {vp[j]:6.1f}")
