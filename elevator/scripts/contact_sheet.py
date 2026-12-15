import sys, subprocess, numpy as np, glob, os
src=sys.argv[1]; out=sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 6
fs=sorted(glob.glob(os.path.join(src,"n_*.png"))); S=300
tiles=[]
for f in fs:
    raw=subprocess.run(["ffmpeg","-v","error","-i",f,"-vf",f"scale={S}:{S}:force_original_aspect_ratio=decrease,pad={S}:{S}:(ow-iw)/2:(oh-ih)/2:color=white","-pix_fmt","rgb24","-f","rawvideo","-"],capture_output=True).stdout
    tiles.append(np.frombuffer(raw,np.uint8).reshape(S,S,3))
rows=(len(tiles)+cols-1)//cols
img=np.zeros((rows*S,cols*S,3),np.uint8)
for i,t in enumerate(tiles): img[(i//cols)*S:(i//cols+1)*S,(i%cols)*S:(i%cols+1)*S]=t
subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{cols*S}x{rows*S}","-i","-",
  "-vf","drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text=' ':fontsize=1",out],input=img.tobytes(),check=True)
print(len(tiles))
