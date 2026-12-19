"""python splice.py <hook take> <body take> <out name> : hook up to the middle of the pause after 'comes back for you.', body from the middle of its pause after 'comes back for you.' -> natural/<out>.wav + .json (merged alignment)"""
import sys,json,subprocess,os,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
SR=48000;hk,bd,out=sys.argv[1:4]
def load(n):
    w=f"natural/_s_{n}.wav";subprocess.run(["ffmpeg","-v","error","-y","-i",f"natural/{n}.mp3","-ac","1","-ar",str(SR),"-c:a","pcm_f32le",w],check=True);x,_=sf.read(w);os.remove(w)
    A=json.load(open(f"natural/{n}.json"))["alignment"];return x,A
def cutpt(x,A):
    t="".join(A["characters"]);i=t.index("comes back for you.")+18;e=A["character_end_times_seconds"][i]
    db=20*np.log10(np.sqrt(uniform_filter1d(x*x,480))+1e-9);q=db<np.percentile(db,98)-42
    d=np.flatnonzero(np.diff(np.r_[0,q.astype(int),0]));runs=[(a,b) for a,b in zip(d[::2],d[1::2]) if b-a>.1*SR]
    a,b=min(runs,key=lambda r:abs(r[0]/SR-e));m=a+int(.03*SR)+int(np.argmin(uniform_filter1d(db,960)[a+int(.03*SR):b-int(.03*SR)]));return m,i,(b-a)/SR,db[m]
xh,Ah=load(hk);xb,Ab=load(bd);ch,ih,ph,dh=cutpt(xh,Ah);cb,ib,pb,dbb=cutpt(xb,Ab)
X=int(.01*SR);w=.5-.5*np.cos(np.pi*(np.arange(X)+.5)/X)
y=np.concatenate([xh[:ch],xh[ch:ch+X]*(1-w)+xb[cb:cb+X]*w,xb[cb+X:]])
sf.write(f"natural/{out}.wav",y,SR,subtype="FLOAT")
sh=(ch-cb)/SR;C=Ah["characters"][:ih+1]+Ab["characters"][ib+1:]
S=Ah["character_start_times_seconds"][:ih+1]+[v+sh for v in Ab["character_start_times_seconds"][ib+1:]]
E=Ah["character_end_times_seconds"][:ih+1]+[v+sh for v in Ab["character_end_times_seconds"][ib+1:]]
json.dump({"hook":hk,"body":bd,"hook_cut_s":ch/SR,"body_cut_s":cb/SR,"alignment":{"characters":C,"character_start_times_seconds":S,"character_end_times_seconds":E}},open(f"natural/{out}.json","w"))
# tone check: long-term spectrum of hook speech vs body speech, octave bands
def bands(s):
    f=np.fft.rfftfreq(4096,1/SR);P=np.zeros(len(f))
    for k in range(0,len(s)-4096,2048):
        fr=s[k:k+4096]*np.hanning(4096)
        if np.sqrt(np.mean(fr**2))>1e-3:P+=np.abs(np.fft.rfft(fr))**2
    return np.array([10*np.log10(P[(f>=lo)&(f<lo*2)].mean()+1e-20) for lo in (125,250,500,1000,2000,4000,8000)])
bh=bands(xh[:ch]);bb=bands(xb[int(.0*SR):cb]);d=(bh-bh.mean())-(bb-bb.mean())
lv=lambda s:10*np.log10(np.mean(s[np.abs(s)>.01]**2))
print(f"{out}: cut in silence {dh:.0f}/{dbb:.0f} dB, hook louder by {lv(xh[:ch])-lv(xb[cb:]):+.1f} dB, tone vs body's own calm hook, per octave (125..8k) {np.round(d,1)}")
