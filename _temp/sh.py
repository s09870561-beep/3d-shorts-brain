import sys
from PIL import Image, ImageDraw
fs=sys.argv[2:]; W,H=405,720; s=Image.new('RGB',(W*len(fs) if len(fs)<5 else W*((len(fs)+1)//2),H if len(fs)<5 else 2*H)); n=len(fs) if len(fs)<5 else (len(fs)+1)//2
for i,f in enumerate(fs):
    im=Image.open(f'D:/3d shorts/_temp/t{int(f):04d}.jpg').resize((W,H)); ImageDraw.Draw(im).text((6,6),f,fill=(255,255,0)); s.paste(im,(i%n*W,i//n*H))
s.save('D:/3d shorts/_temp/'+sys.argv[1]+'.jpg',quality=90)
