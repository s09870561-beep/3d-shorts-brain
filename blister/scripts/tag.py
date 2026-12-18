"""AST AudioSet tags.  tag.py files id:a:d ...   |  tag.py stem file.wav f0-f1 ..."""
import sys,os,subprocess,numpy as np,torch
os.environ["HF_HUB_OFFLINE"]="1"
from transformers import AutoFeatureExtractor,ASTForAudioClassification as A
n="MIT/ast-finetuned-audioset-10-10-0.4593";fe=AutoFeatureExtractor.from_pretrained(n);M=A.from_pretrained(n).eval();DS=["assets/blister/sfx/","assets/beesting/sfx/","assets/ingrown/sfx/","assets/skintag/sfx/"]
def rd(p,ss,d): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(ss),"-t",str(d),"-i",p,"-f","f32le","-ac","2","-ar","16000","-"],capture_output=True).stdout,np.float32).reshape(-1,2)[:,0]
def tag(x):
    x=x/(abs(x).max()+1e-9)*.5
    with torch.no_grad(): q=torch.sigmoid(M(**fe(x,sampling_rate=16000,return_tensors="pt")).logits)[0]
    v,i=q.topk(6);return ", ".join(f"{M.config.id2label[int(k)]} {float(a):.2f}" for a,k in zip(v,i))
if sys.argv[1]=="files":
    for q in sys.argv[2:]:
        i,a,d=q.split(":");p=next(D+i+".mp3" for D in DS if os.path.exists(D+i+".mp3"));x=rd(p,a,d);x=np.tile(x,max(1,int(np.ceil(16000*3/len(x)))));print(q,"|",tag(x),flush=True)
else:
    for q in sys.argv[3:]: a,b=map(int,q.split("-"));print(q,"|",tag(rd(sys.argv[2],(a-1)/30,(b-a)/30)),flush=True)
