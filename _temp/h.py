from PIL import Image, ImageDraw
import sys
fs=[int(x) for x in sys.argv[2:]]; n=min(10,(len(fs)+1)//2 if len(fs)>6 else len(fs)); w=2400//n; h=w*16//9; im=Image.new('RGB',(w*n,h*((len(fs)+n-1)//n)))
for i,f in enumerate(fs): a=Image.open(f't{f:04d}.jpg').resize((w,h)); ImageDraw.Draw(a).text((5,5),str(f),fill=(255,255,0)); im.paste(a,(i%n*w,i//n*h))
im.save(sys.argv[1]+'.jpg')
