import sys,os,json,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
x,S=sf.read("t1.wav");e=10*np.log10(np.maximum(uniform_filter1d(x*x,int(.01*S)),1e-12))[::S//200]
print("len",len(x)/S,"level pcts 1/5/10/20/50/95",np.percentile(e,[1,5,10,20,50,95]).round(1))
W=json.load(open("t1_whisper.json"));q=e<-50;i=0
while i<len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]: j+=1
        s,t=i/200,j/200
        if t-s>=.08:
            c=(s+t)/2;b=[w["w"] for w in W if (w["s"]+w["e"])/2<c][-2:];d=[w["w"] for w in W if (w["s"]+w["e"])/2>=c][:2];sl=e[i:j]
            print(f"{s:7.3f}-{t:7.3f} {t-s:.3f}  med {np.median(sl):.0f} max {sl.max():.0f}  {' '.join(b)} | {' '.join(d)}")
        i=j
    else: i+=1
print(" ".join(f"{w['w']}@{w['s']:.2f}" for w in W))
if os.path.exists("t1_eleven.json"): print("\nEL "+" ".join(f"{w['text']}@{w['start']:.2f}-{w['end']:.2f}" for w in json.load(open("t1_eleven.json"))["words"] if w["text"].strip()))
