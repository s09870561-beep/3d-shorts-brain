import json,re,numpy as np,librosa
for s in (11,23,37):
    f=f"cactus_s{s}";a,S=librosa.load(f+".mp3",sr=16000)
    f0,vd,_=librosa.pyin(a,fmin=70,fmax=300,sr=S,frame_length=1024,hop_length=160)
    tt=np.arange(len(f0))*.01
    al=json.load(open(f+".json"))["alignment"];t="".join(al["characters"]);st=al["character_start_times_seconds"];en=al["character_end_times_seconds"]
    i0=t.index("]")+2;W=[(m.group(),st[i0+m.start()],en[i0+m.end()-1]) for m in re.finditer(r"\S+",t[i0:])]
    def wp(x,y):
        q=(tt>=x)&(tt<=y)&vd&~np.isnan(f0);p=f0[q]
        return (12*np.log2(p/147)) if len(p)>2 else None
    line=[]
    for w,x,y in W:
        if re.search(r"[.?,]$",w) or w in("Ninety-five",):
            p=wp(x,y)
            if p is not None: line.append(f"{w}{p[:max(1,len(p)//3)].mean():+.0f}>{p[-max(1,len(p)//3):].mean():+.0f}")
    print(f"s{s}:"," ".join(line))
    allp=12*np.log2(f0[vd&~np.isnan(f0)]/147);print(f"   median {np.nanmedian(f0[vd]):.0f}Hz, 10-90% spread {np.percentile(allp,90)-np.percentile(allp,10):.1f} st")
