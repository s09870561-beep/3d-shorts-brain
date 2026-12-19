import numpy as np,subprocess,glob,os,sys
from scipy.ndimage import uniform_filter1d
SR=48000
for p in sorted(glob.glob("D:/3d shorts/assets/ripcurrent/sfx/*.mp3")):
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","2","-ar",str(SR),"-f","f32le","-"],stdout=subprocess.PIPE).stdout,np.float32).reshape(-1,2).astype(float)
    m=x.mean(1);d=len(m)/SR;c=np.corrcoef(x[:,0],x[:,1])[0,1] if x.std()>0 else 1
    e=np.sqrt(uniform_filter1d(m**2,int(.05*SR)));db=20*np.log10(e+1e-9)
    # peaks: local max over 0.4 s that stand 10 dB above 1 s median
    pk=[];step=int(.05*SR)
    for i in range(0,len(db),step):
        a=max(0,i-int(.5*SR));b=min(len(db),i+int(.5*SR))
        if db[i]>=db[max(0,i-int(.2*SR)):i+int(.2*SR)].max()-.01 and db[i]-np.median(db[a:b])>8:pk.append((round(i/SR,2),round(db[i],1)))
    pk=sorted(pk,key=lambda t:-t[1])[:8]
    sec=[round(float(db[int(s*SR):int((s+1)*SR)].mean()),0) for s in range(0,int(min(d,30)))]
    print(os.path.basename(p),f"{d:.1f}s corr {c:.2f} rms {20*np.log10(np.sqrt((m**2).mean())):.1f}","peaks",sorted(pk),"\n   per-s",sec)
