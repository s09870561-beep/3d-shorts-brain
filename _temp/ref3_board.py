import sys
from PIL import Image
R="frames30/f_%05d.jpg"
def board(fr,out,w=480,cols=4):
    h=int(w*16/9); rows=(len(fr)+cols-1)//cols
    s=Image.new("RGB",(w*cols,h*rows))
    for i,f in enumerate(fr): s.paste(Image.open(R%f).resize((w,h),Image.LANCZOS),((i%cols)*w,(i//cols)*h))
    s.save(out,quality=88)
board([6,62,115,158,247,258,272,300],"key_a.jpg")
board([345,400,430,505,570,690,790,865],"key_b.jpg")
board([940,985,1050,1058,1062,1072,1085,1155],"key_c.jpg")
