"""stitches_timestamps.json from the locked master: wav2vec2 CTC (fa.py) -> onset rules (refine.py) -> hand fixes from spectrograms (spec/p*.png)."""
import json,math,re,sys,hashlib,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
sys.stdout.reconfigure(encoding="utf-8")
LOCK=r"D:\3d shorts\stitches\stitches_vo_LOCKED.wav"
T=open("../../vo_clean.txt",encoding="utf8").read().split()
R=json.load(open("D_refined.json"));assert [r["w"] for r in R]==T
FIX={0:.027,2:.195,3:.665,7:1.81,8:2.0,34:10.29,67:20.10}  # When, stitches (s), come (k), can (k), rip (r), rope (r), C (s)
S=[FIX.get(i,r["s"]) for i,r in enumerate(R)];assert all(a<b for a,b in zip(S,S[1:]))
M=json.load(open("D_meta.json"));N=M["N"];x,sr=sf.read(LOCK);assert len(x)==N*1600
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
    k=max(i for i in range(len(S)) if S[i]<a);d=S[k+1]-b;print(f"{a:.3f}-{b:.3f} {b-a:.2f}s {T[k]}|{T[k+1]} {d:+.3f}");E[k]=min(a,E[k])
fr=lambda t:int(math.floor(t*30+1e-9))+1;key=[re.sub(r"\W","",w).lower() for w in T]
B=[("B01","Stitches out, wound rips open (hook)","when your stitches"),("B02","Looks healed","most people think"),("B03","Stitches only hold the edges","but stitches dont"),("B04","Cells weave the rope","underneath your cells"),("B05","Under ten percent (stat pop)","and after two"),("B06","Months to get strong","it takes months"),("B07","Constant repair, vitamin C","and your body"),("B08","Run out: old scar opens","run out and"),("B09","The orange (payoff, loop)","the fix is")]
idx=[];c=0
for _,_,p in B:
    p=p.split();c=next(i for i in range(c,len(key)) if key[i:i+len(p)]==p);idx.append(c)
beats=[]
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(T);fs=1 if z==0 else fr(S[i]);fe=fr(S[j])-1 if j<len(T) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,speech_end_frame=fr(E[j-1]),text=" ".join(T[i:j])));print(f"{b[0]} f{fs}-{fe} {(fe-fs+1)/30:.2f}s {beats[-1]['text']}")
assert beats[0]["frame_start"]==1 and beats[-1]["frame_end"]==N and all(a["frame_end"]+1==b["frame_start"] for a,b in zip(beats,beats[1:]))
NM=[(2,"stitches: s"),(4,"out: vowel"),(8,"rip: onset"),(10,"back: 'b' burst"),(11,"open: vowel"),(16,"healed: h"),(20,"heal: h"),(24,"hold: h"),(27,"shut: sh"),(28,"Underneath: onset"),(32,"weaving: onset"),(34,"rope: onset"),(37,"gap: 'g' burst"),(39,"collagen: 'k' burst"),(42,"two: 't' burst"),(48,"ten: 't' burst"),(49,"percent: 'p' burst"),(50,"strength: s"),(53,"months: onset"),(56,"strong: s"),(63,"repairing: onset"),(66,"vitamin: onset"),(67,"C: s"),(68,"Run: onset"),(73,"fifty: f"),(74,"scar: s"),(76,"open (2): vowel"),(79,"fix: f"),(82,"orange: vowel")]
C=[(n,round(S[k],3)) for k,n in NM]
W=[dict(i=k,word=w,start=round(s,3),end=round(t,3),frame_start=fr(s),frame_end=fr(t)) for k,(w,s,t) in enumerate(zip(T,S,E))]
assert all(w["start"]<w["end"]<=v["start"]+1e-6 for w,v in zip(W,W[1:]))
out=dict(audio=LOCK,audio_sha256=hashlib.sha256(open(LOCK,"rb").read()).hexdigest(),script=r"stitches\vo_clean.txt (SCRIPT.md v3)",fps=30,frame_rule="frame = floor(t*30)+1",N=N,duration_s=round(M["duration_s"],4),speech_end_s=M["speech_end_s"],speech_end_frame=fr(M["speech_end_s"]),loudness=dict(I_LUFS=M["I"],TP_dBTP=M["TP"],LRA_LU=M["LRA"]),tempo=1.0,method="wav2vec2 CTC forced alignment, then acoustic onset rules (refine.py), then 7 hand fixes from spectrograms",word_count=len(W),words=W,beats=beats,impact_cues=[dict(name=n,t=t,frame=fr(t)) for n,t in C],silences=[dict(start=round(a,3),end=round(b,3),frame_start=fr(a),frame_end=fr(b)) for a,b in P])
p=r"D:\3d shorts\stitches\stitches_timestamps.json"
import os;assert not os.path.exists(p),"exists"
json.dump(out,open(p,"w",encoding="utf8"),indent=1,ensure_ascii=False)
print(f"{len(T)} words, {len(T)/M['speech_end_s']:.2f} words/s, N={N}, speech end frame {fr(M['speech_end_s'])}")
