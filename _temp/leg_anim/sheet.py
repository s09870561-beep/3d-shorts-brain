import sys
from PIL import Image,ImageDraw
fr=sys.argv[3].split(","); n=int(sys.argv[4]) if len(sys.argv)>4 else 8; pre=sys.argv[1]; W=int(2160/n); H=W*16//9; R=(len(fr)+n-1)//n; S=Image.new("RGB",(W*n,H*R))
for i,f in enumerate(fr):
    im=Image.open("%s_%04d.png"%(pre,int(f))).convert("RGB").resize((W,H)); ImageDraw.Draw(im).text((4,2),f,fill=(255,0,0)); S.paste(im,((i%n)*W,(i//n)*H))
S.save(sys.argv[2])
