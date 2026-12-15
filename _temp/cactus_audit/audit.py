# cactus mix audit (veins v4 recipe): LTAS, music vs VO in the phone band, mono fold, key cues vs the voice, section levels
import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfiltfilt, welch
from scipy.ndimage import uniform_filter1d
SR=48000; R="D:/3d shorts/cactus/audio/"
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
ph=lambda x: sosfiltfilt(butter(4,[300,7000],"band",fs=SR,output="sos"),x,axis=0)
pk=lambda x: 20*np.log10(np.convolve(np.abs(x.mean(1) if x.ndim>1 else x),np.ones(480)/480,"same").max()+1e-12)
T=lambda f:(f-1)/30
def lts(x):
    f,p=welch(x.mean(1),SR,nperseg=8192); out={}
    for c in (31,63,125,250,500,1000,2000,4000,8000,12000): out[c]=10*np.log10(p[(f>c/1.26)&(f<c*1.26)].mean()+1e-20)
    return {c:round(v-out[1000],1) for c,v in out.items()}
for tag in sys.argv[1:]:
    m,_=sf.read(R+f"cactus_mix_{tag}.wav"); vo,_=sf.read(R+f"stem_vo_{tag}.wav"); mu,_=sf.read(R+f"stem_music_{tag}.wav"); fx,_=sf.read(R+f"stem_sfx_{tag}.wav")
    print(f"\n===== {tag}"); print("LTAS rel 1k (pink = +12 @63)", lts(m))
    v=ph(vo); e=np.sqrt(uniform_filter1d(v.mean(1)**2,int(.05*SR))); act=e>e.max()*.1; ga=uniform_filter1d(act.astype(float),int(.3*SR))<.01
    mp=ph(mu); print("music phone re VO: under voice %.1f  in gaps %.1f"%(db(mp[act])-db(v[act]), db(mp[ga])-db(v[act])))
    print("mono loss: mix %.1f sfx %.1f"%(db(m.mean(1))-db(m), db(fx.mean(1))-db(fx)))
    w=SR//4; Lw=sorted([(i/SR, db(m[i:i+w].mean(1))-db(m[i:i+w])) for i in range(0,len(m)-w,w)],key=lambda t:t[1])[:3]; print("worst mix mono windows",[(round(a,2),round(b,1)) for a,b in Lw])
    vpk=pk(ph(vo)); row=[]
    for f,n in ((1,"OPEN"),(46,"lift"),(65,"halfLB"),(150,"barbs"),(180,"hook"),(239,"RIP"),(263,"rewind"),(298,"SNAP"),(409,"brush"),(447,"tapeslap"),(481,"taperip"),(499,"WORSE"),(532,"pluck"),(601,"glue"),(645,"gauze"),(741,"PEEL"),(776,"peelsnap"),(834,"95"),(859,"sparkle"),(875,"drop")):
        a=max(0,int((T(f)-.05)*SR)); b=int((T(f)+.3)*SR); s=fx[a:b]; row.append(f"{n} {pk(ph(s))-vpk:+.1f}/{db(s.mean(1))-db(s):+.1f}")
    print("key cue phone pk re VO / mono loss:"); print("  "+" | ".join(row))
    secs=((0,3.3,"hook"),(3.3,6.6,"barbs"),(6.6,11.1,"rip/snap"),(11.1,14.7,"prickly"),(14.7,17.4,"tape"),(17.4,23.6,"fix"),(23.6,27.6,"peel"),(27.6,29.8,"95%"))
    print("phone-band mix:", " ".join(f"{n} {db(ph(m[int(a*SR):int(b*SR)])):.1f}" for a,b,n in secs))
    print("full-band mix: ", " ".join(f"{n} {db(m[int(a*SR):int(b*SR)]):.1f}" for a,b,n in secs))
    # seam: level step across the loop point
    print("loop seam: last 0.25 s %.1f dB | first 0.25 s %.1f dB"%(db(m[-SR//4:]), db(m[:SR//4])))
