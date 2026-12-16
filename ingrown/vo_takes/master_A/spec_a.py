import sys,json,numpy as np,soundfile as sf,scipy.signal as ss,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
# spec_a.py wav words.json prefix row_seconds
wav,wj,pre,r=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4])
x,S=sf.read(wav);x=np.pad(x,(0,6*S));f,t,P=ss.spectrogram(x,S,nperseg=720,noverlap=600,nfft=2048);P=10*np.log10(P+1e-12);k=f<9000
J=json.load(open(wj,encoding="utf8"));W=[(w["word"],w["start"]) for w in J["words"]] if isinstance(J,dict) else [(w["w"],w["s"]) for w in J]
top=np.percentile(P,99.7);D=(len(x)/S-6);pg=0
while pg*2*r<D:
    F,A=plt.subplots(2,1,figsize=(20,12))
    for q,ax in enumerate(A):
        a=(pg*2+q)*r-.05;m=(t>=a)&(t<=a+r+.1)
        if m.any():ax.imshow(P[k][:,m],origin="lower",aspect="auto",extent=[t[m][0],t[m][-1],0,9000],cmap="magma",vmin=top-62,vmax=top)
        for n,(w,s) in enumerate(W):
            if a<=s<=a+r+.1:ax.axvline(s,c="cyan",lw=1);ax.text(s+.01,8500-(n%3)*450,w,c="w",fontsize=13)
        ax.set_xticks(np.arange(np.ceil(a*10)/10,a+r+.1,.1));ax.tick_params(axis="x",labelrotation=90,labelsize=10);ax.set_xlim(a,a+r+.1)
    plt.tight_layout();plt.savefig(f"{pre}{pg}.png",dpi=80);plt.close();pg+=1
print(pg,"pages")
