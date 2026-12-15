import sys,os,subprocess,numpy as np
from scipy.signal import butter,sosfilt
SR=48000
def load(p):
    r=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","2","-ar",str(SR),"-f","f32le","-"],stdout=subprocess.PIPE).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).astype(float)
print("file dur peak_dB onset_s peak_s rms | %energy <120 120-500 500-2k 2k-6k >6k | clipped% | decay(s to -20dB)")
for p in sys.argv[1:]:
    x=load(p)
    if not len(x): print(p,'EMPTY');continue
    m=x.mean(1);a=np.abs(x).max(1);pk=a.max();F=np.abs(np.fft.rfft(m))**2;f=np.fft.rfftfreq(len(m),1/SR);T=F.sum()+1e-12
    b=[100*F[(f>=l)&(f<h)].sum()/T for l,h in((0,120),(120,500),(500,2000),(2000,6000),(6000,24000))]
    w=480;e=np.sqrt((m[:len(m)//w*w].reshape(-1,w)**2).mean(1));ip=e.argmax();d=np.where(e[ip:]<e[ip]*.1)[0]
    print(f"{os.path.basename(p):12s} {len(x)/SR:6.2f} {20*np.log10(pk+1e-9):6.1f} {np.argmax(a>.1*pk)/SR:6.2f} {a.argmax()/SR:6.2f} {20*np.log10(np.sqrt((m**2).mean())+1e-9):6.1f} | "+" ".join(f"{q:4.0f}" for q in b)+f" | {100*(a>.985*pk).mean():.2f} | {d[0]*.01 if len(d) else -1:.2f}")
