import sys,subprocess,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
SR=48000
for f in sys.argv[1:]:
    w=f[:-4]+"_tmp.wav";subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-ac","1","-ar",str(SR),w],check=True)
    x,_=sf.read(w);import os;os.remove(w)
    e=np.sqrt(uniform_filter1d(x*x,480)+1e-14);db=20*np.log10(e);pk=np.percentile(db,98);q=db<pk-42
    d=np.flatnonzero(np.diff(np.r_[0,q.astype(int),0]));runs=[(a/SR,b/SR) for a,b in zip(d[::2],d[1::2]) if b-a>.1*SR]
    tot=sum(b-a for a,b in runs[1:-1])
    print(f,"len %.2f"%(len(x)/SR),"speech start %.2f end %.2f"%(runs[0][1] if runs[0][0]<.01 else 0, runs[-1][0]),"inner silence %.1f s in %d gaps"%(tot,len(runs)-2))
    print("  ",[round(b-a,2) for a,b in runs])
