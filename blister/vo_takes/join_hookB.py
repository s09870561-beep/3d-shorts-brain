"""python join_hookB.py <seed> <out.wav>: new first sentence + the locked voice from the pause before "And it wasn't" on. Everything from 4.20 s stays sample-identical."""
import sys,subprocess,numpy as np,soundfile as sf
s,out=sys.argv[1:3];SR=48000;L,_=sf.read("../blister_vo_LOCKED.wav");two=L.ndim==2;l=L if not two else L.mean(1)
x,_=sf.read(f"natural/finB_s{s}.wav");x=x if x.ndim==1 else x.mean(1)
from scipy.ndimage import uniform_filter1d
e=20*np.log10(np.sqrt(uniform_filter1d(x*x,480))+1e-9);on=np.flatnonzero(e>np.percentile(e,98)-38);a=max(0,on[0]-int(.025*SR));g=np.diff(on);j=[k for k in np.flatnonzero(g>.22*SR) if on[k]/SR>3.5][0];b=on[j]+int(.03*SR)
sf.write("natural/_j.wav",x[a:b],SR,subtype="FLOAT");dur=(b-a)/SR;T=float(sys.argv[3]) if len(sys.argv)>3 else 4.12;r=dur/T
subprocess.run(["ffmpeg","-v","error","-y","-i","natural/_j.wav","-af",f"rubberband=tempo={r}:formant=preserved:pitchq=quality","-c:a","pcm_f32le","natural/_k.wav"],check=True);y,_=sf.read("natural/_k.wav")
lv=lambda q:10*np.log10(np.mean(q[abs(q)>.01]**2));y=y*10**((lv(l[:int(4.05*SR)])-lv(y))/20)
c=int(4.20*SR);z=np.zeros(c);n=min(c,len(y));z[:n]=y[:n];k=int(.004*SR);z[:k]*=np.linspace(0,1,k);k=int(.03*SR);z[n-k:n]*=.5+.5*np.cos(np.linspace(0,np.pi,k));P=abs(z).max();o=np.r_[z,l[c:]]
print(f"s{s} tempo x{r:.3f} peak {20*np.log10(P):.1f} dBFS, locked level at join {20*np.log10(abs(l[c-480:c+480]).max()+1e-9):.0f} dB, N {len(o)/SR*30:.1f}")
m=10**(-1.5/20)
from scipy.ndimage import minimum_filter1d
import scipy.signal as ss
up=np.abs(ss.resample_poly(z,4,1)).reshape(-1,4).max(1);gr=np.minimum(1,m*.985/np.maximum(up,1e-9));n_=int(.003*SR);gm=minimum_filter1d(gr,2*n_+1);q=1.;rel=np.empty(c);kk=np.exp(-1/(.06*SR))
for i,u in enumerate(gm): q=u if u<q else u+(q-u)*kk;rel[i]=q
z=z*uniform_filter1d(rel,n_);o[:c]=z;print("limiter",round(20*np.log10(rel.min()),1),"dB")
sf.write(out,np.c_[o,o] if two else o,SR,subtype="PCM_24")
