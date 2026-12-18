import librosa,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
L,SR=sf.read("../blister_vo_LOCKED.wav");L=L if L.ndim==1 else L.mean(1)
def rep(n,x,t1):
    x=x[:int(t1*SR)];e=20*np.log10(np.sqrt(uniform_filter1d(x*x,480))+1e-9);q=e<np.percentile(e,98)-38;d=np.flatnonzero(np.diff(np.r_[0,q.astype(int),0]));r=[(round(a/SR,2),round(b/SR,2)) for a,b in zip(d[::2],d[1::2]) if b-a>.07*SR]
    y=librosa.resample(x.astype(np.float32),orig_sr=SR,target_sr=16000);p,_,_=librosa.pyin(y,fmin=65,fmax=400,sr=16000,frame_length=1024,hop_length=160);m=np.nanmedian(p);print(n,"pitch",round(m),"spread",round(np.nanstd(12*np.log2(p/m)),1),"p95",round(np.nanpercentile(p,95)),"level",round(10*np.log10(np.mean(x[abs(x)>.01]**2)),1),"quiet",r)
rep("LOCKED first sentence",L,4.33);rep("LOCKED 2nd",L[int(4.33*SR):],2.6)
for s in(11,23,37):
    x,_=sf.read(f"natural/finB_s{s}.wav");x=x if x.ndim==1 else x.mean(1);rep(f"s{s}",x,5.2)
