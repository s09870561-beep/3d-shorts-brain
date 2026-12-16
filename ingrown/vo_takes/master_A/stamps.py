"""ingrown_timestamps.json from the locked master: wav2vec2 CTC (fa.py) -> onset rules (refine.py) -> hand fixes from spectrograms (spec/p*.png)."""
import json,math,re,sys,hashlib,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
sys.stdout.reconfigure(encoding="utf-8")
LOCK=r"D:\3d shorts\ingrown\ingrown_vo_LOCKED.wav"
T=open("../../vo_clean.txt",encoding="utf8").read().split()
R=json.load(open("A_refined.json"));assert [r["w"] for r in R]==T
FIX={0: 0.045, 4: 1.295, 9: 2.165, 13: 4.275, 15: 4.565, 17: 5.44, 26: 7.7, 29: 8.455, 30: 8.59, 33: 9.795, 34: 10.205, 37: 10.465, 40: 11.6, 42: 12.68, 44: 13.34, 45: 13.755, 52: 16.545, 57: 17.205, 67: 20.85, 70: 21.525, 71: 22.01, 78: 24.64, 85: 26.84, 92: 28.505}  # read off spectrogram pages spec/p0-p5, 2026-12-16
S=[FIX.get(i,r["s"]) for i,r in enumerate(R)];assert all(a<b for a,b in zip(S,S[1:]))
M=json.load(open(r"D:\3d shorts\ingrown\ingrown_vo_LOCKED_meta.json"));N=M["N"];x,sr=sf.read(LOCK);assert len(x)==N*1600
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
B=[('B01', 'Hook: razor slices one hair', 'shave a hair'), ('B02', 'The cut end is a spear point', 'and you can'), ('B03', 'Stubble grows straight out', 'normally it grows'), ('B04', 'Curly hair bends over', 'but a curly'), ('B05', 'STAB back into the skin, world splits open', 'and stab right'), ('B06', 'Inside: defence cells rush the tip', 'your body attacks'), ('B07', 'Swells, turns red, traps it', 'the skin swells'), ('B08', 'Full cutaway, name it', 'thats an ingrown'), ('B09', 'Rip it out, half a second of calm', 'so you rip'), ('B10', 'It snapped: piece still buried, red returns', 'but if it'), ('B11', 'Needle lifts the tip free', 'instead a sterile'), ('B12', 'Red drains, hair stands up', 'then leave the'), ('B13', 'Razor comes back, loops to frame 1', 'until you shave')]
idx=[];c=0
for _,_,p in B:
    p=p.split();c=next(i for i in range(c,len(key)) if key[i:i+len(p)]==p);idx.append(c)
beats=[]
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(T);fs=1 if z==0 else fr(S[i]);fe=fr(S[j])-1 if j<len(T) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,speech_end_frame=fr(E[j-1]),text=" ".join(T[i:j])));print(f"{b[0]} f{fs}-{fe} {(fe-fs+1)/30:.2f}s {beats[-1]['text']}")
assert beats[0]["frame_start"]==1 and beats[-1]["frame_end"]==N and all(a["frame_end"]+1==b["frame_start"] for a,b in zip(beats,beats[1:]))
NM=[(0, 'Shave: sh (razor already moving)'), (2, 'hair: h (blade cuts the hero hair)'), (6, 'turn: t burst'), (10, 'tiny: t burst (move in on the cut end)'), (11, 'spear: s (point gleams)'), (12, 'Normally: n (razor gone)'), (14, 'grows: g burst (stubble pops up)'), (16, 'out: vowel'), (17, 'But: b burst (attention to hero hair)'), (19, 'curly: k burst'), (22, 'bend: b burst (hair arcs over)'), (25, 'stab: s (point drops)'), (27, 'back: b burst'), (30, 'skin: s (world splits open)'), (32, 'body: b burst'), (33, 'attacks: vowel (cells rush in)'), (37, 'splinter: s'), (40, 'swells: s (skin bulges)'), (41, 'turns: t burst'), (42, 'red: r (red spreads)'), (44, 'traps: t burst (skin closes over)'), (46, 'inside: vowel'), (49, 'ingrown: vowel (full cutaway)'), (53, 'rip: r (grip and tent)'), (55, 'out: vowel (hair leaves)'), (57, 'tweezers: t burst'), (58, 'Feels: f (calm)'), (59, 'good: g burst'), (60, 'But: b burst (dive back inside)'), (63, 'snaps: s (break shown)'), (65, 'piece: p burst (broken end centred)'), (67, 'buried: b burst'), (70, 'swelling: s (red returns)'), (72, 'back: b burst'), (73, 'Instead: vowel (move to the right way)'), (75, 'sterile: s'), (76, 'needle: n (needle enters)'), (78, 'lift: l (needle under the loop)'), (81, 'tip: t burst'), (82, 'free: f (TIP SPRINGS OUT)'), (84, 'leave: l'), (86, 'razor: r'), (87, 'alone: vowel'), (91, 'grows: g burst (hair rises)'), (92, 'out: vowel'), (95, 'own: vowel (stands among the others)'), (96, 'Until: vowel (razor edge enters)'), (98, 'shave: sh (razor sweeps in, loop)')]
C=[(n,round(S[k],3)) for k,n in NM]
C+=[('spear: p release', 3.005), ('stab: loud vowel (STAB LANDS HERE)', 7.48), ('swells: loud vowel', 11.8), ('rip: loud vowel (RIP LANDS HERE)', 16.73), ('snaps: loud vowel (SNAP LANDS HERE)', 19.38), ('snaps: p release', 19.685), ('free: loud vowel', 25.73)];C.sort(key=lambda c:c[1])
W=[dict(i=k,word=w,start=round(s,3),end=round(t,3),frame_start=fr(s),frame_end=fr(t)) for k,(w,s,t) in enumerate(zip(T,S,E))]
assert all(w["start"]<w["end"]<=v["start"]+1e-6 for w,v in zip(W,W[1:]))
out=dict(audio=LOCK,audio_sha256=hashlib.sha256(open(LOCK,"rb").read()).hexdigest(),script=r"ingrown\vo_clean.txt (SCRIPT.md v1)",hook=dict(note="hook line spliced from separate energetic take",take="hook_s37 (stab 0.5)",body="body_s23 (stab 0.75)",splice=r"ingrown\vo_takes\natural\spl_A.json"),fps=30,frame_rule="frame = floor(t*30)+1",N=N,duration_s=round(M["duration_s"],4),speech_end_s=M["speech_end_s"],speech_end_frame=fr(M["speech_end_s"]),loudness=dict(I_LUFS=M["I"],TP_dBTP=M["TP"],LRA_LU=M["LRA"]),tempo=1.0,process="finish.py: pauses shortened only, no tempo change",method="wav2vec2 CTC forced alignment, then acoustic onset rules (refine.py), then 24 starts corrected by hand from spectrograms",word_count=len(W),words=W,beats=beats,impact_cues=[dict(name=n,t=t,frame=fr(t)) for n,t in C],silences=[dict(start=round(a,3),end=round(b,3),frame_start=fr(a),frame_end=fr(b)) for a,b in P])
p=r"D:\3d shorts\ingrown\ingrown_timestamps.json"
import os;assert not os.path.exists(p),"exists"
json.dump(out,open(p,"w",encoding="utf8"),indent=1,ensure_ascii=False)
print(f"{len(T)} words, {len(T)/M['speech_end_s']:.2f} words/s, N={N}, speech end frame {fr(M['speech_end_s'])}")
