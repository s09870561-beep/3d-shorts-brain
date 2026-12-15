import json,numpy as np,soundfile as sf,sys
from scipy.ndimage import uniform_filter1d
for n in ("raw","A"):
    x,S=sf.read(n+".wav");e=10*np.log10(np.maximum(uniform_filter1d(x*x,int(.01*S)),1e-12))[::S//200]
    W=json.load(open(n+"_whisper.json"));p95=np.percentile(e,95);q=e<p95-38
    print("\n##",n,"len",len(x)/S,"pcts 1/5/10/50/95",np.percentile(e,[1,5,10,50,95]).round(1),"peak",20*np.log10(abs(x).max()).round(2))
    i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]:j+=1
            s,t=i/200,j/200
            if t-s>=.09:
                c=(s+t)/2;b=[w["w"] for w in W if (w["s"]+w["e"])/2<c][-2:];d=[w["w"] for w in W if (w["s"]+w["e"])/2>=c][:2]
                print(f"{s:7.3f}-{t:7.3f} {t-s:.3f} max {e[i:j].max():.0f} med {np.median(e[i:j]):.0f} {' '.join(b)} | {' '.join(d)}")
            i=j
        else:i+=1
    print(" ".join(f"{w['w']}@{w['s']:.2f}({w['p']:.2f})" for w in W))
