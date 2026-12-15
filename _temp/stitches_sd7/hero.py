import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import uniform_filter1d
SR=48000; R="D:/3d shorts/stitches/audio/"
ph=lambda x: sosfiltfilt(butter(4,[300,7000],"band",fs=SR,output="sos"),x,axis=0)
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
H=dict(open=1,rip1=61,rip4=85,catch=134,pull5=235,snap=415,stat=436,clamp=513,click=604,snap2=640,rip_old=697,rip2=731,orange=794)
for t in sys.argv[1:]:
    m=sf.read(R+f"stitches_mix_{t}.wav")[0]; v=sf.read(R+f"stem_vo_{t}.wav")[0]; s=sf.read(R+f"stem_sfx_{t}.wav")[0]
    vp=np.sqrt(uniform_filter1d(ph(v).mean(1)**2,4800).clip(0)).max()
    sp=np.sqrt(uniform_filter1d(ph(s).mean(1)**2,4800).clip(0)); fp=np.sqrt(uniform_filter1d(s.mean(1)**2,4800).clip(0)); fv=np.sqrt(uniform_filter1d(v.mean(1)**2,4800).clip(0)).max()
    row=[]
    for n,f in H.items():
        a=int(max(0,(f-1)/30-.05)*SR); b=int(((f-1)/30+.35)*SR); row.append(f"{n} {20*np.log10(sp[a:b].max()/vp):+.0f}/{20*np.log10(fp[a:b].max()/fv):+.0f}")
    hook=db(m[:3*SR]); body=db(m[3*SR:])
    print(f"{t:9s} hook-body {hook-body:+.1f} | hero phone/full pk re VO: "+" ".join(row))
