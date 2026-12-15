import numpy as np, subprocess, json
W,H=180,320
raw=subprocess.run(["ffmpeg","-v","error","-i","D:/3d shorts/cactus/cactus_FINAL_1080x1920_no_captions.mp4","-vf",f"scale={W}:{H}","-pix_fmt","gray","-f","rawvideo","-"],capture_output=True).stdout
v=np.frombuffer(raw,np.uint8).reshape(-1,H,W).astype(float); n=len(v)
win=np.outer(np.hanning(H),np.hanning(W))
def pc(a,b):
    A=np.fft.fft2((a-a.mean())*win); B=np.fft.fft2((b-b.mean())*win); R=A*np.conj(B); R/=np.abs(R)+1e-9
    r=np.real(np.fft.ifft2(R)); i=np.unravel_index(r.argmax(),r.shape); dy,dx=i
    if dy>H//2: dy-=H
    if dx>W//2: dx-=W
    return dx,dy,r.max()
out=[]
for i in range(n):
    a=v[i]; b=v[i-1] if i else v[-1]
    dx,dy,q=pc(a,b); out.append((int(dx),int(dy),float(q)))
md=json.load(open("motion.json"))
json.dump({"flow":out,"diff":md},open("flow.json","w"))
for i in range(0,n):
    dx,dy,q=out[i]
    if md[i]>4: print(i+1,f"diff {md[i]:5.1f} dx {dx:4d} dy {dy:4d} q {q:.2f}")
