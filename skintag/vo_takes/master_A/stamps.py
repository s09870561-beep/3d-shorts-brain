"""skintag_timestamps.json from the locked master: wav2vec2 CTC (fa.py) -> onset rules (refine.py) -> hand fixes from spectrograms (spec/p*.png)."""
import json,math,re,sys,hashlib,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
sys.stdout.reconfigure(encoding="utf-8")
LOCK=r"D:\3d shorts\skintag\skintag_vo_LOCKED.wav"
T=open("../../vo_clean.txt",encoding="utf8").read().split()
R=json.load(open("A_refined.json"));assert [r["w"] for r in R]==T
FIX={1:.17,4:.69,7:1.71,12:3.18,18:4.995,20:5.15,21:5.935,24:6.42,26:6.825,27:7.175,30:7.695,34:9.66,36:10.175,40:11.49,41:11.91,46:13.53,50:14.69,56:16.86,61:17.93,66:19.77,67:20.41,68:20.535,69:21.115,70:21.275,75:23.58,76:23.92,77:24.03,82:25.96,85:26.60,88:27.635,89:27.92,95:29.99}  # read off spectrogram pages spec/p0-p5, 2026-12-16
S=[FIX.get(i,r["s"]) for i,r in enumerate(R)];assert all(a<b for a,b in zip(S,S[1:]))
M=json.load(open(r"D:\3d shorts\skintag\skintag_vo_LOCKED_meta.json"));N=M["N"];x,sr=sf.read(LOCK);assert len(x)==N*1600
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
B=[('B01', 'Hook: tweezers, rip 1 on "tag"', 'if you rip'), ('B02', 'Open question, dive at the hole', 'this is what'), ('B03', 'Looks like loose skin, giant world', 'it looks like'), ('B04', 'Under the tag: thin stalk', 'but it hangs'), ('B05', 'Inside: living vessel, then nerves', 'and inside runs'), ('B06', 'Pull, stretch, rip 2 on "snaps"', 'so when you'), ('B07', 'Bleeding', 'and it can'), ('B08', 'Open hole, bacteria climb in', 'that leaves an'), ('B09', 'Doctor freezes it', 'instead a doctor'), ('B10', 'Blood supply shuts down, tag turns dark', 'the blood supply'), ('B11', 'Tag falls off, loops to frame 1', 'and within weeks')]
idx=[];c=0
for _,_,p in B:
    p=p.split();c=next(i for i in range(c,len(key)) if key[i:i+len(p)]==p);idx.append(c)
beats=[]
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(T);fs=1 if z==0 else fr(S[i]);fe=fr(S[j])-1 if j<len(T) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,speech_end_frame=fr(E[j-1]),text=" ".join(T[i:j])));print(f"{b[0]} f{fs}-{fe} {(fe-fs+1)/30:.2f}s {beats[-1]['text']}")
assert beats[0]["frame_start"]==1 and beats[-1]["frame_end"]==N and all(a["frame_end"]+1==b["frame_start"] for a,b in zip(beats,beats[1:]))
NM=[(0, 'If: vowel (tweezers already closing)'), (2, 'rip: r (skin tents)'), (5, 'skin: s'), (6, 'tag: t burst (RIP 1)'), (7, 'this: th (torn stalk to lens)'), (12, 'tearing: t burst (dive at hole)'), (14, 'looks: l (tag whole again, giant world)'), (17, 'loose: l'), (20, 'skin: s'), (23, 'hangs: h (camera ducks under)'), (29, 'thin: th'), (30, 'stalk: s (stalk centred)'), (32, 'inside: vowel (stalk opens)'), (35, 'living: l (vessel pulses)'), (36, 'blood: b burst'), (38, 'rooted: r (roots into skin)'), (43, 'nerves: n (nerves light up)'), (47, 'pull: p burst (giant tweezers pull)'), (50, 'stretches: s (skin tents, vessel thins)'), (52, 'vessel: v'), (53, 'snaps: s (last strain)'), (57, 'bleed: b burst (blood wells up)'), (58, 'more: m'), (61, 'expect: vowel'), (65, 'open: vowel (hole centred)'), (66, 'hole: h'), (68, 'bacteria: b burst (over the rim)'), (70, 'climb: k burst'), (72, 'in: vowel'), (73, 'Instead: vowel (spin back out to the arm)'), (75, 'doctor: d burst (gloved hand)'), (77, 'freeze: f (spray starts)'), (80, 'liquid: l'), (81, 'nitrogen: n'), (83, 'blood: b burst (back inside)'), (85, 'shuts: sh (pulse stops)'), (86, 'down: d burst'), (88, 'tag: t burst'), (90, 'dark: d burst (tag dark)'), (93, 'weeks: w (time passes)'), (95, 'just: j burst'), (96, 'falls: f (TAG DROPS)'), (97, 'off: vowel (clean skin, second tag, loop)')]
C=[(n,round(S[k],3)) for k,n in NM]
C+=[('tag: loud vowel',1.17),('snaps: loud vowel (RIP 2 lands here)',16.04),('snaps: p release (tag gone)',16.265),('falls: loud vowel',30.23)];C.sort(key=lambda c:c[1])
W=[dict(i=k,word=w,start=round(s,3),end=round(t,3),frame_start=fr(s),frame_end=fr(t)) for k,(w,s,t) in enumerate(zip(T,S,E))]
assert all(w["start"]<w["end"]<=v["start"]+1e-6 for w,v in zip(W,W[1:]))
out=dict(audio=LOCK,audio_sha256=hashlib.sha256(open(LOCK,"rb").read()).hexdigest(),script=r"skintag\vo_clean.txt (SCRIPT.md v1)",hook=dict(note="hook line spliced from separate energetic take",take="hook_s11 (stab 0.5)",body="body_s11 (stab 0.75)",splice=r"skintag\vo_takes\natural\spl_11.json"),fps=30,frame_rule="frame = floor(t*30)+1",N=N,duration_s=round(M["duration_s"],4),speech_end_s=M["speech_end_s"],speech_end_frame=fr(M["speech_end_s"]),loudness=dict(I_LUFS=M["I"],TP_dBTP=M["TP"],LRA_LU=M["LRA"]),tempo=1.0,process="finish.py: pauses as performed, no tempo change",method="wav2vec2 CTC forced alignment, then acoustic onset rules (refine.py), then 32 starts corrected by hand from spectrograms",word_count=len(W),words=W,beats=beats,impact_cues=[dict(name=n,t=t,frame=fr(t)) for n,t in C],silences=[dict(start=round(a,3),end=round(b,3),frame_start=fr(a),frame_end=fr(b)) for a,b in P])
p=r"D:\3d shorts\skintag\skintag_timestamps.json"
import os;assert not os.path.exists(p),"exists"
json.dump(out,open(p,"w",encoding="utf8"),indent=1,ensure_ascii=False)
print(f"{len(T)} words, {len(T)/M['speech_end_s']:.2f} words/s, N={N}, speech end frame {fr(M['speech_end_s'])}")
