import librosa,numpy as np,json,glob
for f in sorted(glob.glob("natural/*_s*.mp3")):
    A=json.load(open(f[:-3]+"json"))["alignment"];t="".join(A["characters"]);i=t.index("stinger out.")+11;T0=A["character_start_times_seconds"][t.index("You have")];T1=A["character_end_times_seconds"][i]
    y,sr=librosa.load(f,sr=16000);p,v,_=librosa.pyin(y,fmin=65,fmax=400,sr=sr,frame_length=1024,hop_length=160);tt=np.arange(len(p))*.01
    q=lambda m:(np.nanmedian(p[m]),np.nanstd(12*np.log2(p[m]/np.nanmedian(p[m]))))
    h=q((tt>=T0)&(tt<T1));b=q(tt>T1);r=librosa.feature.rms(y=y,hop_length=160)[0]
    k=t.index("[") if "[" in t else -1
    gaps=[(t[max(0,j-9):j+1].replace("\n"," "),round(A["character_start_times_seconds"][j+1]-A["character_end_times_seconds"][j],2)) for j in range(len(t)-1) if A["character_start_times_seconds"][j+1]-A["character_end_times_seconds"][j]>.15]
    print(f"{f[8:]:14s} hook {T0:.2f}-{T1:.2f}s pitch {h[0]:.0f}Hz spread {h[1]:.1f}st | rest {b[0]:.0f}Hz spread {b[1]:.1f}st | {gaps}")
