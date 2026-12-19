import sys,os,subprocess,numpy as np
from scipy.ndimage import uniform_filter1d
SR=48000;DS=["assets/blister/sfx/","assets/beesting/sfx/","assets/ingrown/sfx/","assets/skintag/sfx/"]
for i in sys.argv[1:]:
    p=next(D+i+".mp3" for D in DS if os.path.exists(D+i+".mp3"))
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","2","-ar",str(SR),"-"],capture_output=True).stdout,np.float32).reshape(-1,2)
    m=x.mean(1);e=np.sqrt(uniform_filter1d(m**2,int(.02*SR))+1e-12);edb=20*np.log10(e/e.max());t=len(m)/SR
    on=np.where(edb>-20)[0];pk=e.argmax()/SR
    # events: count separate bursts above -20 dB separated by > .15 s gap
    ab=(edb>-20).astype(int);starts=np.where(np.diff(ab)==1)[0];ev=len([s for s in starts])+(ab[0]==1)
    S=np.abs(np.fft.rfft(m*np.hanning(len(m))));f=np.fft.rfftfreq(len(m),1/SR);c=(S*f).sum()/S.sum()
    lo=S[f<300].sum()/S.sum();cor=np.corrcoef(x[:,0],x[:,1])[0,1] if x[:,0].std()>0 and x[:,1].std()>0 else 1
    rise=pk-on[0]/SR;fall=on[-1]/SR-pk;nf=np.percentile(edb,5)
    print(f"{i:>7} {t:5.2f}s pk {pk:5.2f} rise {rise:4.2f} fall {fall:4.2f} bursts {ev:2d} centroid {c:5.0f}Hz low<300 {lo:4.2f} corr {cor:5.2f} floor {nf:5.0f}dB")
