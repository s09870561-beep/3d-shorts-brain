import sys,glob,os
from PIL import Image,ImageDraw
src,out,w,h,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
fs=sorted(glob.glob(src)); s=Image.new('RGB',(n*(w+5),((len(fs)+n-1)//n)*(h+22))); d=ImageDraw.Draw(s)
for i,f in enumerate(fs):
    m=Image.open(f).convert('RGB'); m.thumbnail((w,h)); x,y=(i%n)*(w+5),(i//n)*(h+22); s.paste(m,(x,y)); d.text((x+5,y+h+4),os.path.basename(f),fill='white')
s.save(out)
