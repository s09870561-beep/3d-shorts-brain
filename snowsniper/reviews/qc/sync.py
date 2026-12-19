import numpy as np, soundfile as sf, cv2, csv
R='D:/3d shorts/snowsniper/'
h,sr=sf.read(R+'audio/stems_v1/hero.wav', always_2d=True); h=h.mean(1)
mx,_=sf.read(R+'audio/ss_mix_v1.wav', always_2d=True); mx=mx.mean(1)
def first_onset(sig,f0,f1,thr_db=20):
    a=int((f0-1)/30*sr); b=int((f1-1)/30*sr); seg=sig[a:b]
    hop=48; e=np.array([np.abs(seg[i:i+hop]).max() for i in range(0,len(seg)-hop,hop)])+1e-7
    base=np.median(e[:max(3,len(e)//6)])
    k=np.argmax(20*np.log10(e/base)>thr_db)
    return round(f0+k*hop/sr*30,2)
L={int(r['f']):float(r['luma']) for r in csv.DictReader(open(R+'reviews/evidence/frames.csv'))}
for name,(a,b) in {'S07 shot (fire=233)':(225,240),'S10 shot (376)':(368,384),'S17 fire (670)':(662,678),'S19 impact (833)':(826,840),'S04 lock click (117)':(110,124)}.items():
    o=first_onset(h,a,b)
    lum=' '.join('%d:%.0f'%(f,L[f]) for f in range(int(o)-3,int(o)+4))
    print(name,'hero-stem onset frame',o,'| mix onset',first_onset(mx,a,b,10),'| luma',lum)
