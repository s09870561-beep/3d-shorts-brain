# cover.py : cover candidates from the graded master. Same look as the sniper and dragon covers.
import subprocess,io
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R="D:/3d shorts/";F=R+"assets/fonts/montserrat/Montserrat-ExtraBold.ttf"
def grab(n):
    b=subprocess.run(["ffmpeg","-v","error","-i",R+"splinter/render_v2_master.mkv","-vf",f"select=eq(n\,{n-1})","-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True,check=True).stdout; return Image.open(io.BytesIO(b)).convert("RGB")
def cover(n,lines,y0):
    im=grab(n); sh=Image.new("L",im.size,0); d=ImageDraw.Draw(sh); y=y0; P=[]
    for t,s,c in lines:
        f=ImageFont.truetype(F,s); b=d.textbbox((0,0),t,font=f,stroke_width=8); x=(1080-(b[2]-b[0]))//2-b[0]; P.append((t,f,c,x,y-b[1])); d.text((x+4,y-b[1]+12),t,font=f,fill=210,stroke_width=14,stroke_fill=210); y+=b[3]-b[1]+14
    im.paste((8,6,5),(0,0),sh.filter(ImageFilter.GaussianBlur(16))); d=ImageDraw.Draw(im)
    for t,f,c,x,y in P: d.text((x,y),t,font=f,fill=c,stroke_width=8,stroke_fill=(20,20,20))
    return im
W,Y=(255,255,255),(255,201,46)
if __name__=="__main__":
    import sys
    C={"a":(331,[("YOUR BODY",110,W),("GOES TO WAR",118,Y)],1290),"b":(885,[("HOW YOUR BODY",92,W),("SPITS IT OUT",124,Y)],1290),"c":(177,[("YOUR BODY",110,W),("GOES TO WAR",118,Y)],1290)}
    ims=[cover(*C[k]) for k in "abc"]; s=Image.new("RGB",(1620,960))
    for i,m in enumerate(ims): s.paste(m.resize((540,960)),(i*540,0))
    s.save(R+"_temp/splinter/cover_options.jpg",quality=90)
    for k,m in zip("abc",ims): m.save(R+f"_temp/splinter/cover_{k}.png")
