"""python sfx_scan.py id...   duration, strongest separate events (second:level dB re file peak) of each recording"""
import sys,subprocess,numpy as np,os
D=["assets/blister/sfx/","assets/beesting/sfx/","assets/ingrown/sfx/","assets/skintag/sfx/"]
for i in sys.argv[1:]:
    p=next(d+i+".mp3" for d in D if os.path.exists(d+i+".mp3"));x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout,np.float32)
    h=160;e=20*np.log10(np.sqrt(np.add.reduceat(x**2,np.arange(0,len(x)-h,h))/h)+1e-7);e-=e.max();n=len(e);ev=[];q=e.copy()
    while len(ev)<12 and q.max()>-24: k=int(q.argmax());ev.append((k/100,round(float(q[k]))));q[max(0,k-35):k+35]=-99
    print(i,f"{len(x)/16000:.1f}s median {np.median(e):.0f} |"," ".join(f"{t:.2f}:{v}" for t,v in sorted(ev)))
