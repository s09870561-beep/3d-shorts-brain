import sys,subprocess,numpy as np
for i in sys.argv[1:]:
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"assets/blister/sfx/{i}.mp3","-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout,np.float32)
    h=128;w=np.hanning(1024);n=(len(x)-1024)//h;S=np.abs(np.fft.rfft(np.stack([x[k*h:k*h+1024]*w for k in range(n)])));o=np.maximum(0,np.diff(np.log1p(S*10),axis=0)).sum(1);o-=o.mean();fr=16000/h
    a=np.correlate(o,o,'full')[len(o)-1:];L=np.arange(int(fr*60/180),int(fr*60/60));c=sorted(L,key=lambda l:-a[l]/(len(o)-l))[:1];b=60*fr/c[0];m=S.mean(0);fq=np.arange(513)*16000/1024;cen=(m*fq).sum()/m.sum();r=np.sqrt(np.add.reduceat(x**2,np.arange(0,len(x),16000*2))/32000);print(i,f"{len(x)/16000:.1f}s bpm~{b:.1f} centroid {cen:.0f} Hz | level per 2 s:",np.round(20*np.log10(r/r.max()+1e-6)).astype(int).tolist())
