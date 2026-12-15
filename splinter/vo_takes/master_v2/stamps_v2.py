"""Word starts placed by hand on the spectrogram of v2.wav (the locked master). Writes stamps.json."""
import json,math,re,sys,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
sys.stdout.reconfigure(encoding="utf-8")
T=open("../../vo_clean_v2.txt",encoding="utf8").read().split()
S=[float(v) for v in """.02 .24 .765 .96 1.34 1.57 1.885 1.97 2.89 3.10 3.255 3.43 4.33 4.73 4.985 5.325 5.60 5.72
6.445 6.715 6.92 7.24 7.635 7.875 7.98 8.23 8.39 8.53 8.98 9.075 9.195 9.72 9.895 9.955 10.26 10.325 10.37
11.72 12.15 12.23 12.47 12.665 12.91 13.495 13.565 14.53 14.62 14.82 15.085
15.655 15.755 15.975 16.185 16.70 17.04 17.12 17.86 17.905 18.395 18.995 19.09 19.645
20.445 20.655 20.885 21.015 21.41 21.615 21.67 22.55 23.505 23.625 23.94 24.62 24.795 25.155
25.72 25.77 26.175 26.415 27.11 27.22 28.02 28.27 28.44 29.16 29.26 29.305 29.90 30.265 30.45 30.585 30.705
31.54 31.60 32.55 32.635 33.465 33.67 33.965 34.225 34.575 34.80 35.17""".split()]
print(len(T),len(S));assert len(T)==len(S) and all(a<b for a,b in zip(S,S[1:]))
M=json.load(open("v2_meta.json"));N=M["N"];x,sr=sf.read("v2.wav");assert len(x)==N*1600
e=10*np.log10(np.maximum(uniform_filter1d(x*x,480),1e-12))[::240];q=e<-42;P=[];i=0
while i<len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]:j+=1
        if (j-i)*.005>=.10 and i:P.append((i*.005,j*.005))
        i=j
    else:i+=1
P=[p for p in P if not 26.40<p[0]<26.43]  # quiet 'th' of the first 'thinner', not a pause
E=S[1:]+[M["speech_end_s"]]
for a,b in P[:-1]:
    k=max(i for i in range(len(S)) if S[i]<a);d=S[k+1]-b;print(f"{a:.3f}-{b:.3f} {b-a:.2f}s {T[k]}|{T[k+1]} {d:+.3f}");assert abs(d)<.025,"pause not at a word edge";E[k]=min(a,E[k])
fr=lambda t:int(math.floor(t*30+1e-9))+1;key=[re.sub(r"\W","",w).lower() for w in T]
B=[("B01","Splinter snaps off inside the finger","this splinter just"),("B02","Too deep for tweezers","too deep for"),("B03","Body goes to war","so your body"),("B04","White cells rush in, try to eat it","white blood cells"),("B05","Skyscraper scale flip","but to them"),("B06","They make bleach and attack","so they make"),("B07","The wood doesn't care","the wood doesnt"),("B08","Your own flesh melts","but your own"),("B09","Cells die in huge numbers","the cells die"),("B10","Pile of bodies has a name (hold)","that pile of"),("B11","Pus (reveal)","pus it keeps"),("B12","It keeps building, pushing up","it keeps building"),("B13","Skin thins, then opens","the skin gets"),("B14","Splinter rides out on the dead","and the splinter"),("B15","But sometimes it stays","but sometimes it"),("B16","One woman, ten years (loop)","one woman carried")]
idx=[];c=0
for _,_,p in B:
    p=p.split();c=next(i for i in range(c,len(key)) if key[i:i+len(p)]==p);idx.append(c)
beats=[]
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(T);fs=1 if z==0 else fr(S[i]);fe=fr(S[j])-1 if j<len(T) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,speech_end_frame=fr(E[j-1]),text=" ".join(T[i:j])));print(f"{b[0]} f{fs}-{fe} {(fe-fs+1)/30:.2f}s {beats[-1]['text']}")
assert beats[0]["frame_start"]==1 and beats[-1]["frame_end"]==N and all(a["frame_end"]+1==b["frame_start"] for a,b in zip(beats,beats[1:]))
C=[("snapped: vowel",1.13),("snapped: final release",1.335),("deep: vowel",3.125),("tweezers: 'twee' vowel",3.56),("war: vowel",5.84),("rush: vowel",7.38),("eat: vowel",8.395),("skyscraper: 'sky' burst",10.605),("skyscraper: 'scra' burst",10.915),("bleach: vowel",13.00),("attack: 'tack' burst",13.69),("care: burst",15.085),("flesh: vowel",16.41),("melt: vowel",17.275),("die: burst",18.395),("numbers: vowel",19.70),("Pus: burst",22.55),("Pus: vowel",22.66),("pushing: burst",24.795),("up: vowel",25.155),("up: final p",25.35),("thinner 1: vowel",26.54),("thinner 2: vowel",27.425),("opens: 'o' onset",28.44),("opens: 'pens' release",28.625),("rides: vowel",29.98),("out: vowel",30.265),("dead: burst",30.705),("stays: vowel",32.795),("ten: burst",34.80)]
W=[dict(i=k,word=w,start=round(s,3),end=round(t,3),frame_start=fr(s),frame_end=fr(t)) for k,(w,s,t) in enumerate(zip(T,S,E))]
assert all(w["start"]<w["end"]<=v["start"]+1e-6 for w,v in zip(W,W[1:]))
json.dump(dict(audio=r"D:\3d shorts\splinter\splinter_vo_v2_LOCKED.wav",script=r"splinter\vo_clean.txt",fps=30,frame_rule="frame = floor(t*30)+1",N=N,duration_s=round(M["duration_s"],4),speech_end_s=M["speech_end_s"],speech_end_frame=fr(M["speech_end_s"]),loudness=dict(I_LUFS=M["I"],TP_dBTP=M["TP"],LRA_LU=M["LRA"]),tempo=1.0,word_count=len(W),words=W,beats=beats,impact_cues=[dict(name=n,t=t,frame=fr(t)) for n,t in C],silences=[dict(start=round(a,3),end=round(b,3),frame_start=fr(a),frame_end=fr(b)) for a,b in P]),open("stamps.json","w",encoding="utf8"),indent=1,ensure_ascii=False)
d=np.array([w["s"] for w in json.load(open("v2_eleven.json"))])-np.array(S);print("ElevenLabs minus mine: median",np.median(d).round(3),"outliers",[(i,T[i],round(v,2)) for i,v in enumerate(d) if abs(v-np.median(d))>.17])
print(f"{len(T)/M['speech_end_s']:.2f} words/s")
