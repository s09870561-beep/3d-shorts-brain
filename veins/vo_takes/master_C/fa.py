"""CTC forced alignment (torchaudio WAV2VEC2_ASR_LARGE_LV60K_960H, char level) of C.wav to vo_clean.txt. Writes C_fa.json (word start/end in master seconds)."""
import os,re,json,torch,torchaudio,numpy as np,soundfile as sf,scipy.signal as ss
os.environ.setdefault("TORCH_HOME",r"D:\3d shorts\_temp\torch_hub")
B=torchaudio.pipelines.WAV2VEC2_ASR_LARGE_LV60K_960H;m=B.get_model().eval();lab=B.get_labels();d={c:i for i,c in enumerate(lab)}
x,sr=sf.read("C.wav");x=ss.resample_poly(x,1,3).astype(np.float32)  # 48k->16k
raw=open("../../vo_clean.txt",encoding="utf8").read().split()
words=[re.sub(r"[^A-Z']","",w.upper().replace("’","'")) for w in raw]
tok=[];own=[]
for k,w in enumerate(words):
    for c in w:tok.append(d[c]);own.append(k)
    if k<len(words)-1:tok.append(d["|"]);own.append(-1)
with torch.inference_mode():em,_=m(torch.from_numpy(x)[None]);em=torch.log_softmax(em,-1)
al,sc=torchaudio.functional.forced_align(em,torch.tensor([tok],dtype=torch.int32),blank=0)
al=al[0].tolist();sc=sc[0].exp().tolist();ratio=len(x)/em.shape[1]/16000
# token spans
sp=[];i=0;ti=-1;prev=0
for f,t in enumerate(al):
    if t!=0 and (t!=prev or f==0 or al[f-1]==0 and False):pass
    prev=t
spans=torchaudio.functional.merge_tokens(torch.tensor(al),torch.tensor(sc))
assert len(spans)==len(tok),(len(spans),len(tok))
out=[]
for k,w in enumerate(raw):
    s=[sp for sp,o in zip(spans,own) if o==k]
    out.append(dict(w=w,s=round(s[0].start*ratio,3),e=round(s[-1].end*ratio,3),score=round(float(np.mean([q.score for q in s])),2)))
json.dump(out,open("C_fa.json","w"),indent=0)
wh=json.load(open("C_whisper.json"))
for n,(o,h) in enumerate(zip(out,wh)):print(n,o["w"],o["s"],o["e"],o["score"],"wh",h["s"],round(o["s"]-h["s"],3))
