import json,subprocess,numpy as np,re
S=16000
for s in (11,23,37):
    f=f"cactus_s{s}"
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f+".mp3","-ac","1","-ar",str(S),"-f","f32le","-"],capture_output=True).stdout,np.float32)
    e=10*np.log10(np.convolve(a*a,np.ones(160)/160,"same")[::160]+1e-12)  # 10 ms
    q=e<e.max()-50
    al=json.load(open(f+".json"))["alignment"];t="".join(al["characters"]);st=al["character_start_times_seconds"]
    i0=t.index("]")+2;words=[(m.group(),st[i0+m.start()]) for m in re.finditer(r"\S+",t[i0:])]
    out=[];i=0
    while i<len(q):
        j=i
        while j<len(q) and q[j]==q[i]:j+=1
        if q[i] and j-i>=12 and i>0:
            mid=(i+j)/200;prev=[w for w,x in words if x<mid][-1:]
            out.append(f"{prev[0] if prev else '^'}{(j-i)/100:.2f}")
        i=j
    print(f"s{s}: "+"  ".join(out))
