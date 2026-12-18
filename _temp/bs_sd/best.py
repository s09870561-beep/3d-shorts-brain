"""best.py id label-substrings(comma) win : scan a file for the windows that the tagger is surest about"""
import sys,os;sys.argv0=sys.argv;i,L,w=sys.argv[1],sys.argv[2].split(","),float(sys.argv[3]);sys.argv=["x","files"]
exec(open("_temp/bs_sd/tag.py").read());p=next(D+i+".mp3" for D in DS if os.path.exists(D+i+".mp3"));X=rd(p,0,60);ids=[k for k,v in M.config.id2label.items() if any(l.lower() in v.lower() for l in L)];R=[]
for a in np.arange(0,len(X)/16000-w,w/2):
    x=X[int(a*16000):int((a+w)*16000)]
    if abs(x).max()<.03*abs(X).max(): continue
    x=np.tile(x/(abs(x).max()+1e-9)*.5,max(1,int(np.ceil(3/w))))
    with torch.no_grad(): q=torch.sigmoid(M(**fe(x,sampling_rate=16000,return_tensors="pt")).logits)[0]
    k=max(ids,key=lambda k:float(q[k]));R.append((round(float(q[k]),2),round(float(a),2),M.config.id2label[k]))
print(i,sorted(R,reverse=True)[:7],flush=True)
