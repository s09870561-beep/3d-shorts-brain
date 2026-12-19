import sys,json,subprocess,numpy as np,soundfile as sf,librosa,os
from scipy.ndimage import uniform_filter1d
SR=22050
def load(f):
    w=f[:-4]+"_h.wav";subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-ac","1","-ar",str(SR),w],check=True);x,_=sf.read(w);os.remove(w);return x
for n in sys.argv[1:]:
    f=f"natural/{n}.mp3";A=json.load(open(f[:-4]+".json"))["alignment"];t="".join(A["characters"]);E=A["character_end_times_seconds"]
    x=load(f);e=E[t.index("comes back for you.")+18]
    db=20*np.log10(np.sqrt(uniform_filter1d(x*x,220))+1e-7);q=db<np.percentile(db,98)-42
    i=int(e*SR); 
    # find silence end of hook: first silent stretch >0.1s after e-0.3
    j=int((e-.3)*SR)
    while j<len(q) and not q[j:j+int(.1*SR)].all(): j+=110
    s0=np.argmax(~q);h=x[s0:j];dur=(j-s0)/SR
    f0,v,_=librosa.pyin(h,fmin=60,fmax=300,sr=SR,frame_length=1024);f0=f0[v];st=12*np.log2(f0/np.median(f0))
    rms=librosa.feature.rms(y=h)[0];rd=20*np.log10(rms[rms>rms.max()*.05])
    print(f"{n:14s} hook {dur:4.2f}s  pitch median {np.median(f0):5.1f}Hz  range(p5-95) {np.percentile(st,95)-np.percentile(st,5):4.1f}st  std {st.std():4.2f}st  loud range {np.percentile(rd,95)-np.percentile(rd,10):4.1f}dB  hookend {j/SR:.2f}s")
