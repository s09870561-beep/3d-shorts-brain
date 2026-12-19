import sys, subprocess, numpy as np
from PIL import Image
def stats(a):
    a=a.astype(float)/255; lin=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
    y=(.2126*a[...,0]+.7152*a[...,1]+.0722*a[...,2])*255
    h,w=y.shape; c=y[int(h*.3):int(h*.7),int(w*.25):int(w*.75)].mean(); e=np.concatenate([y[:int(h*.1)].ravel(),y[-int(h*.1):].ravel()]).mean()
    mx=a.max(2); mn=a.min(2); sat=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0).mean()
    return dict(mean=y.mean(),p05=np.percentile(y,5),p50=np.percentile(y,50),p95=np.percentile(y,95),std=y.std(),crush=(y<8).mean()*100,clip=(y>250).mean()*100,ce=c-e,sat=sat*100,rb=(a[...,0]-a[...,2]).mean()*100)
def vid(p,n=40):
    d=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout)
    out=[]
    for t in np.linspace(.5,d-.5,n):
        raw=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",p,"-frames:v","1","-vf","scale=270:480","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
        out.append(stats(np.frombuffer(raw,np.uint8).reshape(480,270,3)))
    return out
def agg(name,L):
    k=L[0].keys(); print(f"{name:22s}"+" ".join(f"{q}={np.mean([d[q] for d in L]):6.1f}" for q in k))
if __name__=="__main__":
    for p in sys.argv[1:]: agg(p.split('/')[-1][:22], vid(p))
