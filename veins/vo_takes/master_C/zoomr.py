import json,numpy as np,soundfile as sf,scipy.signal as ss,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt,sys
x,S=sf.read("C.wav");f,t,P=ss.spectrogram(x,S,nperseg=480,noverlap=432,nfft=2048);P=10*np.log10(P+1e-12);k=f<8000;top=np.percentile(P,99.7)
fa=[dict(w=o["w"],s=o["s"]) for o in json.load(open("C_refined.json"))];wh=json.load(open("C_whisper.json"))
idx=[int(v) for v in sys.argv[2].split(",")];out=sys.argv[1]
n=len(idx);F,A=plt.subplots(n,1,figsize=(16,2.6*n))
for ax,i in zip(np.atleast_1d(A),idx):
    c=(fa[i]["s"]+wh[i]["s"])/2;a,b=c-.45,c+.45;m=(t>=a)&(t<=b)
    ax.imshow(P[k][:,m],origin="lower",aspect="auto",extent=[a,b,0,8000],cmap="magma",vmin=top-60,vmax=top)
    for j in range(len(fa)):
        if a<=fa[j]["s"]<=b:ax.axvline(fa[j]["s"],c="cyan",lw=1.5);ax.text(fa[j]["s"]+.005,7300,fa[j]["w"],c="cyan",fontsize=11)
        if a<=wh[j]["s"]<=b:ax.axvline(wh[j]["s"],c="lime",lw=1,ls="--");ax.text(wh[j]["s"]+.005,6400,wh[j]["w"],c="lime",fontsize=9)
    ax.set_xticks(np.arange(np.ceil(a*50)/50,b,.02));ax.tick_params(axis="x",labelrotation=90,labelsize=7);ax.set_xlim(a,b);ax.set_title(f"#{i} {fa[i]['w']}",fontsize=10,loc="left")
plt.tight_layout();plt.savefig(out,dpi=70)
