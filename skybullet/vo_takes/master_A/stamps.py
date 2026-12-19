"""skybullet_timestamps.json from the locked master: wav2vec2 CTC (fa.py) -> onset rules (refine.py). Beats S01-S12 (SCRIPT.md beat sheet) + cue frames."""
import json,math,re,hashlib
LOCK=r"D:\3d shorts\skybullet\skybullet_vo_LOCKED.wav"
T=open("../../vo_clean.txt",encoding="utf8").read().split()
R=json.load(open("A_refined.json"));F=json.load(open("A_fa.json"));assert [r["w"] for r in R]==T
M=json.load(open(r"D:\3d shorts\skybullet\skybullet_vo_LOCKED_meta.json"));N=M["N"]
S=[r["s"] for r in R];E=[f["e"] for f in F]
fr=lambda t:int(math.floor(t*30+1e-9))+1;key=[re.sub(r"\W","",w).lower() for w in T]
def at(phrase,start=0):
    p=phrase.split();return next(i for i in range(start,len(key)) if key[i:i+len(p)]==p)
B=[("S01","Muzzle flash, tip fills lens, rips up past balloons","you fire one"),
("S02","Flight clock slams in, ride beside the bullet","fortynine seconds later"),
("S03","Whip to shooter's face, dot in sky turns toward him (open loop)","it comes back"),
("S04","Altitude ladder 2.7 km, bullet slows to a dead hang","it climbs almost"),
("S05","Spin rings, gyro ring, drops tail first","still spinning it"),
("S06","Drag arrows vs gravity arrow balance, 330 km/h","the air brakes"),
("S07","Sound drop, base-first thud into plank","thats the lucky"),
("S08","Barrel tilts, ghost arc over city, 3 km, unaware person","tilt the barrel"),
("S09","San Juan map pin, yellow 19 pop","one new years"),
("S10","1919 Miami platform reveal","in nineteen nineteen"),
("S11","500 splashes ring the platform, two plop into the pail","over five hundred"),
("S12","Pull back to the armour roof, clang flips bullet up, loop to f1","the soldiers")]
idx=[];c=0
for b in B:c=at(b[2],c);idx.append(c)
beats=[]
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(T);fs=1 if z==0 else fr(S[i]);fe=fr(S[j])-1 if j<len(T) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,text=" ".join(T[i:j])))
cues={}
for name,ph,use_end,st in [("fire","fire",0,0),("bullet","bullet",0,0),("straight_up","straight up",0,0),("fortynine_pop","fortynine",0,0),("comes_back","back",0,0),("you_open_loop","you",0,9),
("climbs","climbs",0,0),("three_km_ladder","three",0,0),("hang_start","kilometres",1,0),("stops_dead","stops",0,0),("dead","dead",0,0),("spinning","spinning",0,0),("cant_turn","turn",0,0),
("falls_backwards","backwards",0,0),("air_brakes","brakes",0,0),("three_hundred_pop","three hundred",0,0),("hour_end","hour",1,0),("lucky_shot","lucky",0,0),("thud_shot","shot",0,40),
("tilt","tilt",0,0),("never_stops","stops",0,50),("point_first","point",0,0),("three_km_bracket","three",0,55),("someone","someone",0,0),("gun_end","gun",1,60),
("puerto_rico","puerto",0,0),("nineteen_pop","nineteen people",0,0),("one_died","died",0,0),("year_1919","nineteen nineteen",0,0),("us_army","army",0,0),("miami","miami",0,0),
("five_hundred_pop","five hundred",0,0),("splashed","splashed",0,0),("bucket","bucket",0,0),("soldiers","soldiers",0,0),("steel_roof_clang","steel",0,0),("roof","roof",0,0)]:
    k=at(ph,st);cues[name]=fr(E[k+len(ph.split())-1]) if use_end else fr(S[k])
words=[dict(i=i,word=w,start=S[i],end=E[i],frame_start=fr(S[i]),frame_end=fr(E[i])) for i,w in enumerate(T)]
out=dict(audio=LOCK,audio_sha256=hashlib.sha256(open(LOCK,"rb").read()).hexdigest(),script="skybullet\\vo_clean.txt (SCRIPT.md v1, approved 2026-12-17)",
 hook=dict(note="hook spliced from separate energetic take",take="hook_s23 (stab 0.5)",body="body_s23 (stab 0.75)",splice="skybullet\\vo_takes\\natural\\x_h23_b23.json",
 why_A="chosen by Claude (user delegated the pick 2026-12-17): widest hook melody (20.5 st range, +3.5 st over the calm read), best splice tone match (max 1.7 dB/oct)"),
 fps=30,frame_rule="frame = floor(t*30)+1",N=N,duration_s=M["duration_s"],speech_end_s=M["speech_end_s"],speech_end_frame=fr(M["speech_end_s"]),
 loudness=dict(I_LUFS=M["I"],TP_dBTP=M["TP"],LRA_LU=M["LRA"]),tempo=1.0,process="finish.py: pauses shortened only, no tempo change",
 method="wav2vec2 CTC forced alignment, then acoustic onset rules (refine.py); no hand spectrogram pass yet",word_count=len(T),words=words,beats=beats,cues=cues)
json.dump(out,open(r"D:\3d shorts\skybullet\skybullet_timestamps.json","w"),indent=1)
for b in beats:print(f"{b['id']} f{b['frame_start']}-{b['frame_end']} ({(b['frame_end']-b['frame_start']+1)/30:.2f}s) {b['text']}")
print(cues)
