import sys,json,subprocess,numpy as np
uniform_filter1d=lambda v,k:np.convolve(v,np.ones(k)/k,"same")
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[1],device="cpu",compute_type="int8");S=48000
for n in (11,27):
    f=f"v2script_lawrence_s75_seed{n}";subprocess.run(["ffmpeg","-v","error","-y","-i",f+".mp3","-ac","1","-ar","48000","-c:a","pcm_f32le",f+".wav"])
    g=lambda r:np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f+".mp3","-ac","1","-ar",str(r),"-f","f32le","-"],capture_output=True).stdout,np.float32)
    x=g(S).astype(float);W=[w for s in m.transcribe(g(16000),language="en",word_timestamps=True,beam_size=5,condition_on_previous_text=False)[0] for w in s.words]
    al=json.load(open(f+".json"))["alignment"];t="".join(al["characters"]);st=al["character_start_times_seconds"];T=open("../../vo_clean_v2.txt",encoding="utf8").read().split();p=t.index("]")+1 if "]" in t else 0;EL=[]
    for w in T:i=t.index(w,p);p=i+len(w);EL.append((w,st[i]))
    e=10*np.log10(np.maximum(uniform_filter1d(x*x,480),1e-12))[::240];q=e<np.percentile(e,95)-38;i=0;print(f"\n## seed {n} len {len(x)/S:.3f} peak {20*np.log10(abs(x).max()):.1f}")
    while i<len(q):
        j=i
        while j<len(q) and q[j]==q[i]:j+=1
        if q[i] and j-i>=18:
            b=[w for w,s in EL if s<(i+j)/400-.02][-1:] ;d=[w for w,s in EL if s>=(i+j)/400-.02][:1];print(f"{i/200:.3f}-{j/200:.3f} {(j-i)/200:.3f} med {np.median(e[i:j]):.0f} maxmid {e[i+8:j-8].max() if j-i>20 else 0:.0f} {b}|{d}")
        i=j
    print(" ".join(f"{w.word.strip()}@{w.start:.2f}" for w in W))
