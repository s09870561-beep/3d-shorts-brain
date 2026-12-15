import numpy as np, soundfile as sf, glob, os
from scipy.ndimage import uniform_filter1d
for p in sorted(glob.glob("D:/3d shorts/cactus/audio/sfx_el/*.wav"))+sorted(glob.glob("D:/3d shorts/veins/audio/sfx_el/*.wav")):
    x,sr=sf.read(p); x=x if x.ndim==2 else np.stack([x,x],-1); m=x.mean(1)
    e=uniform_filter1d(np.abs(m),int(.01*sr)); pk=e.argmax()/sr
    db=20*np.log10(np.sqrt(np.mean(m**2))+1e-9); c=np.corrcoef(x[:,0],x[:,1])[0,1]
    sp=np.abs(np.fft.rfft(m)); f=np.fft.rfftfreq(len(m),1/sr); cen=(sp*f).sum()/sp.sum()
    on=np.argmax(e>e.max()*.25)/sr
    print(f"{os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(p))))[:6]:6} {os.path.basename(p)[:-4]:14} {len(x)/sr:5.2f}s rms {db:6.1f} onset {on:4.2f} peak@{pk:4.2f} corr {c:+.2f} cen {cen:5.0f}")
