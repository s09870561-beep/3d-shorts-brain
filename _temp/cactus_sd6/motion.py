import numpy as np, subprocess, json
W,H=135,240
raw=subprocess.run(["ffmpeg","-v","error","-i","D:/3d shorts/cactus/cactus_FINAL_1080x1920_no_captions.mp4","-vf",f"scale={W}:{H}","-pix_fmt","gray","-f","rawvideo","-"],capture_output=True).stdout
v=np.frombuffer(raw,np.uint8).reshape(-1,H,W).astype(float); n=len(v)
d=[0.]+[float(np.abs(v[i]-v[i-1]).mean()) for i in range(1,n)]
d.append(float(np.abs(v[0]-v[-1]).mean()))  # seam
json.dump(d,open("motion.json","w"))
for i in range(0,n,3): print(i+1, round(d[i],1), "#"*int(min(60,d[i]*2)))
