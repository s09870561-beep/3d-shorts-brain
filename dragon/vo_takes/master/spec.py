import sys,json,numpy as np,soundfile as sf,scipy.signal as ss,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
x,S=sf.read("tight.wav");x=np.pad(x,(0,S));f,t,P=ss.spectrogram(x,S,nperseg=720,noverlap=600,nfft=2048);P=10*np.log10(P+1e-12);k=f<8000
try: W=[(w["word"],w["start"]) for w in json.load(open("stamps.json",encoding="utf8"))["words"]]
except Exception: W=[(w["w"],w["s"]) for w in json.load(open("tight_whisper.json"))]
if len(sys.argv)>1: W=[(w["w"],w["s"]) for w in json.load(open("tight_whisper.json"))]
r=4.8
for pg in range(4):
    F,A=plt.subplots(2,1,figsize=(20,12))
    for q,ax in enumerate(A):
        a=(pg*2+q)*r-.05;m=(t>=a)&(t<=a+r+.1);ax.imshow(P[k][:,m],origin="lower",aspect="auto",extent=[a,a+r+.1,0,8000],cmap="magma",vmin=-95,vmax=-35)
        for n,(w,s) in enumerate(W):
            if a<=s<=a+r+.1: ax.axvline(s,c="cyan",lw=1);ax.text(s+.01,7500-(n%3)*450,w,c="w",fontsize=13)
        ax.set_xticks(np.arange(np.ceil(a*10)/10,a+r+.1,.1));ax.tick_params(axis="x",labelrotation=90,labelsize=10);ax.set_xlim(a,a+r+.1)
    plt.tight_layout();plt.savefig(f"spec{pg}.png",dpi=80);plt.close()
