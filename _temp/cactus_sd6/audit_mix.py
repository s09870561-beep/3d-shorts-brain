import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfiltfilt, welch
from scipy.ndimage import uniform_filter1d
TAG=sys.argv[1]; A="D:/3d shorts/cactus/audio/"; SR=48000
st={k:sf.read(A+f"stem_{k}_{TAG}.wav")[0] for k in ("vo","music","sfx")}; mix=sf.read(A+f"cactus_mix_{TAG}.wav")[0]
ph=lambda x: sosfiltfilt(butter(4,[300,5000],"band",fs=SR,output="sos"),x,axis=0)
P={k:ph(v.mean(1)) for k,v in st.items()}
db=lambda x: 20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
shots=[("S01",1,98),("S02",99,199),("S03",200,330),("S04",331,430),("S05",431,514),("S06",515,699),("S07",700,833),("S08",834,894)]
ve=np.sqrt(np.maximum(uniform_filter1d(P["vo"]**2,int(.03*SR)),0)); act=ve>ve.max()*.06
vref=db(P["vo"][act])
print(f"VO phone-band active ref {vref:.1f} dB (all values relative to it)")
print("shot   sfx_all  sfx_gap  mus_gap  mus_speech  sfx_peak100ms")
for n,a,b in shots:
    i,j=int((a-1)/30*SR),int(b/30*SR); g=~act[i:j]; s=act[i:j]
    sp=np.sqrt(np.maximum(uniform_filter1d(P["sfx"][i:j]**2,int(.1*SR)),0)).max()
    print(f"{n}   {db(P['sfx'][i:j])-vref:6.1f}  {db(P['sfx'][i:j][g]) - vref if g.any() else 0:6.1f}  {db(P['music'][i:j][g])-vref if g.any() else 0:6.1f}  {db(P['music'][i:j][s])-vref if s.any() else 0:6.1f}  {20*np.log10(sp+1e-12)-vref:6.1f}")
m=mix.mean(1); f,Pm=welch(m,SR,nperseg=8192); 
def band(lo,hi): k=(f>=lo)&(f<hi); return 10*np.log10(Pm[k].mean())
r=band(900,1100)
print("LTAS rel 1k:", " ".join(f"{c}:{band(c*.8,c*1.25)-r:+.1f}" for c in (40,63,100,160,250,500,2000,4000,8000,12000)))
side=(mix[:,0]-mix[:,1])/2; print("mono fold: side/mid dB", round(db(side)-db(m),1))
