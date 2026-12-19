"""dna_timestamps.json from the locked master: wav2vec2 CTC (fa.py) -> onset rules (refine.py). Shot beats S01-S12 + cue frames."""
import json,math,re,hashlib
LOCK=r"D:\3d shorts\dna\dna_vo_LOCKED.wav"
T=open("../../vo_clean.txt",encoding="utf8").read().split()
R=json.load(open("C_refined.json"));F=json.load(open("C_fa.json"));assert [r["w"] for r in R]==T
M=json.load(open(r"D:\3d shorts\dna\dna_vo_LOCKED_meta.json"));N=M["N"]
S=[r["s"] for r in R];E=[f["e"] for f in F]
fr=lambda t:int(math.floor(t*30+1e-9))+1;key=[re.sub(r"\W","",w).lower() for w in T]
def at(phrase,start=0):
    p=phrase.split();return next(i for i in range(start,len(key)) if key[i:i+len(p)]==p)
B=[("S01","Fingertip, thread whips out","every cell in"),("S02","Chase the tip up past your face","hides a thread"),
("S03","Thread coils taller than you","taller than you"),("S04","Dive into the cell, thread winds into a speck","its your dna"),
("S05","Threads burst from every cell, braid, knot","now pull it"),("S06","STOP: the twist, empty red cells","except nine in"),
("S07","Red cell spits out its nucleus","red blood cells"),("S08","Three trillion, rope launches","that still leaves"),
("S09","Ride the tip: Moon, Sun, Jupiter, Saturn, Neptune","watch it go"),("S10","Slow down, thread runs out by Pluto","six billion kilometres"),
("S11","New Horizons glides past the thread end","nasas new horizons"),("S12","Rope reels back into the fingertip, loop","and all of")]
idx=[];c=0
for b in B:c=at(b[2],c);idx.append(c)
beats=[]
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(T);fs=1 if z==0 else fr(S[i]);fe=fr(S[j])-1 if j<len(T) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,text=" ".join(T[i:j])))
cues={}
for name,ph,use_end in [("thread_whip","cell",0),("look_up","taller",0),("two_metres_pop","two metres",0),("speck","speck",0),("burst_every_cell","of every cell",0),
("tie","tie",0),("knot_end_to_end","end to end",0),("music_cut_except","except",0),("none","have none",0),("nucleus_pop_throw","throw",0),("oxygen","oxygen",0),
("three_trillion_pop","three trillion",0),("launch_after_threads","threads",1),("watch_it_go","watch",0),("moon","moon",0),("sun","sun",0),("jupiter","jupiter",0),
("saturn","saturn",0),("neptune","neptune",0),("six_billion","six billion",0),("runs_out","runs out",0),("pluto","pluto",0),("new_horizons","new horizons",0),
("nine_and_a_half_years","nine and a",0),("get_there","get there",0),("inside_you","inside you",0),("right_now","right now",0)]:
    k=at(ph);cues[name]=fr(E[k+len(ph.split())-1]) if use_end else fr(S[k])
words=[dict(i=i,word=w,start=S[i],end=E[i],frame_start=fr(S[i]),frame_end=fr(E[i])) for i,w in enumerate(T)]
out=dict(audio=LOCK,audio_sha256=hashlib.sha256(open(LOCK,"rb").read()).hexdigest(),script="dna\\vo_clean.txt (SCRIPT.md v1)",
 hook=dict(note="hook spliced from separate energetic take",take="hook_s37 (stab 0.5)",body="body_s37 (stab 0.75)",splice="dna\\vo_takes\\natural\\spl_C.json",
 why_C="chosen by Claude (user delegated all decisions 2026-12-16): hook +3.6 st over calm read, best splice tone match (max 1.6 dB/oct), tightest pace"),
 fps=30,frame_rule="frame = floor(t*30)+1",N=N,duration_s=M["duration_s"],speech_end_s=M["speech_end_s"],speech_end_frame=fr(M["speech_end_s"]),
 loudness=dict(I_LUFS=M["I"],TP_dBTP=M["TP"],LRA_LU=M["LRA"]),tempo=1.0,process="finish.py: pauses shortened only, no tempo change",
 method="wav2vec2 CTC forced alignment, then acoustic onset rules (refine.py); no hand spectrogram pass yet",word_count=len(T),words=words,beats=beats,cues=cues)
json.dump(out,open(r"D:\3d shorts\dna\dna_timestamps.json","w"),indent=1)
for b in beats:print(f"{b['id']} f{b['frame_start']}-{b['frame_end']} ({(b['frame_end']-b['frame_start']+1)/30:.2f}s) {b['text']}")
print(cues)
