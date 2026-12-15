import numpy as np, soundfile as sf, glob, os
from scipy.signal import butter, sosfiltfilt
SR=48000; R="D:/3d shorts/"
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
pass
for p in []:
    x,_=sf.read(p)
    if x.ndim==2: c=np.corrcoef(x[:,0],x[:,1])[0,1]; ml=db(x.mean(1))-db(x); print(f"  {os.path.basename(p):18s} corr {c:+.2f}  mono loss {ml:+.1f} dB")
fx,_=sf.read(R+"veins/audio/stem_sfx_v3.wav"); vo,_=sf.read(R+"veins/audio/stem_vo_v3.wav"); m,_=sf.read(R+"_temp/sd_audit/final.wav")
ph=lambda x: sosfiltfilt(butter(4,[300,7000],"band",fs=SR,output="sos"),x,axis=0)
pk=lambda x: 20*np.log10(np.convolve(np.abs(x.mean(1)),np.ones(480)/480,"same").max()+1e-12)
vpk=pk(ph(vo)); print("\nVO phone-band 10ms peak", round(vpk,1))
T=lambda f:(f-1)/30
for f,n in ((1,"cold open"),(49,"needle through"),(152,"rewind snap"),(246,"back-hole squirt"),(399,"crash push"),(496,"clot seal"),(613.5,"crook slam"),(681,"SEAL TEAR"),(808.5,"press"),(1061,"egg crack")):
    a=max(0,int((T(f)-.05)*SR)); b=int((T(f)+.3)*SR); s=fx[a:b]
    print(f"  {n:16s} f{f:<6} sfx phone pk {pk(ph(s))-vpk:+5.1f} dB vs VO | full pk {pk(s)-vpk:+5.1f} | mono loss {db(s.mean(1))-db(s):+5.1f}")
