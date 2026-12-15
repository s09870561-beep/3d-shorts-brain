import numpy as np,subprocess,json,sys,os
from scipy.signal import butter,sosfilt
from scipy.ndimage import uniform_filter1d
SR=48000; R='D:/3d shorts/'
ld=lambda p:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],stdout=subprocess.PIPE).stdout,np.float32).reshape(-1,2).astype(float)
bp=lambda x,lo,hi:sosfilt(butter(4,[lo,hi],'band',fs=SR,output='sos'),x,axis=0); r=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9)
def rep(n,dd,js,mix):
    W=json.load(open(R+js,encoding='utf-8'))['words']; vo=ld(dd+'stem_vo.wav'); a=np.zeros(len(vo),bool)
    for w in W: a[int(w['start']*SR):int(w['end']*SR)]=1
    v=bp(vo,300,5000); V=r(v[a]); VF=r(vo[a]); print(n)
    for k in ('hit','fx','foley','air','wh','mus','amb'):
        p=dd+f'stem_{k}.wav'
        if not os.path.exists(p): continue
        x=ld(p)[:len(vo)]; y=bp(x,300,5000); print(f'  {k:6s} phone-band vs voice: speech {r(y[a[:len(y)]])-V:6.1f} gaps {r(y[~a[:len(y)]])-V:6.1f} | full {r(x[a[:len(x)]])-VF:6.1f} / {r(x[~a[:len(x)]])-VF:6.1f}')
    m=ld(mix); e=uniform_filter1d((bp(m,300,7000)**2).mean(1),int(.2*SR))[::int(.1*SR)]; e=10*np.log10(e+1e-9); f=uniform_filter1d((m**2).mean(1),int(.2*SR))[::int(.1*SR)]; f=10*np.log10(f+1e-9); print('  200ms phone percentiles 5/25/50/75/95/max',np.round(np.percentile(e,[5,25,50,75,95,100]),1),'full',np.round(np.percentile(f,[5,25,50,75,95,100]),1), 'crest',round(20*np.log10(np.abs(m).max())-r(m),1))
    if n!='sniper': print('  phone 0.5s:',' '.join(f'{int(i*3+1)}:{e[i:i+5].mean():.0f}' for i in range(0,len(e)-5,5)))
rep('sniper',R+'sniper/audio/','sniper/sniper_timestamps.json',R+'sniper/audio/sniper_mix_FINAL.wav')
rep('freefall',R+'freefall/audio/','freefall/freefall_timestamps.json',R+'freefall/audio/freefall_mix_v1.wav')
