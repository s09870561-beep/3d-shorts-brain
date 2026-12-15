import sys, json, re, subprocess, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
SR=16000
def load(p):
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.float32)
def db(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-9) if len(x) else -99
for n in sys.argv[1:]:
    x=load(rf"D:\3d shorts\bunker\vo_takes\{n}.mp3")
    W=json.load(open(rf"D:\3d shorts\bunker\vo_work\{n}_words.json",encoding="utf-8"))
    t=[re.sub(r"[^a-z']","",w["w"].lower()) for w in W]
    def find(seq,start=0):
        for i in range(start,len(t)-len(seq)+1):
            if t[i:i+len(seq)]==seq: return i
    def span(a,b): return db(x[int(W[a]["s"]*SR):int(W[b]["e"]*SR)])
    allw=db(np.concatenate([x[int(w["s"]*SR):int(w["e"]*SR)] for w in W]))
    i=find(["it","is","pitch","black"]); j=find(["day","two"])
    whisper=span(i,j+1)-allw
    k=find(["canned","beans"]); gap_laugh=W[k+2]["s"]-W[k+1]["e"]; laugh_db=db(x[int(W[k+1]["e"]*SR):int(W[k+2]["s"]*SR)])
    m=find(["and","that","bent"]); pre=W[m]["s"]-W[m-1]["e"]
    hook=span(0,15)-allw; hook_rate=16/(W[15]["e"]-W[0]["s"])
    q=find(["pipe"],m); qgap=W[q+1]["s"]-W[q]["e"]  # pause after "And that bent air pipe?"
    end=find(["congratulations"])
    endrate=(len(t)-end)/(W[-1]["e"]-W[end]["s"])
    print(f"{n}: hook {hook:+.1f}dB @{hook_rate:.1f}w/s | whisper {whisper:+.1f}dB | laugh gap {gap_laugh:.2f}s ({laugh_db:.0f}dB) | pause before reveal {pre:.2f}s, after 'pipe?' {qgap:.2f}s | ending {endrate:.1f}w/s")
