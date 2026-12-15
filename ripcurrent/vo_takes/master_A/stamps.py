"""ripcurrent_timestamps.json from the locked master: wav2vec2 CTC (fa.py) -> onset rules (refine.py) -> hand fixes from spectrograms (spec/p*.png)."""
import json,math,re,sys,hashlib,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
sys.stdout.reconfigure(encoding="utf-8")
LOCK=r"D:\3d shorts\ripcurrent\ripcurrent_vo_LOCKED.wav"
T=open("../../vo_clean.txt",encoding="utf8").read().split()
R=json.load(open("A_refined.json"));assert [r["w"] for r in R]==T
FIX={1: 0.22, 3: 0.59, 7: 1.85, 8: 2.06, 9: 2.43, 10: 2.54, 11: 2.65, 12: 2.73, 13: 3.06, 14: 3.17, 19: 5.005, 23: 6.135, 24: 6.9, 27: 7.37, 30: 8.34, 34: 9.84, 44: 12.345, 67: 20.135, 69: 21.06, 70: 21.365, 73: 22.7, 81: 25.515, 82: 25.715, 83: 26.215, 87: 27.515, 90: 28.33, 93: 29.205, 97: 31.12, 98: 31.41, 101: 32.31, 102: 32.55, 103: 32.62, 108: 35.34, 109: 35.56, 110: 35.85}  # read off spectrogram pages spec/p0-p5, 2026-12-14
S=[FIX.get(i,r["s"]) for i,r in enumerate(R)];assert all(a<b for a,b in zip(S,S[1:]))
M=json.load(open(r"D:\3d shorts\ripcurrent\ripcurrent_vo_LOCKED_meta.json"));N=M["N"];x,sr=sf.read(LOCK);assert len(x)==N*1600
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
B=[('B01', 'Hook: pick a spot, dragged out, 0:60 clock', 'pick a spot'), ('B02', 'You picked the calm one, trap', 'you picked the'), ('B03', 'Four in five miss it', 'four out of'), ('B04', 'Hero cutaway: waves in, channel out, you in the exit', 'every wave'), ('B05', '0:30, swim for shore, go backwards', 'thirty seconds'), ('B06', 'Stop, float, swim sideways', 'so stop'), ('B07', 'One pool length wide', 'its only one'), ('B08', 'Florida: two, seven, nine trapped', 'in florida'), ('B09', 'Eighty strangers link arms', 'then eighty'), ('B10', 'Everyone lived', 'everyone lived'), ('B11', 'Tomorrow calm again, So: loops to frame 1', 'tomorrow the water')]
idx=[];c=0
for _,_,p in B:
    p=p.split();c=next(i for i in range(c,len(key)) if key[i:i+len(p)]==p);idx.append(c)
beats=[]
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(T);fs=1 if z==0 else fr(S[i]);fe=fr(S[j])-1 if j<len(T) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,speech_end_frame=fr(E[j-1]),text=" ".join(T[i:j])));print(f"{b[0]} f{fs}-{fe} {(fe-fs+1)/30:.2f}s {beats[-1]['text']}")
assert beats[0]["frame_start"]==1 and beats[-1]["frame_end"]==N and all(a["frame_end"]+1==b["frame_start"] for a,b in zip(beats,beats[1:]))
NM=[(0, 'Pick: p burst (rings slam on)'), (2, 'spot: s'), (6, 'wrong: r'), (8, 'drags: d burst (rip yank)'), (12, 'sea: s (shore shrinks)'), (14, 'sixty: s (0:60 clock)'), (17, 'picked: p burst'), (19, 'calm: k burst'), (23, 'trap: t burst (sand gives way)'), (24, 'Four: f (4 in 5 pop)'), (29, 'miss: m'), (32, 'wave: w (wave hits)'), (33, 'pushes: p burst (arrows climb)'), (37, 'beach: b burst'), (43, 'back: b burst (flow turns)'), (44, 'out: vowel (flow pours out)'), (47, 'standing: s'), (50, 'exit: vowel (channel outline)'), (51, 'Thirty: th (0:30)'), (54, 'swim: s'), (58, 'go: g burst'), (59, 'backwards: b burst'), (61, 'stop: s (everything quiet)'), (64, 'pull: p burst'), (67, 'Float: f (roll onto back)'), (70, 'sideways: s (turn along beach)'), (74, 'pool: p burst (80 ft ruler)'), (76, 'wide: w'), (78, 'Florida: f (2017)'), (79, 'two: t burst (2)'), (82, 'caught: k burst'), (83, 'Seven: s (+7)'), (91, 'nine: n (9)'), (93, 'trapped: t burst'), (95, 'eighty: vowel (80 pop)'), (97, 'linked: l (hands lock)'), (100, 'walked: w'), (103, 'sea: s'), (104, 'Everyone: vowel'), (105, 'lived: l (hand grab)'), (106, 'Tomorrow: t burst'), (110, 'calm: k burst'), (112, 'So: s (loop)')]
C=[(n,round(S[k],3)) for k,n in NM]
W=[dict(i=k,word=w,start=round(s,3),end=round(t,3),frame_start=fr(s),frame_end=fr(t)) for k,(w,s,t) in enumerate(zip(T,S,E))]
assert all(w["start"]<w["end"]<=v["start"]+1e-6 for w,v in zip(W,W[1:]))
out=dict(audio=LOCK,audio_sha256=hashlib.sha256(open(LOCK,"rb").read()).hexdigest(),script=r"ripcurrent\vo_clean.txt (SCRIPT.md v1)",hook=dict(note="hook A spliced from separate energetic take",take="hook_s23 (stab 0.5)",body="body_s23 (stab 0.75)",splice=r"ripcurrent\vo_takes\natural\spl_A.json"),fps=30,frame_rule="frame = floor(t*30)+1",N=N,duration_s=round(M["duration_s"],4),speech_end_s=M["speech_end_s"],speech_end_frame=fr(M["speech_end_s"]),loudness=dict(I_LUFS=M["I"],TP_dBTP=M["TP"],LRA_LU=M["LRA"]),tempo=1.0,process="finish.py: pauses shortened only, no tempo change",method="wav2vec2 CTC forced alignment, then acoustic onset rules (refine.py), then 35 starts corrected by hand from spectrograms",word_count=len(W),words=W,beats=beats,impact_cues=[dict(name=n,t=t,frame=fr(t)) for n,t in C],silences=[dict(start=round(a,3),end=round(b,3),frame_start=fr(a),frame_end=fr(b)) for a,b in P])
p=r"D:\3d shorts\ripcurrent\ripcurrent_timestamps.json"
import os;assert not os.path.exists(p),"exists"
json.dump(out,open(p,"w",encoding="utf8"),indent=1,ensure_ascii=False)
print(f"{len(T)} words, {len(T)/M['speech_end_s']:.2f} words/s, N={N}, speech end frame {fr(M['speech_end_s'])}")
