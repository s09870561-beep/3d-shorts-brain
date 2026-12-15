import sys
from PIL import Image
ims=[Image.open(p) for p in sys.argv[2:]]; w,h=ims[0].size; s=Image.new("RGB",(w*len(ims),h)); [s.paste(i,(k*w,0)) for k,i in enumerate(ims)]; s.save(sys.argv[1])
