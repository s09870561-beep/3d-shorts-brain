import sys
from PIL import Image,ImageDraw
def sh(fr,out,c,w=150,h=267):
    s=Image.new('RGB',(c*(w+4),((len(fr)+c-1)//c)*(h+16)));d=ImageDraw.Draw(s)
    for i,f in enumerate(fr):
        m=Image.open(f'full/f_{f:04d}.png').convert('RGB').resize((w,h));x,y=(i%c)*(w+4),(i//c)*(h+16);s.paste(m,(x,y));d.text((x+3,y+h+2),str(f),fill='white')
    s.save(out)
a,b,st,out=sys.argv[1:5]; sh(list(range(int(a),int(b)+1,int(st))),out,12)
