import wave,numpy as np
w=wave.open("audio48.wav"); x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.; sr=48000
n=sr//30; F=len(x)//n; X=x[:F*n].reshape(F,n)*np.hanning(n); S=np.abs(np.fft.rfft(X,axis=1))**2; fr=np.fft.rfftfreq(n,1/sr)
B={"sub<90":(20,90),"low90-250":(90,250),"mid":(250,3000),"air>7k":(7000,16000)}
db={k:10*np.log10(S[:,(fr>=a)&(fr<b)].sum(1)/n+1e-9) for k,(a,b) in B.items()}
for k in("sub<90","air>7k"):
    v=db[k]; base=np.array([np.median(v[max(0,i-20):i+20]) for i in range(F)])
    r=np.convolve(v-base,np.ones(3)/3,"same"); pk=[i for i in range(2,F-2) if r[i]==r[i-2:i+3].max() and r[i]>9]
    print(k,[f"{i/30:.2f}s(+{r[i]:.0f})" for i in pk])
rms=20*np.log10(np.sqrt((X**2).mean(1))+1e-6); print("quietest 1/3s windows",[(round(i/3,2),round(float(rms[i*10:i*10+10].mean()),1)) for i in np.argsort([rms[i*10:i*10+10].mean() for i in range(F//10)])[:8]])
