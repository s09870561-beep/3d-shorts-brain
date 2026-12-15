# sndlib.py : loads the CC0 recordings, finds and cuts single events
import numpy as np, subprocess, glob, os
SR=48000; SD="D:/3d shorts/assets/splinter/sfx/"; _c={}
def load(i):
    if i not in _c: _c[i]=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",SD+f"fs_{i}.mp3","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).astype(float)
    return _c[i]
def env(x,w=.01): n=int(w*SR); m=len(x)//n; return np.sqrt((x[:m*n].reshape(m,n)**2).mean(1)+1e-12)
def events(x,k=8,gap=.35):
    """strongest attacks: (time, level dB re file peak, rise dB, length s until -20 dB, centroid Hz)"""
    e=env(x); d=20*np.log10(e/e.max()); bg=np.array([d[max(0,i-12):max(1,i-2)].mean() for i in range(len(d))]); sc=np.where(d>-22,d-bg,0)+.5*d; o=[]
    for i in np.argsort(-sc):
        if all(abs(i-j)*.01>gap for j,*_ in o) and d[i]>-25:
            j=i
            while j<len(d)-1 and d[j]>d[i]-20 and j-i<300: j+=1
            s=x[int(i*.01*SR):int((i*.01+.15)*SR)]; F=np.abs(np.fft.rfft(s*np.hanning(len(s)))) if len(s)>64 else np.ones(3); fr=np.fft.rfftfreq(len(s),1/SR) if len(s)>64 else np.ones(3); o.append((i,round(d[i],1),round(d[i]-bg[i],1),round((j-i)*.01,2),int((F*fr).sum()/F.sum())))
        if len(o)>=k: break
    return sorted((round(i*.01,2),*r) for i,*r in o)
if __name__=="__main__":
    import json; S=json.load(open(SD+"sources.json")) if os.path.exists(SD+"sources.json") else {}
    for p in sorted(glob.glob(SD+"fs_*.mp3")): i=os.path.basename(p)[3:-4]; x=load(i); print(i,S.get(i,{}).get("title","?")[:42].encode("ascii","ignore").decode(),f"{len(x)/SR:.1f}s",events(x,6))
