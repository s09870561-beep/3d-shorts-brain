import json, numpy as np, soundfile as sf, scipy.signal as ss, sys
sys.path.insert(0, r"D:\3d shorts\_temp\dam_build"); import mix_cinema_audio as M
S=r"D:\3d shorts\_temp\g5b_audio\\"; SR=48000
vo=sf.read(S+"stem_vo.wav")[0]; st={k:sf.read(S+f"stem_{k}.wav")[0].mean(1) for k in ("bed","fx","duckfx","music")}
y=sf.read(r"D:\3d shorts\dam\audio\dam_audio_master.wav")[0]; o=sf.read(M.VO_PATH)[0]
# the pocket is applied to the summed bus before mastering, so rebuild the heard bed as master - vo
bedh=y.mean(1)-vo
sos=ss.butter(4,[300,4000],"band",fs=SR,output="sos"); V=ss.sosfiltfilt(sos,vo); B=ss.sosfiltfilt(sos,bedh); hop=int(.05*SR)
e=lambda x,a,b: np.array([(x[i:i+hop]**2).mean() for i in range(a,b-hop+1,hop)])
W=json.load(open(r"D:\3d shorts\_temp\dam_timestamps.json")); W=W["words"] if isinstance(W,dict) else W
rows=[]; lv=[]
for w in W:
    a,b=int((w["frame_start"]-1)/30*SR),int((w["frame_end"]-1)/30*SR); b=max(b,a+2*hop)
    ev=e(V,a,b); eb=e(B,a,b); act=ev>ev.max()*0.1
    rows.append((10*np.log10(ev[act].sum()/(eb[act].sum()+1e-15)),(w["frame_start"]-1)/30,w.get("word",w.get("text")).strip(".,—- ")))
    lv.append(10*np.log10(ev[act].mean()+1e-15))
s=np.array([r[0] for r in rows]); lv=np.array(lv); ok=np.array([abs(r[1]-44.10)>0.01 for r in rows])
print("speech-band SNR per word (excl. mistimed 'and'@44.10): median %.1f dB, p10 %.1f dB, min %.1f dB, <6 dB: %d of %d"%(np.median(s[ok]),np.percentile(s[ok],10),s[ok].min(),(s[ok]<6).sum(),ok.sum()))
print("word-level spread (speech band, consistency): p10-p90 %.1f dB"%(np.percentile(lv[ok],90)-np.percentile(lv[ok],10)))
for key in (("It",3.9),("doesn't",4.1),("cracks",33.4),("lights",50.9),("up",51.3)):
    i=min(range(len(rows)),key=lambda k:abs(rows[k][1]-key[1])+(0 if rows[k][2].lower()==key[0].lower() else 9))
    print("  %-8s @%.2fs  SNR %5.1f dB  level vs median word %+.1f dB"%(rows[i][2],rows[i][1],rows[i][0],lv[i]-np.median(lv[ok])))
print("worst:",[(round(r[0],1),round(r[1],2),r[2]) for r in sorted([r for r,k in zip(rows,ok) if k])[:4]])
# sample lock: master and finished VO vs original dam_vo
def lag(a,b):
    bp=ss.butter(4,[150,4000],"band",fs=SR,output="sos"); A=ss.sosfiltfilt(bp,a); Bb=ss.sosfiltfilt(bp,b)
    c=ss.correlate(A,Bb,"full","fft"); L=np.arange(-len(Bb)+1,len(A)); k=np.abs(L)<=4800; c=c[k]; L=L[k]; i=np.argmax(np.abs(c))
    y0,y1,y2=np.abs(c[i-1:i+2]); return -(L[i]+0.5*(y0-y2)/(y0-2*y1+y2)), c[i]/np.sqrt((A**2).sum()*(Bb**2).sum())
print("sample lock vs dam_vo.wav: finished VO lag %+.3f samples (corr %.3f) | master lag %+.3f samples (corr %.3f)"%(*lag(o,vo),*lag(o,y.mean(1))))
print("master: %d samples, first/last sample %.6f / %.6f"%(len(y),np.abs(y[0]).max(),np.abs(y[-1]).max()))
mu=st["music"]; r=lambda a,b:20*np.log10(np.sqrt((mu[int(a*SR):int(b*SR)]**2).mean())+1e-12); sec=lambda f:(f-1)/30
print("music silences: f444 %.0f dB, f1004 %.0f dB"%(r(sec(444)-.34,sec(444)-.01),r(sec(1004)-.34,sec(1004)-.01)))
m,c=M.momentary(np.stack([mu,mu],1)); t=c/SR
print("swell f1460 %.1f -> f1555 %.1f LUFS"%(m[np.argmin(abs(t-sec(1460)))],m[np.argmin(abs(t-sec(1555)))]))
