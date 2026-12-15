import sys, os, glob
from PIL import Image, ImageDraw
root=sys.argv[1]; fr=sorted(glob.glob(os.path.join(root,"frames30","f_*.jpg")))
out=os.path.join(root,"sheets4s"); os.makedirs(out,exist_ok=True)
tw,th=108,192
for start in range(0,len(fr),120):
    sel=fr[start:start+120:2]
    sh=Image.new("RGB",(tw*10,th*6)); d=ImageDraw.Draw(sh)
    for j,f in enumerate(sel):
        x,y=(j%10)*tw,(j//10)*th; sh.paste(Image.open(f).resize((tw,th)),(x,y))
        d.text((x+2,y+2),f"{(start+2*j)/30:.1f}",fill=(255,255,0))
    sh.save(os.path.join(out,f"s{start//30:02d}.jpg"),quality=80)
