import numpy as np,soundfile as sf,scipy.signal as ss,glob,os
from scipy.ndimage import uniform_filter1d
x,S=sf.read("raw.wav")
PH=[("You're a dragon",0,1.25),("Breathe..explodes",1.3,4.0),("Unless..animal",4.2,6.3),("Never store fire",6.5,7.95),("Store two..touch",8.1,10.5),("But mix..mouth",10.7,11.95),("Goodbye face",12.08,13.2),("So you grow",13.38,15.8),("But the blast",16,18.6),("So add flap",18.75,20.6),("slams door",20.82,23.3),("You're safe",23.46,24.2),("one second",24.3,25.4),("cook inside",25.58,27.5),("you pulse",27.75,28.7),("hundreds..between",28.82,32.6),("Now breathe",32.85,33.8),("perfect flame",33.95,35.5),("that animal",35.75,36.5),("beetle",36.74,38.8),("butt",38.95,41.15)]
def lev(s):
    e=uniform_filter1d(s*s,480)[::480];return 10*np.log10(e[e>e.max()*1e-3].mean())
L=[lev(x[int(a*S):int(b*S)]) for _,a,b in PH];m=np.median(L)
def f0(s):
    r=[]
    for i in range(0,len(s)-2400,480):
        w=s[i:i+2400]*np.hanning(2400)
        if (w**2).mean()<1e-5:continue
        a=ss.correlate(w,w,"full","fft")[2399:];lo,hi=S//260,S//65;k=lo+a[lo:hi].argmax()
        if a[k]>.45*a[0]:r.append(S/k)
    return (np.median(r),np.percentile(r,90)) if r else (0,0)
for (n,a,b),l in zip(PH,L):
    s=x[int(a*S):int(b*S)];hb=ss.sosfilt(ss.butter(4,[5000,10500],"band",fs=S,output="sos"),s);print(f"{n:20s} {l-m:+.1f} dB  f0 %.0f/%.0f  sib pk {20*np.log10(np.sqrt(uniform_filter1d(hb*hb,480)).max())-l:+.1f}"%f0(s))
def ltas(p):
    y,r=sf.read(p);y=y if y.ndim==1 else y.mean(1);f,P=ss.welch(y,r,nperseg=8192);o=[]
    for c in (80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500,16000):
        k=(f>=c/1.122)&(f<c*1.122);o.append(10*np.log10(P[k].sum()+1e-16))
    o=np.array(o);return o-10*np.log10((10**(o/10))[3:16].sum())
R={"raw":"raw.wav","A":"A.wav","m2":"m2.wav","oldT1":"../superseded_t1/dragon_vo_LOCKED.wav","sniper":"../../../sniper/sniper_vo_v3_LOCKED.wav"}
d=glob.glob("../../../dam/**/dam_vo.wav",recursive=True)
if d:R["dam"]=d[0]
F=(80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500,16000)
T={k:ltas(v) for k,v in R.items()};print("Hz     "+" ".join(f"{k:>7s}" for k in T))
for i,c in enumerate(F):print(f"{c:6d} "+" ".join(f"{T[k][i]:7.1f}" for k in T))
