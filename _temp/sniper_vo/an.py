import soundfile as sf,numpy as np,sys
import scipy.signal as ss
x,sr=sf.read(sys.argv[1]); h=int(.005*sr); n=len(x)//h
r=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-9)
print('dur',len(x)/sr,'noise p1/p5/p10 dB',np.percentile(r,[1,5,10]).round(1),'speech p90',np.percentile(r,90).round(1),'DC',x.mean(), 'peak',abs(x).max())
q=np.convolve(r,np.ones(3)/3,'same')<-48
i=0
while i<n:
    if q[i]:
        j=i
        while j<n and q[j]:j+=1
        if (j-i)*.005>=.12: print(f'pause {i*.005:.3f}-{j*.005:.3f} = {(j-i)*.005:.3f}s  floor {r[i:j].mean():.1f}')
        i=j
    else:i+=1
f,P=ss.welch(x,sr,nperseg=8192);
for a,b in[(20,60),(60,120),(120,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,6000),(6000,9000),(9000,12000),(12000,16000),(16000,20000)]:
    m=(f>=a)&(f<b);print(a,b,round(10*np.log10(P[m].sum()*(f[1]-f[0])+1e-20),1))
