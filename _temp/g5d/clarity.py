import json, numpy as np, soundfile as sf, sys
sys.path.insert(0, r"D:\3d shorts\_temp\dam_build")
import mix_cinema_audio as M
S=r"D:\3d shorts\_temp\g5b_audio\\"
vo,_=sf.read(M.VO_PATH); VO=np.stack([vo,vo],1)
st={k:sf.read(S+f"stem_{k}.wav")[0] for k in ("bed","fx","duckfx","music")}
L=json.load(open(S+"mix_log.json")); gain=[float(l.split("gain ")[1].split(" dB")[0]) for l in L if l.startswith("master iter")][-1]
g=10**(gain/20); BED=sum(st.values())
vm,c=M.momentary(VO*g); parts={k:M.momentary(v+1e-12)[0] for k,v in st.items()}; bm,_=M.momentary(BED)
W=json.load(open(r"D:\3d shorts\_temp\dam_timestamps.json")); W=W["words"] if isinstance(W,dict) else W
t=c/M.SR; rows=[]
for w in W:
    a,b=(w["frame_start"]-1)/30,(w["frame_end"]-1)/30; sel=(t>=a)&(t<=max(b,a+0.1))
    if not sel.any(): continue
    d=(vm-bm)[sel].mean(); dom=max(parts,key=lambda k:parts[k][sel].mean())
    rows.append((d,a,w.get("word",w.get("text")),dom,{k:round(parts[k][sel].mean()-vm[sel].mean(),1) for k in parts}))
rows.sort()
print("words with VO-minus-bed < 6 dB:",sum(r[0]<6 for r in rows),"of",len(rows))
for r in rows[:14]: print("%5.1f dB  %6.2fs  %-12s dominant %-7s  stems vs VO %s"%r)
# music level in gaps: VO momentary < -45 (pause)
mm=parts["music"]; gap=(vm< (np.median(vm[vm>-40])-25)); sp=vm>np.median(vm[vm>-40])-6
Ls=np.median(vm[vm>-40])
print("speech level %.1f LUFS; music under speech median %.1f dB; in pauses (n=%d blocks) median %.1f dB, p90 %.1f dB"%(Ls,np.median(mm[sp])-Ls,gap.sum(),np.median(mm[gap&(mm>-70)])-Ls,np.percentile(mm[gap&(mm>-70)],90)-Ls))
