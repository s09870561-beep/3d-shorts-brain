import glob,sys
from PIL import Image,ImageDraw
fs=sorted(glob.glob(sys.argv[1])); out=sys.argv[2]; c=int(sys.argv[3]); w,h=int(sys.argv[4]),int(int(sys.argv[4])*16/9)
S=Image.new("RGB",(c*w,-(-len(fs)//c)*h))
for i,f in enumerate(fs):
    im=Image.open(f).convert("RGB").resize((w,h)); ImageDraw.Draw(im).text((4,4),f[-8:-4],fill="red"); S.paste(im,(i%c*w,i//c*h))
S.save(out,quality=88)
