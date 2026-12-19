import numpy as np, soundfile as sf, json
R='D:/3d shorts/snowsniper/'
x,sr=sf.read(R+'audio/ss_mix_v1.wav', always_2d=True)
print('sr',sr,'len',len(x),'dur',len(x)/sr,'frames',len(x)/sr*30)
print('peak',20*np.log10(np.abs(x).max()),'clipped samples(>=0.999)',int((np.abs(x)>=0.999).sum()))
print('DC L/R', x.mean(0))
m=(x[:,0]+x[:,1])/2; s=(x[:,0]-x[:,1])/2
print('corr L/R', np.corrcoef(x[:,0],x[:,1])[0,1], 'mono vs stereo rms dB', 20*np.log10(np.sqrt((m**2).mean())/np.sqrt((x**2).mean())))
# clicks: second difference outliers relative to local rms
d2=np.abs(np.diff(m,2))
win=480
loc=np.sqrt(np.convolve(m**2,np.ones(win)/win,'same'))[1:-1]+1e-5
ratio=d2/loc
idx=np.where(ratio>8)[0]
# group
grp=[]
for i in idx:
    if not grp or i-grp[-1][-1]>sr*0.01: grp.append([i])
    else: grp[-1].append(i)
print('click candidates (d2/localRMS>8):', [(round(g[0]/sr*30+1,1), round(float(ratio[g].max()),1)) for g in grp][:40], 'n',len(grp))
# silence / level per frame
rms=[20*np.log10(np.sqrt((m[int((f-1)/30*sr):int(f/30*sr)]**2).mean())+1e-9) for f in range(1,1054)]
print('min frame rms dB', round(min(rms),1), 'at f', int(np.argmin(rms))+1)
print('first 5 frames rms', [round(r,1) for r in rms[:5]], 'last 5', [round(r,1) for r in rms[-5:]])
print('first/last sample', x[0], x[-1], 'last 10ms rms', 20*np.log10(np.sqrt((m[-480:]**2).mean())), 'first 10ms', 20*np.log10(np.sqrt((m[:480]**2).mean())))
# onsets around sync points: find energy-rise frame in windows
def onset(f0,f1):
    a=int((f0-1)/30*sr); b=int((f1)/30*sr)
    seg=m[a:b]; hop=160
    e=np.array([np.sqrt((seg[i:i+hop]**2).mean()) for i in range(0,len(seg)-hop,hop)])
    de=np.diff(20*np.log10(e+1e-6))
    k=int(np.argmax(de))
    return round(f0+ (k*hop)/sr*30,2), round(float(de[k]),1)
for name,(a,b) in {'shot S07 f233':(226,240),'blast f246':(240,252),'shot S10 f376':(370,382),'flare f433':(428,440),'fire S17 f670':(664,676),'shatter f833':(826,840),'crosshair lock f118':(112,124)}.items():
    print(name, onset(a,b))
json.dump(rms, open(R+'reviews/qc/rms_per_frame.json','w'))
