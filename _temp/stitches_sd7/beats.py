import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import uniform_filter1d
SR=48000; R="D:/3d shorts/stitches/audio/"
ph=lambda x: sosfiltfilt(butter(4,[300,7000],"band",fs=SR,output="sos"),x)
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
B=[("hook",1,60),("RIP",61,109),("healed",110,154),("rewind",155,212),("pulls",213,246),("slice",247,276),("rope",277,379),("<10%",380,480),("months",481,535),("repair",536,614),("runout",615,647),("50yrs",648,696),("SCAR",697,724),("scurvy",725,750),("suck",750,764),("ORANGE",764,816)]
D={}
for t in sys.argv[1:]:
    v=sf.read(R+f"stem_vo_{t}.wav")[0].mean(1); s=sf.read(R+f"stem_sfx_{t}.wav")[0].mean(1); m=sf.read(R+f"stitches_mix_{t}.wav")[0].mean(1)
    vp=ph(v); e=np.sqrt(uniform_filter1d(vp**2,2400).clip(0)); vref=db(vp[e>e.max()*.1])
    sp=ph(s); pk=np.sqrt(uniform_filter1d(sp**2,4800).clip(0))
    D[t]=[(db(sp[int((a-1)/30*SR):int(b/30*SR)])-vref, 20*np.log10(pk[int((a-1)/30*SR):int(b/30*SR)].max()+1e-9)-vref) for n,a,b in B]
print(f"{'beat':8s}"+"".join(f"{t:>16s}" for t in D)+"     (SFX phone-band re voice: avg / 100ms peak)")
for i,(n,a,b) in enumerate(B): print(f"{n:8s}"+"".join(f"{D[t][i][0]:8.1f}{D[t][i][1]:8.1f}" for t in D))
for t in D: x=np.array([d[0] for d in D[t]]); print(f"{t}: spread of beat averages (max-min) {x.max()-x.min():.1f} dB, mean {x.mean():.1f}")
