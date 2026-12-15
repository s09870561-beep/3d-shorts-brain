import numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d
SR=48000; s=sf.read("D:/3d shorts/cactus/audio/stem_sfx_v6.wav")[0].mean(1)
# spectral-flux onset strength at 1 ms hop
n=1024; hop=48; w=np.hanning(n); fr=np.lib.stride_tricks.sliding_window_view(np.pad(s,(n,n)),n)[::hop]*w
M=np.abs(np.fft.rfft(fr,axis=1)); flux=np.maximum(np.diff(np.log1p(M*50),axis=0),0).sum(1); flux=uniform_filter1d(flux,5)
t=np.arange(len(flux))*hop/SR - n/SR
EV=[(1,"pierce"),(37,"tweezer bite"),(56,"board release"),(65,"1/2 LB pop"),(138,"arrow pop"),(180,"hook ting"),(200,"yank click"),(239,"RIP"),(280,"snap back"),(289,"press 2"),(298,"SNAP"),(413,"press tuft"),(447,"TAPE SLAP"),(480,"tape rip"),(499,"worse"),(529,"pluck1 close"),(532,"pluck1 out"),(549,"pluck2 out"),(573,"pluck3 out"),(601,"squeeze"),(656,"gauze lands"),(712,"pinch"),(776,"peel release"),(834,"95 pop"),(850,"95 lock")]
for f,nm in EV:
    tc=(f-1)/30; k=(t>tc-.12)&(t<tc+.12); i=np.argmax(np.where(k,flux,0)); off=(t[i]-tc)*30
    print(f"{f:4d} {nm:14s} nearest onset {off:+5.2f} frames")
