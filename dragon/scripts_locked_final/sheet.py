import sys
from PIL import Image,ImageDraw
import os,glob
# sheet.py <dir> <out> <cols> [frames comma]
d,o,c=sys.argv[1],sys.argv[2],int(sys.argv[3]); F=sorted(glob.glob(d+"/f_*.png"))
if len(sys.argv)>4:
    w=set()
    for p in sys.argv[4].split(","):
        p,_,st=p.partition(":"); q=p.split("-"); w|=set(range(int(q[0]),int(q[-1])+1,int(st or 1)))
    F=[f for f in F if int(f[-8:-4]) in w]
W=int(sys.argv[5]) if len(sys.argv)>5 else 200; H=W*16//9; R=(len(F)+c-1)//c; S=Image.new("RGB",(c*W,R*H)); dr=ImageDraw.Draw(S)
for i,f in enumerate(F):
    S.paste(Image.open(f).convert("RGB").resize((W,H),Image.LANCZOS),((i%c)*W,(i//c)*H)); dr.text(((i%c)*W+4,(i//c)*H+3),str(int(f[-8:-4])),fill=(255,255,0))
S.save(o); print(len(F))
