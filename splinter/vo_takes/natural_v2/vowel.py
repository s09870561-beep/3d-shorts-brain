import json,subprocess,numpy as np,glob
from scipy.linalg import solve_toeplitz
S=10000
def formants(s):
    s=np.append(s[0],s[1:]-.95*s[:-1])*np.hamming(len(s));r=np.correlate(s,s,'full')[len(s)-1:][:13]
    a=solve_toeplitz(r[:12],r[1:13]);R=np.roots(np.r_[1,-a]);R=R[R.imag>0]
    f=np.angle(R)*S/2/np.pi;b=-np.log(abs(R))*S/np.pi
    return sorted(x for x,y in zip(f,b) if 250<x<3500 and y<500)[:2]
for p in sorted(glob.glob('*.mp3')):
    z=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(S),"-f","f32le","-"],capture_output=True).stdout,np.float32).astype(float)
    al=json.load(open(p[:-4]+'.json'))['alignment'];t="".join(al['characters']);st,en=al['character_start_times_seconds'],al['character_end_times_seconds']
    out=[]
    for w,v in (("Pus.",1),("rush",1),("wood",1)):
        i=t.index(w);a,b=st[i],en[i+len(w.strip('.'))-1]
        seg=z[int(max(0,a-.05)*S):int((b+.05)*S)];n=300;F=[]
        E=np.array([np.sum(seg[k:k+n]**2) for k in range(0,len(seg)-n,50)])
        for k in np.flatnonzero(E>E.max()*.4):
            f=formants(seg[k*50:k*50+n])
            if len(f)==2:F.append(f)
        out.append(f"{w} {a:.2f}-{b:.2f}s F1/F2 {np.median(F,0).round()} n{len(F)}")
    print(p,' | '.join(out))
