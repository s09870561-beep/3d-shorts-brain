import os,sys,re
os.environ["TORCH_HOME"]=r"D:\3d shorts\_temp\torch_hub"
import torch,numpy as np,soundfile as sf,scipy.signal as ss,torchaudio
B=torchaudio.pipelines.WAV2VEC2_ASR_LARGE_LV60K_960H;m=B.get_model().eval();d={c:i for i,c in enumerate(B.get_labels())}
W=[re.sub(r"[^A-Z']","",w.upper()) for w in open("../hook_v2_words.txt").read().split()];t=[];o=[]
for k,w in enumerate(W):
    for c in w:t.append(d[c]);o.append(k)
    if k<len(W)-1:t.append(d["|"]);o.append(-1)
for f in sys.argv[1:]:
    x,_=sf.read(f);x=x if x.ndim==1 else x.mean(1);x=ss.resample_poly(x,1,3).astype(np.float32)
    with torch.inference_mode():e=torch.log_softmax(m(torch.from_numpy(x)[None])[0],-1)
    a,s=torchaudio.functional.forced_align(e,torch.tensor([t],dtype=torch.int32),blank=0);r=len(x)/e.shape[1]/16000;sp=torchaudio.functional.merge_tokens(a[0],s[0].exp())
    print(f," ".join(f"{w}:{[q for q,k in zip(sp,o) if k==i][0].start*r:.2f}-{[q for q,k in zip(sp,o) if k==i][-1].end*r:.2f}" for i,w in enumerate(W[:14])))
