"""Writes D:/3d shorts/veins/veins_timestamps.json from C_refined.json (CTC alignment + acoustic rules, refine.py) plus hand fixes
read off zoomed spectrograms (spec/z*.png, spec/r*.png) on 2026-12-09."""
import json,math,re,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
R=json.load(open("C_refined.json"));FA=json.load(open("C_fa.json"));M=json.load(open("C_meta.json"));N=M["N"]
FIX={0:0.0,3:0.885,22:6.89,30:9.50,47:14.76,100:33.165}
S=[FIX.get(i,r["s"]) for i,r in enumerate(R)];T=[r["w"] for r in R]
assert all(a<b for a,b in zip(S,S[1:]))
x,sr=sf.read("../../veins_vo_LOCKED.wav");assert len(x)==N*sr//30
H=.005;e=10*np.log10(np.maximum(uniform_filter1d(x*x,480),1e-12))[::240];q=e<np.percentile(e,99.5)-45;P=[];i=0
while i<len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]:j+=1
        if (j-i)*H>=.12 and i:P.append((round(i*H,3),round(j*H,3)))
        i=j
    else:i+=1
E=[min(FA[i]["e"]+.04,S[i+1]) for i in range(len(S)-1)]+[M["speech_end_s"]]
for a,b in P:  # word ends snap to the start of a following silence
    k=[i for i in range(len(S)) if S[i]<a]
    if k and k[-1]+1<len(S):E[k[-1]]=min(max(a,S[k[-1]]+.05),S[k[-1]+1])
fr=lambda t:int(math.floor(t*30+1e-9))+1;key=[re.sub(r"[^\w']","",w).lower() for w in T]
B=[("B01","Needle goes through the back wall","this needle just"),("B02","Open question: two minutes decide the bruise","the next two"),
("B03","Tourniquet on, blood forced out the back","the tourniquet's still"),("B04","Needle out, front hole leaks","needle out and"),
("B05","Spreads between muscles; the race","it spreads between"),("B06","Platelets + fibrin net seal it (false win)","platelets pile on"),
("B07","The classic move: bend over the cotton","then you do"),("B08","Straighten later, seal tears, bleeds again","straighten it later"),
("B09","The fix: keep it straight, and press","that's why the"),("B10","Body eats the trapped blood","your body eats"),
("B11","Red, purple, green, yellow","red purple green"),("B12","Robin's egg reveal + loop","and that green")]
idx=[];c=0
for _,_,p in B:
    p=p.split();c=next(i for i in range(c,len(key)) if key[i:i+len(p)]==p);idx.append(c)
beats=[]
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(T);fs=1 if z==0 else fr(S[i]);fe=fr(S[j])-1 if j<len(T) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,speech_end_frame=fr(E[j-1]),text=" ".join(T[i:j])))
assert beats[0]["frame_start"]==1 and beats[-1]["frame_end"]==N and all(a["frame_end"]+1==b["frame_start"] for a,b in zip(beats,beats[1:]))
W=[dict(i=k,word=w,start=round(s,3),end=round(t,3),frame_start=fr(s),frame_end=fr(t)) for k,(w,s,t) in enumerate(zip(T,S,E))]
assert all(w["start"]<w["end"]<=v["start"]+1e-6 for w,v in zip(W,W[1:])),[(w,v) for w,v in zip(W,W[1:]) if not w["start"]<w["end"]<=v["start"]+1e-6]
cue=lambda n,i:dict(name=n,word=T[i],t=round(S[i],3),frame=fr(S[i]))
C=[cue("needle pop: through",5),cue("bruise flash-forward",16),cue("rewind snap",17),cue("tourniquet",19),cue("back-hole pulse",27),cue("needle out",29),cue("front hole leaks",34),
cue("spreads",37),cue("race",44),cue("platelets",45),cue("pile",46),cue("fibre net",50),cue("weaves",51),cue("shut (false win)",53),cue("classic move",58),cue("bend",61),cue("cotton",66),
cue("straighten",67),cue("seal",72),cue("tears",73),cue("bleeds",75),cue("keep",82),cue("straight",84),cue("press",86),cue("eats",89),cue("red",93),cue("purple",94),cue("green",95),cue("yellow",96),
cue("green (2)",99),cue("pigment",103),cue("robin's",106),cue("eggs",107),cue("blue",108)]
out=dict(audio=r"D:\3d shorts\veins\veins_vo_LOCKED.wav",audio_sha256="485ef98aed3e9789e9b70f99a140e36bccf37054940d822fcf5796250ca59a4c",script=r"veins\vo_clean.txt",fps=30,frame_rule="frame = floor(t*30)+1",N=N,
duration_s=round(M["duration_s"],4),speech_end_s=M["speech_end_s"],speech_end_frame=fr(M["speech_end_s"]),loudness=dict(I_LUFS=M["I"],TP_dBTP=M["TP"],LRA_LU=M["LRA"]),tempo=1.0,
method="wav2vec2 CTC forced alignment, then acoustic onset rules (refine.py), then 6 hand fixes from spectrograms",word_count=len(W),words=W,beats=beats,impact_cues=C,
silences=[dict(start=a,end=b,frame_start=fr(a),frame_end=fr(b)) for a,b in P])
json.dump(out,open("../../veins_timestamps.json","w",encoding="utf8"),indent=1,ensure_ascii=False)
for b in beats:print(f"{b['id']} f{b['frame_start']}-{b['frame_end']} ({(b['frame_end']-b['frame_start']+1)/30:.2f}s) speech end f{b['speech_end_frame']}: {b['text']}")
print(" ".join(f"{w['word']}{w['frame_start']}" for w in W))
print(len(W),"words",f"{len(W)/M['speech_end_s']:.2f} w/s; silences",len(P))
