import subprocess, numpy as np, json
SR=48000
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",r"D:\3d shorts\audio\VO_elevator.wav","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32)
w=json.load(open(r"D:\3d shorts\elevator\vo\vo_words.json",encoding="utf-8"))
hop=SR//100; fr=a[:len(a)//hop*hop].reshape(-1,hop); db=20*np.log10(np.sqrt((fr**2).mean(1))+1e-9)
for thr in (-45,-38):
    sil=db<thr; g=[]; i=0
    while i<len(sil):
        if sil[i]:
            j=i
            while j<len(sil) and sil[j]: j+=1
            if j-i>=12: g.append((i/100,(j-i)/100))
            i=j
        else: i+=1
    tot=sum(d for _,d in g)
    print(f"thr {thr}dB: {len(g)} pauses >=0.12s, total {tot:.1f}s of {len(a)/SR:.1f}s")
    if thr==-38:
        for s,d in g:
            prev=[x["w"] for x in w if x["e"]<=s+0.05][-1:] ; nxt=[x["w"] for x in w if x["s"]>=s+d-0.1][:1]
            print(f"  {s:6.2f}s  {d:.2f}s  {prev} -> {nxt}")
