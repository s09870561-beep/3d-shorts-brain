import json,subprocess,numpy as np,re
S=16000
def dec(f):return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar",str(S),"-f","f32le","-"],capture_output=True).stdout,np.float32)
def f0(a,t0,t1):
    n=1024;T=[];P=[]
    for i in range(int(t0*S),min(int(t1*S),len(a))-n,160):
        w=a[i:i+n]*np.hanning(n);r=np.fft.irfft(abs(np.fft.rfft(w,4096))**2);e=r[0]
        if e<1e-7:continue
        lo,hi=S//320,S//65;k=lo+np.argmax(r[lo:hi])
        if r[k]/e>.6:T.append(round(i/S,2));P.append(round(S/k))
    return T,P
for s in (11,23,37):
    f=f"cactus_s{s}";a=dec(f+".mp3")
    al=json.load(open(f+".json"))["alignment"];t="".join(al["characters"]);st=al["character_start_times_seconds"];en=al["character_end_times_seconds"]
    i0=t.index("]")+2;W=[(m.group(),st[i0+m.start()],en[i0+m.end()-1]) for m in re.finditer(r"\S+",t[i0:])]
    # pitch per word for last line
    out=[]
    for w,x,y in W[-4:]:
        T,P=f0(a,x,y+.05);out.append(f"{w}{int(np.median(P[:3])) if P else 0}->{int(np.median(P[-3:])) if P else 0}")
    print(f"s{s} ending:", " ".join(out))
    # sentence-final pitch fall for each sentence
    fin=[]
    for w,x,y in W:
        if re.search(r"[.?]$",w):
            T,P=f0(a,x,y+.05)
            if len(P)>4:fin.append(f"{w}{P[-3]-P[1]:+d}")
    print("   final-word pitch moves:"," ".join(fin))
