"""vest_timestamps.json from the locked master: wav2vec2 CTC (fa.py) -> onset rules (refine.py). Beats S01-S14 (SHOT_TABLE_v1.md) + cue frames."""
import json,math,re,hashlib
LOCK=r"D:\3d shorts\vest\vest_vo_LOCKED.wav"
T=open("../../vo_clean.txt",encoding="utf8").read().split()
R=json.load(open("V_refined.json"));F=json.load(open("V_fa.json"));assert [r["w"] for r in R]==T
M=json.load(open(r"D:\3d shorts\vest\vest_vo_LOCKED_meta.json"));N=M["N"]
S=[r["s"] for r in R];E=[f["e"] for f in F]
fr=lambda t:int(math.floor(t*30+1e-9))+1;key=[re.sub(r"\W","",w).lower() for w in T]
def at(phrase,start=0):
    p=phrase.split();return next(i for i in range(start,len(key)) if key[i:i+len(p)]==p)
B=[("S01","Ride the bullet into the vest, impact on 'stopped'","this vest"),("S02","Macro arc round the stuck bullet","bullet"),
("S03","Section through vest + chest, 4 CM bracket","four centimetres"),("S04","Rewind + side-track, 1,400 KM/H","it hits"),
("S05","Dolly across the Kevlar weave, 5x STEEL","kevlar"),("S06","Weave stretches like a net","catches"),
("S07","Tip mushrooms","the tip"),("S08","Pull back through layers, arrow ring","and the layers"),("S09","Whip to body side","but the push"),
("S10","Back-face bulge, clay block 44 mm","the vest bulges"),("S11","Officer staggers, bruise, rib, walks away","officers"),
("S12","1970s backyard, man in vest, revolver","the man who"),("S13","Richard Davis, pizza, straps vest on","richard"),("S14","Fires into own vest, tally to 192, loop","and shot")]
idx=[];c=0
for b in B:c=at(b[2],c);idx.append(c)
beats=[]
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(T);fs=1 if z==0 else fr(S[i]);fe=fr(S[j])-1 if j<len(T) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,text=" ".join(T[i:j])))
cues={}
for name,ph,use_end in [("stopped","stopped",0),("bullet","bullet",0),("punch","punch",0),("four","four",0),("chest","chest",0),("hits","hits",0),("fourteen","fourteen",0),
("hour_end","hour",1),("kevlar","kevlar",0),("five","five",0),("steel","steel",0),("catches","catches",0),("net","net",0),("tip","tip",0),("squashes","squashes",0),("flat","flat",0),
("through","through",0),("layers","layers",0),("spread","spread",0),("but","but the push",0),("vanish","vanish",0),("bulges","bulges",0),("you_end","into you",1),("officers","officers",0),
("bruised","bruised",0),("broken","broken",0),("but_they","but they",0),("walk_away2","they walk",0),("man","the man who",0),("invented","invented",0),("proved","proved",0),
("richard","richard",0),("pizza","pizza",0),("put_one_on","put one on",0),("shot","shot",0),("hundred","a hundred",0),("ninety","ninety",0),("times","ninety two times",0),("times_end","ninety two times",1)]:
    k=at(ph);k2=k+2 if name=="times" else k;cues[name]=fr(E[k+len(ph.split())-1]) if use_end else fr(S[k2])
words=[dict(i=i,word=w,start=S[i],end=E[i],frame_start=fr(S[i]),frame_end=fr(E[i])) for i,w in enumerate(T)]
out=dict(audio=LOCK,audio_sha256=hashlib.sha256(open(LOCK,"rb").read()).hexdigest(),script="vest\\vo_clean.txt (SCRIPT.md v1)",
 fps=30,frame_rule="frame = floor(t*30)+1",N=N,duration_s=M["duration_s"],speech_end_s=M["speech_end_s"],speech_end_frame=fr(M["speech_end_s"]),
 loudness=dict(I_LUFS=M["I"],TP_dBTP=M["TP"],LRA_LU=M["LRA"]),
 method="wav2vec2 CTC forced alignment, then acoustic onset rules (refine.py). Whisper fast pass kept as vest_timestamps_whisper_fastpass.json",word_count=len(T),words=words,beats=beats,cues=cues)
json.dump(out,open(r"D:\3d shorts\vest\vest_timestamps.json","w"),indent=1)
for b in beats:print(f"{b['id']} f{b['frame_start']}-{b['frame_end']} ({(b['frame_end']-b['frame_start']+1)/30:.2f}s) {b['text']}")
print(cues)
