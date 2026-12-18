"""beesting_timestamps.json: forced alignment (fa.py) + onset rules (refine.py). Starts checked by eye on spectrogram page p0 (within 1-2 frames); later pages not hand-corrected."""
import json,math,os,hashlib
P=r"D:\3d shorts\beesting";H=os.path.dirname(os.path.abspath(__file__));R=json.load(open(H+"/A_refined.json"));F=json.load(open(H+"/A_fa.json"));M=json.load(open(P+r"\beesting_vo_LOCKED_meta.json"));N=M["N"]
fr=lambda t:int(math.floor(t*30+1e-9))+1
B=[(0,"S01 the sting"),(9,"S02 still working"),(19,"S03 own muscles, own nerves"),(34,"S04 two blades"),(44,"S05 the pump"),(51,"S06 bananas"),(59,"S07 sting here"),(66,"S08 scrape it"),(78,"S09 seventy stings"),(87,"S10 no difference"),(94,"S11 get it out"),(102,"S12 or wait")]
W=[dict(i=i,word=r["w"],start=r["s"],end=min(f["e"],R[i+1]["s"] if i+1<len(R) else 1e9),frame_start=fr(r["s"]),frame_end=fr(f["e"])) for i,(r,f) in enumerate(zip(R,F))]
b=[]
for k,(i,n) in enumerate(B):
    j=B[k+1][0] if k+1<len(B) else len(W);b.append(dict(name=n,frame_start=1 if k==0 else W[i]["frame_start"],frame_end=W[j]["frame_start"]-1 if j<len(W) else N,text=" ".join(w["word"] for w in W[i:j])))
for x in b: print(x["frame_start"],x["frame_end"],x["name"],"|",x["text"])
L=P+r"\beesting_vo_LOCKED.wav";json.dump(dict(audio=L,audio_sha256=hashlib.sha256(open(L,"rb").read()).hexdigest(),fps=30,frame_rule="frame = floor(t*30)+1",N=N,duration_s=N/30,words=W,beats=b,clock=dict(start_frame=77,zero_frame=677)),open(P+r"\beesting_timestamps.json","w"),indent=1)
