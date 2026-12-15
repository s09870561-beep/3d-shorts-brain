"""VO v2: shrink every pause to a per-gap target (only dramatic beats stay long)."""
import subprocess, numpy as np
SR=48000; SRC=r"D:\3d shorts\audio\VO_elevator.wav"; DST=r"D:\3d shorts\audio\VO_elevator_v2.wav"
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",SRC,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).copy()
hop=SR//100; fr=a[:len(a)//hop*hop].reshape(-1,hop); sil=20*np.log10(np.sqrt((fr**2).mean(1))+1e-9)<-38
g=[]; i=0
while i<len(sil):
    if sil[i]:
        j=i
        while j<len(sil) and sil[j]: j+=1
        if j-i>=12: g.append((i*hop,j*hop))
        i=j
    else: i+=1
T=[0.12,0.45,0.12,0.18,0.12,0.15,0.15,0.22,0.18,0.15,0.15,0.08,0.12,0.50,0.15,0.10,0.10,0.15,0.12,0.10,
   0.10,0.12,0.08,0.30,0.12,0.10,0.25,0.35,0.60,0.40,0.35]
assert len(g)==len(T), (len(g),len(T))
F=int(0.006*SR); ramp=np.linspace(0,1,F,dtype=np.float32)
out=[]; cur=0
for (s,e),t in zip(g,T):
    tgt=int(min(t,(e-s)/SR)*SR); l=tgt//2; r=tgt-l
    left=a[cur:s+l].copy(); left[-F:]*=ramp[::-1]
    out.append(left); cur=e-r
    a[cur:cur+F]*=ramp
out.append(a[cur:])
v=np.concatenate(out)
tmp=DST+".f32"; v.tofile(tmp)
subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i",tmp,"-af","loudnorm=I=-16:TP=-1.5:LRA=9","-ar",str(SR),DST],check=True)
import os; os.remove(tmp)
print(f"v1 {len(a)/SR:.2f}s -> v2 {len(v)/SR:.2f}s")
