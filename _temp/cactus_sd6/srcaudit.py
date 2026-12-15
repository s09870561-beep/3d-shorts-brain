import numpy as np, subprocess, sys, glob, os, json
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfiltfilt
SR=48000
def dec(p):
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).astype(float)
T=json.load(open("D:/3d shorts/assets/cactus/sfx/sources.json"))
for p in sorted(glob.glob("D:/3d shorts/assets/cactus/sfx/*.mp3")):
    i=os.path.basename(p)[3:-4]; x=dec(p); m=x.mean(1); d=len(x)/SR
    c=np.corrcoef(x[:,0],x[:,1])[0,1] if x[:,1].std()>0 else 1
    lo=sosfiltfilt(butter(2,200,"low",fs=SR,output="sos"),x,axis=0); cl=np.corrcoef(lo[:,0],lo[:,1])[0,1] if lo[:,1].std()>0 else 1
    e=np.sqrt(uniform_filter1d(m**2,int(.05*SR))); db=20*np.log10(e+1e-9)
    floor=np.percentile(db,10); pk=db.max()
    # transients: 10ms envelope local maxima above floor+20
    e2=uniform_filter1d(np.abs(m),int(.01*SR)); d2=20*np.log10(e2+1e-9); hop=int(.01*SR)
    ev=[]; s=d2[::hop]
    for k in range(1,len(s)-1):
        if s[k]>s[k-1] and s[k]>=s[k+1] and s[k]>max(floor+18,pk-22):
            if not ev or k*.01-ev[-1][0]>.15: ev.append((round(k*.01,2),round(s[k]-pk,1)))
    spec=np.abs(np.fft.rfft(m[:min(len(m),SR*20)])); f=np.fft.rfftfreq(min(len(m),SR*20),1/SR); cen=(spec*f).sum()/spec.sum()
    print(f"{i:>7} {d:6.2f}s corr {c:+.2f} lowcorr {cl:+.2f} floor {floor-pk:6.1f}dB cen {cen:5.0f}Hz | {T[i]['title'][13:60]}")
    print("        ev:", ev[:14], "..." if len(ev)>14 else "")
