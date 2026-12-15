"""freefall_timestamps.json from the locked master: wav2vec2 CTC (fa.py) -> onset rules (refine.py) -> hand fixes from spectrograms (spec/p*.png)."""
import json,math,re,sys,hashlib,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
sys.stdout.reconfigure(encoding="utf-8")
LOCK=r"D:\3d shorts\freefall\freefall_vo_LOCKED.wav"
T=open("../../vo_clean.txt",encoding="utf8").read().split()
R=json.load(open("A_refined.json"));assert [r["w"] for r in R]==T
FIX={1:.115,12:3.38,20:5.75,22:6.455,25:7.995,27:9.17,35:11.69,37:12.97,47:16.07,56:18.54,59:19.78,62:20.615,87:29.775,88:30.255}  # read off spectrogram pages spec/p0-p5, 2026-12-14
S=[FIX.get(i,r["s"]) for i,r in enumerate(R)];assert all(a<b for a,b in zip(S,S[1:]))
M=json.load(open(r"D:\3d shorts\freefall\freefall_vo_LOCKED_meta.json"));N=M["N"];x,sr=sf.read(LOCK);assert len(x)==N*1600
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
B=[('B01', 'Hook: the ground, 1:20 clock, glass roof glint', 'the ground hits'),('B02', 'Fell out of the bomber, 22,000 ft', 'you just fell'),('B03', '1:00, 200 mph feet-first dive', 'sixty seconds'),('B04', 'Speed stalls and drops', 'then something'),('B05', 'Thicker air', 'the air is'),('B06', 'Spread: impact halves, clock jumps +20 s', 'so spread'),('B07', 'Aim, not water', 'now aim'),('B08', 'Something that breaks', 'you need'),('B09', '0:10 tension hold', 'ten seconds'),('B10', '1943, through the glass roof', 'in nineteen'),('B11', 'And he lived', 'and he lived'),('B12', 'Unconscious, look up through the hole', 'but he was'),('B13', 'You will: loops to frame 1', 'you will')]
idx=[];c=0
for _,_,p in B:
    p=p.split();c=next(i for i in range(c,len(key)) if key[i:i+len(p)]==p);idx.append(c)
beats=[]
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(T);fs=1 if z==0 else fr(S[i]);fe=fr(S[j])-1 if j<len(T) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,speech_end_frame=fr(E[j-1]),text=" ".join(T[i:j])));print(f"{b[0]} f{fs}-{fe} {(fe-fs+1)/30:.2f}s {beats[-1]['text']}")
assert beats[0]["frame_start"]==1 and beats[-1]["frame_end"]==N and all(a["frame_end"]+1==b["frame_start"] for a,b in zip(beats,beats[1:]))
NM=[(1, 'ground: g burst (threat)'), (5, 'eighty: vowel (1:20 pop)'), (12, 'first: f (riddle, glint)'), (15, 'fell: f'), (19, 'bomber: b burst'), (20, 'four: f (22,000 ft pop)'), (24, 'parachute: p burst (torn pack)'), (25, 'Sixty: s (1:00)'), (29, 'two: t burst (200 mph pop)'), (36, 'strange: s (music hiccup)'), (39, 'slowing: s (speed number drops)'), (45, 'thicker: th (dense layer)'), (47, 'spread: s (arms snap open, clock +20)'), (53, 'cuts: k burst'), (57, 'half: h (impact bar halves)'), (59, 'aim: vowel'), (62, 'water: w (red X)'), (67, 'fast: f'), (73, 'breaks: b burst (branch snap)'), (77, 'Ten: t burst (0:10 red, music out)'), (80, 'nineteen: n (1943 pop)'), (82, 'Alan: vowel (name)'), (87, 'Straight: s'), (90, 'glass: g burst (ROOF SMASH)'), (91, 'roof: r'), (94, 'lived: l'), (98, 'unconscious: vowel'), (103, 'ground: g burst'), (105, 'You: y (rush up)'), (106, 'will: w (loop)')]
C=[(n,round(S[k],3)) for k,n in NM]
W=[dict(i=k,word=w,start=round(s,3),end=round(t,3),frame_start=fr(s),frame_end=fr(t)) for k,(w,s,t) in enumerate(zip(T,S,E))]
assert all(w["start"]<w["end"]<=v["start"]+1e-6 for w,v in zip(W,W[1:]))
out=dict(audio=LOCK,audio_sha256=hashlib.sha256(open(LOCK,"rb").read()).hexdigest(),script=r"freefall\vo_clean.txt (SCRIPT.md v1)",hook=dict(note="hook A spliced from separate energetic take",take="hookA_s11 (stab 0.5)",body="body_s11 (stab 0.75)",splice=r"freefall\vo_takes\natural\spl_A.json"),fps=30,frame_rule="frame = floor(t*30)+1",N=N,duration_s=round(M["duration_s"],4),speech_end_s=M["speech_end_s"],speech_end_frame=fr(M["speech_end_s"]),loudness=dict(I_LUFS=M["I"],TP_dBTP=M["TP"],LRA_LU=M["LRA"]),tempo=1.0,process="finish.py: pauses shortened only, no tempo change",method="wav2vec2 CTC forced alignment, then acoustic onset rules (refine.py), then 14 starts corrected by hand from spectrograms",word_count=len(W),words=W,beats=beats,impact_cues=[dict(name=n,t=t,frame=fr(t)) for n,t in C],silences=[dict(start=round(a,3),end=round(b,3),frame_start=fr(a),frame_end=fr(b)) for a,b in P])
p=r"D:\3d shorts\freefall\freefall_timestamps.json"
import os;assert not os.path.exists(p),"exists"
json.dump(out,open(p,"w",encoding="utf8"),indent=1,ensure_ascii=False)
print(f"{len(T)} words, {len(T)/M['speech_end_s']:.2f} words/s, N={N}, speech end frame {fr(M['speech_end_s'])}")
