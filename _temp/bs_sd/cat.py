"""python cat.py ids|all -> events (onset peaks) of each recording: time, level below file peak, length over -20 dB, centroid; stereo correlation; noise floor"""
import sys,os,subprocess,numpy as np
from scipy.ndimage import uniform_filter1d
SR=48000;DS=["assets/beesting/sfx/","assets/ingrown/sfx/","assets/skintag/sfx/"]
for i in sys.argv[1:]:
    p=next((d+i+".mp3" for d in DS if os.path.exists(d+i+".mp3")),None)
    if not p: print(i,"missing");continue
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-t","90","-f","f32le","-ac","2","-ar",str(SR),"-"],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
    m=x.mean(1);c=np.corrcoef(x[::7,0],x[::7,1])[0,1] if x.std()>0 else 1;m=x[:,0] if c<.6 else m
    h=480;e=np.sqrt(uniform_filter1d(m**2,1200)[::h]+1e-14);L=20*np.log10(e/e.max());fl=np.percentile(L,10);ev=[];used=np.zeros(len(L),bool)
    for k in np.argsort(-L):
        if len(ev)>=9 or L[k]<-22: break
        if used[k]: continue
        a=k
        while a>0 and L[a-1]>L[k]-20 and k-a<150: a-=1
        b=k
        while b<len(L)-1 and L[b+1]>L[k]-20 and b-k<300: b+=1
        used[max(0,a-5):b+6]=True;s=m[a*h:(b+1)*h];S=np.abs(np.fft.rfft(s*np.hanning(len(s))))**2;f=np.fft.rfftfreq(len(s),1/SR);ev.append((a/100,k/100,(b-a)/100,L[k],(S*f).sum()/S.sum()))
    print(f"{i} {len(m)/SR:.1f}s corr {c:.2f} floor {fl:.0f} |"," ".join(f"[{a:.2f} pk{k:.2f} len{l:.2f} {v:.0f}dB {int(cf)}Hz]" for a,k,l,v,cf in sorted(ev)))
