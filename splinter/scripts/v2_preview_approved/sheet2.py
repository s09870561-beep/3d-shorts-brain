import sys
from PIL import Image
P="D:/3d shorts/_temp/splinter/v2/"; out=sys.argv[1]; L=sys.argv[2:]; n=6 if len(L)>4 else len(L); r=(len(L)+n-1)//n; s=Image.new("RGB",(330*n,587*r))
for i,x in enumerate(L):
    try: s.paste(Image.open(P+x+".png").resize((330,587)),(i%n*330,i//n*587))
    except Exception as e: print(e)
s.save(P+out+".png")
