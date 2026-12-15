# pk.py <frames dir> <out> f1 f2 ... : contact sheet of rendered frames
import sys,os
from PIL import Image,ImageDraw
d,o=sys.argv[1:3]; fs=[int(x) for x in sys.argv[3:] if os.path.exists(f"{d}/f_{int(x):04d}.png")]; n=(len(fs)+6)//7; W=Image.new("RGB",(280*7,498*n)); dr=ImageDraw.Draw(W)
for i,f in enumerate(fs): W.paste(Image.open(f"{d}/f_{f:04d}.png").convert("RGB").resize((280,498)),(i%7*280,i//7*498)); dr.text((i%7*280+8,i//7*498+8),str(f),fill="white",stroke_width=2,stroke_fill="black")
W.save(o); print(fs)
