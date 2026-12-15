import numpy as np, soundfile as sf, sys, subprocess, re
from scipy.signal import butter, sosfiltfilt, welch
from scipy.ndimage import uniform_filter1d
SR=48000; R="D:/3d shorts/"
L=lambda p: sf.read(R+p)[0]
def sets():
    yield "SNIPER", dict(mix=L("sniper/audio/sniper_mix_FINAL.wav"),vo=L("sniper/audio/stem_vo.wav"),mus=L("sniper/audio/stem_mus.wav"),sfx=sum(L(f"sniper/audio/stem_{k}.wav") for k in ("fx","hit","foley","air","amb"))), "sniper/audio/sniper_mix_FINAL.wav"
    for t in sys.argv[1:]:
        yield t, dict(mix=L(f"stitches/audio/stitches_mix_{t}.wav"),vo=L(f"stitches/audio/stem_vo_{t}.wav"),mus=L(f"stitches/audio/stem_music_{t}.wav"),sfx=L(f"stitches/audio/stem_sfx_{t}.wav")), f"stitches/audio/stitches_mix_{t}.wav"
db=lambda x:20*np.log10(np.sqrt(np.mean(np.asarray(x)**2))+1e-12)
ph=lambda x: sosfiltfilt(butter(4,[300,7000],"band",fs=SR,output="sos"),x,axis=0)
def lufs(p,af=""):
    s=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",R+p,"-af",(af+"," if af else "")+"ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr.split("Summary:")[-1]
    return [float(re.search(k+r":\s+(-?[\d.]+)",s).group(1)) for k in ("I","LRA","Peak")]
def lts(x):
    f,p=welch(x.mean(1),SR,nperseg=8192); o={c:10*np.log10(p[(f>c/1.26)&(f<c*1.26)].mean()+1e-20) for c in (63,125,250,500,1000,2000,4000,8000)}
    return " ".join(f"{c}:{v-o[1000]:+.1f}" for c,v in o.items())
print(f"{'':10s} {'I':>6s} {'LRA':>4s} {'TP':>5s} | {'VOrel':>5s} | sfxPH:spk gap | sfxFB:spk | musPH:spk gap | musFB | sfxpk100 FB max/p99/p90 | onset/s | phoneI | LTAS")
for n,D,p in sets():
    I,LRA,TP=lufs(p); vI=I+ (db(D['vo'])-db(D['mix']))
    v=ph(D["vo"]).mean(1); e=np.sqrt(uniform_filter1d(v**2,int(.05*SR)).clip(0)); act=e>e.max()*.1; gap=uniform_filter1d(act.astype(float),int(.3*SR))<.01; vr=db(v[act])
    sp=ph(D['sfx']).mean(1); mp=ph(D['mus']).mean(1)
    fe=np.sqrt(uniform_filter1d(D['sfx'].mean(1)**2,4800).clip(0)); fv=np.sqrt(uniform_filter1d(D['vo'].mean(1)**2,4800).clip(0)).max()
    env=np.sqrt(uniform_filter1d(D['sfx'].mean(1)**2,480).clip(0))[::480]; d=np.diff(20*np.log10(env+1e-9)); on=np.sum((d[1:]>6)&(d[:-1]<=6))/(len(env)/100)
    pI=lufs(p,"pan=mono|c0=0.5*c0+0.5*c1,highpass=f=300,highpass=f=300,lowpass=f=7000")[0]
    vF=D['vo'].mean(1)
    print(f"{n:10s} {I:6.1f} {LRA:4.1f} {TP:5.1f} | {db(D['vo'])-db(D['mix']):+5.1f} | {db(sp[act])-vr:+5.1f} {db(sp[gap])-vr:+5.1f} | {db(D['sfx'].mean(1)[act])-db(vF[act]):+5.1f} | {db(mp[act])-vr:+5.1f} {db(mp[gap])-vr:+5.1f} | {db(D['mus'].mean(1)[act])-db(vF[act]):+5.1f} | {20*np.log10(fe.max()/fv):+5.1f} {20*np.log10(np.percentile(fe,99)/fv):+5.1f} {20*np.log10(np.percentile(fe,90)/fv):+5.1f} | {on:4.1f} | {pI:5.1f} | {lts(D['mix'])}")
