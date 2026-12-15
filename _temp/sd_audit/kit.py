import numpy as np, soundfile as sf, subprocess, os
from scipy.signal import butter, sosfiltfilt, find_peaks, welch
from scipy.ndimage import uniform_filter1d
SR=48000; A="D:/3d shorts/assets/veins/sfx/"; K=A+"kit/"; os.makedirs(K,exist_ok=True)
def dec(p):
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).astype(float)
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
def slices(name,lo,hi,mindist,pre,dur,maxn,tag,thr=.25):
    x=dec(A+f"fs_{name}.mp3"); m=x.mean(1)
    e=uniform_filter1d(np.abs(sosfiltfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),m)),int(.01*SR))
    pk,_=find_peaks(e,height=e.max()*thr,distance=int(mindist*SR))
    out=[]
    for p in pk:
        a=max(0,p-int(pre*SR)); y=m[a:a+int(dur*SR)].copy()
        if len(y)<int(dur*SR*.9): continue
        f=np.ones(len(y)); f[:96]=np.linspace(0,1,96); n=int(.06*SR); f[-n:]=np.linspace(1,0,n); y*=f
        out.append((e[p],y))
    out=sorted(out,key=lambda t:-t[0])[:maxn]
    for k,(_,y) in enumerate(out): sf.write(K+f"{tag}_{k:02d}.wav",y/np.abs(y).max()*.9,SR,subtype="PCM_24")
    print(name,tag,"found",len(pk),"kept",len(out),"corr",round(np.corrcoef(x[:,0],x[:,1])[0,1],2))
#slices("43621",20,200,.5,.06,.62,8,"hbA")

slices("249716",20,200,.6,.06,.7,6,"hbC")
#slices("412751",1500,9000,.3,.01,.12,8,"tickA",.35)
#slices("434841",1500,9000,.3,.01,.12,8,"tickB",.35)
for n in []:
    x=dec(A+f"fs_{n}.mp3"); f,P=welch(x.mean(1),SR,nperseg=8192); P=10*np.log10(P+1e-20)
    b=lambda c:P[(f>c/1.2)&(f<c*1.2)].mean()
    lo=sosfiltfilt(butter(4,150,"low",fs=SR,output="sos"),x,axis=0)
    print(n,"len %.1f"%(len(x)/SR),"rms %.1f"%db(x),"corr %+.2f"%np.corrcoef(x[:,0],x[:,1])[0,1],"low corr %+.2f"%np.corrcoef(lo[:,0],lo[:,1])[0,1],
          "spec 60/250/1k/4k/10k:",[round(b(c)-b(1000),1) for c in (60,250,1000,4000,10000)])
