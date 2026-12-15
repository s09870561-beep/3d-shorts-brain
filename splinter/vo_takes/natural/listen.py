"""Light listening masters: cap long silences, linear gain to -15.5 LUFS, gentle peak limit. No stretch, no pitch change, no compressor."""
import subprocess,re,numpy as np,soundfile as sf,os,sys
from scipy.ndimage import uniform_filter1d
S=48000
def ff(*a): return subprocess.run(["ffmpeg","-hide_banner","-nostats","-y",*a],capture_output=True)
def lufs(p):
    t=ff("-i",p,"-af","ebur128=peak=true","-f","null","-").stderr.decode("utf8","replace");t=t[t.rfind("Summary:"):]
    return float(re.findall(r"I:\s+(-?[\d.]+)",t)[-1]),float(re.findall(r"Peak:\s+(-?[\d.]+)",t)[-1])
def silences(x):
    e=20*np.log10(np.sqrt(uniform_filter1d(x*x,int(.012*S)).clip(1e-14)));q=e<np.percentile(e,95)-38
    d=np.flatnonzero(np.diff(np.r_[0,q.astype(int),0]));return [(a,b) for a,b in zip(d[::2],d[1::2]) if b-a>.12*S]
def trim(x,cap):
    X=int(.01*S);w=.5-.5*np.cos(np.pi*(np.arange(X)+.5)/X);y=None;cur=0;n=0
    def app(y,s):
        if y is None:return s.copy()
        y=y.copy();y[-X:]=y[-X:]*(1-w)+s[:X]*w;return np.concatenate([y,s[X:]])
    sil=silences(x);a0=sil[0][1]-int(.03*S) if sil and sil[0][0]<S*.02 else 0;end=sil[-1][0]+int(.25*S) if sil[-1][1]>len(x)-S*.05 else len(x);cur=max(a0,0)
    for a,b in sil:
        if a<S*.02 or b>len(x)-S*.05: continue
        L=(b-a)/S;t=cap+.35*(L-cap)   # soft cap: longer pauses stay longer than short ones
        if L>cap+.03:
            c0=a+int(t*.55*S);c1=b-int(t*.45*S);y=app(y,x[cur:c0]);cur=c1;n+=1
    return app(y,x[cur:min(end,len(x))]),n
for src,out in [("lawrence_talk_s75_seed11","A_Lawrence"),("lawrence_talk_s75_seed27","B_Lawrence"),("lawrence_talk_s75_seed42","C_Lawrence")]:
    ff("-i",src+".mp3","-ac","1","-ar",str(S),"-c:a","pcm_f32le","_x.wav");x,_=sf.read("_x.wav")
    for cap in (.45,.40,.35,.30,.26,.22,.18):
        y,n=trim(x,cap)
        if len(y)/S<=39.6:break
    sf.write("_y.wav",y,S,subtype="FLOAT");g=-15.5-lufs("_y.wav")[0];dst=f"../../VO_LISTEN/{out}.wav"
    for _ in range(4):
        ff("-i","_y.wav","-af",f"highpass=f=60,volume={g}dB,aresample=192000,alimiter=limit=0.8:attack=4:release=80:level=0,aresample=48000","-ar","48000","-c:a","pcm_s24le",dst)
        I,TP=lufs(dst)
        if abs(I+15.5)<.1:break
        g+=-15.5-I
    print(f"{out}: raw {len(x)/S:.1f}s -> {len(y)/S:.2f}s, pause cap {cap}, {n} pauses shortened, {I} LUFS, TP {TP}, gain {g:+.1f}")
for f in("_x.wav","_y.wav"):os.remove(f)
