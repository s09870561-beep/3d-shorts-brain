import sys
from PIL import Image
n,out,w=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]);F=sys.argv[4:]
a=[Image.open(f).convert("RGB") for f in F];a=[i.resize((w,int(i.height*w/i.width))) for i in a];h=a[0].height;r=-(-len(a)//n);c=Image.new("RGB",(n*w,r*h))
for k,i in enumerate(a):c.paste(i,((k%n)*w,(k//n)*h))
c.save(out,quality=88)
