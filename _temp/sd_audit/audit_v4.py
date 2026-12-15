import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfiltfilt, welch
from scipy.ndimage import uniform_filter1d
SR=48000; R="D:/3d shorts/veins/audio/"
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
ph=lambda x: sosfiltfilt(butter(4,[300,7000],"band",fs=SR,output="sos"),x,axis=0)
pk=lambda x: 20*np.log10(np.convolve(np.abs(x.mean(1)),np.ones(480)/480,"same").max()+1e-12)
T=lambda f:(f-1)/30
def lts(x):
    f,p=welch(x.mean(1),SR,nperseg=8192); out={}
    for c in (31,63,125,250,500,1000,2000,4000,8000,12000): out[c]=10*np.log10(p[(f>c/1.26)&(f<c*1.26)].mean()+1e-20)
    return {c:round(v-out[1000],1) for c,v in out.items()}
for tag in sys.argv[1:]:
    m,_=sf.read(R+f"veins_mix_{tag}.wav"); vo,_=sf.read(R+f"stem_vo_{tag}.wav"); mu,_=sf.read(R+f"stem_music_{tag}.wav"); fx,_=sf.read(R+f"stem_sfx_{tag}.wav")
    print(f"\n===== {tag}"); print("LTAS rel 1k", lts(m))
    v=ph(vo); e=np.sqrt(uniform_filter1d(v.mean(1)**2,int(.05*SR))); act=e>e.max()*.1; ga=uniform_filter1d(act.astype(float),int(.3*SR))<.01
    mp=ph(mu); print("music phone re VO: under voice %.1f  in gaps %.1f"%(db(mp[act])-db(v[act]), db(mp[ga])-db(v[act])))
    print("mono loss: mix %.1f sfx %.1f"%(db(m.mean(1))-db(m), db(fx.mean(1))-db(fx)))
    w=SR//4; L=sorted([(i/SR, db(m[i:i+w].mean(1))-db(m[i:i+w])) for i in range(0,len(m)-w,w)],key=lambda t:t[1])[:3]; print("worst mix mono windows",[(round(a,2),round(b,1)) for a,b in L])
    vpk=pk(ph(vo)); row=[]
    for f,n in ((1,"open"),(49,"needle"),(152,"rewind"),(246,"squirt"),(399,"crash"),(496,"seal"),(613.5,"crook"),(681,"TEAR"),(808.5,"press"),(1061,"egg")):
        a=max(0,int((T(f)-.05)*SR)); b=int((T(f)+.3)*SR); s=fx[a:b]; row.append(f"{n} {pk(ph(s))-vpk:+.1f}/{db(s.mean(1))-db(s):+.1f}")
    print("key cue phone pk re VO / mono loss:", " | ".join(row))
    secs=((0,3,"hook"),(3,6,"2min"),(6,13.2,"race"),(13.2,16.5,"race2"),(16.5,22.1,"falsewin"),(22.1,22.65,"VACUUM"),(22.65,24,"TEAR"),(24,27.5,"nurse"),(27.5,32.4,"heal"),(32.4,35.87,"robin"))
    print("phone-band mix:", " ".join(f"{n} {db(ph(m[int(a*SR):int(b*SR)])):.1f}" for a,b,n in secs))
    print("full-band mix: ", " ".join(f"{n} {db(m[int(a*SR):int(b*SR)]):.1f}" for a,b,n in secs))
    sv=[db(v[s*SR:(s+1)*SR]) for s in range(35)]; print("VO per-second phone spread (p90-p10): %.1f dB"%(np.percentile(sv,90)-np.percentile(sv,10)))
