import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import uniform_filter1d
TAG=sys.argv[1]; A="D:/3d shorts/cactus/audio/"; SR=48000
mix=sf.read(A+f"cactus_mix_{TAG}.wav")[0]; sfx=sf.read(A+f"stem_sfx_{TAG}.wav")[0]; vo=sf.read(A+f"stem_vo_{TAG}.wav")[0]
ph=lambda x: sosfiltfilt(butter(4,[300,5000],"band",fs=SR,output="sos"),x,axis=0)
db=lambda x: 20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
S=lambda f:int((f-1)/30*SR)
vp=np.sqrt(np.maximum(uniform_filter1d(ph(vo.mean(1))**2,int(.05*SR)),0)); vpk=20*np.log10(np.percentile(vp[vp>vp.max()*.1],95))
print(f"VO phone 50ms p95 = {vpk:.1f} dB; cue rows: frame | SFX phone-band 50ms peak rel VO p95 | mono loss of SFX (dB) | mix mono loss")
for f,name in [(1,"pierce/loop"),(41,"load creak"),(56,"board release"),(65,"1/2 LB pop"),(116,"dive"),(133,"barbs ratchet"),(180,"hook ting"),(200,"whip in"),(239,"RIP"),(270,"rewind"),(298,"SNAP"),(334,"crane"),(386,"bloom"),(409,"swing"),(447,"tape slap"),(484,"tape rip"),(499,"worse"),(533,"pluck1"),(574,"pluck3"),(602,"squeeze"),(628,"spread"),(656,"gauze"),(712,"pinch"),(758,"PEEL"),(776,"release"),(834,"95 pop"),(850,"95 lock"),(858,"sparkle"),(879,"withdraw"),(890,"fall")]:
    i,j=S(f)-int(.05*SR),S(f)+int(.35*SR); i=max(i,0)
    s=sfx[i:j]; e=np.sqrt(np.maximum(uniform_filter1d(ph(s.mean(1))**2,int(.05*SR)),0)).max()
    st=db(s); mo=db(s.mean(1))+0; loss=st-mo-0  # stereo rms (per-channel avg) vs mono rms
    st_=10*np.log10((np.mean(s[:,0]**2)+np.mean(s[:,1]**2))/2+1e-20); mo_=10*np.log10(np.mean(s.mean(1)**2)+1e-20)
    m=mix[i:j]; mst=10*np.log10((np.mean(m[:,0]**2)+np.mean(m[:,1]**2))/2+1e-20); mmo=10*np.log10(np.mean(m.mean(1)**2)+1e-20)
    print(f"{f:4d} {name:14s} {20*np.log10(e+1e-12)-vpk:+6.1f}   mono loss sfx {st_-mo_:4.1f}   mix {mst-mmo:4.1f}")
