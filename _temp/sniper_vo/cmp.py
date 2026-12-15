import json,re,numpy as np,soundfile as sf,librosa,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(8,1,figsize=(24,30));res={}
for q,t in enumerate(('take1','take2')):
    x,sr=sf.read(f'v3/{t}.wav');W=[w for s in json.load(open(f'v3/{t}.json',encoding='utf-8'))['segments'] for w in s['words']]
    y=librosa.resample(x,orig_sr=sr,target_sr=16000);f0,vf,vp=librosa.pyin(y,fmin=65,fmax=350,sr=16000,frame_length=1024,hop_length=160);T=np.arange(len(f0))*.01
    st=12*np.log2(f0/np.nanmedian(f0));v=np.isfinite(st)
    print(t,'median f0',np.nanmedian(f0).round(1),'pitch SD st',np.nanstd(st).round(2),'p5-p95',np.round(np.nanpercentile(st,95)-np.nanpercentile(st,5),2),'voiced prob',np.nanmean(vp[v]).round(3),'low-prob words',[(w['word'],round(w['probability'],2)) for w in W if w['probability']<.75],'octave jumps',int((abs(np.diff(st))>7).sum()))
    P=[0,4.1,8.8,11.1,17.8,21.6,25.5,26.45 if q==0 else 26.4,30.3 if q==0 else 29.8,34.6 if q==0 else 33.9,35.7 if q==0 else 35.1,37.95 if q==0 else 37.3,99]
    for a,b in zip(P,P[1:]):
        m=(T>=a)&(T<b)&v;ww=[w for w in W if a<=(w['start']+w['end'])/2<b];s=x[int(a*sr):int(b*sr)];e=np.array([(s[i:i+480]**2).mean() for i in range(0,len(s)-480,480)]);g=10*np.log10(e[e>e.max()*1e-3].mean())
        d=ww[-1]['end']-ww[0]['start'];print(f"  {a:5.1f} sd {st[m].std():.1f} mean {st[m].mean():+.1f} max {np.percentile(st[m],97):+.1f} lvl {g:.1f} {len(ww)/d:.2f}w/s "+' '.join(w['word'].strip() for w in ww)[:60])
    for r in range(4):
        a=ax[r*2+q];t0=r*10.4;t1=t0+10.4;a.specgram(np.pad(x,(0,sr*3))[int(t0*sr):int(t1*sr)],NFFT=768,noverlap=512,Fs=sr,xextent=(t0,t1),cmap='magma',vmin=-140,vmax=-50);a.set_ylim(0,10000);a.set_title(t);m=(T>=t0)&(T<t1);a.plot(T[m],f0[m]*15,'c.',ms=3);a.set_xlim(t0,t1)
        for w in W:
            if t0<=w['start']<t1:a.text(w['start'],9200,w['word'].strip(),color='lime',fontsize=9)
plt.tight_layout();plt.savefig('v3/cmp.png',dpi=60)
