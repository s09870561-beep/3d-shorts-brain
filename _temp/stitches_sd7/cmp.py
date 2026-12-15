import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, welch, sosfilt
from scipy.ndimage import uniform_filter1d
SR=48000; R="D:/3d shorts/"
def load(p): return sf.read(R+p)[0]
SN=dict(mix=load("sniper/audio/sniper_mix_FINAL.wav"),vo=load("sniper/audio/stem_vo.wav"),mus=load("sniper/audio/stem_mus.wav"))
SN["sfx"]=sum(load(f"sniper/audio/stem_{k}.wav") for k in ("fx","hit","foley","air","amb"))
ST=dict(mix=load("stitches/audio/stitches_mix_v2_final.wav"),vo=load("stitches/audio/stem_vo_v2_final.wav"),mus=load("stitches/audio/stem_music_v2_final.wav"),sfx=load("stitches/audio/stem_sfx_v2_final.wav"))
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
def kw(x):  # K-weighting approx
    from scipy.signal import bilinear
    sos1=butter(2,1500,"high",fs=SR,output="sos")  # rough shelf stand-in
    return x
ph=lambda x: sosfiltfilt(butter(4,[300,7000],"band",fs=SR,output="sos"),x,axis=0)
def lts(x):
    f,p=welch(x.mean(1),SR,nperseg=8192); out={}
    for c in (31,63,125,250,500,1000,2000,4000,8000,12000): out[c]=10*np.log10(p[(f>c/1.26)&(f<c*1.26)].mean()+1e-20)
    return " ".join(f"{c}:{v-out[1000]:+.1f}" for c,v in out.items())
for name,D in (("SNIPER",SN),("STITCH",ST)):
    m=D["mix"]; s=D["vo"]+D["mus"]+D["sfx"]
    print(f"\n==== {name} dur {len(m)/SR:.1f}s  stems-sum vs mix: {db(s)-db(m):+.2f} dB, residual {db(m-s)-db(m):+.1f}")
    print(" LTAS mix rel 1k:", lts(m))
    print(" LTAS sfx rel 1k:", lts(D["sfx"]))
    v=ph(D["vo"]).mean(1); e=np.sqrt(uniform_filter1d(v**2,int(.05*SR))); act=e>e.max()*.1; gap=uniform_filter1d(act.astype(float),int(.3*SR))<.01
    vref=db(v[act])
    for k in ("mus","sfx"):
        x=ph(D[k]).mean(1); print(f" {k} phone re VO: under voice {db(x[act])-vref:+.1f}  in gaps {db(x[gap])-vref:+.1f}  overall {db(x)-vref:+.1f}")
    print(f" speech fraction {act.mean()*100:.0f}%  gap fraction {gap.mean()*100:.0f}%")
    # full-band ratios
    for k in ("mus","sfx"): print(f" {k} full-band re VO (active): {db(D[k].mean(1)[act])-db(D['vo'].mean(1)[act]):+.1f}   in gaps abs {db(D[k].mean(1)[gap]) if gap.any() else 0:.1f} dBFS")
    # sfx peak events: 100ms phone-band peaks relative to VO phone peak
    w=int(.1*SR); pe=np.sqrt(uniform_filter1d(ph(D['sfx']).mean(1)**2,w)); vp=np.sqrt(uniform_filter1d(v**2,w)).max()
    print(f" sfx phone 100ms peak re VO peak: max {20*np.log10(pe.max()/vp):+.1f}, p99 {20*np.log10(np.percentile(pe,99)/vp):+.1f}, p90 {20*np.log10(np.percentile(pe,90)/vp):+.1f}")
    fe=np.sqrt(uniform_filter1d(D['sfx'].mean(1)**2,w)); fv=np.sqrt(uniform_filter1d(D['vo'].mean(1)**2,w)).max()
    print(f" sfx FULL 100ms peak re VO peak: max {20*np.log10(fe.max()/fv):+.1f}, p99 {20*np.log10(np.percentile(fe,99)/fv):+.1f}, p90 {20*np.log10(np.percentile(fe,90)/fv):+.1f}")
    print(f" mono loss mix {db(m.mean(1))-db(m):+.1f}  side/mid {db((m[:,0]-m[:,1])/2)-db(m.mean(1)):+.1f}")
    # per-second sfx activity density: count onsets
    env=np.sqrt(uniform_filter1d(D['sfx'].mean(1)**2,int(.01*SR)))[::480]; d=np.diff(20*np.log10(env+1e-9)); on=np.sum((d[1:]>6)&(d[:-1]<=6))
    print(f" sfx onsets(>6dB/10ms) per s: {on/(len(m)/SR):.1f}")
    # crest/punch: momentary peaks
    mm=np.sqrt(uniform_filter1d(m.mean(1)**2,int(.4*SR))); print(f" 400ms RMS p95-p10 spread: {20*np.log10(np.percentile(mm,95)/np.percentile(mm,10)):.1f} dB")
