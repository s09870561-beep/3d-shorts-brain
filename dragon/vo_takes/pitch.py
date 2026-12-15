import glob,subprocess,numpy as np
S=16000
for f in sorted(glob.glob("lawrence_v4_t?.mp3")):
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar",str(S),"-af","lowpass=900","-f","f32le","-"],capture_output=True).stdout,np.float32)
    n=1024;T=[];P=[];E=[]
    for i in range(0,len(a)-n,160):
        w=a[i:i+n]*np.hanning(n);r=np.fft.irfft(abs(np.fft.rfft(w,4096))**2);e=r[0]
        if e<1e-9: continue
        lo,hi=S//320,S//65;k=lo+np.argmax(r[lo:hi])
        if r[k]/e>.55: T.append(i/S);P.append(S/k);E.append(e)
    T,P,E=map(np.array,(T,P,E));ok=E>E.max()*1e-3;T,P=T[ok],P[ok];st=12*np.log2(P/np.median(P))
    sp=lambda m:np.percentile(st[m],90)-np.percentile(st[m],10)
    print(f,"median %.0f Hz | spread all %.1f st | hook 0-6 s %.1f | middle %.1f | last 8 s %.1f"%(np.median(P),sp(T>=0),sp(T<6),sp((T>6)&(T<30)),sp(T>T[-1]-8)))
