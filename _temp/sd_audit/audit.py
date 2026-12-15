import numpy as np, soundfile as sf, json, re, glob, os
from scipy.signal import butter, sosfiltfilt, welch, stft
from scipy.ndimage import uniform_filter1d
SR=48000; R="D:/3d shorts/"
m,_=sf.read(R+"_temp/sd_audit/final.wav"); vo,_=sf.read(R+"veins/audio/stem_vo_v3.wav"); mu,_=sf.read(R+"veins/audio/stem_music_v3.wav"); fx,_=sf.read(R+"veins/audio/stem_sfx_v3.wav")
z,_=sf.read(R+"reference/J9t9XfHG1lc/a48.wav"); z=z if z.ndim==2 else np.stack([z,z],1)
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
def bp(x,lo,hi): return sosfiltfilt(butter(4,[lo,hi],"band",fs=SR,output="sos"),x,axis=0)
# 1 per-second stem table (phone band 300-7000)
print("sec | VO  MUS  SFX (phone band dBFS) | MUS-VO SFX-VO")
for s in range(0,36):
    a,b=s*SR,(s+1)*SR
    v,mm,f=[db(bp(x[a:b],300,7000)) for x in (vo,mu,fx)]
    print(f"{s:3d} | {v:5.1f} {mm:5.1f} {f:5.1f} | {mm-v:5.1f} {f-v:5.1f}")
# 2 long-term spectrum third-octave, ours vs zack (normalised to 1k)
def lts(x):
    f,p=welch(x.mean(1),SR,nperseg=8192); bands=[31,63,125,250,500,1000,2000,4000,8000,12000,16000,19000]
    out=[]
    for c in bands:
        sel=(f>c/1.26)&(f<c*1.26); out.append(10*np.log10(p[sel].mean()+1e-20))
    k=bands.index(1000); return bands,[o-out[k] for o in out]
b,o=lts(m); _,zz=lts(z)
print("\nLTAS rel 1k:", *[f"{c}:{a:+.1f}/{q:+.1f}" for c,a,q in zip(b,o,zz)], "(ours/zack)")
# 3 stereo
def st(x):
    M=(x[:,0]+x[:,1])/2; S=(x[:,0]-x[:,1])/2; c=np.corrcoef(x[:,0],x[:,1])[0,1]; return db(S)-db(M),c
print("\nstereo side-mid dB, corr: ours",st(m)," music",st(mu)," sfx",st(fx))
# 4 crest / PLR, short-term loudness proxy range
print("crest dB ours",20*np.log10(np.abs(m).max()/np.sqrt(np.mean(m**2))),"zack",20*np.log10(np.abs(z).max()/np.sqrt(np.mean(z**2))))
# 5 HF energy above 12k per stem
for n,x in (("vo",vo),("mus",mu),("sfx",fx),("mix",m)): print(n,"16k+ rel total", db(sosfiltfilt(butter(4,16000,"high",fs=SR,output="sos"),x,axis=0))-db(x), " sub<60", db(sosfiltfilt(butter(4,60,"low",fs=SR,output="sos"),x,axis=0))-db(x), " 200-500", db(bp(x,200,500))-db(x))
# 6 clicks: sample-to-sample jumps in sfx stem far above local
d=np.abs(np.diff(fx.mean(1))); loc=uniform_filter1d(np.abs(fx.mean(1)),480)[1:]+1e-4
cl=np.where(d>8*loc+0.02)[0]
print("possible discontinuities in SFX stem:",len(cl), (cl[:20]/SR).round(2))
# 7 silence/dead air in mix (100ms windows below -45 dBFS)
w=int(.1*SR); e=np.array([db(m[i:i+w]) for i in range(0,len(m)-w,w)]); print("100ms windows < -40 dBFS:", (e<-40).sum(), "min", e.min().round(1))
# 8 bandwidth of EL sfx files
print()
for p in sorted(glob.glob(R+"veins/audio/sfx_el/*.wav")):
    x,_=sf.read(p); x=x if x.ndim==1 else x.mean(1); f,P=welch(x,SR,nperseg=4096); Pd=10*np.log10(P+1e-20); top=Pd.max()
    bw=f[np.where(Pd>top-60)[0].max()]
    print(f"{os.path.basename(p):18s} bw~{bw/1000:4.1f}k dur {len(x)/SR:4.1f}s")
