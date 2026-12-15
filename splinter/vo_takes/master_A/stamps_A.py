"""Word starts placed by hand on the spectrogram of m1.wav (the locked master). Writes stamps.json."""
import json,math,re,sys,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
sys.stdout.reconfigure(encoding="utf-8")
T=open("../../vo_clean.txt",encoding="utf8").read().split()
S=[float(v) for v in """.02 .23 .76 .97 1.345 1.555 1.87 1.965 2.88 3.09 3.25 3.42 4.295 4.43 4.65 5.03 5.305 5.44
6.26 6.50 6.71 7.05 7.42 7.66 7.755 8.00 8.165 8.31 8.775 8.875 8.98 9.61 9.77 9.82 10.175 10.23 10.285
11.485 11.635 11.72 11.955 12.165 12.425 13.015 13.09 13.95 14.035 14.24 14.52
15.07 15.165 15.335 15.535 16.03 16.38 16.46 17.195 17.295 17.355 17.83 18.44 18.56 19.08
19.89 20.095 20.335 20.475 20.89 21.08 21.14 21.975 22.755 22.885 23.23
23.905 23.955 24.225 24.635 24.875 25.465 25.59 26.34 26.585 26.725
27.45 27.55 27.605 28.20 28.585 28.75 28.89 29.015 29.79 29.855 30.72 30.815
31.605 31.84 32.15 32.445 32.505 33.005 33.285 33.68""".split()]
print(len(T),len(S));assert len(T)==len(S) and all(a<b for a,b in zip(S,S[1:]))
M=json.load(open("m1_meta.json"));N=M["N"];x,sr=sf.read("m1.wav");assert len(x)==N*1600
e=10*np.log10(np.maximum(uniform_filter1d(x*x,480),1e-12))[::240];q=e<-42;P=[];i=0
while i<len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]:j+=1
        if (j-i)*.005>=.10 and i:P.append((i*.005,j*.005))
        i=j
    else:i+=1
E=S[1:]+[M["speech_end_s"]]
for a,b in P[:-1]:
    k=max(i for i in range(len(S)) if S[i]<a);d=S[k+1]-b;print(f"{a:.3f}-{b:.3f} {b-a:.2f}s {T[k]}|{T[k+1]} {d:+.3f}");assert abs(d)<.025,"pause not at a word edge";E[k]=min(a,E[k])
for k,w,t in ((30,"them,",9.335),(78,"thinner,",25.385)):assert T[k]==w;E[k]=t  # voice ends here, soft breath after
fr=lambda t:int(math.floor(t*30+1e-9))+1;key=[re.sub(r"\W","",w).lower() for w in T]
B=[("B01","Splinter snaps off inside the finger","this splinter just"),("B02","Too deep for tweezers","too deep for"),("B03","Body goes to war","so your body"),("B04","White cells rush in, try to eat it","white blood cells"),("B05","Skyscraper scale flip","but to them"),("B06","They make bleach and attack","so they make"),("B07","The wood doesn't care","the wood doesnt"),("B08","Your own flesh melts","but your own"),("B09","Cells die in huge numbers","and the cells"),("B10","Pile of bodies has a name (hold)","that pile of"),("B11","Pus (reveal)","pus it keeps"),("B12","It keeps building","it keeps building"),("B13","Skin thins, then opens","the skin above"),("B14","Splinter rides out on the dead","and the splinter"),("B15","But sometimes it stays","but sometimes it"),("B16","One woman, ten years (loop)","one woman carried")]
idx=[];c=0
for _,_,p in B:
    p=p.split();c=next(i for i in range(c,len(key)) if key[i:i+len(p)]==p);idx.append(c)
beats=[]
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(T);fs=1 if z==0 else fr(S[i]);fe=fr(S[j])-1 if j<len(T) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,speech_end_frame=fr(E[j-1]),text=" ".join(T[i:j])));print(f"{b[0]} f{fs}-{fe} {(fe-fs+1)/30:.2f}s {beats[-1]['text']}")
assert beats[0]["frame_start"]==1 and beats[-1]["frame_end"]==N and all(a["frame_end"]+1==b["frame_start"] for a,b in zip(beats,beats[1:]))
C=[("snapped: vowel",1.13),("snapped: final release",1.335),("deep: vowel",3.12),("tweezers: 'twee' vowel",3.55),("war: vowel",5.57),("rush: vowel",7.17),("eat: vowel",8.17),("skyscraper: 'sky' burst",10.495),("skyscraper: 'scra' burst",10.81),("bleach: vowel",12.52),("attack: 'tack' burst",13.21),("care: burst",14.52),("flesh: vowel",15.74),("melt: vowel",16.62),("die: burst",17.83),("numbers: vowel",19.13),("Pus: burst",21.975),("Pus: vowel",22.055),("thinner 1: vowel",24.97),("thinner 2: vowel",25.775),("opens: 'o' onset",26.725),("opens: 'pens' release",26.91),("rides: vowel",28.30),("out: vowel",28.585),("dead: burst",29.015),("stays: vowel",30.95),("ten: burst",33.285)]
W=[dict(i=k,word=w,start=round(s,3),end=round(t,3),frame_start=fr(s),frame_end=fr(t)) for k,(w,s,t) in enumerate(zip(T,S,E))]
assert all(w["start"]<w["end"]<=v["start"]+1e-6 for w,v in zip(W,W[1:]))
json.dump(dict(audio=r"D:\3d shorts\splinter\splinter_vo_LOCKED.wav",script=r"splinter\vo_clean.txt",fps=30,frame_rule="frame = floor(t*30)+1",N=N,duration_s=round(M["duration_s"],4),speech_end_s=M["speech_end_s"],speech_end_frame=fr(M["speech_end_s"]),loudness=dict(I_LUFS=M["I"],TP_dBTP=M["TP"],LRA_LU=M["LRA"]),tempo=1.0,word_count=len(W),words=W,beats=beats,impact_cues=[dict(name=n,t=t,frame=fr(t)) for n,t in C],silences=[dict(start=round(a,3),end=round(b,3),frame_start=fr(a),frame_end=fr(b)) for a,b in P]),open("stamps.json","w",encoding="utf8"),indent=1,ensure_ascii=False)
d=np.array([w["s"] for w in json.load(open("m1_eleven.json"))])-np.array(S);print("ElevenLabs minus mine: median",np.median(d).round(3),"outliers",[(i,T[i],round(v,2)) for i,v in enumerate(d) if abs(v-np.median(d))>.17])
print(f"{len(T)/M['speech_end_s']:.2f} words/s")
