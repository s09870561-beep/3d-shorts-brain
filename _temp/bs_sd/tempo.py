import subprocess,numpy as np,sys
from scipy.signal import butter,sosfiltfilt
from scipy.ndimage import uniform_filter1d
SR=48000;D="assets/beesting/sfx/"
def rd(i): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",D+i+".mp3","-f","f32le","-ac","2","-ar",str(SR),"-"],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
def env(x,lo,hi):
    y=sosfiltfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),x);return np.sqrt(uniform_filter1d(y*y,960)[::480])
for i,lo,hi in(("843467",40,200),("843467",1000,8000),("405127",40,200),("871122",300,1500),("387223",40,200)):
    try: x=rd(i)[:,0]
    except Exception as e:
        import os;x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","assets/ingrown/sfx/"+i+".mp3" if os.path.exists("assets/ingrown/sfx/"+i+".mp3") else "assets/skintag/sfx/"+i+".mp3","-f","f32le","-ac","2","-ar",str(SR),"-"],capture_output=True).stdout,np.float32).reshape(-1,2)[:,0].astype(float)
    e=env(x,lo,hi);o=np.maximum(0,np.diff(np.log(e+1e-5)));o-=o.mean();a=np.correlate(o,o,"full")[len(o)-1:];L=np.arange(25,220);k=L[np.argsort(-a[L])[:5]];
    ph=[o[np.arange(p,len(o)-1,50)].mean() for p in range(50)] ;print(i,lo,hi,"lags(s)",k/100,"bpm",np.round(6000/k,1),"phase@120bpm",np.argmax(ph)/100)
x=rd("843467")[:,0];
print("drum loop level by 2 s bar:",[int(20*np.log10(np.sqrt(np.mean(x[k*2*SR:(k+1)*2*SR]**2))+1e-9)) for k in range(len(x)//(2*SR))])
e=env(x,40,200);E=e/e.max()
print("bar pattern low band 16ths bars 0,4,8,12,16,20:")
for b in(0,4,8,12,16,20): print(b,[round(float(E[int((b*2+k/8)*100):int((b*2+k/8)*100)+10].max()),2) for k in range(16)])
