"""Join hook/main/ending, tighten silences, keep dramatic pauses, mild tempo lift, write VO_elevator.wav."""
import subprocess, numpy as np, json
SR=48000; ROOT=r"D:\3d shorts\elevator\vo"
def load(n):
    raw=subprocess.run(["ffmpeg","-v","error","-i",rf"{ROOT}\{n}.mp3","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).copy()
def gaps(a):
    hop=SR//100; fr=a[:len(a)//hop*hop].reshape(-1,hop); sil=20*np.log10(np.sqrt((fr**2).mean(1))+1e-9)<-45
    out=[]; i=0
    while i<len(sil):
        if sil[i]:
            j=i
            while j<len(sil) and sil[j]: j+=1
            if j-i>=15: out.append((i*hop,j*hop))
            i=j
        else: i+=1
    return out
# gap targets: default 0.28s; keyed overrides by approx start time (s) in source file
KEEP={"hook":{3.08:0.60},             # after "It does this." -> cold-open BONK
      "main":{13.6:0.70, 31.94:0.50},  # "...split second early" | before "1945"
      "ending":{1.69:0.80,3.25:0.55,5.82:0.50}}
DEF=0.28
def tighten(n):
    a=load(n); g=gaps(a); segs=[]; cur=0
    # strip lead/trail silence
    g_in=[x for x in g if x[0]>0 and x[1]<len(a)]
    for s,e in g_in:
        t=next((v for k,v in KEEP[n].items() if abs(k-s/SR)<0.15),DEF)
        dur=e-s; tgt=int(min(dur,t)*SR)
        keep_l=tgt//2; keep_r=tgt-keep_l
        segs.append(a[cur:s+keep_l]); cur=e-keep_r
    segs.append(a[cur:])
    out=np.concatenate(segs)
    # trim edges below -45 dB
    nz=np.where(np.abs(out)>10**(-45/20))[0]; out=out[max(0,nz[0]-480):nz[-1]+2400]
    return out
parts=[tighten("hook"),np.zeros(int(0.35*SR),np.float32),tighten("main"),np.zeros(int(0.45*SR),np.float32),tighten("ending")]
vo=np.concatenate(parts)
tmp=ROOT+r"\vo_tight.f32"; vo.astype(np.float32).tofile(tmp)
print("tightened", round(len(vo)/SR,2),"s")
# mild tempo lift (pitch preserved) + loudness to -16 LUFS (final mix goes to -14 with SFX)
subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i",tmp,
  "-af","atempo=1.04,highpass=f=60,loudnorm=I=-16:TP=-1.5:LRA=9","-ar",str(SR),"-ac","1",
  r"D:\3d shorts\audio\VO_elevator.wav"],check=True)
