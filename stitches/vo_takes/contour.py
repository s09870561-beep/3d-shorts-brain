import json,numpy as np,librosa
for s in("11","23","37"):
    x,sr=librosa.load(f"natural/w{s}.wav",sr=16000);f,v,_=librosa.pyin(x,fmin=70,fmax=400,sr=sr,hop_length=160,frame_length=1024)
    e=20*np.log10(librosa.feature.rms(y=x,frame_length=320,hop_length=160)[0]+1e-6);A=json.load(open(f"natural/stitches_s{s}.json"))["alignment"];t="".join(A["characters"])
    print("s"+s)
    for k in("rip right back open.","healed.","edges shut.","ten percent strength.","vitamin C.","open again.","The fix?","An orange."):
        i=t.index(k);a=A["character_start_times_seconds"][i];b=A["character_end_times_seconds"][i+len(k)-1];u,w=int(a*100),int(b*100);g=f[u:w];g=g[~np.isnan(g)]
        c=[int(np.median(h)) for h in np.array_split(g,5) if len(h)] if len(g)>5 else "-";print(f"   {k:22s} peak {e[u:w].max():.0f}dB Hz {c}")
