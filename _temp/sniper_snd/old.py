import soundfile as sf,numpy as np,json
from scipy.signal import butter,sosfilt
R="D:/3d shorts/";W=json.load(open(R+"sniper/sniper_timestamps.json"))["words"]
v,SR=sf.read(R+"sniper/sniper_vo_v3_LOCKED.wav");v=v if v.ndim==2 else np.stack([v,v],1);x,_=sf.read(R+"sniper/previews/v2_full.wav");n=min(len(v),len(x));v,x=v[:n],x[:n]
g=(v*x).sum()/(v*v).sum();b=x-g*v;bp=lambda q:sosfilt(butter(2,[600,5000],'band',fs=SR,output='sos'),q,axis=0);V,B=bp(g*v),bp(b);rms=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9)
m=[(rms(V[int(w['start']*SR):int(w['end']*SR)])-rms(B[int(w['start']*SR):int(w['end']*SR)]),w['word'],w['frame_start']) for w in W];print('OLD mix clarity median',round(np.median([a[0] for a in m]),1),[(w,f,round(a,1)) for a,w,f in sorted(m)[:10]])
