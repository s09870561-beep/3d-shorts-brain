"""Word starts placed by hand on the spectrogram of m2.wav (the v2 locked master). Writes stamps.json."""
import json,math,re,sys,numpy as np,soundfile as sf
sys.stdout.reconfigure(encoding="utf-8")
T=open("../../vo_clean.txt",encoding="utf8").read().split()
S=[float(v) for v in """.02 .24 .37 1.375 1.67 2.03 2.54 2.72 2.88 3.15 4.28 4.54 4.64 5.02 5.38 5.71
6.44 6.86 7.18 7.845 8.205 8.41 8.86 8.97 9.36 9.49 9.655 10.27 10.38 10.67 10.77 10.86 10.965 11.645 12.07
12.845 13.02 13.13 13.37 13.575 13.93 14.43 14.505 14.64 15.28 15.37 15.46 15.815 16.17 16.815 17.03 17.165
17.90 18.255 18.46 18.805 19.15 19.80 19.87 20.445 20.97 21.205 21.47 21.655
22.38 22.475 23.22 23.43 23.665 24.505 24.955 25.145 25.33 25.545 25.71
26.52 26.66 26.86 27.51 27.975 28.03 28.645 28.69 29.40 29.675 30.18 30.49 30.62 31.45 31.645 32.55 33.075 33.49
34.235 34.33 34.455 35.235 35.30 35.765 35.84 36.235 36.31 36.41 37.305 37.365 37.77 38.27 38.735 38.89 39.01""".split()]
print(len(T),len(S));assert len(T)==len(S) and all(a<b for a,b in zip(S,S[1:]))
M=json.load(open("m2_meta.json"));N=M["N"];x,sr=sf.read("m2.wav");assert len(x)==N*1600
from scipy.ndimage import uniform_filter1d
e=10*np.log10(np.maximum(uniform_filter1d(x*x,480),1e-12))[::240];q=e<-42;P=[];i=0
while i<len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]:j+=1
        if (j-i)*.005>=.15 and i:P.append((i*.005,j*.005))
        i=j
    else:i+=1
E=S[1:]+[M["speech_end_s"]]
for t in (13.52,16.75,18.225,21.12,24.905,29.17,32.985):
    k=max(i for i in range(len(S)) if S[i]<t);assert t<=E[k];E[k]=t
for a,b in P[:-1]:
    k=max(i for i in range(len(S)) if S[i]<a);E[k]=min(a,E[k]);d=S[k+1]-b;print(f"{a:.2f}-{b:.2f} {T[k]}|{T[k+1]} {d:+.3f}",end="  ")
    assert abs(d)<.02
fr=lambda t:int(math.floor(t*30+1e-9))+1;key=[re.sub(r"\W","",w).lower() for w in T]
B=[("B01","Breathe fire once, head explodes","youre a dragon"),("B02","One real animal (tease)","unless you copy"),("B03","Two liquids, ignite on touch","never store fire"),("B04","Mix in mouth: goodbye, face","but mix them"),("B05","Armored chamber grows","so you grow"),("B06","Blast shoots backward into fuel","but the blast"),("B07","One soft flap, door slams shut","so add one"),("B08","Safe one second, then cook inside","youre safe for"),("B09","Pulse: hundreds a second, cold fuel","so you pulse"),("B10","Now breathe: one perfect flame","now breathe one"),("B11","Beetle reveal","and that animal"),("B12","Boiling chemicals from its butt (loop)","it fires boiling")]
idx=[];c=0
for _,_,p in B:
    p=p.split();c=next(i for i in range(c,len(key)) if key[i:i+len(p)]==p);idx.append(c)
beats=[];print()
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(T);fs=1 if z==0 else fr(S[i]);fe=fr(S[j])-1 if j<len(T) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,speech_end_frame=fr(E[j-1]),text=" ".join(T[i:j])));print(f"{b[0]} f{fs}-{fe} {(fe-fs+1)/30:.2f}s {beats[-1]['text']}")
# loud moments inside a word, for impact keys
C=[("explodes: '-plodes' burst",3.43),("touch: vowel",9.74),("face: vowel",12.16),("chest: vowel",14.76),("blast: vowel",15.53),("backward: 'back' burst",16.255),("flap: vowel",19.30),("slams: vowel",20.70),("shut: vowel",21.84),("shut: final t",22.00),("cook: vowel",25.22),("pulse: vowel",26.92),("One (flame leaves): vowel",32.66),("flame: vowel",33.63),("beetle: 'bee' burst",35.435),("butt: burst",39.135)]
W=[dict(i=k,word=w,start=round(s,3),end=round(t,3),frame_start=fr(s),frame_end=fr(t)) for k,(w,s,t) in enumerate(zip(T,S,E))]
assert all(w["start"]<w["end"]<=v["start"]+1e-6 for w,v in zip(W,W[1:]))
json.dump(dict(audio=r"D:\3d shorts\dragon\dragon_vo_v2_LOCKED.wav",script=r"dragon\vo_clean.txt",fps=30,frame_rule="frame = floor(t*30)+1",N=N,duration_s=M["duration_s"],speech_end_s=M["speech_end_s"],speech_end_frame=fr(M["speech_end_s"]),loudness=dict(I_LUFS=M["I"],TP_dBTP=M["TP"],LRA_LU=M["LRA"]),tempo=1.0,word_count=len(W),words=W,beats=beats,impact_cues=[dict(name=n,t=t,frame=fr(t)) for n,t in C],silences=[dict(start=round(a,3),end=round(b,3),frame_start=fr(a),frame_end=fr(b)) for a,b in P]),open("stamps.json","w",encoding="utf8"),indent=1,ensure_ascii=False)
EL=json.load(open("m2_eleven.json"));d=np.array([w["s"] for w in EL])-np.array(S);print("ElevenLabs minus mine: median",np.median(d).round(3),"outliers",[(i,T[i],round(v,2)) for i,v in enumerate(d) if abs(v-np.median(d))>.17])
cum=0
for a,b,c,c0 in M["edits"]:
    t=c0-cum;cum+=c;s=x[int((t-.012)*sr):int((t+.012)*sr)];print(f"join {t:.2f}s {20*np.log10(np.sqrt((s**2).mean())+1e-9):.0f}dB",end=" | ")
print(f"\n{len(T)/M['speech_end_s']:.2f} words/s")
