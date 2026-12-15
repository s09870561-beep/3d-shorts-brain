"""meteor_timestamps.json from the locked master: wav2vec2 CTC (fa.py) -> onset rules (refine.py) -> hand fixes from spectrograms (spec/p*.png)."""
import json,math,re,sys,hashlib,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
sys.stdout.reconfigure(encoding="utf-8")
LOCK=r"D:\3d shorts\meteor\meteor_vo_v2_LOCKED.wav"
T=open("../../vo_clean.txt",encoding="utf8").read().split()
R=json.load(open("A_refined.json"));assert [r["w"] for r in R]==T
FIX={}  # spectrogram pages spec/p0-p5 + zoom_explode checked 2026-12-13: no fixes needed
S=[FIX.get(i,r["s"]) for i,r in enumerate(R)];assert all(a<b for a,b in zip(S,S[1:]))
M=json.load(open(r"D:\3d shorts\meteor\meteor_vo_v2_LOCKED_meta.json"));N=M["N"];x,sr=sf.read(LOCK);assert len(x)==N*1600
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
B=[("B01","Hook: the window is the danger, 3:00 clock","that meteor"),("B02","Building-sized rock, 20x a sniper bullet","a buildingsized"),("B03","Airburst whiteout","it explodes"),("B04","Silence beat","and then"),("B05","Light vs shock front map","because light"),("B06","2:00, 44 kids to the window","two minutes"),("B07","1:00, teacher's order, under desks","one minute"),("B08","0:10 tension hold","ten seconds"),("B09","Blast, glass bursts","the blast hits"),("B10","Big numbers: 1,491 hurt / 258 children","nearly fifteen"),("B11","Payoff: not a scratch","the teacher was"),("B12","Reveal: Chelyabinsk 2013","that was chelyabinsk"),("B13","Lesson line, loops to frame 1","if the sky")]
idx=[];c=0
for _,_,p in B:
    p=p.split();c=next(i for i in range(c,len(key)) if key[i:i+len(p)]==p);idx.append(c)
beats=[]
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(T);fs=1 if z==0 else fr(S[i]);fe=fr(S[j])-1 if j<len(T) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,speech_end_frame=fr(E[j-1]),text=" ".join(T[i:j])));print(f"{b[0]} f{fs}-{fe} {(fe-fs+1)/30:.2f}s {beats[-1]['text']}")
assert beats[0]["frame_start"]==1 and beats[-1]["frame_end"]==N and all(a["frame_end"]+1==b["frame_start"] for a,b in zip(beats,beats[1:]))
NM=[(3,"hurt: h (hook threat)"),(6,"window: w (hook noun)"),(9,"three: th (3:00 clock slam)"),(13,"rock: r"),(14,"twenty: t burst (20x pop)"),(19,"sniper: s (bullet callback)"),(22,"explodes: vowel (airburst whiteout)"),(26,"sun: s"),(29,"nothing: n (music out)"),(32,"sound: s"),(34,"light: l"),(42,"coming: k burst"),(43,"Two: t burst (2:00)"),(45,"Forty-four: f (44 pop)"),(50,"window: w (kids reach glass)"),(53,"One: vowel (1:00)"),(60,"Get: g burst (kids drop)"),(63,"desks: d burst"),(64,"Ten: t burst (0:10 red)"),(67,"blast: b burst"),(68,"hits: h (0:00, glass bursts)"),(70,"explode: vowel"),(75,"fifteen: f (1,491 pop)"),(80,"two: t burst (258 children pop)"),(86,"glass: g burst"),(91,"cut: k burst"),(94,"kids?: k burst"),(97,"scratch: s (0 pop)"),(100,"Chelyabinsk: ch (title)"),(106,"flashes: f (flash)"),(110,"down: d burst (loop)")]
C=[(n,round(S[k],3)) for k,n in NM]
W=[dict(i=k,word=w,start=round(s,3),end=round(t,3),frame_start=fr(s),frame_end=fr(t)) for k,(w,s,t) in enumerate(zip(T,S,E))]
assert all(w["start"]<w["end"]<=v["start"]+1e-6 for w,v in zip(W,W[1:]))
out=dict(audio=LOCK,audio_sha256=hashlib.sha256(open(LOCK,"rb").read()).hexdigest(),script=r"meteor\vo_clean.txt (SCRIPT_v1.md)",hook=dict(note="hook spliced from separate energetic take",take="hE_s05_11 (stab 0.5, [energetic, punchy, gripping storyteller])",body="meteor_v1_s37",splice=r"meteor\vo_takes\natural\sp_hE_s05_11_b37.json"),fps=30,frame_rule="frame = floor(t*30)+1",N=N,duration_s=round(M["duration_s"],4),speech_end_s=M["speech_end_s"],speech_end_frame=fr(M["speech_end_s"]),loudness=dict(I_LUFS=M["I"],TP_dBTP=M["TP"],LRA_LU=M["LRA"]),tempo=1.15,v1_lock="meteor_vo_LOCKED.wav",process=M["process"],method="wav2vec2 CTC forced alignment, then acoustic onset rules (refine.py), re-run on v2 lock (master_C3)",word_count=len(W),words=W,beats=beats,impact_cues=[dict(name=n,t=t,frame=fr(t)) for n,t in C],silences=[dict(start=round(a,3),end=round(b,3),frame_start=fr(a),frame_end=fr(b)) for a,b in P])
p=r"D:\3d shorts\meteor\meteor_v2_timestamps.json"
import os;assert not os.path.exists(p),"exists"
json.dump(out,open(p,"w",encoding="utf8"),indent=1,ensure_ascii=False)
print(f"{len(T)} words, {len(T)/M['speech_end_s']:.2f} words/s, N={N}, speech end frame {fr(M['speech_end_s'])}")
