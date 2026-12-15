import sys,numpy as np
from scipy.io import wavfile
from scipy.signal import stft
sr,x=wavfile.read(sys.argv[1]);x=x.astype(float)/32768
m=x.mean(1);s=(x[:,0]-x[:,1])/2
db=lambda v:20*np.log10(np.sqrt(np.mean(v**2))+1e-9)
print('mid',db(m),'side',db(s))
h=sr//30;n=len(m)//h;R=np.array([db(m[i*h:(i+1)*h]) for i in range(n)])
print('frame rms p5/50/95',np.percentile(R,[5,50,95]),'frames<-40dB',np.where(R<-40)[0])
f,t,Z=stft(m,sr,nperseg=2048,noverlap=2048-h);P=abs(Z)**2
lo=10*np.log10(P[(f>25)&(f<90)].sum(0)+1e-12);hi=10*np.log10(P[(f>7000)].sum(0)+1e-12)
for nm,b in(('LOW 25-90Hz',lo),('HIGH >7k',hi)):
    print(nm,'per-second mean:',' '.join(f"{b[i:i+30].mean():.0f}" for i in range(0,len(b),30)))
    d=b[2:]-b[:-2];k=[]
    for i in np.argsort(-d):
        if b[i+2]>np.percentile(b,85) and all(abs(i-j)>8 for j in k):k.append(i)
        if len(k)==25:break
    print(nm,'onsets s:',sorted(round((i+2)/30,2) for i in k))
