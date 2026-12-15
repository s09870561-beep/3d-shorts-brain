import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, stft
from scipy.ndimage import uniform_filter1d
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
SR=48000; R="D:/3d shorts/"
m,_=sf.read(R+"_temp/sd_audit/final.wav"); fx,_=sf.read(R+"veins/audio/stem_sfx_v3.wav"); mu,_=sf.read(R+"veins/audio/stem_music_v3.wav"); vo,_=sf.read(R+"veins/audio/stem_vo_v3.wav")
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
def mono_loss(x):
    return db(x.mean(1))-db(x)  # 0 = perfectly mono-compatible for correlated; -3 for uncorrelated
print("mono fold loss dB: sfx",round(mono_loss(fx),1),"music",round(mono_loss(mu),1),"mix",round(mono_loss(m),1))
# per-cue window: sfx mono loss over time (worst windows)
w=SR//2; L=[(i/SR, db(fx[i:i+w].mean(1))-db(fx[i:i+w])) for i in range(0,len(fx)-w,w) if db(fx[i:i+w])>-50]
L.sort(key=lambda t:t[1]); print("worst sfx mono-loss windows:",[(round(a,1),round(b,1)) for a,b in L[:6]])
# K-weight-ish sub share: how much of the LUFS is <80 Hz
lo=sosfiltfilt(butter(4,80,"low",fs=SR,output="sos"),m,axis=0); print("mix energy <80Hz vs total:",round(db(lo)-db(m),1),"dB")
# short-term loudness proxy (3 s, phone band) per section
ph=sosfiltfilt(butter(4,[300,7000],"band",fs=SR,output="sos"),m,axis=0)
for a,b,n in ((0,3,"hook"),(3,6,"two min"),(6,16,"race"),(16,19,"false win"),(19,24,"classic move"),(22.6,24,"TEAR"),(24,31,"nurse/eats"),(31,34.5,"colours"),(34.5,35.9,"robin")):
    print(f"{n:12s} phone-band {db(ph[int(a*SR):int(b*SR)]):6.1f}  full {db(m[int(a*SR):int(b*SR)]):6.1f}")
# spectrogram figure
fig,ax=plt.subplots(4,1,figsize=(18,13),sharex=True)
for a_,(x,n) in zip(ax,((m,"MIX"),(vo,"VO"),(mu,"MUSIC"),(fx,"SFX"))):
    f,t,Z=stft(x.mean(1),SR,nperseg=2048,noverlap=1536); P=20*np.log10(np.abs(Z)+1e-9)
    a_.pcolormesh(t,f,P,vmin=-110,vmax=-30,shading="auto",cmap="magma"); a_.set_yscale("symlog",linthresh=200); a_.set_ylim(20,20000); a_.set_title(n); a_.set_ylabel("Hz")
for s in (2.9,6,16,19,22.6,27.5,31,34.6):
    for a_ in ax: a_.axvline(s,color="cyan",lw=.6)
ax[-1].set_xlabel("s"); plt.tight_layout(); plt.savefig(R+"_temp/sd_audit/spec.png",dpi=55)
