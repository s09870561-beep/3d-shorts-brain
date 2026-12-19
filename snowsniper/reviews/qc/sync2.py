import numpy as np, soundfile as sf, json
R='D:/3d shorts/snowsniper/'
h,sr=sf.read(R+'audio/stems_v1/hero.wav', always_2d=True); h=h.mean(1)
c=json.load(open(R+'audio/stems_v1/cues.json'))
for f0 in (233,376,670,833):
    print('cues at', f0, [x for x in c if abs(x[0]-f0)<1.01 and x[1] in ('49513','457528','167080','789222')])
    # per-half-frame peak
    s=''
    for q in np.arange(f0-3,f0+3,0.5):
        a=int((q-1)/30*sr); b=int((q-0.5)/30*sr)
        s+=' %.1f:%.0f'%(q,20*np.log10(np.abs(h[a:b]).max()+1e-9))
    print(s)
    # first sample above -20 dBFS in hero within f0-3..f0+3
    a=int((f0-4)/30*sr); seg=np.abs(h[a:a+int(8/30*sr)]); k=np.argmax(seg>10**(-18/20))
    print('  first > -18 dBFS at frame %.2f'%(f0-3+k/sr*30))
