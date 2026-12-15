import sys, glob, os, numpy as np, soundfile as sf, scipy.signal as ss, librosa
O=r"D:\3d shorts\dam\audio\sfx_real\_orig"
B=[(20,60),(60,90),(90,140),(140,300),(300,1000),(1000,4000),(4000,8000),(8000,14000),(14000,24000)]
print("%-34s %5s %6s %6s %5s %5s %6s %5s | "%("file","dur","peak","cent","att","flat","clip","crest")+" ".join("%5s"%("%dk"%(a//1000) if a>=1000 else a) for a,b in B))
for slot in sys.argv[1:]:
    for f in sorted(glob.glob(os.path.join(O,slot+"_PREV_g5b.wav")))+sorted(glob.glob(os.path.join(O,slot+"_cand*.wav"))):
        x,sr=sf.read(f); m=x.mean(1); fr,P=ss.welch(m,sr,nperseg=4096); tot=P.sum()
        sh=[100*P[(fr>=a)&(fr<b)].sum()/tot for a,b in B]
        e=np.sqrt(np.convolve(m**2,np.ones(240)/240,"same")); pk=e.argmax(); a10=np.argmax(e>0.1*e.max()); att=(pk-a10)/sr*1000
        flat=float(np.mean(librosa.feature.spectral_flatness(y=m)))
        crest=20*np.log10(np.abs(m).max()/np.sqrt((m**2).mean()))
        print("%-34s %5.2f %6.1f %6.0f %5.0f %5.2f %6d %5.1f | "%(os.path.basename(f)[:34],len(m)/sr,20*np.log10(np.abs(x).max()),(fr*P).sum()/tot,att,flat,(np.abs(x)>0.999).sum(),crest)+" ".join("%5.1f"%v for v in sh))
        if "-env" in os.environ.get("QC",""):
            hop=int(0.1*sr); L=[20*np.log10(np.sqrt((m[i:i+hop]**2).mean())+1e-9) for i in range(0,len(m)-hop+1,hop)]
            print("      env/100ms:", " ".join("%.0f"%v for v in L))
