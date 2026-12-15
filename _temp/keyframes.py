import sys, os
from PIL import Image, ImageDraw
root, out = sys.argv[1], sys.argv[2]; ts=[float(x) for x in sys.argv[3].split(",")]
w,h=405,720; im=Image.new("RGB",(w*len(ts),h)); d=ImageDraw.Draw(im)
for k,t in enumerate(ts):
    f=os.path.join(root,"frames30",f"f_{int(round(t*30))+1:04d}.jpg")
    im.paste(Image.open(f).resize((w,h)),(k*w,0)); d.text((k*w+5,5),f"{t}s",fill=(255,255,0))
im.save(out,quality=88)
