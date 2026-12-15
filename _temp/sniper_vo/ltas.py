import soundfile as sf,numpy as np,scipy.signal as ss
def L(p):
    x,sr=sf.read(p); x=x if x.ndim==1 else x.mean(1)
    f,t,S=ss.spectrogram(x,sr,nperseg=4096,noverlap=2048); e=S.sum(0); S=S[:,e>e.max()*1e-3].mean(1)
    o=[]
    for c in C:
        m=(f>=c/2**(1/6))&(f<c*2**(1/6)); o.append(10*np.log10(S[m].sum()+1e-20))
    o=np.array(o); return o-10*np.log10(S[(f>200)&(f<4000)].sum())
C=np.array([63,80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500,15000,18000])
A=L('tight.wav');B=L(r'D:/3d shorts/dam/dam_vo.wav');E=L(r'D:/3d shorts/dam/dam_vo-enhanced-v2.wav')
for c,a,b,e in zip(C,A,B,E): print(f'{c:6d} sniper {a:6.1f} dam {b:6.1f} damEnh {e:6.1f}  diff {a-b:+.1f} {a-e:+.1f}')
x,sr=sf.read('raw_48k.wav')
for i in range(0,30): 
    s=x[i*240:(i+1)*240]; print(round(20*np.log10(np.sqrt((s**2).mean())+1e-9)),end=' ')
