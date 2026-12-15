import sys,glob
from PIL import Image,ImageDraw
fs=[int(x) for x in sys.argv[2].split(',')]; n=12; s=Image.new('RGB',(n*200,-(-len(fs)//n)*356))
for i,f in enumerate(fs): im=Image.open(f'render_full/f{f:04d}.png').resize((200,356),Image.LANCZOS); ImageDraw.Draw(im).text((4,340),str(f),fill=(255,255,0)); s.paste(im,(i%n*200,i//n*356))
s.save(sys.argv[1],quality=90)
