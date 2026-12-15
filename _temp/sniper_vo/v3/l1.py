import json,re,numpy as np,soundfile as sf,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
x,sr=sf.read('tight.wav');R=[w for s in json.load(open('tight_whisper.json',encoding='utf-8'))['segments'] for w in s['words']]
fig,ax=plt.subplots(5,1,figsize=(22,22))
for a,(t0,t1) in zip(ax,[(0,4.2),(4,8.4),(8.2,12.6),(12.4,17.4),(17.2,21.2)]):
    s=x[int(t0*sr):int(t1*sr)];a.specgram(s,NFFT=768,noverlap=640,Fs=sr,xextent=(t0,t1),cmap='magma',vmin=-130,vmax=-40);a.set_ylim(0,12500);a.set_xlim(t0,t1);a.set_xticks(np.arange(t0,t1,.2).round(1))
    for L,y,c in((R,11400,'lime'),):
        for w in L:
            if t0<=w['start']<t1:a.axvline(w['start'],color=c,lw=1,ymin=.8 if c=='cyan' else 0);a.text(w['start']+.005,y,w['word'].strip(),color=c,fontsize=11)
plt.tight_layout();plt.savefig('l1.png',dpi=70)
