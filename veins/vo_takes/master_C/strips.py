import json,numpy as np,soundfile as sf,scipy.signal as ss,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt,sys
x,S=sf.read("C.wav");f,t,P=ss.spectrogram(x,S,nperseg=480,noverlap=432,nfft=2048);P=10*np.log10(P+1e-12);k=f<8000;top=np.percentile(P,99.7)
fa=json.load(open("C_fa.json"));wh=json.load(open("C_whisper.json"));R=2.0;rows=6
for pg in range(3):
    F,A=plt.subplots(rows,1,figsize=(17,15))
    for q,ax in enumerate(A):
        a=(pg*rows+q)*R-.05;b=a+R+.1;m=(t>=a)&(t<=b)
        if not m.any():ax.axis("off");continue
        ax.imshow(P[k][:,m],origin="lower",aspect="auto",extent=[t[m][0],t[m][-1],0,8000],cmap="magma",vmin=top-60,vmax=top)
        for j in range(len(fa)):
            if a<=fa[j]["s"]<=b:ax.axvline(fa[j]["s"],c="cyan",lw=1.3);ax.text(fa[j]["s"]+.004,7200,f"{j}{fa[j]['w']}",c="cyan",fontsize=10)
            if a<=wh[j]["s"]<=b:ax.axvline(wh[j]["s"],c="lime",lw=1,ls="--")
        ax.set_xticks(np.arange(np.ceil(a*50)/50,b,.02));ax.tick_params(axis="x",labelrotation=90,labelsize=6);ax.set_xlim(a,b);ax.set_yticks([])
    plt.tight_layout();plt.savefig(f"spec/s{pg}.png",dpi=72);plt.close()
