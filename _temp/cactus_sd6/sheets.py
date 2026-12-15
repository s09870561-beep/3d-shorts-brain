import numpy as np, subprocess
from PIL import Image, ImageDraw
W,H=150,266
raw=subprocess.run(["ffmpeg","-v","error","-i","D:/3d shorts/cactus/cactus_FINAL_1080x1920_no_captions.mp4","-vf",f"scale={W}:{H}","-pix_fmt","rgb24","-f","rawvideo","-"],capture_output=True).stdout
v=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
fr=list(range(1,895,3)); C,R=8,4
for s in range(0,len(fr),C*R):
    im=Image.new("RGB",(C*W,R*H)); d=ImageDraw.Draw(im)
    for k,f in enumerate(fr[s:s+C*R]):
        x,y=(k%C)*W,(k//C)*H; im.paste(Image.fromarray(v[f-1]),(x,y)); d.rectangle([x,y,x+38,y+16],fill=(0,0,0)); d.text((x+3,y+3),str(f),fill=(255,255,0))
    im.save(f"sheets/s_{fr[s]:03d}.jpg",quality=85)
print("ok")
