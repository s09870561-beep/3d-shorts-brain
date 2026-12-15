# voice margin per word against effects + music, 300-5000 Hz.   python audit_vo.py <tag>
import soundfile as sf,numpy as np,json,sys
from scipy.signal import butter,sosfiltfilt
t=sys.argv[1]; L={k:sf.read(f"stem_{k}_{t}.wav")[0] for k in("vo","sfx","music")}; sr=48000; sos=butter(4,[300,5000],"band",fs=sr,output="sos"); B={k:sosfiltfilt(sos,v.mean(1) if v.ndim>1 else v) for k,v in L.items()}; db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
o=[]
for w in json.load(open("../stitches_timestamps_v2.json",encoding="utf8"))["words"]:
    a,b=int(w["start"]*sr),int(w["end"]*sr); v,s,m=(float(db(B[k][a:b])) for k in("vo","sfx","music")); o.append((round(v-10*np.log10(10**(s/10)+10**(m/10)),1),w["word"],w["frame_start"]))
print(sorted(o)[:12],"median",np.median([x[0] for x in o])); print("music 725-793",round(float(db(B["music"][int(24.1*sr):int(26.4*sr)])),1))
