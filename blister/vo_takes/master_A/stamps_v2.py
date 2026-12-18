"""blister_timestamps.json: forced alignment (fa.py) + onset rules (refine.py). Not hand-corrected on spectrograms."""
import json,math,os,hashlib
P=r"D:\3d shorts\blister";H=os.path.dirname(os.path.abspath(__file__));R=json.load(open(H+"/V2_refined.json"));F=json.load(open(H+"/V2_fa.json"));M=json.load(open(P+r"\blister_vo_v2_LOCKED_meta.json"));N=M["N"]
fr=lambda t:int(math.floor(t*30+1e-9))+1
B=[(0,"S01 pop, rip, germs walk in"),(13,"S02 not your shoe"),(19,"S03 your own bone"),(24,"S04 sock grips, bone slides"),(37,"S05 the tear"),(44,"S06 fluid cushion"),(56,"S07 new skin"),(66,"S08 eighty-three people"),(76,"S09 skin on hurt less"),(85,"S10 one tiny hole"),(99,"S11 never peel it"),(103,"S12 it is the bandage")]
W=[dict(i=i,word=r["w"],start=r["s"],end=min(f["e"],R[i+1]["s"] if i+1<len(R) else 1e9),frame_start=fr(r["s"]),frame_end=fr(f["e"])) for i,(r,f) in enumerate(zip(R,F))]
b=[]
for k,(i,n) in enumerate(B):
    j=B[k+1][0] if k+1<len(B) else len(W);b.append(dict(name=n,frame_start=1 if k==0 else W[i]["frame_start"],frame_end=W[j]["frame_start"]-1 if j<len(W) else N,text=" ".join(w["word"] for w in W[i:j])))
for x in b: print(x["frame_start"],x["frame_end"],x["name"],"|",x["text"])
L=P+r"\blister_vo_v2_LOCKED.wav";json.dump(dict(audio=L,audio_sha256=hashlib.sha256(open(L,"rb").read()).hexdigest(),fps=30,frame_rule="frame = floor(t*30)+1",N=N,duration_s=N/30,words=W,beats=b),open(P+r"\blister_timestamps.json","w"),indent=1)
