"""Word timestamps for the locked VO: Whisper large-v3-turbo word times, each start snapped to the nearest energy onset (+-0.12 s) -> snowsniper_timestamps.json"""
import json,subprocess,numpy as np
from faster_whisper import WhisperModel
from scipy.ndimage import uniform_filter1d
SR,FPS,SRC=16000,30,"snowsniper_vo_LOCKED.wav"
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",SRC,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32)
m=WhisperModel("large-v3-turbo",device="cpu",compute_type="int8")
segs,_=m.transcribe(a,language="en",word_timestamps=True,beam_size=5)
W=[w for s in segs for w in s.words]
db=20*np.log10(np.sqrt(uniform_filter1d(a.astype(float)**2,160))+1e-9)   # 10 ms RMS
rise=np.r_[0,np.diff(uniform_filter1d(db,80))]                            # onset strength
out=[]
for w in W:
    i0,i1=int(max(0,w.start-.12)*SR),int(min(len(a)/SR,w.start+.12)*SR)
    k=i0+int(np.argmax(rise[i0:i1])) if i1>i0 else int(w.start*SR)
    s=round(k/SR,3) if abs(k/SR-w.start)<.12 and db[k:k+800].max()>-45 else round(w.start,3)
    prev=out[-1]["s"] if out else -1
    if s<prev+.06: s=round(max(w.start,prev+.06),3)   # never collapse onto the previous word
    out.append(dict(w=w.word.strip(),s=s,e=round(w.end,3),f=int(round(s*FPS))+1))
N=json.load(open("snowsniper_vo_LOCKED_meta.json"))["N"]
json.dump(dict(source=SRC,fps=FPS,N=N,method="whisper large-v3-turbo word times, starts snapped to energy onsets (+-0.12 s); refine on the spectrogram for impact frames",words=out),open("snowsniper_timestamps.json","w"),indent=1)
print(N,"frames;",len(out),"words");print(" ".join(f"{o['w']}@{o['f']}" for o in out))
