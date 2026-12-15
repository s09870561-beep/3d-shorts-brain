import json, numpy as np, soundfile as sf, scipy.signal as ss, sys
sys.path.insert(0, r"D:\3d shorts\_temp\dam_build"); import mix_cinema_audio as M
S=r"D:\3d shorts\_temp\g5b_audio\\"; SR=48000
vo,_=sf.read(M.VO_PATH)
L=json.load(open(S+"mix_log.json")); gain=[float(l.split("gain ")[1].split(" dB")[0]) for l in L if l.startswith("master iter")][-1]
st={k:sf.read(S+f"stem_{k}.wav")[0].mean(1) for k in ("bed","fx","duckfx","music")}
sos=ss.butter(4,[300,4000],"band",fs=SR,output="sos"); V=ss.sosfiltfilt(sos,vo*10**(gain/20)); P={k:ss.sosfiltfilt(sos,v) for k,v in st.items()}
Bd=sum(P.values()); hop=int(.05*SR)
e=lambda x,a,b: np.array([(x[i:i+hop]**2).mean() for i in range(a,b-hop+1,hop)])
W=json.load(open(r"D:\3d shorts\_temp\dam_timestamps.json")); W=W["words"] if isinstance(W,dict) else W
rows=[]
for w in W:
    a,b=int((w["frame_start"]-1)/30*SR),int((w["frame_end"]-1)/30*SR)
    if b-a<2*hop: b=a+2*hop
    ev=e(V,a,b); eb=e(Bd,a,b); act=ev>ev.max()*0.1
    snr=10*np.log10(ev[act].sum()/(eb[act].sum()+1e-15))
    dom=max(P,key=lambda k:e(P[k],a,b)[act].sum())
    rows.append((snr,(w["frame_start"]-1)/30,w.get("word",w.get("text")),dom))
s=np.array([r[0] for r in rows])
print("speech-band (300-4k) SNR per word: median %.1f dB, p10 %.1f dB, min %.1f dB, words < 10 dB: %d, < 6 dB: %d of %d"%(np.median(s),np.percentile(s,10),s.min(),(s<10).sum(),(s<6).sum(),len(s)))
for r in sorted(rows)[:8]: print("  %5.1f dB  %6.2fs  %-12s dominant %s"%r)
