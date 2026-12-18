import cv2,numpy as np,subprocess,sys
from scipy.signal import stft
out=[];L=sys.argv[2:]
for i in L:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'assets/beesting/sfx/{i}.mp3','-t','100','-f','f32le','-ac','2','-ar','22050','-'],capture_output=True).stdout,np.float32).reshape(-1,2);c=np.corrcoef(x.T)[0,1];m=x[:,0];T=len(m)/22050
    f,t,Z=stft(m,22050,nperseg=1024,noverlap=768);S=20*np.log10(abs(Z)+1e-7);fi=np.geomspace(80,10000,200);S=S[np.searchsorted(f,fi).clip(0,512)][::-1];hi=np.percentile(S,99.7);im=(np.clip((S-hi+60)/60,0,1)*255).astype(np.uint8);im=cv2.applyColorMap(cv2.resize(im,(620,200),interpolation=cv2.INTER_AREA),cv2.COLORMAP_INFERNO)
    for s in range(0,int(T)+1,max(1,round(T/10))): X=int(s/T*620);cv2.line(im,(X,188),(X,200),(255,255,255),1);cv2.putText(im,str(s),(X+2,198),0,.4,(255,255,255),1)
    cv2.putText(im,i,(5,18),0,.6,(0,255,0),2);out.append(cv2.copyMakeBorder(im,0,4,0,4,cv2.BORDER_CONSTANT));n=int(22050*max(.1,T/40));print(i,f"{T:.1f}s step {n/22050:.2f} corr {c:.2f}",[int(20*np.log10(np.sqrt(np.mean(m[j:j+n]**2))+1e-6)) for j in range(0,len(m)-n,n)])
while len(out)%3: out.append(out[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(out[k:k+3]) for k in range(0,len(out),3)]))
