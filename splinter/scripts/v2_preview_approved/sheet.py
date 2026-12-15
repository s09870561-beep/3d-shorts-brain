# grades the three stills and puts each one next to the v1 preview and Zack's matching frame
import glob,os
from PIL import Image,ImageDraw,ImageFont
from grade2 import grade
P="D:/3d shorts/"; T=P+"_temp/splinter/v2/"; O=P+"splinter/previews/stills_v2/"; os.makedirs(O,exist_ok=True); fn=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",30); W,H=540,960
for f,z,nm in((36,10,"1_skin_gives_way_f036"),(256,480,"2_hero_cell_f256"),(857,780,"3_skin_pops_f857")):
    g=grade(Image.open(T+f"F{f}.png")); g.save(O+nm+".png"); s=Image.new("RGB",(W*3+40,H+60),(18,18,20)); d=ImageDraw.Draw(s)
    for i,(im,t) in enumerate(((Image.open(glob.glob(P+f"reference/yGw0nhlUtkQ/frames30/f_{z:04d}.*")[0]),"Zack D. Films"),(Image.open(glob.glob(P+f"_temp/splinter/pv1/f_{f:04d}*.png")[0]),"Our preview v1"),(g,"New still (v2)"))): s.paste(im.convert("RGB").resize((W,H),Image.LANCZOS),(i*(W+20),60)); d.text((i*(W+20)+12,12),t,font=fn,fill=(240,240,240))
    s.save(O+"compare_"+nm+".png"); print(nm,g.size)
